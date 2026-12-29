from app.profile_manager import create_backup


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
    profile = tmp_path / "missing.json"

    try:
        create_backup(str(profile))
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass