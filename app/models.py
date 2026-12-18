from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class PersonalInfo(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
class OnlineProfiles(BaseModel):
    profiles: dict[str, str] = Field(default_factory=dict)
class Education(BaseModel):
    institution: str
    degree: str
    field_of_study: Optional[str] = None
    graduation_year: Optional[int] = None
    grade: Optional[str] = None

class Project(BaseModel):
    name: str
    technologies: list[str]
    description: list[str]
    github: Optional[str] = None
    live: Optional[str] = None

class Skills(BaseModel):
    categories: dict[str, list[str]]

class Experience(BaseModel):
    role: str
    organisation: str
    duration: Optional[str] = None
    description: list[str] = Field(default_factory=list)

class Achievement(BaseModel):
    title: str
    description: Optional[str] = None
    date: Optional[str] = None

class PositionOfResponsibility(BaseModel):
    role: str
    organisation: str
    duration: Optional[str] = None
    description: list[str] = Field(default_factory=list)

class ExtracurricularActivity(BaseModel):
    title: str
    organisation: Optional[str] = None
    duration: Optional[str] = None
    description: list[str] = Field(default_factory=list)

class UserProfile(BaseModel):
    personal_info: PersonalInfo
    online_profiles: OnlineProfiles = Field(default_factory=OnlineProfiles)
    education: list[Education] = Field(default_factory=list)
    coursework: list[str] = Field(default_factory=list)
    skills: Skills
    projects: list[Project] = Field(default_factory=list)
    experience: list[Experience] = Field(default_factory=list)
    achievements: list[Achievement] = Field(default_factory=list)
    positions_of_responsibility: list[PositionOfResponsibility] = Field(default_factory=list)
    extracurricular_activities: list[ExtracurricularActivity] = Field(default_factory=list)

