import pytest
from pydantic import ValidationError

from app.models import ProfileChange, ProfileReview
from app.review import generate_review, set_change_decision


def empty_comparison():
    return {
        "education": {"new": [], "missing": [], "common": [], "details": []},
        "experience": {"new": [], "missing": [], "common": [], "details": []},
        "projects": {"new": [], "missing": [], "common": [], "details": []},
        "skills": {"new": [], "missing": [], "common": []},
        "achievements": {"new": [], "missing": [], "common": [], "details": {}},
        "por": {"new": [], "missing": [], "common": [], "details": []},
        "extracurricular": {"new": [], "missing": [], "common": [], "details": {}},
        "online_profiles": {"new": [], "missing": [], "common": [], "details": {}},
        "coursework": {"new": [], "missing": [], "common": []},
        "personal_info": {
            "name": {"old": "Agrim", "new": "Agrim", "changed": False},
            "email": {"old": None, "new": None, "changed": False},
            "phone": {"old": None, "new": None, "changed": False}
        },
        "summary": {"old": None, "new": None, "changed": False}
    }


def test_profile_change_creation():
    change = ProfileChange(
        section="skills",
        change_type="new",
        new_value="FastAPI"
    )

    assert change.section == "skills"
    assert change.change_type == "new"
    assert change.new_value == "FastAPI"
    assert change.decision == "pending"


def test_invalid_change_type():
    with pytest.raises(ValidationError):
        ProfileChange(
            section="skills",
            change_type="added",
            new_value="FastAPI"
        )


def test_invalid_decision():
    with pytest.raises(ValidationError):
        ProfileChange(
            section="skills",
            change_type="new",
            new_value="FastAPI",
            decision="maybe"
        )


def test_profile_review_creation():
    change = ProfileChange(
        section="skills",
        change_type="new",
        new_value="FastAPI"
    )

    review = ProfileReview(changes=[change])

    assert len(review.changes) == 1
    assert review.changes[0].decision == "pending"


def test_empty_profile_review():
    review = ProfileReview()

    assert review.changes == []

def test_generate_review_detects_experience_changes():
    comparison = {
        "education": {"new": [], "missing": [], "common": [], "details": []},
        "experience": {
            "new": [],
            "missing": [],
            "common": [],
            "details": [
                {
                    "organisation": "ABC",
                    "role": "Developer",
                    "duration": {
                        "old": "Jan-June 2025",
                        "new": "Jan-Aug 2025",
                        "changed": True
                    },
                    "description": {
                        "new": ["Improved performance"],
                        "missing": ["Wrote documentation"],
                        "common": ["Built APIs"]
                    }
                }
            ]
        },
        "projects": {"new": [], "missing": [], "common": [], "details": []},
        "skills": {"new": [], "missing": [], "common": []},
        "achievements": {"new": [], "missing": [], "common": [], "details": {}},
        "por": {"new": [], "missing": [], "common": [], "details": []},
        "extracurricular": {"new": [], "missing": [], "common": [], "details": {}},
        "online_profiles": {"new": [], "missing": [], "common": [], "details": {}},
        "coursework": {"new": [], "missing": [], "common": []},
        "personal_info": {},
        "summary": {"old": None, "new": None, "changed": False}
    }

    review = generate_review(comparison)

    assert len(review.changes) == 2

    changes = {
        change.section + "." + change.change_type: change
        for change in review.changes
    }

    assert "experience.duration.modified" in changes
    assert "experience.description.new" in changes

    assert changes["experience.duration.modified"].old_value["value"] == "Jan-June 2025"
    assert changes["experience.duration.modified"].new_value["value"] == "Jan-Aug 2025"

    assert changes["experience.description.new"].new_value["value"] == "Improved performance"


def test_generate_review_detects_new_and_missing_items():
    comparison = empty_comparison()

    sections = [
        "education",
        "experience",
        "projects",
        "skills",
        "achievements",
        "por",
        "extracurricular",
        "online_profiles",
        "coursework"
    ]

    for section in sections:
        comparison[section]["new"] = ["new-item"]
        comparison[section]["missing"] = ["old-item"]

    review = generate_review(comparison)

    # Only 9 new items should generate review requests
    assert len(review.changes) == 9

    for section in sections:
        new_change = next(
            change for change in review.changes
            if change.section == section
            and change.change_type == "new"
        )

        assert new_change.new_value == "new-item"
        assert new_change.decision == "pending"

    # Missing items must never generate review requests
    assert all(
        change.change_type != "missing"
        for change in review.changes
    )

def test_generate_review_detects_personal_info_and_summary_changes():
    comparison = empty_comparison()

    comparison["personal_info"]["email"] = {
        "old": "old@example.com",
        "new": "new@example.com",
        "changed": True
    }

    comparison["summary"] = {
        "old": "Old summary",
        "new": "New summary",
        "changed": True
    }

    review = generate_review(comparison)

    assert len(review.changes) == 2

    email_change = next(
        change for change in review.changes
        if change.section == "personal_info.email"
    )

    summary_change = next(
        change for change in review.changes
        if change.section == "summary"
    )

    assert email_change.change_type == "modified"
    assert email_change.old_value == "old@example.com"
    assert email_change.new_value == "new@example.com"

    assert summary_change.change_type == "modified"
    assert summary_change.old_value == "Old summary"
    assert summary_change.new_value == "New summary"

def test_generate_review_detects_education_changes():

    comparison = empty_comparison()

    comparison["education"]["details"] = [
        {
            "institution": "DTU",
            "degree": "B.Tech",
            "field_of_study": "Software Engineering",
            "graduation_year": {
                "old": 2028,
                "new": 2028,
                "changed": False
            },
            "grade": {
                "old": "8.5 CGPA",
                "new": "8.7 CGPA",
                "changed": True
            }
        }
    ]

    review = generate_review(comparison)

    assert len(review.changes) == 1

    change = review.changes[0]

    assert change.section == "education.grade"
    assert change.change_type == "modified"
    assert change.old_value["value"] == "8.5 CGPA"
    assert change.new_value["value"] == "8.7 CGPA"
    assert change.decision == "pending"

def test_generate_review_detects_project_changes():
    comparison = empty_comparison()

    comparison["projects"]["details"] = [
        {
            "name": "CP Tracker",
            "comparison": {
                "technologies": {
                    "new": ["FastAPI"],
                    "missing": ["Flask"],
                    "common": ["Python"]
                },
                "descriptions": {
                    "new": ["Added authentication"],
                    "missing": ["Old feature"],
                    "common": ["Built dashboard"]
                },
                "github": {
                    "old": "github.com/old",
                    "new": "github.com/new",
                    "changed": True
                },
                "live": {
                    "old": None,
                    "new": "https://example.com",
                    "changed": True
                }
            }
        }
    ]

    review = generate_review(comparison)

    assert len(review.changes) == 4

    change_types = [
        (change.section, change.change_type)
        for change in review.changes
    ]

    assert ("projects.technologies", "new") in change_types
    assert ("projects.descriptions", "new") in change_types
    assert ("projects.github", "modified") in change_types
    assert ("projects.live", "modified") in change_types

def test_generate_review_detects_achievement_changes():
    comparison = empty_comparison()

    comparison["achievements"]["details"] = {
        "Hackathon Winner": {
            "description": {
                "old": "Won first prize",
                "new": "Won first prize at Vihaan",
                "changed": True
            },
            "date": {
                "old": "2025",
                "new": "2026",
                "changed": True
            }
        }
    }

    review = generate_review(comparison)

    assert len(review.changes) == 2

    changes = {change.section: change for change in review.changes}

    assert changes["achievements.description"].change_type == "modified"
    assert changes["achievements.description"].old_value["value"] == "Won first prize"
    assert changes["achievements.description"].new_value["value"] == "Won first prize at Vihaan"

    assert changes["achievements.date"].change_type == "modified"
    assert changes["achievements.date"].old_value["value"] == "2025"
    assert changes["achievements.date"].new_value["value"] == "2026"

def test_generate_review_detects_por_changes():
    comparison = empty_comparison()

    comparison["por"]["details"] = [
        {
            "role": "Treasurer",
            "organisation": "IGTS",
            "duration": {
                "old": "2025",
                "new": "2026",
                "changed": True
            },
            "description": {
                "new": ["Managed finances"],
                "missing": ["Old responsibility"],
                "common": ["Organised events"]
            }
        }
    ]

    review = generate_review(comparison)

    assert len(review.changes) == 2

    change_types = [
        (change.section, change.change_type)
        for change in review.changes
    ]

    assert ("por.duration", "modified") in change_types
    assert ("por.description", "new") in change_types

    assert all(
        change.change_type != "missing"
        for change in review.changes
    )

def test_generate_review_detects_extracurricular_changes():
    comparison = empty_comparison()

    comparison["extracurricular"]["details"] = {
        "Event Organiser": {
            "organisation": {
                "old": "Old Club",
                "new": "New Club",
                "changed": True
            },
            "duration": {
                "old": "2025",
                "new": "2026",
                "changed": True
            },
            "description": {
                "new": ["Managed sponsorships"],
                "missing": ["Old activity"],
                "common": ["Organised events"]
            }
        }
    }

    review = generate_review(comparison)

    assert len(review.changes) == 3

    change_types = [
        (change.section, change.change_type)
        for change in review.changes
    ]

    assert ("extracurricular.organisation", "modified") in change_types
    assert ("extracurricular.duration", "modified") in change_types
    assert ("extracurricular.description", "new") in change_types

    assert all(
        change.change_type != "missing"
        for change in review.changes
    )

def test_generate_review_detects_online_profile_changes():
    comparison = empty_comparison()

    comparison["online_profiles"]["details"] = {
        "LinkedIn": {
            "old": "https://linkedin.com/old",
            "new": "https://linkedin.com/new",
            "changed": True
        }
    }

    review = generate_review(comparison)

    assert len(review.changes) == 1

    change = review.changes[0]

    assert change.section == "online_profiles.url"
    assert change.change_type == "modified"
    assert change.old_value["value"] == "https://linkedin.com/old"
    assert change.new_value["value"] == "https://linkedin.com/new"
    assert change.decision == "pending"


def test_approve_change():
    review = ProfileReview(changes=[
        ProfileChange(
            section="skills",
            change_type="new",
            new_value={"skill": "Python"}
        )
    ])

    result = set_change_decision(review, 0, "approved")

    assert result.changes[0].decision == "approved"


def test_reject_change():
    review = ProfileReview(changes=[
        ProfileChange(
            section="skills",
            change_type="new",
            new_value={"skill": "Python"}
        )
    ])

    result = set_change_decision(review, 0, "rejected")

    assert result.changes[0].decision == "rejected"


def test_invalid_decision():
    review = ProfileReview(changes=[
        ProfileChange(
            section="skills",
            change_type="new",
            new_value={"skill": "Python"}
        )
    ])

    with pytest.raises(ValueError):
        set_change_decision(review, 0, "maybe")