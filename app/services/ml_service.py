from __future__ import annotations

import base64
import sys
from io import BytesIO
from pathlib import Path
from typing import Any

try:
    from pypdf import PdfReader
except Exception:  # pragma: no cover
    PdfReader = None

ML_PATH = Path(__file__).resolve().parents[3] / "SkillConnect4.0ML"
if str(ML_PATH) not in sys.path:
    sys.path.insert(0, str(ML_PATH))

from skillconnect_ml import calculate_match, extract_skills, recommend_trainings  # noqa: E402
from skillconnect_ml.matching import calculate_profile_completeness  # noqa: E402


def extract_pdf_text(data_url: str | None) -> str:
    if not data_url or not data_url.startswith("data:application/pdf"):
        return ""
    if PdfReader is None:
        return ""
    try:
        encoded = data_url.split(",", 1)[1]
        raw = base64.b64decode(encoded)
        reader = PdfReader(BytesIO(raw))
        return "\n".join(page.extract_text() or "" for page in reader.pages[:8])
    except Exception:
        return ""


def profile_to_ml(profile: Any) -> dict[str, Any]:
    return {
        "name": profile.name,
        "email": profile.email,
        "phone": profile.phone,
        "location": profile.location,
        "desired_role": profile.desired_role,
        "desired_salary": profile.desired_salary,
        "portfolio": profile.portfolio,
        "educations": profile.educations or [],
        "experiences": profile.experiences or [],
        "trainings": profile.trainings or [],
        "skills": profile.skills or [],
        "cv_file_name": profile.cv_file_name,
        "cv_text": profile.cv_text or "",
    }


def job_to_ml(job: Any) -> dict[str, Any]:
    return {
        "title": job.title,
        "company_name": job.company_name,
        "location": job.location,
        "type": job.type,
        "salary": job.salary,
        "description": job.description,
        "skills": job.skills or [],
    }


def training_to_ml(training: Any) -> dict[str, Any]:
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
        "official_link": training.official_link,
        "description": training.description,
        "tags": training.tags or [],
    }
