from unittest.mock import MagicMock

from app.jd.service import process_jd_pdf
from app.jd.models import JobDescription


def test_process_jd_pdf_success(monkeypatch):

    expected_jd = JobDescription(
        job_title="Python Developer",
        description="Looking for a Python developer.",
        required_skills=["Python", "SQL"]
    )

    mock_client = MagicMock()

    def mock_extract(pdf_path):
        assert pdf_path == "test_jd.pdf"
        return "Looking for a Python developer with SQL knowledge."

    def mock_parse(jd_text, client=None):
        assert "Python developer" in jd_text
        assert client is mock_client
        return expected_jd

    monkeypatch.setattr(
        "app.jd.service.extract_jd_text",
        mock_extract
    )

    monkeypatch.setattr(
        "app.jd.service.parse_job_description",
        mock_parse
    )

    result = process_jd_pdf("test_jd.pdf", client=mock_client)

    assert result is expected_jd