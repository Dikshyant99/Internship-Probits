"""Create embeddings for the jobs and candidates that do not have one yet."""

from sqlalchemy import select

from week2_api.db import SessionLocal
from week2_api.models import CandidateRow, JobRow
from week2_api.services.candidate import embed_candidate
from week2_api.services.jobs import embed_job

with SessionLocal() as session:
    jobs = session.scalars(select(JobRow).where(JobRow.embedding.is_(None))).all()
    for job in jobs:
        embed_job(row=job)

    candidates = session.scalars(
        select(CandidateRow).where(CandidateRow.embedding.is_(None))
    ).all()
    for candidate in candidates:
        embed_candidate(row=candidate)

    session.commit()
    print(f"Filled in {len(jobs)} jobs and {len(candidates)} candidates")
