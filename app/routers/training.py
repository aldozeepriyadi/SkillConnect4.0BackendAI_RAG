from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import require_complete_jobseeker_profile
from ..models import JobPosting, TrainingCatalog, User
from ..serializers import training_out
from ..services.ml_service import (
    calculate_match,
    job_to_ml,
    profile_to_ml,
    recommend_trainings,
    training_to_ml,
)
from ..services.vector_service import rank_training_ids

router = APIRouter(prefix="/training", tags=["training"])


@router.get("")
def list_training(q: str | None = Query(default=None), db: Session = Depends(get_db)):
    query = db.query(TrainingCatalog)
    vector_scores: dict[int, float] = {}
    if q:
        vector_scores = rank_training_ids(q)
        like = f"%{q}%"
        text_filter = or_(
            TrainingCatalog.title.ilike(like),
            TrainingCatalog.provider.ilike(like),
            TrainingCatalog.category.ilike(like),
            TrainingCatalog.description.ilike(like),
        )
        if vector_scores:
            query = query.filter(or_(TrainingCatalog.id.in_(vector_scores.keys()), text_filter))
        else:
            query = query.filter(text_filter)

    trainings = query.order_by(TrainingCatalog.title.asc()).all()
    rows = []
    for item in trainings:
        if q:
            score = vector_scores.get(item.id, 0)
            relevance = round(55 + score * 45) if score else 55
        else:
            relevance = 70
        rows.append(training_out(item, relevance=relevance))
    if vector_scores:
        rows.sort(key=lambda item: (vector_scores.get(int(item["id"]), 0), item["relevance"]), reverse=True)
    return rows


@router.get("/recommendations")
def recommendations(
    job_id: int | None = None,
    user: User = Depends(require_complete_jobseeker_profile),
    db: Session = Depends(get_db),
):
    trainings = db.query(TrainingCatalog).all()
    missing_skills: list[str] = []
    if user.profile and job_id:
        job = db.get(JobPosting, job_id)
        if job:
            result = calculate_match(profile_to_ml(user.profile), job_to_ml(job))
            missing_skills = result["missing_skills"]
    elif user.profile:
        missing_skills = user.profile.extracted_skills or user.profile.skills or []

    vector_query = " ".join(missing_skills)
    if user.profile and user.profile.desired_role:
        vector_query = f"{vector_query} {user.profile.desired_role}".strip()
    vector_scores = rank_training_ids(vector_query) if vector_query else {}

    ranked = recommend_trainings(
        missing_skills=missing_skills,
        trainings=[training_to_ml(item) for item in trainings],
        profile=profile_to_ml(user.profile) if user.profile else {},
        limit=8,
    )
    by_id = {str(item.id): item for item in trainings}
    output = []
    for item in ranked:
        training = by_id.get(str(item["id"]))
        if training:
            vector_relevance = round(vector_scores.get(training.id, 0) * 100)
            relevance = max(item["relevance"], vector_relevance)
            output.append(training_out(training, relevance=relevance, reason=item["reason"]))
    if vector_scores:
        output.sort(key=lambda item: (item["relevance"], vector_scores.get(int(item["id"]), 0)), reverse=True)
    return output
