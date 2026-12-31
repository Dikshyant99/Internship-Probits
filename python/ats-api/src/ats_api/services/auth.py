from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ats_api.db import broken_constraint
from ats_api.errors import ConflictError, UnauthorizedError
from ats_api.models import CandidateRow, UserRow
from ats_api.schemas import Role, SignUp, Token, User
from ats_api.security import create_token, hash_password, read_token, verify_password
from ats_api.services.candidate import embed_candidate


def to_user(*, row: UserRow) -> User:
    """Turn a database row into the User the API returns."""
    return User.model_validate(row, from_attributes=True)


def sign_up(*, session: Session, data: SignUp) -> User:
    """Create a candidate profile and its login, in one transaction."""
    email = data.email.lower()
    candidate = CandidateRow(name=data.name, email=email, profile=data.profile)
    embed_candidate(row=candidate)
    user = UserRow(
        email=email,
        password_hash=hash_password(data.password.get_secret_value()),
        role=Role.CANDIDATE.value,
        candidate=candidate,
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        if broken_constraint(exc=exc) in {"uq_users_email", "uq_candidates_email"}:
            raise ConflictError(
                code="email_taken", message=f"The email {email} is already in use"
            ) from exc
        raise
    return to_user(row=user)


def log_in(*, session: Session, email: str, password: str) -> Token:
    """Check the password and return a token."""
    user = session.scalar(select(UserRow).where(UserRow.email == email.lower()))
    if user is None or not verify_password(password, user.password_hash):
        # One message for both, so nobody learns which emails have an account.
        raise UnauthorizedError(
            code="wrong_login", message="The email or password is wrong"
        )
    return Token(access_token=create_token(user_id=user.id))


def get_user_from_token(*, session: Session, token: str) -> User:
    """Return the user a token belongs to."""
    user = session.get(UserRow, read_token(token))
    if user is None:
        raise UnauthorizedError(
            code="invalid_token", message="The token is invalid or has expired"
        )
    return to_user(row=user)
