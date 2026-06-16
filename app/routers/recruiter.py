from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import require_role
from ..models import JobPosting, User, UserProfile
from ..services.ml_service import calculate_match, job_to_ml, profile_to_ml

router = APIRouter(prefix="/recruiter", tags=["recruiter"])


def candidate_out(profile: UserProfile, job: JobPosting, score: dict) -> dict:
    initials = "".join(part[:1] for part in profile.name.split()[:2]).upper() or "K"
    return {
        "id": f"p{profile.id}-j{job.id}",
        "name": profile.name,
        "email": profile.email,
        "phone": profile.phone or "-",
        "location": profile.location or "Jawa Barat",
        "education": (profile.educations or [{}])[0].get("level", "-") if profile.educations else "-",
        "major": (profile.educations or [{}])[0].get("major", "-") if profile.educations else "-",
        "experience": (profile.experiences or [{}])[0].get("duration", "-") if profile.experiences else "-",
        "skills": profile.skills or [],
        "desiredRole": profile.desired_role or job.title,
        "desiredSalary": profile.desired_salary or "-",
        "aiScore": score["score"],
        "screeningScore": score["score"],
        "docScore": profile.completeness_score,
        "skillScore": score["components"].get("skill", 0),
        "appliedJob": job.title,
        "appliedDate": datetime.utcnow().date().isoformat(),
        "status": "new" if score["score"] >= 75 else "rejected",
        "avatar": initials,
        "summary": "Kandidat memiliki kecocokan berdasarkan profil, CV, skill, dan preferensi karier.",
        "portfolio": profile.portfolio or "",
        "cv": profile.cv_data_url or "",
        "lastActive": "Baru saja",
    }


@router.get("/dashboard")
def dashboard(user: User = Depends(require_role("recruiter")), db: Session = Depends(get_db)):
    jobs = db.query(JobPosting).filter(JobPosting.recruiter_id == user.id).all()
    if not jobs:
        jobs = db.query(JobPosting).limit(5).all()

    profiles = db.query(UserProfile).all()
    candidates = []
    for job in jobs:
        for profile in profiles:
            score = calculate_match(profile_to_ml(profile), job_to_ml(job))
            if score["score"] >= 55:
                candidates.append(candidate_out(profile, job, score))

    candidates.sort(key=lambda item: item["aiScore"], reverse=True)
    job_postings = [
        {
            "id": f"j{job.id}",
            "title": job.title,
            "department": "Recruitment",
            "location": job.location,
            "type": job.type,
            "salary": job.salary or "-",
            "candidates": sum(1 for item in candidates if item["appliedJob"] == job.title),
            "newCandidates": sum(1 for item in candidates if item["appliedJob"] == job.title and item["status"] == "new"),
            "status": job.status,
            "postedDate": job.created_at.date().isoformat(),
            "deadline": job.deadline or "",
        }
        for job in jobs
    ]
    return {
        "candidates": candidates[:40],
        "jobPostings": job_postings,
        "activityLogs": [
            {
                "id": "a1",
                "type": "new_candidate",
                "candidateName": candidates[0]["name"] if candidates else "-",
                "message": "Dashboard recruiter berhasil memuat kandidat berbasis matching score",
                "time": "Baru saja",
            }
        ],
    }
