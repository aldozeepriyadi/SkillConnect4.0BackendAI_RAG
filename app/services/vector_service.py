from __future__ import annotations

import sys
from pathlib import Path

ML_PATH = Path(__file__).resolve().parents[3] / "SkillConnect4.0ML"
if str(ML_PATH) not in sys.path:
    sys.path.insert(0, str(ML_PATH))

from skillconnect_ml import query_vector_index  # noqa: E402


VECTOR_DIR = ML_PATH / "artifacts" / "vector_store"


def _score_by_db_id(kind: str, query: str, limit: int = 25) -> dict[int, float]:
    scores: dict[int, float] = {}
    try:
        rows = query_vector_index(kind, query, VECTOR_DIR, limit=limit)
    except Exception:
        return scores

    for row in rows:
        metadata = row.get("metadata") or {}
        raw_id = metadata.get("db_id") or row.get("id")
        try:
            db_id = int(raw_id)
        except (TypeError, ValueError):
            continue
        scores[db_id] = float(row.get("score") or 0)
    return scores


def rank_job_ids(query: str, limit: int = 25) -> dict[int, float]:
    return _score_by_db_id("job", query, limit)


def rank_training_ids(query: str, limit: int = 25) -> dict[int, float]:
    return _score_by_db_id("training", query, limit)
