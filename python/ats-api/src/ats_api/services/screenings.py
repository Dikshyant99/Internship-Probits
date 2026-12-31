from typing import Protocol

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ats_api.db import broken_constraint
from ats_api.models import ScreeningRow
from ats_api.schemas import Candidate, Job, Role, ScreeningResult, User
from ats_api.services.application import get_application_row
from ats_api.services.candidate import to_candidate
from ats_api.services.jobs import to_job
from ats_api.services.permissions import require_role


class Screener(Protocol):
    """Any function that looks like screen(). The tests pass in a fake one."""

    def __call__(self, *, job: Job, candidate: Candidate) -> ScreeningResult: ...


def get_saved_result(
    *, session: Session, application_id: int
) -> ScreeningResult | None:
    """Return the stored result, or None if this application was never screened."""
    query = select(ScreeningRow).where(ScreeningRow.application_id == application_id)
    row = session.scalar(query)
    if row is None:
        return None
    return ScreeningResult.model_validate(row, from_attributes=True)


def screen_application(
    *, session: Session, user: User, application_id: int, screen: Screener
) -> ScreeningResult:
    """Screen an application once. After that, return the stored result."""
    require_role(user=user, role=Role.RECRUITER)
    application = get_application_row(
        session=session, user=user, application_id=application_id
    )
    saved = get_saved_result(session=session, application_id=application_id)
    if saved is not None:
        return saved

    result = screen(
        job=to_job(row=application.job),
        candidate=to_candidate(row=application.candidate),
    )
    # We save only the result. The stage stays the same: a person decides that.
    session.add(ScreeningRow(application_id=application_id, **result.model_dump()))
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        # Someone else screened it while we were waiting. Return their result.
        if broken_constraint(exc=exc) == "uq_screenings_application":
            saved = get_saved_result(session=session, application_id=application_id)
            if saved is not None:
                return saved
        raise
    return result