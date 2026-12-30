from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response

# The stages to go through, in order, to reach each stage from applied
PATH_TO: dict[str, list[str]] = {
    "applied": [],
    "screening": ["screening"],
    "interview": ["screening", "interview"],
    "offer": ["screening", "interview", "offer"],
    "hired": ["screening", "interview", "offer", "hired"],
    "rejected": ["rejected"],
}

ALLOWED_MOVES = [
    ("applied", "screening"),
    ("applied", "rejected"),
    ("screening", "interview"),
    ("screening", "rejected"),
    ("interview", "offer"),
    ("interview", "rejected"),
    ("offer", "hired"),
    ("offer", "rejected"),
]

# Every other pair of stages, including staying on the same stage
FORBIDDEN_MOVES = [
    (start, end)
    for start in PATH_TO
    for end in PATH_TO
    if (start, end) not in ALLOWED_MOVES
]


def create_job(*, client: TestClient) -> int:
    """Helper: create a job through the API and return its id."""
    response = client.post(
        "/jobs",
        json={
            "title": "Backend Engineer",
            "description": "Build APIs",
            "location": "Kathmandu",
        },
    )
    assert response.status_code == 201
    job_id: int = response.json()["id"]
    return job_id


def create_candidate(*, client: TestClient, email: str = "sita@example.com") -> int:
    """Helper: create a candidate through the API and return its id."""
    response = client.post(
        "/candidates",
        json={"name": "Sita Sharma", "email": email, "profile": "Python developer"},
    )
    assert response.status_code == 201
    candidate_id: int = response.json()["id"]
    return candidate_id


def apply(*, client: TestClient, job_id: int, candidate_id: int) -> dict[str, Any]:
    """Helper: apply for a job through the API and return the application's JSON."""
    response = client.post(
        "/applications", json={"job_id": job_id, "candidate_id": candidate_id}
    )
    assert response.status_code == 201
    data: dict[str, Any] = response.json()
    return data


def create_application(*, client: TestClient, stage: str = "applied") -> dict[str, Any]:
    """Helper: create an application and move it to the given stage."""
    application = apply(
        client=client,
        job_id=create_job(client=client),
        candidate_id=create_candidate(client=client),
    )
    for next_stage in PATH_TO[stage]:
        response = client.patch(
            f"/applications/{application['id']}", json={"stage": next_stage}
        )
        assert response.status_code == 200
        application = response.json()
    return application


def assert_error(*, response: Response, status: int, code: str) -> None:
    """Helper: check the status and that the body has our error shape."""
    assert response.status_code == status
    body = response.json()
    assert body["error"]["code"] == code
    assert isinstance(body["error"]["message"], str)


# ---------- Create ----------


def test_create_application_returns_201_at_applied(client: TestClient) -> None:
    job_id = create_job(client=client)
    candidate_id = create_candidate(client=client)
    response = client.post(
        "/applications", json={"job_id": job_id, "candidate_id": candidate_id}
    )
    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "job_id": job_id,
        "candidate_id": candidate_id,
        "stage": "applied",
    }


def test_create_application_ignores_the_stage_sent_by_client(
    client: TestClient,
) -> None:
    body = {
        "job_id": create_job(client=client),
        "candidate_id": create_candidate(client=client),
        "stage": "hired",
    }
    response = client.post("/applications", json=body)
    assert response.status_code == 201
    assert response.json()["stage"] == "applied"


def test_create_application_missing_candidate_id_returns_422(
    client: TestClient,
) -> None:
    response = client.post("/applications", json={"job_id": 1})
    assert_error(response=response, status=422, code="validation_error")
    assert "candidate_id" in response.json()["error"]["message"]


def test_create_application_for_missing_job_returns_404(client: TestClient) -> None:
    candidate_id = create_candidate(client=client)
    response = client.post(
        "/applications", json={"job_id": 99, "candidate_id": candidate_id}
    )
    assert_error(response=response, status=404, code="job_not_found")


def test_create_application_for_missing_candidate_returns_404(
    client: TestClient,
) -> None:
    job_id = create_job(client=client)
    response = client.post("/applications", json={"job_id": job_id, "candidate_id": 99})
    assert_error(response=response, status=404, code="candidate_not_found")


def test_create_application_for_closed_job_returns_409(client: TestClient) -> None:
    job_id = create_job(client=client)
    candidate_id = create_candidate(client=client)
    patch_response = client.patch(f"/jobs/{job_id}", json={"status": "closed"})
    assert patch_response.status_code == 200
    response = client.post(
        "/applications", json={"job_id": job_id, "candidate_id": candidate_id}
    )
    assert_error(response=response, status=409, code="job_closed")


def test_create_application_twice_returns_409(client: TestClient) -> None:
    application = create_application(client=client)
    response = client.post(
        "/applications",
        json={
            "job_id": application["job_id"],
            "candidate_id": application["candidate_id"],
        },
    )
    assert_error(response=response, status=409, code="already_applied")


def test_candidate_can_apply_to_two_jobs(client: TestClient) -> None:
    candidate_id = create_candidate(client=client)
    first = apply(
        client=client, job_id=create_job(client=client), candidate_id=candidate_id
    )
    second = apply(
        client=client, job_id=create_job(client=client), candidate_id=candidate_id
    )
    assert first["id"] != second["id"]


# ---------- Get ----------


def test_get_application_returns_application(client: TestClient) -> None:
    application = create_application(client=client)
    response = client.get(f"/applications/{application['id']}")
    assert response.status_code == 200
    assert response.json() == application


def test_get_missing_application_returns_404(client: TestClient) -> None:
    response = client.get("/applications/99")
    assert_error(response=response, status=404, code="application_not_found")


# ---------- List for a job ----------


def test_list_applications_empty_for_new_job(client: TestClient) -> None:
    job_id = create_job(client=client)
    response = client.get(f"/jobs/{job_id}/applications")
    assert response.status_code == 200
    assert response.json() == []


def test_list_applications_returns_only_that_jobs_applications(
    client: TestClient,
) -> None:
    job_id = create_job(client=client)
    other_job_id = create_job(client=client)
    first_id = create_candidate(client=client, email="a@example.com")
    second_id = create_candidate(client=client, email="b@example.com")
    first = apply(client=client, job_id=job_id, candidate_id=first_id)
    second = apply(client=client, job_id=job_id, candidate_id=second_id)
    apply(client=client, job_id=other_job_id, candidate_id=first_id)

    response = client.get(f"/jobs/{job_id}/applications")
    assert response.status_code == 200
    assert response.json() == [first, second]


def test_list_applications_for_missing_job_returns_404(client: TestClient) -> None:
    response = client.get("/jobs/99/applications")
    assert_error(response=response, status=404, code="job_not_found")


# ---------- Move between stages ----------


@pytest.mark.parametrize(("start", "end"), ALLOWED_MOVES)
# Decorator: "run the test below once for each (start, end) pair in the list."
def test_allowed_move_is_saved(client: TestClient, start: str, end: str) -> None:
    application = create_application(client=client, stage=start)
    url = f"/applications/{application['id']}"
    response = client.patch(url, json={"stage": end})
    assert response.status_code == 200
    assert response.json() == {**application, "stage": end}
    assert client.get(url).json()["stage"] == end


@pytest.mark.parametrize(("start", "end"), FORBIDDEN_MOVES)
# Decorator: "run the test below once for each (start, end) pair in the list."
def test_forbidden_move_returns_409(client: TestClient, start: str, end: str) -> None:
    application = create_application(client=client, stage=start)
    url = f"/applications/{application['id']}"
    response = client.patch(url, json={"stage": end})
    assert_error(response=response, status=409, code="invalid_stage_change")
    # The stage must not change
    assert client.get(url).json()["stage"] == start


def test_move_to_unknown_stage_returns_422(client: TestClient) -> None:
    application = create_application(client=client)
    response = client.patch(
        f"/applications/{application['id']}", json={"stage": "promoted"}
    )
    assert_error(response=response, status=422, code="validation_error")


def test_move_missing_application_returns_404(client: TestClient) -> None:
    response = client.patch("/applications/99", json={"stage": "screening"})
    assert_error(response=response, status=404, code="application_not_found")


# ---------- Delete a job that has applications ----------


def test_delete_job_with_applications_returns_409(client: TestClient) -> None:
    application = create_application(client=client)
    response = client.delete(f"/jobs/{application['job_id']}")
    assert_error(response=response, status=409, code="job_has_applications")
    assert client.get(f"/jobs/{application['job_id']}").status_code == 200
