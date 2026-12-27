from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Literal


class PersonalInfo(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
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

class SkillCategory(BaseModel):
    category: str
    skills: list[str] = Field(default_factory=list)
class OnlineProfile(BaseModel):
    platform: str
    url: str
class Skills(BaseModel):
    categories: list[SkillCategory] = Field(default_factory=list)
class OnlineProfiles(BaseModel):
    profiles: list[OnlineProfile] = Field(default_factory=list)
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
    summary: Optional[str] = None
    online_profiles: OnlineProfiles = Field(default_factory=OnlineProfiles)
    education: list[Education] = Field(default_factory=list)
    coursework: list[str] = Field(default_factory=list)
    skills: Skills
    projects: list[Project] = Field(default_factory=list)
    experience: list[Experience] = Field(default_factory=list)
    achievements: list[Achievement] = Field(default_factory=list)
    positions_of_responsibility: list[PositionOfResponsibility] = Field(default_factory=list)
    extracurricular_activities: list[ExtracurricularActivity] = Field(default_factory=list)

class ProfileChange(BaseModel):
    section: str
    change_type: Literal["new", "modified", "missing"]
    old_value: Optional[dict | str | list] = None
    new_value: Optional[dict | str | list] = None
    decision: Literal["pending", "approved", "rejected"] = "pending"

class ProfileReview(BaseModel):
    changes: list[ProfileChange] = Field(default_factory=list)