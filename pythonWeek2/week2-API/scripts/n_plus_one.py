"""Count the queries needed to list 50 applications with their candidates' names."""

from sqlalchemy import event, select
from sqlalchemy.orm import Session, selectinload

from week2_api.db import engine
from week2_api.models import ApplicationRow, CandidateRow, JobRow

queries: list[str] = []


@event.listens_for(engine, "before_cursor_execute")
# Decorator: "run the function below just before every query is sent."
def remember_query(conn, cursor, statement, *args) -> None:  # type: ignore[no-untyped-def]
    queries.append(statement)


with Session(engine) as session:
    # Example data. It is never committed, so your database does not change.
    job = JobRow(title="Test", description="Test", location="Test")
    for number in range(50):
        candidate = CandidateRow(
            name=f"Person {number}", email=f"n{number}@test.example", profile="Test"
        )
        session.add(ApplicationRow(job=job, candidate=candidate))
    session.flush()
    job_id = job.id
    session.expunge_all()  # forget the objects, like a new request would
    queries.clear()

    query = (
        select(ApplicationRow)
        .where(ApplicationRow.job_id == job_id)
        .options(selectinload(ApplicationRow.candidate))
    )
    names = [application.candidate.name for application in session.scalars(query)]

    print(f"{len(names)} applications, {len(queries)} queries")
    session.rollback()
