
import json

from app.models import UserProfile, PersonalInfo, Skills
from app.profile_store import save_profile, load_profile


def create_test_profile():
    return UserProfile(
        personal_info=PersonalInfo(
            name="Rahul Sharma",
            email="rahul@example.com"
        ),
        skills=Skills()
    )


def test_save_profile(tmp_path):
    profile = create_test_profile()

    file_path = tmp_path / "data" / "test_profile.json"

    save_profile(profile, str(file_path))

    assert file_path.exists()

    with open(file_path, "r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data["personal_info"]["name"] == "Rahul Sharma"
    assert saved_data["personal_info"]["email"] == "rahul@example.com"


def test_load_profile(tmp_path):
    profile = create_test_profile()

    file_path = tmp_path / "test_profile.json"

    save_profile(profile, str(file_path))

    loaded_profile = load_profile(str(file_path))

    assert isinstance(loaded_profile, UserProfile)
    assert loaded_profile.personal_info.name == "Rahul Sharma"
    assert loaded_profile.personal_info.email == "rahul@example.com"
