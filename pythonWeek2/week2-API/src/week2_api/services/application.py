from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from week2_api.db import broken_constraint
from week2_api.errors import ConflictError, NotFoundError
from week2_api.models import ApplicationRow
from week2_api.schemas import (
    Application,
    ApplicationCreate,
    ApplicationUpdate,
    JobStatus,
    Stage,
)
from week2_api.services import candidate as candidates_service
from week2_api.services import jobs as jobs_service

# For each stage, the stages an application may move to next.
NEXT_STAGES: dict[Stage, set[Stage]] = {
    Stage.APPLIED: {Stage.SCREENING, Stage.REJECTED},
    Stage.SCREENING: {Stage.INTERVIEW, Stage.REJECTED},
    Stage.INTERVIEW: {Stage.OFFER, Stage.REJECTED},
    Stage.OFFER: {Stage.HIRED, Stage.REJECTED},
    Stage.HIRED: set(),
    Stage.REJECTED: set(),
}


def to_application(*, row: ApplicationRow) -> Application:
    """Turn a database row into the Application the API returns."""
    return Application.model_validate(row, from_attributes=True)


def get_application_row(*, session: Session, application_id: int) -> ApplicationRow:
    """Return one row. Raise NotFoundError if it does not exist."""
    row = session.get(ApplicationRow, application_id)
    if row is None:
        raise NotFoundError(
            code="application_not_found",
            message=f"Application {application_id} not found",
        )
    return row


def get_application(*, session: Session, application_id: int) -> Application:
    """Return one application. Raise NotFoundError if it does not exist."""
    return to_application(
        row=get_application_row(session=session, application_id=application_id)
    )


def list_applications_for_job(*, session: Session, job_id: int) -> list[Application]:
    """Return a job's applications. Raise NotFoundError if the job does not exist."""
    jobs_service.get_job(session=session, job_id=job_id)
    query = (
        select(ApplicationRow)
        .where(ApplicationRow.job_id == job_id)
        .order_by(ApplicationRow.id)
    )
    return [to_application(row=row) for row in session.scalars(query)]


def create_application(*, session: Session, data: ApplicationCreate) -> Application:
    """Apply for a job. New applications always start at applied."""
    # Rule 1: the job and the candidate must exist
    job = jobs_service.get_job(session=session, job_id=data.job_id)
    candidates_service.get_candidate(session=session, candidate_id=data.candidate_id)

    # Rule 2: the job must be open
    if job.status == JobStatus.CLOSED:
        raise ConflictError(code="job_closed", message=f"Job {job.id} is closed")

    row = ApplicationRow(**data.model_dump(), stage=Stage.APPLIED.value)
    session.add(row)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        # Rule 3: one application per candidate per job. The database checks it.
        if broken_constraint(exc=exc) == "uq_applications_candidate_job":
            raise ConflictError(
                code="already_applied",
                message=f"Candidate {data.candidate_id} already applied to job {data.job_id}",
            ) from exc
        raise
    return to_application(row=row)


def move_application(
    *, session: Session, application_id: int, changes: ApplicationUpdate
) -> Application:
    """Move an application to its next stage. Stages cannot be skipped."""
    row = get_application_row(session=session, application_id=application_id)
    current = Stage(row.stage)
    if changes.stage not in NEXT_STAGES[current]:
        raise ConflictError(
            code="invalid_stage_change",
            message=f"Cannot move from {current.value} to {changes.stage.value}",
        )
    row.stage = changes.stage.value
    session.commit()
    return to_application(row=row)
