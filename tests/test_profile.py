from app.models import PersonalInfo, Education

education = Education(
    institution="Delhi Technological University",
    degree="B.Tech",
    field_of_study="Software Engineering",
    graduation_year=2028,
    grade="8.514 CGPA"
)

print(education.model_dump())