import json
from app.models import (
    UserProfile,
    Project,
    Education,
    Experience,
    PersonalInfo,
    Skills,
    SkillCategory,
    Achievement,
    PositionOfResponsibility,
    ExtracurricularActivity,
    OnlineProfiles,
    OnlineProfile
)
from app.profile_store import(
    compare_profiles,
    compare_summary,
    compare_education,
    compare_experience,
    compare_skills,
    compare_projects,
    compare_project_details,
    compare_achievements,
    compare_por,
    compare_extracurricular,
    compare_personal_info,
    compare_online_profiles,
    compare_coursework
)

profile = UserProfile(
    personal_info=PersonalInfo(
    name="Agrim Kansal",
    email="agrim.old@example.com",
    phone="9876543210"
    ),
    education=[
        Education(
            institution="DTU",
            degree="B.Tech",
            field_of_study="Software Engineering",
            graduation_year=2028,
            grade="8.5 CGPA"
        )
    ],
    summary="Software engineering student interested in backend development.",
    experience=[
    Experience(
        role="Software Intern",
        organisation="ABC Technologies",
        duration="June 2026 - August 2026",
        description=["Worked on backend APIs"]
    ),
    Experience(
            role="Web Developer",
            organisation="XYZ Club",
            duration="January 2026 - May 2026",
            description=["Developed club website"]
        )
    ],
    skills=Skills(
        categories=[
            SkillCategory(
                category="Languages",
                skills=["Python", "C++"]
            )
        ]
    ),
    projects=[
        Project(
            name="CP Tracker",
            technologies=["Python", "Streamlit"],
            description=["Tracks competitive programming progress"],
            github="https://github.com/example/cp-tracker"
        ),
        Project(
            name="QuickAid",
            technologies=["Python", "Flask"],
            description=["Provides first-aid guidance"]
        )
    ],
    achievements=[
        Achievement(
            title="Hackathon Winner",
            description="Won first place in a national hackathon",
            date="March 2026"
        ),
        Achievement(
            title="Codeforces Specialist",
            description="Achieved Specialist rating",
            date="January 2026"
        )
    ],
    positions_of_responsibility=[
        PositionOfResponsibility(
            role="Corporate Executive",
            organisation="Literature and Film Club",
            duration="2025-2026",
            description=["Managed sponsorship outreach"]
        )
    ],
    extracurricular_activities=[
        ExtracurricularActivity(
            title="Hackathon Participation",
            organisation="IEEE DTU",
            duration="2026",
            description=["Participated in Vihaan 8.0"]
        )
    ],
    online_profiles=OnlineProfiles(
        profiles=[
            OnlineProfile(
                platform="GitHub",
                url="https://github.com/old-user"
            ),
            OnlineProfile(
                platform="LinkedIn",
                url="https://linkedin.com/in/old-user"
            )
        ]
    ),
    coursework=[
        "Data Structures",
        "Database Management Systems",
        "Operating Systems"
    ]
)

newprofile = UserProfile(
    personal_info=PersonalInfo(
    name="Agrim Kansal",
    email="agrim.new@example.com",
    phone="9876543210"
    ),
    education=[
        Education(
            institution="DTU",
            degree="B.Tech",
            field_of_study="Software Engineering",
            graduation_year=2028,
            grade="8.7 CGPA"
        ),
        Education(
            institution="ABC School",
            degree="Class XII",
            grade="90%"
        )
    ],
    summary="Software engineering student focused on backend and AI engineering.",
    experience=[
        Experience(
            role="Software Intern",
            organisation="ABC Technologies",
            duration="June 2026 - September 2026",
            description=["Worked on backend APIs"]
        ),
        Experience(
            role="ML Intern",
            organisation="Data Labs",
            duration="October 2026 - December 2026",
            description=["Built machine learning models"]
        )
    ],
    skills=Skills(
        categories=[
            SkillCategory(
                category="Languages",
                skills=["Python", "Java"]
            ),
            SkillCategory(
                category="developer tools",
                skills=["Git","API"]
            )
        ]
    ),
    projects=[
        Project(
            name="CP Tracker",
            technologies=["Python", "FastAPI"],
            description=[
                "Tracks competitive programming progress",
                "Displays coding statistics"
            ],
            github="https://github.com/example/cp-tracker-v2"
        ),
        Project(
            name="Avsar",
            technologies=["Python", "FastAPI"],
            description=["AI-powered job application assistant"]
        )
    ],
    achievements=[
        Achievement(
            title="Hackathon Winner",
            description="Won first place in a national hackathon",
            date="April 2026"
        ),
        Achievement(
            title="LeetCode Knight",
            description="Achieved Knight badge",
            date="December 2026"
        )
    ],
    positions_of_responsibility=[
        PositionOfResponsibility(
            role="Corporate Executive",
            organisation="Literature and Film Club",
            duration="2025-2027",
            description=[
                "Managed sponsorship outreach",
                "Coordinated corporate partnerships"
            ]
        ),
        PositionOfResponsibility(
            role="Treasurer",
            organisation="IGTS",
            duration="2026-2027",
            description=["Managed society finances"]
        )
    ],
    extracurricular_activities=[
        ExtracurricularActivity(
            title="Hackathon Participation",
            organisation="IEEE DTU",
            duration="2026",
            description=[
                "Participated in Vihaan 8.0",
                "Developed QuickAid"
            ]
        ),
        ExtracurricularActivity(
            title="Game Design",
            organisation="Personal",
            duration="2026",
            description=["Explored game mechanics and design"]
        )
    ],
    online_profiles=OnlineProfiles(
        profiles=[
            OnlineProfile(
                platform="GitHub",
                url="https://github.com/new-user"
            ),
            OnlineProfile(
                platform="Codeforces",
                url="https://codeforces.com/profile/agrim"
            )
        ]
    ),
    coursework=[
        "Data Structures",
        "Operating Systems",
        "Machine Learning"
    ]
)

# education_result = compare_education(profile, newprofile)
# print("Education:", education_result)
# experience_result =compare_experience(profile, newprofile)
# print("Experience:", experience_result)
# achievement_result = compare_achievements(profile, newprofile)
# print("Achievements:", achievement_result)
# por_result = compare_por(profile, newprofile)
# # print("POR", por_result)
# ex_result = compare_extracurricular(profile, newprofile)
# print("EX", ex_result)
# PI_result = compare_personal_info(profile, newprofile)
# print("PI", PI_result)
# OP_result = compare_online_profiles(profile, newprofile)
# print("OP", OP_result)
# Course_result = compare_coursework(profile, newprofile)
# print("CR", Course_result)
# comparison = compare_profiles(profile, newprofile)
# print(comparison)
comparison = compare_summary(profile, newprofile)
print(comparison)


# def test_save_profile():

#     profile = UserProfile(
#         personal_info=PersonalInfo(
#             name="Rahul Sharma",
#             email="rahul@example.com"
#         ),
#         skills=Skills(
#             categories=[
#                 SkillCategory(
#                     category="Languages",
#                     skills=["Python", "C++"]
#                 )
#             ]
#         )
#     )

#     save_profile(profile, "data/test_profile.json")

#     with open("data/test_profile.json", "r", encoding="utf-8") as file:
#         saved_data = json.load(file)

#     assert saved_data["personal_info"]["name"] == "Rahul Sharma"
#     assert saved_data["skills"]["categories"][0]["skills"] == ["Python", "C++"]

#     print("Profile storage test passed!")


# if __name__ == "__main__":
#     test_save_profile()

# loaded_profile = load_profile("data/test_profile.json")

# print(loaded_profile.personal_info.name)
# print(type(loaded_profile))