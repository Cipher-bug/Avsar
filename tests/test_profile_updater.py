import pytest

from app.models import (
    UserProfile,
    PersonalInfo,
    Education,
    Skills,
    SkillCategory,
    Project,
    ProfileReview,
    ProfileChange
)

from app.profile_updater import apply_approved_changes


@pytest.fixture
def sample_profile():
    return UserProfile(
        personal_info=PersonalInfo(
            name="Agrim Kansal",
            email="old@example.com",
            phone="9876543210"
        ),
        skills=Skills()
    )


def test_apply_approved_personal_info_change(sample_profile):
    review = ProfileReview(changes=[
        ProfileChange(
            section="personal_info.phone",
            change_type="modified",
            old_value="9876543210",
            new_value="9999999999",
            decision="approved"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert updated.personal_info.phone == "9999999999"


def test_ignore_rejected_change(sample_profile):
    review = ProfileReview(changes=[
        ProfileChange(
            section="personal_info.phone",
            change_type="modified",
            old_value="9876543210",
            new_value="9999999999",
            decision="rejected"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert updated.personal_info.phone == "9876543210"


def test_ignore_pending_change(sample_profile):
    review = ProfileReview(changes=[
        ProfileChange(
            section="personal_info.phone",
            change_type="modified",
            old_value="9876543210",
            new_value="9999999999"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert updated.personal_info.phone == "9876543210"


def test_original_profile_remains_unchanged(sample_profile):
    review = ProfileReview(changes=[
        ProfileChange(
            section="personal_info.phone",
            change_type="modified",
            old_value="9876543210",
            new_value="9999999999",
            decision="approved"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert sample_profile.personal_info.phone == "9876543210"
    assert updated.personal_info.phone == "9999999999"
    assert updated is not sample_profile


def test_existing_project_is_preserved_when_not_in_new_resume(sample_profile):
    sample_profile.projects = [
        Project(
            name="CP Tracker",
            technologies=["Python", "Streamlit"],
            description=["Tracks competitive programming progress"],
            github="https://github.com/example/cp-tracker"
        )
    ]

    review = ProfileReview(changes=[])

    updated = apply_approved_changes(sample_profile, review)

    assert len(updated.projects) == 1
    assert updated.projects[0].name == "CP Tracker"
    assert updated.projects[0].technologies == ["Python", "Streamlit"]
    assert updated.projects[0].description == [
        "Tracks competitive programming progress"
    ]
    assert updated.projects[0].github == "https://github.com/example/cp-tracker"


def test_existing_project_description_is_preserved_when_bullet_is_omitted(sample_profile):
    sample_profile.projects = [
        Project(
            name="CP Tracker",
            technologies=["Python", "Streamlit"],
            description=[
                "Tracks competitive programming progress",
                "Identifies weak topics"
            ]
        )
    ]

    review = ProfileReview(changes=[
        ProfileChange(
            section="projects",
            change_type="new",
            new_value={
                "name": "CP Tracker",
                "technologies": ["Python"],
                "description": ["Tracks competitive programming progress"]
            },
            decision="approved"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert updated.projects[0].description == [
        "Tracks competitive programming progress",
        "Identifies weak topics"
    ]


def test_existing_project_technology_is_preserved_when_omitted(sample_profile):
    sample_profile.projects = [
        Project(
            name="CP Tracker",
            technologies=["Python", "Streamlit"],
            description=["Tracks competitive programming progress"]
        )
    ]

    review = ProfileReview(changes=[
        ProfileChange(
            section="projects",
            change_type="new",
            new_value={
                "name": "CP Tracker",
                "technologies": ["Python", "FastAPI"],
                "description": ["Tracks competitive programming progress"]
            },
            decision="approved"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert updated.projects[0].technologies == [
        "Python", "Streamlit", "FastAPI"
    ]


def test_none_does_not_overwrite_existing_phone(sample_profile):
    review = ProfileReview(changes=[
        ProfileChange(
            section="personal_info.phone",
            change_type="modified",
            old_value="9876543210",
            new_value=None,
            decision="approved"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert updated.personal_info.phone == "9876543210"


def test_education_grade_updates_with_different_capitalization(sample_profile):
    sample_profile.education = [
        Education(
            institution="DTU",
            degree="B.Tech",
            field_of_study="Software Engineering",
            grade="8.5 CGPA"
        )
    ]

    review = ProfileReview(changes=[
        ProfileChange(
            section="education.grade",
            change_type="modified",
            old_value={
                "institution": "dtu",
                "degree": "b.tech",
                "field_of_study": "software engineering",
                "value": "8.5 CGPA"
            },
            new_value={"value": "8.7 CGPA"},
            decision="approved"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert updated.education[0].grade == "8.7 CGPA"
    assert updated.education[0].institution == "DTU"


def test_project_github_updates_with_different_capitalization(sample_profile):
    sample_profile.projects = [
        Project(
            name="CP Tracker",
            technologies=["Python"],
            description=["Tracks progress"],
            github="https://github.com/old-link"
        )
    ]

    review = ProfileReview(changes=[
        ProfileChange(
            section="projects.github",
            change_type="modified",
            old_value={
                "project": "cp tracker",
                "value": "https://github.com/old-link"
            },
            new_value={
                "project": "cp tracker",
                "value": "https://github.com/new-link"
            },
            decision="approved"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert len(updated.projects) == 1
    assert updated.projects[0].github == "https://github.com/new-link"
    assert updated.projects[0].name == "CP Tracker"


def test_skill_uses_existing_category_with_different_capitalization(sample_profile):
    sample_profile.skills.categories = [
        SkillCategory(
            category="Languages",
            skills=["Python"]
        )
    ]

    review = ProfileReview(changes=[
        ProfileChange(
            section="skills",
            change_type="new",
            new_value={
                "skill": "Java",
                "category": "languages"
            },
            decision="approved"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert len(updated.skills.categories) == 1
    assert updated.skills.categories[0].category == "Languages"
    assert updated.skills.categories[0].skills == ["Python", "Java"]


def test_skill_removal_with_different_capitalization(sample_profile):
    sample_profile.skills.categories = [
        SkillCategory(
            category="Languages",
            skills=["Python", "C++"]
        )
    ]

    review = ProfileReview(changes=[
        ProfileChange(
            section="skills",
            change_type="missing",
            old_value={
                "skill": "python",
                "category": "languages"
            },
            decision="approved"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert len(updated.skills.categories) == 1
    assert updated.skills.categories[0].category == "Languages"
    assert updated.skills.categories[0].skills == ["C++"]


def test_project_creation_with_different_capitalization(sample_profile):
    sample_profile.projects = [
        Project(
            name="CP Tracker",
            technologies=["Python"],
            description=["Tracks coding progress"]
        )
    ]

    review = ProfileReview(changes=[
        ProfileChange(
            section="projects",
            change_type="new",
            new_value={
                "name": "cp tracker",
                "technologies": ["FastAPI"],
                "description": ["Displays statistics"]
            },
            decision="approved"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert len(updated.projects) == 1
    assert updated.projects[0].name == "CP Tracker"
    assert updated.projects[0].technologies == ["Python", "FastAPI"]


def test_coursework_addition_with_different_capitalization(sample_profile):
    sample_profile.coursework = ["Data Structures"]

    review = ProfileReview(changes=[
        ProfileChange(
            section="coursework",
            change_type="new",
            new_value=" data structures ",
            decision="approved"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert len(updated.coursework) == 1
    assert updated.coursework[0] == "Data Structures"


def test_coursework_removal_with_different_capitalization(sample_profile):
    sample_profile.coursework = ["Data Structures", "Operating Systems"]

    review = ProfileReview(changes=[
        ProfileChange(
            section="coursework",
            change_type="missing",
            old_value="data structures",
            decision="approved"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert updated.coursework == ["Operating Systems"]


def test_apply_education_grade_change_with_expanded_degree(
    sample_profile
):
    sample_profile.education = [
        Education(
            institution="DTU",
            degree="B.Tech",
            field_of_study="Software Engineering",
            graduation_year=2028,
            grade="8.0"
        )
    ]

    review = ProfileReview(changes=[
        ProfileChange(
            section="education.grade",
            change_type="modified",
            old_value={
                "institution": "DTU",
                "degree": "B.Tech in Software Engineering",
                "field_of_study": "Software Engineering",
                "value": "8.0"
            },
            new_value={
                "institution": "DTU",
                "degree": "B.Tech in Software Engineering",
                "field_of_study": "Software Engineering",
                "value": "8.7"
            },
            decision="approved"
        )
    ])

    updated = apply_approved_changes(sample_profile, review)

    assert updated.education[0].grade == "8.7"
    assert sample_profile.education[0].grade == "8.0"


    