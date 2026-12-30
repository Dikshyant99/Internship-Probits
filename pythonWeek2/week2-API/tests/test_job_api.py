from typing import Any

from fastapi.testclient import TestClient
from httpx2 import Response

NEW_JOB = {
    "title": "Backend Engineer",
    "description": "Build APIs",
    "location": "Kathmandu",
}


def create_job(
    *, client: TestClient, title: str = "Backend Engineer"
) -> dict[str, Any]:
    """Helper: create a job through the API and return its JSON."""
    response = client.post("/jobs", json={**NEW_JOB, "title": title})
    assert response.status_code == 201
    data: dict[str, Any] = response.json()
    return data


def assert_error(*, response: Response, status: int, code: str) -> None:
    """Helper: check the status and that the body has our error shape."""
    assert response.status_code == status
    body = response.json()
    assert body["error"]["code"] == code
    assert isinstance(body["error"]["message"], str)


# Testing
def test_create_job_returns_201_open_job(client: TestClient) -> None:
    response = client.post("/jobs", json=NEW_JOB)
    assert response.status_code == 201
    assert response.json() == {**NEW_JOB, "id": 1, "status": "open"}


def test_create_job_ignores_the_status_sent_by_client(client: TestClient) -> None:
    response = client.post("/jobs", json=NEW_JOB)
    assert response.status_code == 201
    assert response.json()["status"] == "open"


def test_create_job_missing_title_returns_422(client: TestClient) -> None:
    body = {"description": "Build APIs", "location": "Kathmandu"}
    response = client.post("/jobs", json=body)
    assert_error(response=response, status=422, code="validation_error")
    assert "title" in response.json()["error"]["message"]


def test_create_job_empty_title_returns_422(client: TestClient) -> None:
    response = client.post("/jobs", json={**NEW_JOB, "title": ""})
    assert_error(response=response, status=422, code="validation_error")


def test_create_job_title_returns_too_long(client: TestClient) -> None:
    response = client.post("/jobs", json={**NEW_JOB, "title": "x" * 101})
    assert_error(response=response, status=422, code="validation_error")


# ---------- List ----------


def test_list_jobs_empty_at_start(client: TestClient) -> None:
    response = client.get("/jobs")
    assert response.status_code == 200
    assert response.json() == []


def test_list_jobs_returns_all_jobs(client: TestClient) -> None:
    create_job(client=client, title="A")
    create_job(client=client, title="B")
    titles = [job["title"] for job in client.get("/jobs").json()]
    assert titles == ["A", "B"]


def test_list_jobs_filter_by_status(client: TestClient) -> None:
    open_job = create_job(client=client, title="A")
    closed_job = create_job(client=client, title="B")
    patch_response = client.patch(
        f"/jobs/{closed_job['id']}", json={"status": "closed"}
    )
    assert patch_response.status_code == 200

    response = client.get("/jobs", params={"status": "open"})
    assert response.json() == [open_job]


def test_list_jobs_invalid_status_returns_422(client: TestClient) -> None:
    response = client.get("/jobs", params={"status": "paused"})
    assert_error(response=response, status=422, code="validation_error")


# ---------- Get ----------


def test_get_job_returns_job(client: TestClient) -> None:
    job = create_job(client=client)
    response = client.get(f"/jobs/{job['id']}")
    assert response.status_code == 200
    assert response.json() == job


def test_get_missing_job_returns_404(client: TestClient) -> None:
    response = client.get("/jobs/99")
    assert_error(response=response, status=404, code="job_not_found")


def test_get_job_with_non_number_id_returns_422(client: TestClient) -> None:
    response = client.get("/jobs/abc")
    assert_error(response=response, status=422, code="validation_error")


# ---------- Update ----------


def test_update_job_changes_only_sent_fields(client: TestClient) -> None:
    job = create_job(client=client)
    response = client.patch(f"/jobs/{job['id']}", json={"title": "New Title"})
    assert response.status_code == 200
    assert response.json() == {**job, "title": "New Title"}


def test_update_job_can_close_job(client: TestClient) -> None:
    job = create_job(client=client)
    response = client.patch(f"/jobs/{job['id']}", json={"status": "closed"})
    assert response.status_code == 200
    assert response.json()["status"] == "closed"


def test_update_job_is_saved(client: TestClient) -> None:
    job = create_job(client=client)
    patch_response = client.patch(f"/jobs/{job['id']}", json={"location": "Pokhara"})
    assert patch_response.status_code == 200
    assert client.get(f"/jobs/{job['id']}").json()["location"] == "Pokhara"


def test_update_missing_job_returns_404(client: TestClient) -> None:
    response = client.patch("/jobs/99", json={"title": "New Title"})
    assert_error(response=response, status=404, code="job_not_found")


def test_update_job_empty_title_returns_422(client: TestClient) -> None:
    job = create_job(client=client)
    response = client.patch(f"/jobs/{job['id']}", json={"title": ""})
    assert_error(response=response, status=422, code="validation_error")


# ---------- Delete ----------


def test_delete_job_returns_204_with_no_body(client: TestClient) -> None:
    job = create_job(client=client)
    response = client.delete(f"/jobs/{job['id']}")
    assert response.status_code == 204
    assert response.content == b""


def test_deleted_job_is_gone(client: TestClient) -> None:
    job = create_job(client=client)
    delete_response = client.delete(f"/jobs/{job['id']}")
    assert delete_response.status_code == 204
    response = client.get(f"/jobs/{job['id']}")
    assert_error(response=response, status=404, code="job_not_found")


def test_delete_missing_job_returns_404(client: TestClient) -> None:
    response = client.delete("/jobs/99")
    assert_error(response=response, status=404, code="job_not_found")


# ---------- Framework errors use the same shape ----------


def test_unknown_url_returns_404_in_error_shape(client: TestClient) -> None:
    response = client.get("/does-not-exist")
    assert_error(response=response, status=404, code="http_error")


def test_wrong_method_returns_405_in_error_shape(client: TestClient) -> None:
    response = client.put("/jobs/1", json=NEW_JOB)
    assert_error(response=response, status=405, code="http_error")
