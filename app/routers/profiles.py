from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user, require_role
from ..models import User, UserProfile
from ..schemas import ProfileIn, ProfileOut
from ..serializers import profile_out
from ..services.ml_service import calculate_profile_completeness, extract_pdf_text, extract_skills

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_model=ProfileOut | None)
def get_profile(user: User = Depends(get_current_user)):
    return profile_out(user.profile) if user.profile else None


@router.put("", response_model=ProfileOut)
def upsert_profile(
    payload: ProfileIn,
    user: User = Depends(require_role("jobseeker")),
    db: Session = Depends(get_db),
):
    if payload.cv and payload.cv_file_name and not payload.cv_file_name.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="MVP hanya mendukung CV PDF")

    cv_text = extract_pdf_text(payload.cv)
    text_for_skills = " ".join(
        [
            payload.desired_role or "",
            payload.location or "",
            " ".join(payload.skills),
            cv_text,
            " ".join(str(item) for item in payload.educations),
            " ".join(str(item) for item in payload.experiences),
            " ".join(str(item) for item in payload.trainings),
        ]
    )
    extracted = extract_skills(text_for_skills, explicit_skills=payload.skills)

    values = {
        "user_id": user.id,
        "name": payload.name,
        "email": payload.email.lower(),
        "phone": payload.phone,
        "location": payload.location,
        "desired_role": payload.desired_role,
        "desired_salary": payload.desired_salary,
        "portfolio": payload.portfolio,
        "educations": payload.educations,
        "experiences": payload.experiences,
        "trainings": payload.trainings,
        "skills": extracted,
        "extracted_skills": extracted,
        "cv_file_name": payload.cv_file_name,
        "cv_data_url": payload.cv,
        "cv_text": cv_text,
    }
    profile_dict = {
        **values,
        "cv_file_name": payload.cv_file_name,
    }
    values["completeness_score"] = calculate_profile_completeness(profile_dict)

    profile = user.profile
    if profile:
        for key, value in values.items():
            setattr(profile, key, value)
    else:
        profile = UserProfile(**values)
        db.add(profile)
    user.name = payload.name
    user.phone = payload.phone
    db.commit()
    db.refresh(profile)
    return profile_out(profile)
