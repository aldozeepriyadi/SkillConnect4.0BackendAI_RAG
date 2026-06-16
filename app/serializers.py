from __future__ import annotations

from typing import Any

from .models import Company, JobPosting, MatchingResult, TrainingCatalog, User, UserProfile


def user_out(user: User) -> dict[str, Any]:
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "role": user.role,
    }


def company_out(company: Company | None) -> dict[str, Any] | None:
    if not company:
        return None
    return {
        "id": company.id,
        "name": company.name,
        "industry": company.industry,
        "logo": company.logo,
    }


def profile_out(profile: UserProfile) -> dict[str, Any]:
    return {
        "id": profile.id,
        "name": profile.name,
        "email": profile.email,
        "phone": profile.phone,
        "location": profile.location,
        "educations": profile.educations or [],
        "experiences": profile.experiences or [],
        "trainings": profile.trainings or [],
        "skills": profile.skills or [],
        "desired_role": profile.desired_role,
        "desired_salary": profile.desired_salary,
        "cv": profile.cv_data_url,
        "cv_file_name": profile.cv_file_name,
        "portfolio": profile.portfolio,
        "extracted_skills": profile.extracted_skills or [],
        "completeness_score": profile.completeness_score,
    }


def job_out(job: JobPosting, match: dict[str, Any] | MatchingResult | None = None) -> dict[str, Any]:
    if isinstance(match, MatchingResult):
        score = match.score
        label = match.label
        matched = match.matched_skills or []
        missing = match.missing_skills or []
        explanation = match.explanation or []
    else:
        match = match or {}
        score = int(match.get("score", 0))
        label = match.get("label", "Perlu Peningkatan")
        matched = match.get("matched_skills", [])
        missing = match.get("missing_skills", [])
        explanation = match.get("explanation", [])

    logo = "".join(word[:1] for word in job.company_name.split()[:2]).upper() or "SC"
    return {
        "id": str(job.id),
        "title": job.title,
        "company": job.company_name,
        "location": job.location,
        "salary": job.salary,
        "type": job.type,
        "match": score,
        "matchLabel": label,
        "skills": job.skills or [],
        "description": job.description,
        "logo": logo[:3],
        "status": job.status,
        "matchedSkills": matched,
        "missingSkills": missing,
        "explanation": explanation,
    }


def training_out(training: TrainingCatalog, relevance: int = 0, reason: str | None = None) -> dict[str, Any]:
    return {
        "id": str(training.id),
        "title": training.title,
        "provider": training.provider,
        "category": training.category,
        "level": training.level,
        "duration": training.duration,
        "price": training.price,
        "rating": training.rating,
        "students": training.students,
        "relevance": relevance,
        "tags": training.tags or [],
        "description": training.description,
        "url": training.official_link,
        "reason": reason,
    }
