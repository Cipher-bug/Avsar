
import pytest
from unittest.mock import MagicMock

from app.gemini_client import extract_profile
from app.models import UserProfile, PersonalInfo, Skills


def create_mock_profile():

    return UserProfile(
        personal_info=PersonalInfo(
            name="Test Candidate",
            email="test@example.com"
        ),
        skills=Skills()
    )


def test_extract_profile_success():

    expected_profile = create_mock_profile()

    mock_client = MagicMock()

    mock_client.models.generate_content.return_value.parsed = (
        expected_profile
    )

    result = extract_profile(
        resume_text="Test resume content",
        resume_links=[],
        client=mock_client
    )

    assert result is expected_profile

    mock_client.models.generate_content.assert_called_once()

    call_args = mock_client.models.generate_content.call_args

    assert call_args.kwargs["model"] == "gemini-3.5-flash"
    assert call_args.kwargs["config"].response_schema == UserProfile


def test_extract_profile_invalid_response():

    mock_client = MagicMock()

    mock_client.models.generate_content.return_value.parsed = None

    with pytest.raises(ValueError, match="could not generate a valid profile"):

        extract_profile(
            resume_text="Test resume content",
            resume_links=[],
            client=mock_client
        )


def test_extract_profile_api_failure():

    mock_client = MagicMock()

    mock_client.models.generate_content.side_effect = RuntimeError(
        "API unavailable"
    )

    with pytest.raises(RuntimeError, match="API unavailable"):

        extract_profile(
            resume_text="Test resume content",
            resume_links=[],
            client=mock_client
        )
