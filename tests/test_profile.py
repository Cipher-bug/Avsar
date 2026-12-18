from app.models import (
    UserProfile,
    PersonalInfo,
    Skills,
    OnlineProfiles,
    PositionOfResponsibility,
    ExtracurricularActivity
)
from pprint import pprint

profile = UserProfile(
    personal_info=PersonalInfo(
        name="Rahul Sharma",
        email="rahul@example.com"
    ),

    skills=Skills(
        categories={
            "Languages": ["Python", "C++"]
        }
    ),

    online_profiles=OnlineProfiles(
        profiles={
            "GitHub": "https://github.com/example",
            "LeetCode": "https://leetcode.com/example"
        }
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
pprint(profile.model_dump())
