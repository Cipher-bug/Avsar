import pymupdf


def extract_jd_text(pdf_path: str) -> str:
    with pymupdf.open(pdf_path) as document:
        pages = []

        for page in document:
            pages.append(page.get_text("text"))

    text = "\n".join(pages).strip()

    if not text:
        raise ValueError("No text could be extracted from the JD PDF")

    return text