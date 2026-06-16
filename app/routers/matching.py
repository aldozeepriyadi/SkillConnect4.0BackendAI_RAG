from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import require_complete_jobseeker_profile
from ..models import JobPosting, MatchingResult, User
from ..schemas import ScreeningOut
from ..serializers import job_out
from ..services.ml_service import calculate_match, job_to_ml, profile_to_ml

router = APIRouter(tags=["matching"])


def calculate_and_store(db: Session, user: User, job: JobPosting) -> MatchingResult:
    if not user.profile:
        raise HTTPException(status_code=400, detail="Profil belum lengkap")
    result = calculate_match(profile_to_ml(user.profile), job_to_ml(job))
    row = MatchingResult(
        user_id=user.id,
        job_id=job.id,
        score=result["score"],
        label=result["label"],
        passed=result["passed"],
        matched_skills=result["matched_skills"],
        missing_skills=result["missing_skills"],
        skill_gap=result["skill_gap"],
        explanation=result["explanation"],
        components=result["components"],
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.post("/matching/{job_id}/screening", response_model=ScreeningOut)
def run_screening(
    job_id: int,
    user: User = Depends(require_complete_jobseeker_profile),
    db: Session = Depends(get_db),
):
    job = db.get(JobPosting, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Lowongan tidak ditemukan")
    row = calculate_and_store(db, user, job)
    return {
        "job": job_out(job, row),
        "score": row.score,
        "label": row.label,
        "passed": row.passed,
        "matched_skills": row.matched_skills,
        "missing_skills": row.missing_skills,
        "skill_gap": row.skill_gap,
        "explanation": row.explanation,
        "components": row.components,
    }


@router.get("/matching/{job_id}", response_model=ScreeningOut)
def get_matching(
    job_id: int,
    user: User = Depends(require_complete_jobseeker_profile),
    db: Session = Depends(get_db),
):
    job = db.get(JobPosting, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Lowongan tidak ditemukan")
    row = (
        db.query(MatchingResult)
        .filter(MatchingResult.user_id == user.id, MatchingResult.job_id == job_id)
        .order_by(MatchingResult.created_at.desc())
        .first()
    )
    if not row:
        row = calculate_and_store(db, user, job)
    return {
        "job": job_out(job, row),
        "score": row.score,
        "label": row.label,
        "passed": row.passed,
        "matched_skills": row.matched_skills,
        "missing_skills": row.missing_skills,
        "skill_gap": row.skill_gap,
        "explanation": row.explanation,
        "components": row.components,
    }


@router.get("/skill-gap")
def get_skill_gap(
    job_id: int,
    user: User = Depends(require_complete_jobseeker_profile),
    db: Session = Depends(get_db),
):
    result = get_matching(job_id, user, db)
    return {
        "job": result["job"],
        "score": result["score"],
        "label": result["label"],
        "skill_gap": result["skill_gap"],
        "matched_skills": result["matched_skills"],
        "missing_skills": result["missing_skills"],
        "explanation": result["explanation"],
    }
