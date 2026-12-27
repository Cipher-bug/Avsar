import json
from pathlib import Path
from app.models import UserProfile


def save_profile(profile: UserProfile, file_path: str):

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    profile_data = profile.model_dump(mode="json")

    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            profile_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"Profile saved successfully at: {path}")

def load_profile(file_path: str) -> UserProfile:
    path = Path(file_path)

    with open(path, "r", encoding="utf-8") as file:
        profile_data = json.load(file)

    return UserProfile.model_validate(profile_data)