import json
from app.models import (
    UserProfile,
    PersonalInfo,
    Skills,
    SkillCategory
)
from app.profile_store import save_profile, load_profile


def test_save_profile():

    profile = UserProfile(
        personal_info=PersonalInfo(
            name="Rahul Sharma",
            email="rahul@example.com"
        ),
        skills=Skills(
            categories=[
                SkillCategory(
                    category="Languages",
                    skills=["Python", "C++"]
                )
            ]
        )
    )

    save_profile(profile, "data/test_profile.json")

    with open("data/test_profile.json", "r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data["personal_info"]["name"] == "Rahul Sharma"
    assert saved_data["skills"]["categories"][0]["skills"] == ["Python", "C++"]

    print("Profile storage test passed!")


if __name__ == "__main__":
    test_save_profile()

loaded_profile = load_profile("data/test_profile.json")

print(loaded_profile.personal_info.name)
print(type(loaded_profile))