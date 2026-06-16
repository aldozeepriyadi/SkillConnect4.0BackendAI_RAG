from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user, get_optional_user, require_role
from ..models import JobPosting, User
from ..schemas import JobIn, JobOut
from ..serializers import job_out
from ..services.ml_service import calculate_match, job_to_ml, profile_to_ml
from ..services.vector_service import rank_job_ids

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("", response_model=list[JobOut])
def list_jobs(
    q: str | None = Query(default=None),
    type: str | None = Query(default=None),
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    query = db.query(JobPosting).filter(JobPosting.status == "active")
    vector_scores: dict[int, float] = {}
    if q:
        vector_scores = rank_job_ids(q)
        like = f"%{q}%"
        text_filter = or_(
            JobPosting.title.ilike(like),
            JobPosting.company_name.ilike(like),
            JobPosting.description.ilike(like),
        )
        if vector_scores:
            query = query.filter(or_(JobPosting.id.in_(vector_scores.keys()), text_filter))
        else:
            query = query.filter(text_filter)
    if type and type != "all":
        query = query.filter(JobPosting.type == type)

    profile = user.profile if user and user.role == "jobseeker" else None
    rows = []
    for job in query.order_by(JobPosting.created_at.desc()).all():
        match = calculate_match(profile_to_ml(profile), job_to_ml(job)) if profile else None
        rows.append(job_out(job, match))
    if vector_scores:
        rows.sort(key=lambda item: (vector_scores.get(int(item["id"]), 0), item["match"]), reverse=True)
    else:
        rows.sort(key=lambda item: item["match"], reverse=True)
    return rows


@router.get("/{job_id}", response_model=JobOut)
def get_job(job_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    job = db.get(JobPosting, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Lowongan tidak ditemukan")
    match = calculate_match(profile_to_ml(user.profile), job_to_ml(job)) if user.profile else None
    return job_out(job, match)


@router.post("", response_model=JobOut)
def create_job(
    payload: JobIn,
    user: User = Depends(require_role("recruiter")),
    db: Session = Depends(get_db),
):
    if not user.company:
        raise HTTPException(status_code=400, detail="Profil perusahaan belum tersedia")
    job = JobPosting(
        recruiter_id=user.id,
        company_id=user.company.id,
        company_name=user.company.name,
        title=payload.title,
        location=payload.location,
        salary=payload.salary,
        type=payload.type,
        description=payload.description,
        skills=payload.skills,
        deadline=payload.deadline,
        status="active",
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job_out(job)
