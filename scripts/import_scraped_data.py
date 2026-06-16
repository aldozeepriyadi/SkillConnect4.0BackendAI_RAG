from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

BACKEND_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_ROOT.parent
ML_ROOT = PROJECT_ROOT / "SkillConnect4.0ML"
for path in [BACKEND_ROOT, ML_ROOT]:
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from app.database import Base, SessionLocal, engine
from app.models import Company, JobPosting, TrainingCatalog, User
from app.security import hash_password
from skillconnect_ml.dataset_pipeline import DEFAULT_JOBS_CSV, DEFAULT_OUTPUT_DIR, DEFAULT_TRAINING_CSV, build_processed_datasets, load_processed_json
from skillconnect_ml.vector_store import DEFAULT_VECTOR_DIR, build_vector_index


DATASET_RECRUITER_EMAIL = "dataset.recruiter@skillconnect.local"


def ensure_dataset_recruiter(db) -> tuple[User, Company]:
    user = db.query(User).filter(User.email == DATASET_RECRUITER_EMAIL).first()
    if not user:
        user = User(
            name="SkillConnect Dataset Recruiter",
            email=DATASET_RECRUITER_EMAIL,
            phone="+62 800-0000-0000",
            role="recruiter",
            password_hash=hash_password("password123"),
        )
        db.add(user)
        db.flush()

    company = user.company
    if not company:
        company = Company(
            user_id=user.id,
            name="SkillConnect Dataset Source",
            industry="Dataset Lowongan",
            logo="D",
            verification_status="verified",
        )
        db.add(company)
        db.flush()
    return user, company


def upsert_job(db, recruiter: User, company: Company, row: dict[str, Any], update_existing: bool) -> str:
    existing = (
        db.query(JobPosting)
        .filter(
            JobPosting.title == row["title"],
            JobPosting.company_name == row["company_name"],
            JobPosting.location == row["location"],
        )
        .first()
    )
    if existing:
        if update_existing:
            existing.type = row["type"]
            existing.salary = row.get("salary")
            existing.description = row["description"]
            existing.skills = row.get("skills") or []
            existing.status = "active"
            return "updated"
        return "skipped"

    db.add(
        JobPosting(
            recruiter_id=recruiter.id,
            company_id=company.id,
            title=row["title"],
            company_name=row["company_name"],
            location=row["location"],
            salary=row.get("salary"),
            type=row["type"],
            description=row["description"],
            skills=row.get("skills") or [],
            status="active",
        )
    )
    return "inserted"


def upsert_training(db, row: dict[str, Any], update_existing: bool) -> str:
    existing = (
        db.query(TrainingCatalog)
        .filter(
            TrainingCatalog.title == row["title"],
            TrainingCatalog.provider == row["provider"],
        )
        .first()
    )
    if existing:
        if update_existing:
            existing.category = row["category"]
            existing.level = row["level"]
            existing.duration = row.get("duration")
            existing.price = row.get("price")
            existing.official_link = row.get("url")
            existing.description = row["description"]
            existing.tags = row.get("skills") or []
            return "updated"
        return "skipped"

    db.add(
        TrainingCatalog(
            title=row["title"],
            provider=row["provider"],
            category=row["category"],
            level=row["level"],
            duration=row.get("duration"),
            price=row.get("price"),
            rating=None,
            students=None,
            official_link=row.get("url"),
            description=row["description"],
            tags=row.get("skills") or [],
        )
    )
    return "inserted"


def deactivate_stale_dataset_jobs(db, company: Company, clean_jobs: list[dict[str, Any]]) -> int:
    active_keys = {
        (
            row["title"].lower(),
            row["company_name"].lower(),
            row["location"].lower(),
        )
        for row in clean_jobs
    }
    changed = 0
    rows = db.query(JobPosting).filter(JobPosting.company_id == company.id).all()
    for job in rows:
        key = (job.title.lower(), job.company_name.lower(), job.location.lower())
        if key not in active_keys and job.status == "active":
            job.status = "inactive"
            changed += 1
    return changed


def db_jobs_for_index(db) -> list[dict[str, Any]]:
    return [
        {
            "id": str(job.id),
            "title": job.title,
            "company_name": job.company_name,
            "location": job.location,
            "type": job.type,
            "skills": job.skills or [],
            "description": job.description,
        }
        for job in db.query(JobPosting).filter(JobPosting.status == "active").all()
    ]


def db_trainings_for_index(db) -> list[dict[str, Any]]:
    return [
        {
            "id": str(training.id),
            "title": training.title,
            "provider": training.provider,
            "category": training.category,
            "level": training.level,
            "skills": training.tags or [],
            "description": training.description,
        }
        for training in db.query(TrainingCatalog).all()
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Import cleaned scraper datasets into the SkillConnect backend database.")
    parser.add_argument("--jobs-csv", type=Path, default=DEFAULT_JOBS_CSV)
    parser.add_argument("--trainings-csv", type=Path, default=DEFAULT_TRAINING_CSV)
    parser.add_argument("--dataset-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--vector-dir", type=Path, default=DEFAULT_VECTOR_DIR)
    parser.add_argument("--update-existing", action="store_true")
    parser.add_argument("--keep-stale-jobs", action="store_true")
    parser.add_argument("--skip-vector", action="store_true")
    parser.add_argument("--no-chroma", action="store_true")
    args = parser.parse_args()

    Base.metadata.create_all(bind=engine)
    dataset_stats = build_processed_datasets(args.jobs_csv, args.trainings_csv, args.dataset_dir)
    jobs = load_processed_json("jobs.json", args.dataset_dir)
    trainings = load_processed_json("trainings.json", args.dataset_dir)

    db = SessionLocal()
    try:
        recruiter, company = ensure_dataset_recruiter(db)
        job_counts = {"inserted": 0, "updated": 0, "skipped": 0}
        training_counts = {"inserted": 0, "updated": 0, "skipped": 0}

        for row in jobs:
            status = upsert_job(db, recruiter, company, row, update_existing=args.update_existing)
            job_counts[status] += 1
        for row in trainings:
            status = upsert_training(db, row, update_existing=args.update_existing)
            training_counts[status] += 1
        stale_jobs_deactivated = 0
        if not args.keep_stale_jobs:
            stale_jobs_deactivated = deactivate_stale_dataset_jobs(db, company, jobs)

        db.commit()

        vector_stats = None
        if not args.skip_vector:
            vector_stats = build_vector_index(
                db_jobs_for_index(db),
                db_trainings_for_index(db),
                args.vector_dir,
                prefer_chroma=not args.no_chroma,
            ).as_dict()

        summary = {
            "dataset": dataset_stats.as_dict(),
            "jobs": job_counts,
            "trainings": training_counts,
            "db_totals": {
                "jobs": db.query(JobPosting).count(),
                "active_jobs": db.query(JobPosting).filter(JobPosting.status == "active").count(),
                "trainings": db.query(TrainingCatalog).count(),
            },
            "stale_jobs_deactivated": stale_jobs_deactivated,
            "vector_index": vector_stats,
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    finally:
        db.close()


if __name__ == "__main__":
    main()
