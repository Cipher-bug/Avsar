from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class PersonalInfo(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None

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

class UserProfile(BaseModel):
    personal_info: PersonalInfo
    education: list[Education] = Field(default_factory=list)
    coursework: list[str] = Field(default_factory=list)
    skills: Skills
    projects: list[Project] = Field(default_factory=list)
    experience: list[Experience] = Field(default_factory=list)
    achievements: list[Achievement] = Field(default_factory=list)

