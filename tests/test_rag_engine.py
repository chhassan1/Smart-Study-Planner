
import pytest

from modules.rag_engine import (
    extract_text_from_pdf,
    chunk_text,
    build_search_engine,
    search_notes
)


def test_pdf_extraction(tmp_path):
    import pymupdf

    pdf_path = tmp_path / "sample.pdf"

    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), "Artificial Intelligence")
    document.save(str(pdf_path))
    document.close()

    pages = extract_text_from_pdf(str(pdf_path))

    assert len(pages) == 1
    assert pages[0]["page"] == 1
    assert "Artificial Intelligence" in pages[0]["text"]


def test_missing_pdf():
    with pytest.raises(FileNotFoundError):
        extract_text_from_pdf("missing_file.pdf")


def test_text_chunking():
    pages = [{
        "page": 1,
        "text": "one two three four five six seven eight"
    }]

    chunks = chunk_text(
        pages,
        chunk_size=4,
        overlap=1
    )

    assert len(chunks) == 3
    assert chunks[0]["page"] == 1
    assert "one two three four" == chunks[0]["text"]
    assert "four five six seven" == chunks[1]["text"]


def test_invalid_chunk_size():
    with pytest.raises(ValueError):
        chunk_text([], chunk_size=0)


def test_semantic_search():
    chunks = [
        {
            "text": "Artificial Intelligence is the simulation of human intelligence.",
            "page": 1
        },
        {
            "text": "Python is a programming language.",
            "page": 2
        }
    ]

    model, index = build_search_engine(chunks)

    results = search_notes(
        "What is Artificial Intelligence?",
        chunks,
        model,
        index,
        top_k=2
    )

    assert len(results) == 2
    assert results[0]["page"] == 1
    assert "Artificial Intelligence" in results[0]["text"]


def test_empty_search_question():
    with pytest.raises(ValueError):
        search_notes("", [], None, None)


import modules.rag_engine as rag_engine


def test_verified_answer_with_source(monkeypatch):
    def fake_search(*args, **kwargs):
        return [{
            "text": "AI is the simulation of human intelligence.",
            "page": 1,
            "score": 0.80
        }]

    monkeypatch.setattr(rag_engine, "search_notes", fake_search)

    result = rag_engine.get_verified_answer(
        "What is AI?", [], None, None
    )

    assert "simulation of human intelligence" in result["answer"]
    assert result["sources"][0]["page"] == 1


def test_verified_answer_not_found(monkeypatch):
    def fake_search(*args, **kwargs):
        return [{
            "text": "Some unrelated information.",
            "page": 1,
            "score": 0.20
        }]

    monkeypatch.setattr(rag_engine, "search_notes", fake_search)

    result = rag_engine.get_verified_answer(
        "Unrelated question?", [], None, None
    )

    assert result["sources"] == []
    assert "could not find" in result["answer"].lower()
