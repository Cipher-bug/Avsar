import pytest

from app.models import (
    UserProfile,
    PersonalInfo,
    Skills,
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




