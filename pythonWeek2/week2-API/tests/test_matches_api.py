from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from week2_api.models import CandidateRow, JobRow


def create_job(*, client: TestClient, description: str = "Python and SQL") -> int:
    """Helper: create a job through the API and return its id."""
    body = {"title": "Developer", "description": description, "location": "Kathmandu"}
    response = client.post("/jobs", json=body)
    assert response.status_code == 201
    job_id: int = response.json()["id"]
    return job_id


def create_candidate(*, client: TestClient, name: str, profile: str) -> None:
    """Helper: create a candidate through the API."""
    body = {"name": name, "email": f"{name.lower()}@example.com", "profile": profile}
    assert client.post("/candidates", json=body).status_code == 201


def test_matches_are_ordered_from_most_to_least_similar(client: TestClient) -> None:
    job_id = create_job(client=client)
    # Created in the wrong order, so the endpoint has to sort them.
    create_candidate(client=client, name="Chandra", profile="Chef")
    create_candidate(client=client, name="Bikash", profile="Python")
    create_candidate(client=client, name="Asha", profile="Python and SQL")

    response = client.get(f"/jobs/{job_id}/matches")

    assert response.status_code == 200
    matches = response.json()
    assert [m["candidate"]["name"] for m in matches] == ["Asha", "Bikash", "Chandra"]
    scores = [m["score"] for m in matches]
    assert scores == sorted(scores, reverse=True)
    assert round(scores[0], 5) == 1.0


def test_limit_returns_only_the_best(client: TestClient) -> None:
    job_id = create_job(client=client)
    create_candidate(client=client, name="Chandra", profile="Chef")
    create_candidate(client=client, name="Asha", profile="Python and SQL")
    matches = client.get(f"/jobs/{job_id}/matches?limit=1").json()
    assert [m["candidate"]["name"] for m in matches] == ["Asha"]


def test_limit_of_zero_returns_422(client: TestClient) -> None:
    job_id = create_job(client=client)
    response = client.get(f"/jobs/{job_id}/matches?limit=0")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_matches_for_missing_job_returns_404(client: TestClient) -> None:
    response = client.get("/jobs/99/matches")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "job_not_found"


def test_matches_are_empty_without_candidates(client: TestClient) -> None:
    job_id = create_job(client=client)
    response = client.get(f"/jobs/{job_id}/matches")
    assert response.status_code == 200
    assert response.json() == []


def test_candidates_without_an_embedding_are_left_out(
    client: TestClient, session: Session
) -> None:
    job_id = create_job(client=client)
    session.add(CandidateRow(name="Old", email="old@example.com", profile="Python"))
    session.commit()
    assert client.get(f"/jobs/{job_id}/matches").json() == []


def test_job_without_an_embedding_returns_409(
    client: TestClient, session: Session
) -> None:
    job = JobRow(title="Old", description="Python", location="Kathmandu")
    session.add(job)
    session.commit()
    response = client.get(f"/jobs/{job.id}/matches")
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "job_has_no_embedding"
