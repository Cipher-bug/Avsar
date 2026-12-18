from app.models import UserProfile, PersonalInfo, Skills

profile = UserProfile(
    personal_info=PersonalInfo(
        name="Rahul Sharma",
        email="rahul@example.com"
    ),
    skills=Skills(
        categories={
            "Languages": ["Python", "C++"],
            "AI/ML": ["PyTorch", "Transformers"]
        }
    )
)

print(profile.model_dump())