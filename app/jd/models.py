
from pydantic import BaseModel, Field
from typing import Optional


class JobDescription(BaseModel):
    job_title: Optional[str] = None
    role_summary: Optional[str] = None
    company: Optional[str] = None

    description: str

    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    candidate_qualities: list[str] = Field(default_factory=list)

    required_qualifications: list[str] = Field(default_factory=list)
    eligibility_criteria: list[str] = Field(default_factory=list)

    experience_required: Optional[str] = None
    preferred_experience: list[str] = Field(default_factory=list)

    responsibilities: list[str] = Field(default_factory=list)

    location: Optional[str] = None
    duration: Optional[str] = None
    industry: Optional[str] = None
