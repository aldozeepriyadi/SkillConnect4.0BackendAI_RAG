from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Feedback, JobPosting, MatchingResult, TrainingCatalog, User, UserProfile

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary")
def summary(db: Session = Depends(get_db)):
    feedback_count = db.query(Feedback).count()
    avg_rating = 0
    if feedback_count:
        avg_rating = round(sum(row.rating for row in db.query(Feedback).all()) / feedback_count, 2)
    return {
        "users": db.query(User).count(),
        "profiles": db.query(UserProfile).count(),
        "jobs": db.query(JobPosting).count(),
        "training": db.query(TrainingCatalog).count(),
        "matching_processes": db.query(MatchingResult).count(),
        "feedback_count": feedback_count,
        "average_feedback_rating": avg_rating,
    }
