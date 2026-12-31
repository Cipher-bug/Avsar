import pytest
import pymupdf

from app.jd.pdf_parser import extract_jd_text


def create_test_pdf(tmp_path, text):

    pdf_path = tmp_path / "test_jd.pdf"

    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((50, 50), text)
    document.save(pdf_path)
    document.close()

    return str(pdf_path)


def test_extract_jd_text_success(tmp_path):

    pdf_path = create_test_pdf(
        tmp_path,
        "Python Developer required. Knowledge of SQL preferred."
    )

    result = extract_jd_text(pdf_path)

    assert "Python Developer required" in result
    assert "SQL preferred" in result


def test_extract_jd_text_empty_pdf(tmp_path):

    pdf_path = create_test_pdf(tmp_path, "")

    with pytest.raises(ValueError, match="No text could be extracted"):
        extract_jd_text(pdf_path)


def test_extract_jd_text_invalid_pdf():

    with pytest.raises(Exception):
        extract_jd_text("nonexistent_file.pdf")