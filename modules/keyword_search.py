
import re

def keyword_search(question, chunks, top_k=3):
    if not question.strip():
        raise ValueError("Question cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be positive.")

    question_words = set(
        re.findall(r"\\b\\w+\\b", question.lower())
    )

    results = []

    for chunk in chunks:
        text_words = set(
            re.findall(r"\\b\\w+\\b", chunk["text"].lower())
        )

        matched_words = question_words.intersection(text_words)

        if matched_words:
            score = len(matched_words) / len(question_words)

            results.append({
                "text": chunk["text"],
                "page": chunk["page"],
                "score": score
            })

    results.sort(key=lambda item: item["score"], reverse=True)

    return results[:top_k]
