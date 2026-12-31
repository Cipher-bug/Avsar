import pytest
from unittest.mock import MagicMock

from app.jd.parser import parse_job_description
from app.jd.models import JobDescription


def create_mock_jd():
    return JobDescription(
        job_title="Python Developer",
        company="Test Company",
        description="Looking for a Python developer.",
        required_skills=["Python", "SQL"],
        preferred_skills=["Docker"],
        experience_required="1 year"
    )


def test_parse_job_description_success():

    expected_jd = create_mock_jd()
    mock_client = MagicMock()

    mock_client.models.generate_content.return_value.parsed = expected_jd

    result = parse_job_description(
        jd_text="Python Developer required.",
        client=mock_client
    )

    assert result is expected_jd
    mock_client.models.generate_content.assert_called_once()

    call_args = mock_client.models.generate_content.call_args

    assert call_args.kwargs["model"] == "gemini-3.5-flash"
    assert call_args.kwargs["config"].response_schema == JobDescription


def test_parse_job_description_invalid_response():

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value.parsed = None

    with pytest.raises(ValueError, match="could not generate a valid job description"):
        parse_job_description(
            jd_text="Python Developer required.",
            client=mock_client
        )


def test_parse_job_description_empty_input():

    mock_client = MagicMock()

    with pytest.raises(ValueError, match="cannot be empty"):
        parse_job_description("   ", client=mock_client)

    mock_client.models.generate_content.assert_not_called()


def test_parse_job_description_api_failure():

    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = RuntimeError(
        "API unavailable"
    )

    with pytest.raises(RuntimeError, match="API unavailable"):
        parse_job_description(
            jd_text="Python Developer required.",
            client=mock_client
        )



