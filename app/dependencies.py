from __future__ import annotations

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from .database import get_db
from .models import User
from .security import decode_access_token


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token tidak tersedia")
    token = authorization.split(" ", 1)[1]
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token tidak valid")
    user = db.get(User, int(payload["sub"]))
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User tidak ditemukan")
    return user


def get_optional_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User | None:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    token = authorization.split(" ", 1)[1]
    payload = decode_access_token(token)
    if not payload:
        return None
    return db.get(User, int(payload["sub"]))


def require_role(*roles: str):
    def _checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Akses tidak diizinkan")
        return user

    return _checker


def is_profile_complete(user: User) -> bool:
    profile = user.profile
    if not profile:
        return False
    return bool(
        profile.name
        and profile.email
        and profile.phone
        and profile.location
        and profile.desired_role
        and profile.desired_salary
        and (profile.skills or profile.extracted_skills)
        and profile.educations
        and profile.experiences
        and (profile.cv_data_url or profile.cv_file_name)
    )


def require_complete_jobseeker_profile(user: User = Depends(require_role("jobseeker"))) -> User:
    if not is_profile_complete(user):
        raise HTTPException(
            status_code=status.HTTP_428_PRECONDITION_REQUIRED,
            detail="Lengkapi profil terlebih dahulu sebelum mengakses rekomendasi kerja, screening, skill gap, dan rekomendasi pelatihan.",
        )
    return user
