from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

BACKEND_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_ROOT.parent
for path in [BACKEND_ROOT]:
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from app.database import SessionLocal
from app.models import Feedback, JobPosting, MatchingResult, TrainingCatalog


DEFAULT_OUTPUT = PROJECT_ROOT / "SkillConnect4.0ML" / "datasets" / "feedback" / "feedback_labels.csv"


def feedback_to_label(row: Feedback, db) -> dict[str, Any]:
    normalized_target = row.target_type.lower().replace("-", "_")
    label = 1 if row.rating >= 4 else 0 if row.rating <= 2 else None
    metadata: dict[str, Any] = {}

    if normalized_target in {"matching", "match", "matching_result"}:
        match = db.get(MatchingResult, row.target_id)
        if match:
            metadata = {
                "matching_id": match.id,
                "job_id": match.job_id,
                "match_score": match.score,
                "system_passed": match.passed,
                "matched_skills": match.matched_skills or [],
                "missing_skills": match.missing_skills or [],
            }
    elif normalized_target == "job":
        job = db.get(JobPosting, row.target_id)
        if job:
            metadata = {
                "job_id": job.id,
                "job_title": job.title,
                "company_name": job.company_name,
            }
    elif normalized_target in {"training", "training_catalog"}:
        training = db.get(TrainingCatalog, row.target_id)
        if training:
            metadata = {
                "training_id": training.id,
                "training_title": training.title,
                "provider": training.provider,
            }

    return {
        "feedback_id": row.id,
        "user_id": row.user_id,
        "target_type": normalized_target,
        "target_id": row.target_id,
        "rating": row.rating,
        "binary_label": "" if label is None else label,
        "label_text": "positive" if label == 1 else "negative" if label == 0 else "neutral",
        "comment": row.comment or "",
        "created_at": row.created_at.isoformat(),
        "metadata": json.dumps(metadata, ensure_ascii=False),
    }


def export_feedback_labels(output_path: Path = DEFAULT_OUTPUT) -> dict[str, int | str]:
    db = SessionLocal()
    try:
        rows = [feedback_to_label(row, db) for row in db.query(Feedback).order_by(Feedback.created_at.asc()).all()]
    finally:
        db.close()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "feedback_id",
        "user_id",
        "target_type",
        "target_id",
        "rating",
        "binary_label",
        "label_text",
        "comment",
        "created_at",
        "metadata",
    ]
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return {
        "output": str(output_path),
        "feedback_rows": len(rows),
        "usable_binary_labels": sum(1 for row in rows if row["binary_label"] != ""),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Export user/recruiter feedback as ML labels.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    print(json.dumps(export_feedback_labels(args.output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
