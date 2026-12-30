"""Add one job and eight candidates, to try the matches endpoint."""

from sqlalchemy import select

from week2_api.db import SessionLocal
from week2_api.models import CandidateRow
from week2_api.schemas import CandidateCreate, JobCreate
from week2_api.services import candidate as candidates_service
from week2_api.services import jobs as jobs_service

JOB = JobCreate(
    title="Backend Engineer",
    description="Build and maintain APIs with Python, FastAPI and PostgreSQL.",
    location="Kathmandu",
)

# name: profile
CANDIDATES = {
    "Asha": "Python developer. Three years building REST APIs with FastAPI.",
    "Bikash": "Server-side programmer working with Django and SQL databases.",
    "Chandra": "I have no experience with Python, FastAPI or PostgreSQL.",
    "Dipa": "Frontend developer. React, CSS and web design.",
    "Eshan": "Recruiter who hires backend engineers with Python and FastAPI.",
    "Gita": "Pastry chef in a busy hotel kitchen.",
    "Hari": "म पाइथन र फास्टएपीआई प्रयोग गर्ने ब्याकएन्ड डेभलपर हुँ।",
    "Indira": "Senior Java engineer. Ten years of microservices and Oracle.",
}

with SessionLocal() as session:
    if session.scalar(
        select(CandidateRow.id).where(CandidateRow.email == "asha@example.com")
    ):
        raise SystemExit("The examples are already there")

    job = jobs_service.create_job(session=session, data=JOB)
    for name, profile in CANDIDATES.items():
        data = CandidateCreate(
            name=name, email=f"{name.lower()}@example.com", profile=profile
        )
        candidates_service.create_candidate(session=session, data=data)

    print(f"Done. Now open /jobs/{job.id}/matches?limit=8")
