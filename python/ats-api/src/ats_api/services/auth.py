from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ats_api.db import broken_constraint
from ats_api.errors import ConflictError
from ats_api.models import CandidateRow, UserRow
from ats_api.schemas import Role, SignUp, User
from ats_api.security import hash_password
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