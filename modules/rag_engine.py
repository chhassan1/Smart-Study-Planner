
# Smart Study Planner - RAG Module

def extract_text_from_pdf(pdf_path):
    """
    Extract text from a student's PDF study material.
    """

    import fitz

    if not os.path.exists(pdf_path):
        raise FileNotFoundError("PDF file not found.")

    document = fitz.open(pdf_path)

    extracted_text = ""

    for page_number, page in enumerate(document, start=1):
        page_text = page.get_text()

        if page_text.strip():
            extracted_text += (
                f"\n[Page {page_number}]\n{page_text}"
            )

    document.close()

    return extracted_text
