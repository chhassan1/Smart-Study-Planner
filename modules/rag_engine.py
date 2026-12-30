
# Smart Study Planner - RAG Search Engine

import os
import pymupdf
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


def extract_text_from_pdf(pdf_path):
    """Extract text from PDF with page numbers."""

    if not os.path.exists(pdf_path):
        raise FileNotFoundError("PDF file not found.")

    document = pymupdf.open(pdf_path)
    pages = []

    for page_number, page in enumerate(document, start=1):
        page_text = page.get_text()

        if page_text.strip():
            pages.append({
                "page": page_number,
                "text": page_text
            })

    document.close()
    return pages


def chunk_text(pages, chunk_size=100, overlap=20):
    """Create topic-based chunks or ordinary overlapping chunks."""

    import re

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    chunks = []

    for page in pages:
        text = page["text"]

        matches = list(re.finditer(
            r"(?m)^\s*(\d+)\.\s+",
            text
        ))

        if not matches:
            words = text.split()
            start = 0

            while start < len(words):
                end = start + chunk_size

                chunks.append({
                    "text": " ".join(words[start:end]),
                    "page": page["page"]
                })

                start += chunk_size - overlap

            continue

        introduction = text[:matches[0].start()].strip()

        if introduction:
            chunks.append({
                "text": " ".join(introduction.split()),
                "page": page["page"]
            })

        for i, match in enumerate(matches):
            number = int(match.group(1))

            if number > 7:
                continue

            section_start = match.start()
            section_end = (
                matches[i + 1].start()
                if i + 1 < len(matches)
                else len(text)
            )

            section = text[section_start:section_end].strip()

            section = re.split(
                r"(?i)practice questions",
                section
            )[0].strip()

            if section:
                chunks.append({
                    "text": " ".join(section.split()),
                    "page": page["page"]
                })

    return chunks

def build_search_engine(chunks):
    """Create embeddings and a FAISS search index."""

    if not chunks:
        raise ValueError("No text chunks available.")

    model = SentenceTransformer("all-MiniLM-L6-v2")

    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        convert_to_numpy=True
    ).astype("float32")

    faiss.normalize_L2(embeddings)

    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    return model, index


def search_notes(question, chunks, model, index, top_k=3):
    """Find the most relevant PDF chunks for a question."""

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be positive.")

    if index.ntotal == 0:
        return []

    query_embedding = model.encode(
        [question],
        convert_to_numpy=True
    ).astype("float32")

    faiss.normalize_L2(query_embedding)

    scores, results = index.search(
        query_embedding,
        min(top_k, len(chunks))
    )

    search_results = []

    for score, chunk_index in zip(scores[0], results[0]):
        if chunk_index >= 0:
            search_results.append({
                "text": chunks[chunk_index]["text"],
                "page": chunks[chunk_index]["page"],
                "score": float(score)
            })

    return search_results



def get_verified_answer(question, chunks, model, index, top_k=3, min_similarity=0.35):
    """Return concise answers from study notes with page references."""
    import re

    results = search_notes(question, chunks, model, index, top_k)

    relevant_results = [
        result for result in results
        if result["score"] >= min_similarity
    ]

    if not relevant_results:
        return {
            "answer": "I could not find this answer in the uploaded study material.",
            "sources": []
        }

    stop_words = {
        "what", "is", "the", "a", "an", "of", "and", "to",
        "in", "for", "does", "do", "how", "are", "can",
        "explain", "define", "tell", "me", "about"
    }

    question_words = set(
        re.findall(r"\b\w+\b", question.lower())
    ) - stop_words

    candidates = []
    seen_sentences = set()

    for result in relevant_results:
        sentences = re.split(r"(?<=[.!?])\s+|\n+", result["text"])

        for sentence in sentences:
            sentence = re.sub(r"\s+", " ", sentence).strip()

            if not sentence or sentence.endswith("?"):
                continue

            normalized = sentence.lower()

            if normalized in seen_sentences:
                continue

            seen_sentences.add(normalized)

            if len(sentence.split()) < 5:
                continue

            if re.match(
                r"^(introduction|study notes|basic concepts|chapter|section)\b",
                sentence,
                re.IGNORECASE
            ):
                continue

            if re.match(r"^\d+[\.)]\s*", sentence):
                continue

            words = set(
                re.findall(r"\b\w+\b", sentence.lower())
            ) - stop_words

            overlap = len(question_words.intersection(words))

            if overlap > 0:
                candidates.append({
                    "sentence": sentence,
                    "overlap": overlap,
                    "similarity": result["score"],
                    "page": result["page"]
                })

    candidates.sort(
        key=lambda item: (
            item["overlap"],
            item["similarity"]
        ),
        reverse=True
    )

    selected = candidates[:2]

    if not selected:
        return {
            "answer": "I could not find a clear answer in the uploaded study material.",
            "sources": []
        }

    answer = " ".join(item["sentence"] for item in selected)

    sources = []
    seen_pages = set()

    for item in selected:
        page = item["page"]

        if page not in seen_pages:
            sources.append({
                "page": page,
                "similarity": round(item["similarity"], 3)
            })
            seen_pages.add(page)

    return {
        "answer": answer,
        "sources": sources
    }
