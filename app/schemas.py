from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class AuthUser(BaseModel):
    id: int
    name: str
    email: str
    phone: str | None = None
    role: str


class CompanyOut(BaseModel):
    id: int
    name: str
    industry: str
    logo: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: AuthUser
    company: CompanyOut | None = None


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    phone: str | None = None
    consent_accepted: bool = True


class CompanyRegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    company_name: str
    industry: str = "Teknologi"
    phone: str | None = None
    consent_accepted: bool = True


class LoginRequest(BaseModel):
    email: str
    password: str
    role: str | None = None


class ProfileIn(BaseModel):
    name: str
    email: str
    phone: str | None = None
    location: str | None = None
    educations: list[dict[str, Any]] = Field(default_factory=list)
    experiences: list[dict[str, Any]] = Field(default_factory=list)
    trainings: list[dict[str, Any]] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    desired_role: str | None = None
    desired_salary: str | None = None
    cv: str | None = None
    cv_file_name: str | None = None
    portfolio: str | None = None


class ProfileOut(ProfileIn):
    id: int
    extracted_skills: list[str] = Field(default_factory=list)
    completeness_score: int = 0


class JobIn(BaseModel):
    title: str
    location: str = "Jawa Barat"
    salary: str | None = None
    type: str = "Full-time"
    description: str
    skills: list[str] = Field(default_factory=list)
    deadline: str | None = None


class JobOut(BaseModel):
    id: str
    title: str
    company: str
    location: str
    salary: str | None = None
    type: str
    match: int = 0
    matchLabel: str = "Perlu Peningkatan"
    skills: list[str] = Field(default_factory=list)
    description: str
    logo: str
    status: str = "active"
    matchedSkills: list[str] = Field(default_factory=list)
    missingSkills: list[str] = Field(default_factory=list)
    explanation: list[str] = Field(default_factory=list)


class TrainingOut(BaseModel):
    id: str
    title: str
    provider: str
    category: str
    level: str
    duration: str | None = None
    price: str | None = None
    rating: str | None = None
    students: str | None = None
    relevance: int = 0
    tags: list[str] = Field(default_factory=list)
    description: str
    url: str | None = None
    reason: str | None = None


class ScreeningOut(BaseModel):
    job: JobOut
    score: int
    label: str
    passed: bool
    matched_skills: list[str]
    missing_skills: list[str]
    skill_gap: list[dict[str, Any]]
    explanation: list[str]
    components: dict[str, Any]


class FeedbackIn(BaseModel):
    target_type: str
    target_id: int
    rating: int = Field(ge=1, le=5)
    comment: str | None = None
