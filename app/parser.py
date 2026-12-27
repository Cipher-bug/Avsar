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

            # Extract words and their coordinates once per page
            words = page.get_text("words")

            for link in page.get_links():
                if link.get("uri"):
                    link_rect = link["from"]

                    matched_words = []

                    for word in words:
                        x0, y0, x1, y1, text = word[:5]

                        word_rect = pymupdf.Rect(x0, y0, x1, y1)
                        intersection = word_rect & link_rect

                        word_area = word_rect.get_area()
                        overlap_area = intersection.get_area()

                        # Include words with at least 50% overlap
                        if word_area > 0 and overlap_area / word_area >= 0.5:
                            block_no, line_no, word_no = word[5:8]

                            matched_words.append(
                                (block_no, line_no, word_no, text)
                            )

                    # Reconstruct anchor text in reading order
                    matched_words.sort(
                        key=lambda item: (item[0], item[1], item[2])
                    )

                    anchor_text = " ".join(
                        item[3] for item in matched_words
                    )

                    # Extract surrounding row context
                    context = " ".join(
                        w[4] for w in words
                        if min(w[3], link_rect.y1) - max(w[1], link_rect.y0)
                           > 0.5 * (w[3] - w[1])
                    )

                    links.append({
                        "page": page_num + 1,
                        "text": anchor_text,
                        "context": context,
                        "url": link["uri"],
                        "position": {
                            "x0": link_rect.x0,
                            "y0": link_rect.y0,
                            "x1": link_rect.x1,
                            "y1": link_rect.y1
                        }
                    })

    return links
