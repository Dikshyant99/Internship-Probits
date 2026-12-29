from typing import Any

from fastapi.testclient import TestClient
from httpx2 import Response

NEW_CANDIDATE = {
    "name": "Sita Sharma",
    "email": "sita@example.com",
    "profile": "Python developer with 2 years of experience",
}


def create_candidate(
    *, client: TestClient, name: str = "Sita Sharma", email: str = "sita@example.com"
) -> dict[str, Any]:
    """Helper: create a candidate through the API and return its JSON."""
    response = client.post(
        "/candidates", json={**NEW_CANDIDATE, "name": name, "email": email}
    )
    assert response.status_code == 201
    data: dict[str, Any] = response.json()
    return data


def assert_error(*, response: Response, status: int, code: str) -> None:
    """Helper: check the status and that the body has our error shape."""
    assert response.status_code == status
    body = response.json()
    assert body["error"]["code"] == code
    assert isinstance(body["error"]["message"], str)


# ---------- Create ----------


def test_create_candidate_returns_201(client: TestClient) -> None:
    response = client.post("/candidates", json=NEW_CANDIDATE)
    assert response.status_code == 201
    assert response.json() == {**NEW_CANDIDATE, "id": 1}


def test_create_candidate_missing_email_returns_422(client: TestClient) -> None:
    body = {"name": "Sita Sharma", "profile": "Python developer"}
    response = client.post("/candidates", json=body)
    assert_error(response=response, status=422, code="validation_error")
    assert "email" in response.json()["error"]["message"]


def test_create_candidate_invalid_email_returns_422(client: TestClient) -> None:
    response = client.post(
        "/candidates", json={**NEW_CANDIDATE, "email": "not-an-email"}
    )
    assert_error(response=response, status=422, code="validation_error")


def test_create_candidate_empty_name_returns_422(client: TestClient) -> None:
    response = client.post("/candidates", json={**NEW_CANDIDATE, "name": ""})
    assert_error(response=response, status=422, code="validation_error")


def test_create_candidate_name_too_long_returns_422(client: TestClient) -> None:
    response = client.post("/candidates", json={**NEW_CANDIDATE, "name": "x" * 101})
    assert_error(response=response, status=422, code="validation_error")


def test_create_candidate_duplicate_email_returns_409(client: TestClient) -> None:
    create_candidate(client=client)
    response = client.post(
        "/candidates", json={**NEW_CANDIDATE, "name": "Other Person"}
    )
    assert_error(response=response, status=409, code="email_taken")


# ---------- List ----------


def test_list_candidates_empty_at_start(client: TestClient) -> None:
    response = client.get("/candidates")
    assert response.status_code == 200
    assert response.json() == []


def test_list_candidates_returns_all(client: TestClient) -> None:
    create_candidate(client=client, name="A", email="a@example.com")
    create_candidate(client=client, name="B", email="b@example.com")
    names = [candidate["name"] for candidate in client.get("/candidates").json()]
    assert names == ["A", "B"]


# ---------- Get ----------


def test_get_candidate_returns_candidate(client: TestClient) -> None:
    candidate = create_candidate(client=client)
    response = client.get(f"/candidates/{candidate['id']}")
    assert response.status_code == 200
    assert response.json() == candidate


def test_get_missing_candidate_returns_404(client: TestClient) -> None:
    response = client.get("/candidates/99")
    assert_error(response=response, status=404, code="candidate_not_found")


def test_get_candidate_with_non_number_id_returns_422(client: TestClient) -> None:
    response = client.get("/candidates/abc")
    assert_error(response=response, status=422, code="validation_error")


# ---------- Update ----------


def test_update_candidate_changes_only_sent_fields(client: TestClient) -> None:
    candidate = create_candidate(client=client)
    response = client.patch(f"/candidates/{candidate['id']}", json={"name": "New Name"})
    assert response.status_code == 200
    assert response.json() == {**candidate, "name": "New Name"}


def test_update_candidate_is_saved(client: TestClient) -> None:
    candidate = create_candidate(client=client)
    patch_response = client.patch(
        f"/candidates/{candidate['id']}", json={"profile": "Senior developer"}
    )
    assert patch_response.status_code == 200
    assert (
        client.get(f"/candidates/{candidate['id']}").json()["profile"]
        == "Senior developer"
    )


def test_update_candidate_can_keep_own_email(client: TestClient) -> None:
    candidate = create_candidate(client=client)
    response = client.patch(
        f"/candidates/{candidate['id']}", json={"email": candidate["email"]}
    )
    assert response.status_code == 200


def test_update_candidate_to_taken_email_returns_409(client: TestClient) -> None:
    create_candidate(client=client, name="A", email="a@example.com")
    second = create_candidate(client=client, name="B", email="b@example.com")
    response = client.patch(
        f"/candidates/{second['id']}", json={"email": "a@example.com"}
    )
    assert_error(response=response, status=409, code="email_taken")


def test_update_missing_candidate_returns_404(client: TestClient) -> None:
    response = client.patch("/candidates/99", json={"name": "New Name"})
    assert_error(response=response, status=404, code="candidate_not_found")


def test_update_candidate_invalid_email_returns_422(client: TestClient) -> None:
    candidate = create_candidate(client=client)
    response = client.patch(
        f"/candidates/{candidate['id']}", json={"email": "not-an-email"}
    )
    assert_error(response=response, status=422, code="validation_error")


# ---------- Delete ----------


def test_delete_candidate_returns_204_with_no_body(client: TestClient) -> None:
    candidate = create_candidate(client=client)
    response = client.delete(f"/candidates/{candidate['id']}")
    assert response.status_code == 204
    assert response.content == b""


def test_deleted_candidate_is_gone(client: TestClient) -> None:
    candidate = create_candidate(client=client)
    delete_response = client.delete(f"/candidates/{candidate['id']}")
    assert delete_response.status_code == 204
    response = client.get(f"/candidates/{candidate['id']}")
    assert_error(response=response, status=404, code="candidate_not_found")


def test_delete_missing_candidate_returns_404(client: TestClient) -> None:
    response = client.delete("/candidates/99")
    assert_error(response=response, status=404, code="candidate_not_found")


def test_deleted_candidate_email_can_be_reused(client: TestClient) -> None:
    candidate = create_candidate(client=client)
    delete_response = client.delete(f"/candidates/{candidate['id']}")
    assert delete_response.status_code == 204
    response = client.post("/candidates", json=NEW_CANDIDATE)
    assert response.status_code == 201


def test_delete_candidate_with_applications_returns_409(client: TestClient) -> None:
    candidate = create_candidate(client=client)
    job_response = client.post(
        "/jobs",
        json={
            "title": "Backend Engineer",
            "description": "Build APIs",
            "location": "Kathmandu",
        },
    )
    assert job_response.status_code == 201
    application_response = client.post(
        "/applications",
        json={"job_id": job_response.json()["id"], "candidate_id": candidate["id"]},
    )
    assert application_response.status_code == 201

    response = client.delete(f"/candidates/{candidate['id']}")
    assert_error(response=response, status=409, code="candidate_has_applications")
    # The candidate must still be there
    assert client.get(f"/candidates/{candidate['id']}").json() == candidate
