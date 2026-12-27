
import pymupdf

from app.parser import extract_text, extract_links


def create_test_pdf(pdf_path):
    """Create a synthetic PDF containing text and hyperlinks."""

    document = pymupdf.open()
    page = document.new_page(width=600, height=800)

    # Insert contact-section text
    page.insert_text((72, 100), "GitHub")
    page.insert_text((150, 100), "LeetCode")

    # Insert a project-section link
    page.insert_text((72, 200), "CP Tracker")
    page.insert_text((400, 200), "Live")

    # Find exact text positions
    github_rect = page.search_for("GitHub")[0]
    leetcode_rect = page.search_for("LeetCode")[0]
    live_rect = page.search_for("Live")[0]

    # Attach hyperlinks to the text
    page.insert_link({
        "kind": pymupdf.LINK_URI,
        "from": github_rect,
        "uri": "https://github.com/example"
    })

    page.insert_link({
        "kind": pymupdf.LINK_URI,
        "from": leetcode_rect,
        "uri": "https://leetcode.com/example"
    })

    page.insert_link({
        "kind": pymupdf.LINK_URI,
        "from": live_rect,
        "uri": "https://example.com/project"
    })

    document.save(pdf_path)
    document.close()


def test_extract_text(tmp_path):
    pdf_path = tmp_path / "test_resume.pdf"

    create_test_pdf(pdf_path)

    text = extract_text(str(pdf_path))

    assert "GitHub" in text
    assert "LeetCode" in text
    assert "CP Tracker" in text


def test_extract_links(tmp_path):
    pdf_path = tmp_path / "test_resume.pdf"

    create_test_pdf(pdf_path)

    links = extract_links(str(pdf_path))

    assert len(links) == 3

    assert links[0]["text"] == "GitHub"
    assert links[0]["url"] == "https://github.com/example"

    assert links[1]["text"] == "LeetCode"
    assert links[1]["url"] == "https://leetcode.com/example"

    assert links[2]["text"] == "Live"
    assert links[2]["url"] == "https://example.com/project"


def test_link_context_and_position(tmp_path):
    pdf_path = tmp_path / "test_resume.pdf"

    create_test_pdf(pdf_path)

    links = extract_links(str(pdf_path))

    github_link = links[0]

    assert "GitHub" in github_link["context"]

    assert github_link["page"] == 1

    assert github_link["position"]["x0"] < github_link["position"]["x1"]
    assert github_link["position"]["y0"] < github_link["position"]["y1"]
