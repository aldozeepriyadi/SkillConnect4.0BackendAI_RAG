from __future__ import annotations

import time
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient

from app.main import app


def main() -> None:
    client = TestClient(app)

    health = client.get("/health")
    assert health.status_code == 200, health.text
    print("health ok")

    email = f"smoke{int(time.time())}@example.com"
    auth = client.post(
        "/api/auth/register",
        json={
            "name": "Smoke User",
            "email": email,
            "password": "password123",
            "phone": "+628100000",
        },
    )
    assert auth.status_code == 200, auth.text
    token = auth.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("auth ok")

    profile = client.put(
        "/api/profile",
        headers=headers,
        json={
            "name": "Smoke User",
            "email": email,
            "phone": "+628100000",
            "location": "Bandung",
            "educations": [
                {"level": "S1", "major": "Teknik Informatika", "school": "Kampus Demo", "year": "2026"}
            ],
            "experiences": [
                {
                    "title": "Frontend Developer",
                    "company": "Demo",
                    "duration": "1 tahun",
                    "description": "React TypeScript SQL Git",
                }
            ],
            "trainings": [],
            "skills": ["React", "TypeScript", "SQL", "Git"],
            "desired_role": "Software Engineer",
            "desired_salary": "Rp 10.000.000 - Rp 15.000.000",
            "cv": "",
            "cv_file_name": "cv.pdf",
            "portfolio": "https://example.com",
        },
    )
    assert profile.status_code == 200, profile.text
    print("profile ok")

    jobs = client.get("/api/jobs", headers=headers)
    assert jobs.status_code == 200, jobs.text
    assert len(jobs.json()) > 0
    job_id = jobs.json()[0]["id"]
    print("jobs ok")

    screening = client.post(f"/api/matching/{job_id}/screening", headers=headers)
    assert screening.status_code == 200, screening.text
    print("screening ok")

    training = client.get(f"/api/training/recommendations?job_id={job_id}", headers=headers)
    assert training.status_code == 200, training.text
    print("training ok")

    recruiter_auth = client.post(
        "/api/auth/login",
        json={"email": "hr@techcorp.id", "password": "password123", "role": "recruiter"},
    )
    assert recruiter_auth.status_code == 200, recruiter_auth.text
    recruiter_token = recruiter_auth.json()["access_token"]
    dashboard = client.get(
        "/api/recruiter/dashboard",
        headers={"Authorization": f"Bearer {recruiter_token}"},
    )
    assert dashboard.status_code == 200, dashboard.text
    print("recruiter dashboard ok")


if __name__ == "__main__":
    main()
