from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from week2_api.models import CandidateRow, JobRow

# In the fake embedding, position 1 is "python" and position 2 is "sql".
PYTHON = 1
SQL = 2


def saved_embedding(
    *, session: Session, table: type[JobRow | CandidateRow], row_id: int
) -> list[float]:
    """Helper: read the embedding that is really in the database."""
    query = select(table.embedding).where(table.id == row_id)
    vector = session.scalar(query)
    assert vector is not None
    return list(vector)


def test_new_job_gets_an_embedding(client: TestClient, session: Session) -> None:
    body = {"title": "Python Developer", "description": "APIs", "location": "Pokhara"}
    job = client.post("/jobs", json=body).json()
    vector = saved_embedding(session=session, table=JobRow, row_id=job["id"])
    assert vector[PYTHON] == 1.0


def test_changed_description_changes_the_embedding(
    client: TestClient, session: Session
) -> None:
    body = {"title": "Developer", "description": "APIs", "location": "Pokhara"}
    job = client.post("/jobs", json=body).json()
    client.patch(f"/jobs/{job['id']}", json={"description": "SQL reports"})
    vector = saved_embedding(session=session, table=JobRow, row_id=job["id"])
    assert vector[SQL] == 1.0


def test_candidate_embedding_uses_the_profile_and_not_the_name(
    client: TestClient, session: Session
) -> None:
    body = {"name": "Python Rai", "email": "rai@example.com", "profile": "Knows SQL"}
    candidate = client.post("/candidates", json=body).json()
    vector = saved_embedding(
        session=session, table=CandidateRow, row_id=candidate["id"]
    )
    assert vector[SQL] == 1.0
    assert vector[PYTHON] == 0.0


def test_changed_profile_changes_the_embedding(
    client: TestClient, session: Session
) -> None:
    body = {"name": "Asha Rai", "email": "asha@example.com", "profile": "Knows SQL"}
    candidate = client.post("/candidates", json=body).json()
    client.patch(f"/candidates/{candidate['id']}", json={"profile": "Knows Python"})
    vector = saved_embedding(
        session=session, table=CandidateRow, row_id=candidate["id"]
    )
    assert vector[PYTHON] == 1.0
    assert vector[SQL] == 0.0
