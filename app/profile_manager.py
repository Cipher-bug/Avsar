from pathlib import Path
from datetime import datetime
import shutil

from app.profile_store import save_profile, load_profile

def save_profile_with_backup(profile, file_path: str):
    backup_path = None

    if Path(file_path).exists():
        backup_path = create_backup(file_path)

    try:
        save_profile(profile, file_path)
    except Exception:
        if backup_path:
            print(f"Backup available at: {backup_path}")
        raise

    return backup_path


def list_profile_backups(file_path: str) -> list[Path]:
    source = Path(file_path)
    backup_dir = source.parent / "backups"

    if not backup_dir.exists():
        return []

    backups = list(
        backup_dir.glob(f"{source.stem}_*{source.suffix}")
    )

    return sorted(backups, reverse=True)


def restore_profile_backup(
    backup_path: str,
    master_path: str
):
    backup = Path(backup_path)

    if not backup.exists():
        raise FileNotFoundError(
            f"Backup not found: {backup}"
        )

    # Validate the backup before changing the master.
    profile = load_profile(str(backup))

    # Save current master as a backup, then restore.
    return save_profile_with_backup(profile, master_path)


def create_backup(file_path: str) -> Path:
    source = Path(file_path)

    if not source.exists():
        raise FileNotFoundError(
            f"Profile not found: {source}"
        )

    backup_dir = source.parent / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    backup_path = backup_dir / (
        f"{source.stem}_{timestamp}{source.suffix}"
    )

    shutil.copy2(source, backup_path)

    backups = sorted(
        backup_dir.glob(f"{source.stem}_*{source.suffix}")
    )

    for old_backup in backups[:-20]:
        old_backup.unlink()

    return backup_path


def delete_profile_entry(profile, section: str, index: int):
    sections = {
        "education": profile.education,
        "projects": profile.projects,
        "experience": profile.experience,
        "achievements": profile.achievements,
        "positions_of_responsibility":
            profile.positions_of_responsibility,
        "extracurricular_activities":
            profile.extracurricular_activities,
        "coursework": profile.coursework,
        "online_profiles": profile.online_profiles.profiles,
        "skill_categories": profile.skills.categories,
    }

    if section not in sections:
        raise ValueError(f"Invalid section: {section}")

    entries = sections[section]

    if index < 0 or index >= len(entries):
        raise IndexError("Invalid entry index")

    return entries.pop(index)


def delete_profile_detail(
    profile,
    section: str,
    index: int,
    field: str,
    detail_index: int | None = None
):
    sections = {
        "personal_info": [profile.personal_info],
        "summary": [profile],
        "education": profile.education,
        "projects": profile.projects,
        "experience": profile.experience,
        "achievements": profile.achievements,
        "positions_of_responsibility":
            profile.positions_of_responsibility,
        "extracurricular_activities":
            profile.extracurricular_activities,
    }

    list_fields = {
        "projects": ["technologies", "description"],
        "experience": ["description"],
        "positions_of_responsibility": ["description"],
        "extracurricular_activities": ["description"],
        "skills": ["skills"],
    }

    optional_fields = {
        "personal_info": ["email", "phone"],
        "summary": ["summary"],
        "education": [
            "field_of_study", "graduation_year", "grade"
        ],
        "projects": ["github", "live"],
        "experience": ["duration"],
        "achievements": ["description", "date"],
        "positions_of_responsibility": ["duration"],
        "extracurricular_activities": [
            "organisation", "duration"
        ],
    }

    if section == "skills":
        if index < 0 or index >= len(profile.skills.categories):
            raise IndexError("Invalid skill category index")

        if field != "skills":
            raise ValueError("Only individual skills can be deleted here")

        target = profile.skills.categories[index]

    else:
        if section not in sections:
            raise ValueError(f"Invalid section: {section}")

        entries = sections[section]

        if index < 0 or index >= len(entries):
            raise IndexError("Invalid entry index")

        target = entries[index]

    if field in list_fields.get(section, []):
        details = getattr(target, field)

        if detail_index is None:
            raise ValueError("A detail index is required")

        if detail_index < 0 or detail_index >= len(details):
            raise IndexError("Invalid detail index")

        return details.pop(detail_index)

    if field in optional_fields.get(section, []):
        if detail_index is not None:
            raise ValueError("Detail index is not needed for this field")

        old_value = getattr(target, field)

        if old_value is None:
            raise ValueError("This field is already empty")

        setattr(target, field, None)
        return old_value

    raise ValueError(
        f"Cannot delete field '{field}' from section '{section}'"
    )
