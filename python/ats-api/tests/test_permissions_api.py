"""Every cell of the permissions table in docs/api.md has a test here."""

from typing import Any, NamedTuple

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from ats_api.main import app
from ats_api.models import ApplicationRow, CandidateRow, JobRow


class Row(NamedTuple):
    """One row of the table: a request, and the status each kind of user gets.

    {mine} is the logged-in candidate's own data, and {other} is someone else's.
    """

    method: str
    url: str
    recruiter: int
    candidate: int
    body: dict[str, Any] | None = None


JOB = {"title": "Developer", "description": "Python", "location": "Kathmandu"}
PERSON = {"name": "New", "email": "new@example.com", "profile": "SQL"}

TABLE = [
    Row("GET", "/me", 200, 200),
    Row("GET", "/jobs", 200, 200),
    Row("GET", "/jobs/{job}", 200, 200),
    Row("POST", "/jobs", 201, 403, JOB),
    Row("PATCH", "/jobs/{job}", 200, 403, {"title": "New"}),
    Row("DELETE", "/jobs/{empty_job}", 204, 403),
    Row("GET", "/jobs/{job}/matches", 200, 403),
    Row("GET", "/candidates", 200, 403),
    Row("POST", "/candidates", 201, 403, PERSON),
    Row("GET", "/jobs/{job}/applications", 200, 200),
    Row("PATCH", "/applications/{mine}", 200, 403, {"stage": "screening"}),
    # "Own only": allowed for your own data, and 404 for someone else's
    Row("GET", "/candidates/{mine}", 200, 200),
    Row("GET", "/candidates/{other}", 200, 404),
    Row("PATCH", "/candidates/{mine}", 200, 200, {"profile": "SQL"}),
    Row("PATCH", "/candidates/{other}", 200, 404, {"profile": "SQL"}),
    Row("DELETE", "/candidates/{idle}", 204, 404),
    Row("GET", "/applications/{mine}", 200, 200),
    Row("GET", "/applications/{other}", 200, 404),
    Row("POST", "/applications", 201, 201, {"job_id": 2, "candidate_id": 1}),
    Row("POST", "/applications", 201, 404, {"job_id": 2, "candidate_id": 2}),
]


@pytest.fixture
def ids(candidate_client: TestClient, session: Session) -> dict[str, int]:
    """Two jobs, and an application for the first one by Maya and by Other."""
    job = JobRow(**JOB, embedding=[1.0] * 384)
    empty_job = JobRow(**JOB)
    other = CandidateRow(name="Other", email="other@example.com", profile="Chef")
    idle = CandidateRow(name="Idle", email="idle@example.com", profile="Chef")
    for row in (job, empty_job, other, idle):
        session.add(row)
        session.flush()
    mine = ApplicationRow(job_id=job.id, candidate_id=1)
    session.add(mine)
    session.flush()
    session.add(ApplicationRow(job_id=job.id, candidate_id=other.id))
    session.commit()
    # Maya and her application both have id 1, and Other's both have id 2.
    return {
        "job": job.id,
        "empty_job": empty_job.id,
        "mine": 1,
        "other": 2,
        "idle": idle.id,
    }


@pytest.mark.parametrize("row", TABLE, ids=lambda row: f"{row.method} {row.url}")
# Decorator: "run the test below once for each row of the table."
def test_recruiter(client: TestClient, ids: dict[str, int], row: Row) -> None:
    response = client.request(row.method, row.url.format(**ids), json=row.body)
    assert response.status_code == row.recruiter


@pytest.mark.parametrize("row", TABLE, ids=lambda row: f"{row.method} {row.url}")
def test_candidate(candidate_client: TestClient, ids: dict[str, int], row: Row) -> None:
    url = row.url.format(**ids)
    response = candidate_client.request(row.method, url, json=row.body)
    assert response.status_code == row.candidate
    if response.status_code == 403:
        assert response.json()["error"]["code"] == "forbidden"


@pytest.mark.parametrize("row", TABLE, ids=lambda row: f"{row.method} {row.url}")
def test_not_logged_in(anonymous: TestClient, ids: dict[str, int], row: Row) -> None:
    response = anonymous.request(row.method, row.url.format(**ids), json=row.body)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "not_logged_in"


def test_candidate_can_delete_their_own_profile(candidate_client: TestClient) -> None:
    assert candidate_client.delete("/candidates/1").status_code == 204
    # The login goes with it, so the old token stops working.
    assert candidate_client.get("/me").status_code == 401


def test_candidate_sees_only_their_own_applications(
    candidate_client: TestClient, client: TestClient, ids: dict[str, int]
) -> None:
    url = f"/jobs/{ids['job']}/applications"
    assert [a["candidate_id"] for a in candidate_client.get(url).json()] == [1]
    assert [a["candidate_id"] for a in client.get(url).json()] == [1, 2]


def test_someone_elses_data_looks_exactly_like_missing_data(
    candidate_client: TestClient, ids: dict[str, int]
) -> None:
    for kind in ("candidates", "applications"):
        other = candidate_client.get(f"/{kind}/2")
        missing = candidate_client.get(f"/{kind}/99")
        assert other.status_code == missing.status_code == 404
        assert other.text.replace("2", "") == missing.text.replace("99", "")


def test_only_signup_and_login_work_without_a_token(anonymous: TestClient) -> None:
    """A new endpoint that forgets to ask who is calling fails this test."""
    open_endpoints = set()
    for path, methods in app.openapi()["paths"].items():
        for method in methods:
            url = path.replace("{", "").replace("}", "")
            url = "/".join(
                "1" if part.endswith("_id") else part for part in url.split("/")
            )
            if anonymous.request(method, url).status_code != 401:
                open_endpoints.add(path)
    assert open_endpoints == {"/auth/signup", "/auth/login"}
