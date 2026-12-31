from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from ats_api.config import settings
from ats_api.errors import UnauthorizedError

ALGORITHM = "HS256"

password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:

    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return password_hasher.verify(password, password_hash)


def create_token(*, user_id: int) -> str:
    """Make a signed token that says who the user is and when it expires."""
    expires = datetime.now(UTC) + timedelta(minutes=settings.token_minutes)
    payload = {"sub": str(user_id), "exp": expires}
    key = settings.token_secret_key.get_secret_value()
    return jwt.encode(payload, key, algorithm=ALGORITHM)


def read_token(token: str) -> int:
    """Check a token and return its user id. Raise UnauthorizedError if it is bad."""
    key = settings.token_secret_key.get_secret_value()
    try:
        # This checks the signature and the expiry time.
        payload = jwt.decode(
            token, key, algorithms=[ALGORITHM], options={"require": ["sub", "exp"]}
        )
        return int(payload["sub"])
    except (jwt.InvalidTokenError, ValueError) as exc:
        raise UnauthorizedError(
            code="invalid_token", message="The token is invalid or has expired"
        ) from exc
