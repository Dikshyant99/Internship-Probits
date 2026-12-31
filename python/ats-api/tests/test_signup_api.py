from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ats_api.models import CandidateRow, UserRow
from ats_api.security import hash_password, verify_password

PASSWORD = "sunflower42"
NEW_USER: dict[str, Any] = {
    "email": "asha@example.com",
    "password": PASSWORD,
    "name": "Asha Rai",
    "profile": "Python developer",
}


# ---------- Hashing ----------


def test_same_password_gives_different_hashes_that_both_verify() -> None:
    first = hash_password(PASSWORD)
    second = hash_password(PASSWORD)
    assert first != second
    assert verify_password(PASSWORD, first)
    assert verify_password(PASSWORD, second)


def test_wrong_password_does_not_verify() -> None:
    assert not verify_password("moonflower42", hash_password(PASSWORD))


# ---------- Sign up ----------


def test_signup_returns_201_without_password_or_hash(anonymous: TestClient) -> None:
    response = anonymous.post("/auth/signup", json=NEW_USER)
    assert response.status_code == 201
    # Exactly these fields, so a password or hash can never slip in.
    assert response.json() == {
        "id": 1,
        "email": "asha@example.com",
        "role": "candidate",
        "candidate_id": 1,
    }


def test_only_an_argon2_hash_is_stored(anonymous: TestClient, session: Session) -> None:
    anonymous.post("/auth/signup", json=NEW_USER)
    stored = session.scalars(select(UserRow.password_hash)).one()
    assert stored.startswith("$argon2")
    assert PASSWORD not in stored


def test_signup_creates_the_candidate_profile(
    anonymous: TestClient, session: Session
) -> None:
    user = anonymous.post("/auth/signup", json=NEW_USER).json()
    candidate = session.scalars(select(CandidateRow)).one()
    assert candidate.id == user["candidate_id"]
    assert candidate.name == "Asha Rai"
    assert candidate.email == "asha@example.com"


def test_signup_twice_returns_409_even_with_capital_letters(
    anonymous: TestClient,
) -> None:
    assert anonymous.post("/auth/signup", json=NEW_USER).status_code == 201
    again = {**NEW_USER, "email": "ASHA@example.com"}
    response = anonymous.post("/auth/signup", json=again)
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "email_taken"


def test_failed_signup_leaves_nothing_behind(
    anonymous: TestClient, session: Session
) -> None:
    anonymous.post("/auth/signup", json=NEW_USER)
    anonymous.post("/auth/signup", json=NEW_USER)
    assert session.scalar(select(func.count()).select_from(UserRow)) == 1
    assert session.scalar(select(func.count()).select_from(CandidateRow)) == 1


def test_client_cannot_choose_to_be_a_recruiter(anonymous: TestClient) -> None:
    response = anonymous.post("/auth/signup", json={**NEW_USER, "role": "recruiter"})
    assert response.status_code == 201
    assert response.json()["role"] == "candidate"


def test_short_password_returns_422_without_repeating_it(anonymous: TestClient) -> None:
    response = anonymous.post("/auth/signup", json={**NEW_USER, "password": "abc123"})
    assert response.status_code == 422
    assert "abc123" not in response.text
