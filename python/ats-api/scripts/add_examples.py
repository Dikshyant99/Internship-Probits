"""Add one job and eight candidates, to try the matches endpoint."""

from sqlalchemy import select

from ats_api.db import SessionLocal
from ats_api.models import CandidateRow
from ats_api.schemas import CandidateCreate, JobCreate, Role, User
from ats_api.services import candidate as candidates_service
from ats_api.services import jobs as jobs_service

# The services ask who is calling, and only recruiters may add these.
RECRUITER = User(
    id=0, email="script@example.com", role=Role.RECRUITER, candidate_id=None
)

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

    job = jobs_service.create_job(session=session, user=RECRUITER, data=JOB)
    for name, profile in CANDIDATES.items():
        data = CandidateCreate(
            name=name, email=f"{name.lower()}@example.com", profile=profile
        )
        candidates_service.create_candidate(session=session, user=RECRUITER, data=data)

    print(f"Done. Now open /jobs/{job.id}/matches?limit=8")
