from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Company, User
from ..schemas import AuthResponse, CompanyRegisterRequest, LoginRequest, RegisterRequest
from ..security import create_access_token, hash_password, verify_password
from ..serializers import company_out, user_out

router = APIRouter(prefix="/auth", tags=["auth"])


def auth_response(user: User) -> dict:
    token = create_access_token(str(user.id), user.role)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user_out(user),
        "company": company_out(user.company),
    }


@router.post("/register", response_model=AuthResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    exists = db.query(User).filter(User.email == payload.email.lower()).first()
    if exists:
        raise HTTPException(status_code=409, detail="Email sudah terdaftar")
    user = User(
        name=payload.name,
        email=payload.email.lower(),
        phone=payload.phone,
        role="jobseeker",
        password_hash=hash_password(payload.password),
        consent_accepted=payload.consent_accepted,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return auth_response(user)


@router.post("/register-company", response_model=AuthResponse)
def register_company(payload: CompanyRegisterRequest, db: Session = Depends(get_db)):
    exists = db.query(User).filter(User.email == payload.email.lower()).first()
    if exists:
        raise HTTPException(status_code=409, detail="Email sudah terdaftar")
    user = User(
        name=payload.name,
        email=payload.email.lower(),
        phone=payload.phone,
        role="recruiter",
        password_hash=hash_password(payload.password),
        consent_accepted=payload.consent_accepted,
    )
    db.add(user)
    db.flush()
    company = Company(
        user_id=user.id,
        name=payload.company_name,
        industry=payload.industry,
        logo=payload.company_name[:1].upper() or "P",
    )
    db.add(company)
    db.commit()
    db.refresh(user)
    return auth_response(user)


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Email atau kata sandi salah")
    if payload.role and payload.role != user.role:
        raise HTTPException(status_code=403, detail="Role akun tidak sesuai")
    return auth_response(user)
