
# Smart Study Planner - RAG Module

import os
import pymupdf


def extract_text_from_pdf(pdf_path):
    """Extract text from a student's PDF study material."""

    if not os.path.exists(pdf_path):
        raise FileNotFoundError("PDF file not found.")

    document = pymupdf.open(pdf_path)
    extracted_text = ""

    for page_number, page in enumerate(document, start=1):
        page_text = page.get_text()

        if page_text.strip():
            extracted_text += (
                f"\n[Page {page_number}]\n{page_text}"
            )

    document.close()
    return extracted_text


def chunk_text(text, chunk_size=100, overlap=20):
    """Divide text into smaller overlapping chunks."""

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap

    return chunks
