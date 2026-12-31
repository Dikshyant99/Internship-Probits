from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi.testclient import TestClient
from httpx2 import Response
from sqlalchemy import delete
from sqlalchemy.orm import Session

from ats_api.config import settings
from ats_api.models import UserRow
from ats_api.security import create_token

EMAIL = "asha@example.com"
PASSWORD = "sunflower42"


def sign_up(*, client: TestClient) -> int:
    """Helper: create an account and return the user's id."""
    body = {
        "email": EMAIL,
        "password": PASSWORD,
        "name": "Asha Rai",
        "profile": "Python developer",
    }
    response = client.post("/auth/signup", json=body)
    assert response.status_code == 201
    user_id: int = response.json()["id"]
    return user_id


def log_in(
    *, client: TestClient, email: str = EMAIL, password: str = PASSWORD
) -> Response:
    """Helper: log in. Login takes a form, not JSON."""
    return client.post("/auth/login", data={"username": email, "password": password})


def get_me(*, client: TestClient, token: str) -> Response:
    """Helper: call GET /me with a token."""
    return client.get("/me", headers={"Authorization": f"Bearer {token}"})


def assert_401(*, response: Response, code: str) -> None:
    """Helper: check that the answer is a 401 in our error shape."""
    assert response.status_code == 401
    assert response.json()["error"]["code"] == code
    assert response.headers["WWW-Authenticate"] == "Bearer"


# ---------- Login ----------


def test_login_returns_a_token_that_works(anonymous: TestClient) -> None:
    user_id = sign_up(client=anonymous)
    response = log_in(client=anonymous)
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"

    me = get_me(client=anonymous, token=response.json()["access_token"])
    assert me.status_code == 200
    assert me.json() == {
        "id": user_id,
        "email": EMAIL,
        "role": "candidate",
        "candidate_id": 1,
    }


def test_login_ignores_capital_letters_in_the_email(anonymous: TestClient) -> None:
    sign_up(client=anonymous)
    assert log_in(client=anonymous, email="ASHA@example.com").status_code == 200


def test_wrong_password_and_unknown_email_give_the_same_answer(
    anonymous: TestClient,
) -> None:
    sign_up(client=anonymous)
    wrong_password = log_in(client=anonymous, password="moonflower42")
    unknown_email = log_in(client=anonymous, email="nobody@example.com")
    assert_401(response=wrong_password, code="wrong_login")
    assert_401(response=unknown_email, code="wrong_login")
    assert wrong_password.json() == unknown_email.json()


def test_token_holds_only_the_user_id_and_the_expiry() -> None:
    payload = jwt.decode(create_token(user_id=7), options={"verify_signature": False})
    assert set(payload) == {"sub", "exp"}
    assert payload["sub"] == "7"


# ---------- Bad tokens ----------


def test_no_token_returns_401(anonymous: TestClient) -> None:
    assert_401(response=anonymous.get("/me"), code="not_logged_in")


def test_expired_token_returns_401(
    anonymous: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    user_id = sign_up(client=anonymous)
    monkeypatch.setattr(settings, "token_minutes", -1)
    token = create_token(user_id=user_id)
    assert_401(response=get_me(client=anonymous, token=token), code="invalid_token")


def test_token_with_one_character_changed_returns_401(anonymous: TestClient) -> None:
    token = create_token(user_id=sign_up(client=anonymous))
    header, payload, signature = token.split(".")
    other = "A" if payload[5] != "A" else "B"
    changed = f"{header}.{payload[:5]}{other}{payload[6:]}.{signature}"
    assert_401(response=get_me(client=anonymous, token=changed), code="invalid_token")


def test_token_signed_with_another_key_returns_401(anonymous: TestClient) -> None:
    user_id = sign_up(client=anonymous)
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(UTC) + timedelta(minutes=5),
    }
    token = jwt.encode(payload, "another-key-that-is-also-long-enough", "HS256")
    assert_401(response=get_me(client=anonymous, token=token), code="invalid_token")


def test_token_of_a_deleted_user_returns_401(
    anonymous: TestClient, session: Session
) -> None:
    token = create_token(user_id=sign_up(client=anonymous))
    assert get_me(client=anonymous, token=token).status_code == 200
    session.execute(delete(UserRow))
    session.commit()
    assert_401(response=get_me(client=anonymous, token=token), code="invalid_token")
