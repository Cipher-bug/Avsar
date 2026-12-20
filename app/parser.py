import pymupdf


def extract_text(pdf_path: str) -> str:
    with pymupdf.open(pdf_path) as document:
        pages = []

        for page in document:
            pages.append(page.get_text("text"))

    return "\n".join(pages)


def extract_links(pdf_path: str) -> list[dict]:
    links = []

    with pymupdf.open(pdf_path) as document:
        for page_num, page in enumerate(document):
            for link in page.get_links():
                if link.get("uri"):
                    rect = link["from"]

                    links.append({
                        "page": page_num + 1,
                        "url": link["uri"],
                        "position": {
                            "x0": rect.x0,
                            "y0": rect.y0,
                            "x1": rect.x1,
                            "y1": rect.y1
                        }
                    })

    return links