from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ats_api import embedding
from ats_api.db import broken_constraint
from ats_api.errors import ConflictError, NotFoundError
from ats_api.models import JobRow
from ats_api.schemas import Job, JobCreate, JobStatus, JobUpdate, Role, User
from ats_api.services.permissions import require_role


def to_job(*, row: JobRow) -> Job:
    """Turn a database row into the Job the API returns."""
    return Job.model_validate(row, from_attributes=True)


def get_job_row(*, session: Session, job_id: int) -> JobRow:
    """Return one row. Raise NotFoundError if it does not exist."""
    row = session.get(JobRow, job_id)
    if row is None:
        raise NotFoundError(code="job_not_found", message=f"Job {job_id} not found")
    return row


def embed_job(*, row: JobRow) -> None:
    """Store numbers that capture what the job is about."""
    row.embedding = embedding.embed(f"{row.title}\n{row.description}")


def list_jobs(*, session: Session, status: JobStatus | None = None) -> list[Job]:
    """Return all jobs, or only those with the given status."""
    query = select(JobRow).order_by(JobRow.id)
    if status is not None:
        query = query.where(JobRow.status == status.value)
    return [to_job(row=row) for row in session.scalars(query)]


def get_job(*, session: Session, job_id: int) -> Job:
    """Return one job. Raise NotFoundError if it does not exist."""
    return to_job(row=get_job_row(session=session, job_id=job_id))


def create_job(*, session: Session, user: User, data: JobCreate) -> Job:
    """Create a job. New jobs are always open."""
    require_role(user=user, role=Role.RECRUITER)
    row = JobRow(**data.model_dump(), status=JobStatus.OPEN.value)
    embed_job(row=row)
    session.add(row)
    session.commit()
    return to_job(row=row)


def update_job(*, session: Session, user: User, job_id: int, changes: JobUpdate) -> Job:
    """Change only the fields that were sent."""
    require_role(user=user, role=Role.RECRUITER)
    row = get_job_row(session=session, job_id=job_id)
    sent = changes.model_dump(mode="json", exclude_unset=True, exclude_none=True)
    for field, value in sent.items():
        setattr(row, field, value)
        # Only these two fields are in the embedding, so only they can change it.
    if "title" in sent or "description" in sent:
        embed_job(row=row)
    session.commit()
    return to_job(row=row)


def delete_job(*, session: Session, user: User, job_id: int) -> None:
    """Delete a job. The database refuses if the job has applications."""
    require_role(user=user, role=Role.RECRUITER)
    session.delete(get_job_row(session=session, job_id=job_id))
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        if broken_constraint(exc=exc) == "fk_applications_job":
            raise ConflictError(
                code="job_has_applications", message=f"Job {job_id} has applications"
            ) from exc
        raise
