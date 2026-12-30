import json

from app import main
from app.models import (
    ProfileReview,
    ProfileChange
)
from app.profile_store import save_profile, load_profile
from app.models import (
    UserProfile,
    PersonalInfo,
    Skills
)


def test_rejecting_all_changes_does_not_create_backup(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)

    data_dir = tmp_path / "data"
    data_dir.mkdir()

    master_path = data_dir / "master_profile.json"
    resume_path = data_dir / "updated_resume.pdf"

    resume_path.write_text("dummy resume")

    profile = UserProfile(
        personal_info=PersonalInfo(
            name="Agrim",
            phone="1234567890"
        ),
        skills=Skills()
    )

    save_profile(profile, str(master_path))

    original_content = master_path.read_text(
        encoding="utf-8"
    )

    review = ProfileReview(changes=[
        ProfileChange(
            section="personal_info.phone",
            change_type="modified",
            old_value="1234567890",
            new_value="9999999999"
        )
    ])

    monkeypatch.setattr(main, "extract_text", lambda path: "dummy")
    monkeypatch.setattr(main, "extract_links", lambda path: [])
    monkeypatch.setattr(main, "extract_profile", lambda *args: profile)
    monkeypatch.setattr(main, "compare_profiles", lambda *args: {})
    monkeypatch.setattr(main, "generate_review", lambda comparison: review)

    # Reject the only proposed change.
    monkeypatch.setattr("builtins.input", lambda prompt="": "r")

    main.update_profile()

    # Master profile must remain unchanged.
    assert master_path.read_text(
        encoding="utf-8"
    ) == original_content

    # No backup should have been created.
    backup_dir = data_dir / "backups"
    assert not backup_dir.exists()