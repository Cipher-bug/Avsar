import pytest
from app.normalization import normalize_grade

from app.compare import (
    compare_profiles,
    compare_personal_info,
    compare_summary,
    compare_education,
    compare_experience,
    compare_skills,
    compare_projects,
    compare_achievements,
    compare_por,
    compare_extracurricular,
    compare_online_profiles,
    compare_coursework,
    compare_lists,
    diff_by_key
)

from app.models import (
    UserProfile,
    PersonalInfo,
    Education,
    Experience,
    Skills,
    SkillCategory,
    Project,
    Achievement,
    PositionOfResponsibility,
    ExtracurricularActivity,
    OnlineProfiles,
    OnlineProfile
)


@pytest.fixture
def existing_profile():
    return UserProfile(
        personal_info=PersonalInfo(
            name="Agrim Kansal",
            email="agrim.old@example.com",
            phone="9876543210"
        ),
        summary="Software engineering student interested in backend development.",
        education=[
            Education(
                institution="DTU",
                degree="B.Tech",
                field_of_study="Software Engineering",
                graduation_year=2028,
                grade="8.5 CGPA"
            )
        ],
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


@pytest.fixture
def new_profile():
    return UserProfile(
        personal_info=PersonalInfo(
            name="Agrim Kansal",
            email="agrim.new@example.com",
            phone="9876543210"
        ),
        summary="Software engineering student focused on backend and AI engineering.",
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
                    category="Backend",
                    skills=["Python", "Java"]
                ),
                SkillCategory(
                    category="Developer Tools",
                    skills=["Git", "API"]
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


def test_compare_personal_info(existing_profile, new_profile):

    result = compare_personal_info(existing_profile, new_profile)

    assert result["name"]["changed"] is False
    assert result["email"]["changed"] is True
    assert result["phone"]["changed"] is False

    assert result["email"]["old"] == "agrim.old@example.com"
    assert result["email"]["new"] == "agrim.new@example.com"


def test_compare_summary(existing_profile, new_profile):

    result = compare_summary(existing_profile, new_profile)

    assert result["changed"] is True

    assert result["old"] == existing_profile.summary
    assert result["new"] == new_profile.summary


def test_diff_by_key():

    old_items = ["Python", "C++", "Java"]
    new_items = ["Python", "JavaScript", "Java"]

    result = diff_by_key(
        old_items,
        new_items,
        lambda item: item
    )

    assert result["new"] == ["JavaScript"]
    assert result["missing"] == []
    assert result["common"] == [
        {"old": "Python", "new": "Python"},
        {"old": "Java", "new": "Java"}
    ]


def test_compare_lists():

    old_list = ["Built APIs", "Used Python", "Created Dashboard"]
    new_list = ["built apis", "Used FastAPI", "Created Dashboard"]

    result = compare_lists(old_list, new_list)

    assert result["new"] == ["Used FastAPI"]
    assert result["missing"] == []
    assert result["common"] == ["built apis", "Created Dashboard"]


def test_compare_education(existing_profile, new_profile):

    result = compare_education(existing_profile, new_profile)

    assert len(result["new"]) == 1
    assert result["new"][0]["institution"] == "ABC School"

    assert result["missing"] == []

    assert len(result["common"]) == 1
    assert result["common"][0]["old"]["grade"] == "8.5 CGPA"
    assert result["common"][0]["new"]["grade"] == "8.7 CGPA"

    assert result["details"][0]["grade"]["changed"] is True
    assert result["details"][0]["graduation_year"]["changed"] is False


def test_compare_experience(existing_profile, new_profile):

    result = compare_experience(existing_profile, new_profile)

    assert len(result["new"]) == 1
    assert result["new"][0]["organisation"] == "Data Labs"

    assert result["missing"] == []

    assert len(result["common"]) == 1
    assert result["details"][0]["duration"]["changed"] is True

    assert result["details"][0]["description"]["new"] == []


def test_compare_skills(existing_profile, new_profile):

    result = compare_skills(existing_profile, new_profile)

    # New skills with their categories
    assert result["new"] == [
        {"skill": "Java", "category": "Backend"},
        {"skill": "Git", "category": "Developer Tools"},
        {"skill": "API", "category": "Developer Tools"}
    ]

    # Missing skill with its old category
    assert result["missing"] == []

    # Python remains common despite moving categories
    python = next(
        item for item in result["common"]
        if item["new"]["skill"] == "Python"
    )

    assert python["old"]["category"] == "Languages"
    assert python["new"]["category"] == "Backend"


def test_compare_projects(existing_profile, new_profile):

    result = compare_projects(existing_profile, new_profile)

    assert len(result["new"]) == 1
    assert result["new"][0]["name"] == "Avsar"

    assert result["missing"] == []

    assert len(result["common"]) == 1

    details = result["details"][0]["comparison"]

    assert details["technologies"]["new"] == ["FastAPI"]
    assert details["technologies"]["missing"] == []

    assert details["descriptions"]["new"] == [
        "Displays coding statistics"
    ]

    assert details["github"]["changed"] is True


def test_compare_achievements(existing_profile, new_profile):

    result = compare_achievements(existing_profile, new_profile)

    assert result["new"][0]["title"] == "LeetCode Knight"
    assert result["missing"] == []

    assert result["details"]["Hackathon Winner"]["date"]["changed"] is True

    assert result["details"]["Hackathon Winner"]["description"]["changed"] is False


def test_compare_por(existing_profile, new_profile):

    result = compare_por(existing_profile, new_profile)

    assert result["new"][0]["role"] == "Treasurer"
    assert result["common"][0]["new"]["duration"] == "2025-2027"

    details = result["details"][0]

    assert details["duration"]["changed"] is True
    assert details["description"]["new"] == [
        "Coordinated corporate partnerships"
    ]


def test_compare_extracurricular(existing_profile, new_profile):

    result = compare_extracurricular(existing_profile, new_profile)

    assert result["new"][0]["title"] == "Game Design"

    details = result["details"]["Hackathon Participation"]

    assert details["organisation"]["changed"] is False
    assert details["description"]["new"] == ["Developed QuickAid"]


def test_compare_online_profiles(existing_profile, new_profile):

    result = compare_online_profiles(existing_profile, new_profile)

    assert result["new"][0]["platform"] == "Codeforces"
    assert result["missing"] == []

    assert result["details"]["GitHub"]["changed"] is True

    assert result["details"]["GitHub"]["new"] == (
        "https://github.com/new-user"
    )


def test_compare_coursework(existing_profile, new_profile):

    result = compare_coursework(existing_profile, new_profile)

    assert result["new"] == ["Machine Learning"]

    assert result["missing"] == []

    assert result["common"] == [
        {"old": "Data Structures", "new": "Data Structures"},
        {"old": "Operating Systems", "new": "Operating Systems"}
    ]


def test_compare_profiles_json_serialization(existing_profile, new_profile):

    import json

    result = compare_profiles(existing_profile, new_profile)

    json_output = json.dumps(result, indent=4)

    assert isinstance(json_output, str)
    assert json.loads(json_output) == result


def test_normalize_grade_removes_cgpa_prefix():
    assert normalize_grade("CGPA: 8.514") == "8.514"
    assert normalize_grade("8.514") == "8.514"


def test_normalize_grade_removes_gpa_prefix():
    assert normalize_grade("GPA: 9.2") == "9.2"


def test_normalize_grade_preserves_percentage():
    assert normalize_grade("94.4%") == "94.4%"
    assert normalize_grade("94.4") != normalize_grade("94.4%")


def test_compare_education_matches_expanded_degree_wording(
    existing_profile, new_profile
):
    new_profile.education[0].degree = (
        "B.Tech in Software Engineering"
    )

    result = compare_education(existing_profile, new_profile)

    # The qualification should match, not appear as a new entry.
    assert len(result["new"]) == 1
    assert result["new"][0]["institution"] == "ABC School"

    assert len(result["common"]) == 1

    # Original incoming wording must be preserved.
    assert (
        result["common"][0]["new"]["degree"]
        == "B.Tech in Software Engineering"
    )



