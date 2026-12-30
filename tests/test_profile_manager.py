from app.models import (
    UserProfile,
    PersonalInfo,
    Skills,
    SkillCategory,
    Project,
    Education
)
from app.profile_manager import (
    delete_profile_entry,
    create_backup,
    delete_profile_detail,
    save_profile_with_backup,
    list_profile_backups,
    restore_profile_backup
)
import pytest

from app.profile_store import save_profile, load_profile

def create_profile():
    return UserProfile(
        personal_info=PersonalInfo(name="Agrim"),
        skills=Skills(),
        projects=[
            Project(
                name="Avsar",
                technologies=["Python"],
                description=["Job application assistant"]
            ),
            Project(
                name="QuickAid",
                technologies=["Python"],
                description=["First aid application"]
            )
        ],
        education=[
            Education(
                institution="DTU",
                degree="B.Tech",
                field_of_study="Software Engineering"
            )
        ]
    )


def test_delete_project():
    profile = create_profile()

    deleted = delete_profile_entry(profile, "projects", 0)

    assert deleted.name == "Avsar"
    assert len(profile.projects) == 1
    assert profile.projects[0].name == "QuickAid"


def test_delete_education():
    profile = create_profile()

    deleted = delete_profile_entry(profile, "education", 0)

    assert deleted.institution == "DTU"
    assert len(profile.education) == 0


def test_delete_invalid_index():
    profile = create_profile()

    with pytest.raises(IndexError):
        delete_profile_entry(profile, "projects", 5)


def test_delete_invalid_section():
    profile = create_profile()

    with pytest.raises(ValueError):
        delete_profile_entry(profile, "invalid_section", 0)


def test_create_backup(tmp_path):
    profile = tmp_path / "master_profile.json"
    profile.write_text(
        '{"name": "Agrim"}',
        encoding="utf-8"
    )

    backup = create_backup(str(profile))

    assert backup.exists()
    assert backup.read_text(encoding="utf-8") == (
        '{"name": "Agrim"}'
    )

    assert profile.exists()


def test_backup_keeps_only_20_versions(tmp_path):
    profile = tmp_path / "master_profile.json"
    profile.write_text(
        '{"name": "Agrim"}',
        encoding="utf-8"
    )

    for _ in range(21):
        create_backup(str(profile))

    backups = list(
        (tmp_path / "backups").glob("master_profile_*.json")
    )

    assert len(backups) == 20


def test_backup_fails_if_profile_does_not_exist(tmp_path):
    profile = tmp_path / "nonexistent.json"

    with pytest.raises(FileNotFoundError):
        create_backup(profile)


def test_delete_project_technology():
    profile = create_profile()

    profile.projects[0].technologies = ["Python", "FastAPI"]

    deleted = delete_profile_detail(
        profile, "projects", 0, "technologies", 0
    )

    assert deleted == "Python"
    assert profile.projects[0].technologies == ["FastAPI"]


def test_delete_description_bullet():
    profile = create_profile()

    profile.projects[0].description = ["First", "Second"]

    deleted = delete_profile_detail(
        profile, "projects", 0, "description", 1
    )

    assert deleted == "Second"
    assert profile.projects[0].description == ["First"]


def test_delete_individual_skill():
    profile = create_profile()

    profile.skills.categories.append(
        SkillCategory(
            category="Programming Languages",
            skills=["Python", "C++", "SQL"]
        )
    )

    deleted = delete_profile_detail(
        profile, "skills", 0, "skills", 1
    )

    assert deleted == "C++"
    assert profile.skills.categories[0].skills == [
        "Python", "SQL"
    ]


def test_clear_optional_education_field():
    profile = create_profile()
    profile.education[0].grade = "8.5"

    deleted = delete_profile_detail(
        profile, "education", 0, "grade"
    )

    assert deleted == "8.5"
    assert profile.education[0].grade is None


def test_delete_detail_invalid_index():
    profile = create_profile()

    with pytest.raises(IndexError):
        delete_profile_detail(
            profile,
            "projects",
            0,
            "technologies",
            100
        )


def test_delete_required_field_is_not_allowed():
    profile = create_profile()

    with pytest.raises(ValueError):
        delete_profile_detail(
            profile,
            "personal_info",
            0,
            "name"
        )


def test_save_profile_with_backup(tmp_path):
    profile = create_profile()
    profile_path = tmp_path / "master_profile.json"

    # Create the original master profile.
    save_profile(profile, str(profile_path))

    # Modify the profile.
    profile.projects.pop(0)

    backup = save_profile_with_backup(
        profile, str(profile_path)
    )

    # Backup should contain the original profile.
    backup_profile = load_profile(str(backup))
    assert len(backup_profile.projects) == 2

    # Master should contain the updated profile.
    updated_profile = load_profile(str(profile_path))
    assert len(updated_profile.projects) == 1
    assert updated_profile.projects[0].name == "QuickAid"


def test_save_profile_with_backup_preserves_original(tmp_path):
    profile = create_profile()
    profile_path = tmp_path / "master_profile.json"

    save_profile(profile, str(profile_path))

    original_content = profile_path.read_text(encoding="utf-8")

    backup = save_profile_with_backup(
        profile, str(profile_path)
    )

    assert backup.read_text(encoding="utf-8") == original_content


def test_list_profile_backups_newest_first(tmp_path):
    profile_path = tmp_path / "master_profile.json"
    profile = create_profile()

    save_profile(profile, str(profile_path))

    # Create three backups with distinct timestamps.
    backups = []

    for _ in range(3):
        backups.append(create_backup(str(profile_path)))

    listed = list_profile_backups(str(profile_path))

    assert len(listed) == 3
    assert listed == sorted(listed, reverse=True)


def test_restore_profile_backup(tmp_path):
    profile_path = tmp_path / "master_profile.json"
    profile = create_profile()

    save_profile(profile, str(profile_path))

    # Create backup of the original profile.
    backup = create_backup(str(profile_path))

    # Modify and save the master profile.
    profile.projects.pop(0)
    save_profile(profile, str(profile_path))

    # Restore the original backup.
    restore_profile_backup(str(backup), str(profile_path))

    restored = load_profile(str(profile_path))

    assert len(restored.projects) == 2
    assert restored.projects[0].name == "Avsar"

    # Current modified version should also have been backed up.
    assert len(list_profile_backups(str(profile_path))) == 2


def test_restore_missing_backup(tmp_path):
    profile_path = tmp_path / "master_profile.json"
    missing_backup = tmp_path / "missing.json"

    with pytest.raises(FileNotFoundError):
        restore_profile_backup(
            str(missing_backup),
            str(profile_path)
        )


def test_delete_personal_email():
    profile = create_profile()
    profile.personal_info.email = "agrim@example.com"

    deleted = delete_profile_detail(
        profile, "personal_info", 0, "email"
    )

    assert deleted == "agrim@example.com"
    assert profile.personal_info.email is None


def test_delete_personal_phone():
    profile = create_profile()
    profile.personal_info.phone = "1234567890"

    deleted = delete_profile_detail(
        profile, "personal_info", 0, "phone"
    )

    assert deleted == "1234567890"
    assert profile.personal_info.phone is None


def test_delete_profile_summary():
    profile = create_profile()
    profile.summary = "Software engineering student."

    deleted = delete_profile_detail(
        profile, "summary", 0, "summary"
    )

    assert deleted == "Software engineering student."
    assert profile.summary is None


def test_personal_name_cannot_be_deleted():
    profile = create_profile()

    with pytest.raises(ValueError):
        delete_profile_detail(
            profile, "personal_info", 0, "name"
        )


def test_delete_already_empty_optional_field():
    profile = create_profile()

    with pytest.raises(ValueError):
        delete_profile_detail(
            profile, "education", 0, "grade"
        )


def test_delete_list_field_without_detail_index():
    profile = create_profile()

    with pytest.raises(ValueError):
        delete_profile_detail(
            profile, "projects", 0, "technologies"
        )


def test_optional_field_rejects_detail_index():
    profile = create_profile()
    profile.education[0].grade = "8.5"

    with pytest.raises(ValueError):
        delete_profile_detail(
            profile, "education", 0, "grade", 0
        )


def test_save_profile_with_backup_when_master_missing(tmp_path):
    profile = create_profile()
    profile_path = tmp_path / "master_profile.json"

    backup = save_profile_with_backup(
        profile, str(profile_path)
    )

    assert profile_path.exists()
    assert backup is None

    saved_profile = load_profile(str(profile_path))
    assert saved_profile.personal_info.name == "Agrim"


def test_restore_profile_backup_when_master_missing(tmp_path):
    profile_path = tmp_path / "master_profile.json"
    profile = create_profile()

    # Create a backup from an existing profile.
    save_profile(profile, str(profile_path))
    backup = create_backup(str(profile_path))

    # Simulate the master profile being deleted.
    profile_path.unlink()

    # Restore using the available backup.
    result = restore_profile_backup(
        str(backup), str(profile_path)
    )

    assert profile_path.exists()
    assert result is None

    restored = load_profile(str(profile_path))
    assert restored.personal_info.name == "Agrim"
    assert len(restored.projects) == 2
