from app.models import (
    UserProfile,
    PersonalInfo,
    Skills,
    SkillCategory,
    OnlineProfiles,
    OnlineProfile,
    PositionOfResponsibility,
    ExtracurricularActivity
)


def test_user_profile_creation():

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
        ),

        online_profiles=OnlineProfiles(
            profiles=[
                OnlineProfile(
                    platform="GitHub",
                    url="https://github.com/example"
                ),
                OnlineProfile(
                    platform="LeetCode",
                    url="https://leetcode.com/example"
                )
            ]
        ),

        positions_of_responsibility=[
            PositionOfResponsibility(
                role="Treasurer",
                organisation="College Society",
                description=["Managed finances."]
            )
        ],

        extracurricular_activities=[
            ExtracurricularActivity(
                title="State-Level Tennis",
                description=["Represented state in tournaments."]
            )
        ]
    )

    assert profile.personal_info.name == "Rahul Sharma"
    assert len(profile.skills.categories) == 1
    assert len(profile.online_profiles.profiles) == 2
    assert profile.positions_of_responsibility[0].role == "Treasurer"
    assert profile.extracurricular_activities[0].title == "State-Level Tennis"