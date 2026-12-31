from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ats_api import embedding
from ats_api.db import broken_constraint
from ats_api.errors import ConflictError, NotFoundError
from ats_api.models import CandidateRow
from ats_api.schemas import Candidate, CandidateCreate, CandidateUpdate, Role, User
from ats_api.services.permissions import may_use_candidate, require_role


def to_candidate(*, row: CandidateRow) -> Candidate:
    """Turn a database row into the Candidate the API returns."""
    return Candidate.model_validate(row, from_attributes=True)


def get_candidate_row(
    *, session: Session, user: User, candidate_id: int
) -> CandidateRow:
    """Return one row. Someone else's gives the same 404 as a missing one."""
    row = session.get(CandidateRow, candidate_id)
    if row is None or not may_use_candidate(user=user, candidate_id=candidate_id):
        raise NotFoundError(
            code="candidate_not_found", message=f"Candidate {candidate_id} not found"
        )
    return row


def embed_candidate(*, row: CandidateRow) -> None:
    """Store numbers that capture the profile. The name stays out, to be fair."""
    row.embedding = embedding.embed(row.profile)


def save_candidate(*, session: Session, email: str) -> None:
    """Commit. The database refuses if another candidate has this email."""
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        if broken_constraint(exc=exc) == "uq_candidates_email":
            raise ConflictError(
                code="email_taken",
                message=f"A candidate with email {email} already exists",
            ) from exc
        raise


def list_candidates(*, session: Session, user: User) -> list[Candidate]:
    """Return all candidates."""
    require_role(user=user, role=Role.RECRUITER)
    query = select(CandidateRow).order_by(CandidateRow.id)
    return [to_candidate(row=row) for row in session.scalars(query)]


def get_candidate(*, session: Session, user: User, candidate_id: int) -> Candidate:
    """Return one candidate. Raise NotFoundError if it does not exist."""
    return to_candidate(
        row=get_candidate_row(session=session, user=user, candidate_id=candidate_id)
    )


def create_candidate(
    *, session: Session, user: User, data: CandidateCreate
) -> Candidate:
    """Register a candidate. Two candidates cannot share an email."""
    require_role(user=user, role=Role.RECRUITER)
    row = CandidateRow(**data.model_dump())
    embed_candidate(row=row)
    session.add(row)
    save_candidate(session=session, email=data.email)
    return to_candidate(row=row)


def update_candidate(
    *, session: Session, user: User, candidate_id: int, changes: CandidateUpdate
) -> Candidate:
    """Change only the fields that were sent."""
    row = get_candidate_row(session=session, user=user, candidate_id=candidate_id)
    sent = changes.model_dump(exclude_unset=True, exclude_none=True)
    for field, value in sent.items():
        setattr(row, field, value)
    if "profile" in sent:
        embed_candidate(row=row)
    save_candidate(session=session, email=row.email)
    return to_candidate(row=row)


def delete_candidate(*, session: Session, user: User, candidate_id: int) -> None:
    """Delete a candidate. The database refuses if they have applications."""
    session.delete(
        get_candidate_row(session=session, user=user, candidate_id=candidate_id)
    )
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        if broken_constraint(exc=exc) == "fk_applications_candidate":
            raise ConflictError(
                code="candidate_has_applications",
                message=f"Candidate {candidate_id} has applications",
            ) from exc
        raise
