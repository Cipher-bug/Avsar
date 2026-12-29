from pathlib import Path
from datetime import datetime
import shutil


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