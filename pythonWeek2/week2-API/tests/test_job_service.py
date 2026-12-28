import pytest
from sqlalchemy.orm import Session

from week2_api.errors import NotFoundError
from week2_api.schemas import Job, JobCreate, JobStatus, JobUpdate
from week2_api.services import jobs as jobs_service


def make_job(*, session: Session, title: str = "Backend Engineer") -> Job:
    """Helper: create a job so each test doesn't repeat this."""
    data = JobCreate(title=title, description="Build APis", location="Kathmandu")
    return jobs_service.create_job(session=session, data=data)


# Create


def test_create_job_gets_an_id_and_is_open(session: Session) -> None:
    job = make_job(session=session)
    assert job.id == 1
    assert job.status == JobStatus.OPEN


def test_eaach_new_job_gets_new_id(session: Session) -> None:
    first = make_job(session=session, title="A")
    second = make_job(session=session, title="B")
    assert second.id == first.id + 1


# Get


def test_get_job_returns_job(session: Session) -> None:
    job = make_job(session=session)
    assert jobs_service.get_job(session=session, job_id=job.id) == job


def test_get_missing_job_raises_not_found(session: Session) -> None:
    with pytest.raises(NotFoundError):
        jobs_service.get_job(session=session, job_id=99)


# list


def test_list_jobs_returns_all_jobs(session: Session) -> None:
    make_job(session=session, title="A")
    make_job(session=session, title="B")
    assert (
        len(
            jobs_service.list_jobs(
                session=session,
            )
        )
        == 2
    )


def test_list_jobs_filter_by_status(session: Session) -> None:
    open_job = make_job(session=session, title="A")
    closed_job = make_job(session=session, title="B")
    jobs_service.update_job(
        session=session,
        job_id=closed_job.id,
        changes=JobUpdate(status=JobStatus.CLOSED),
    )
    assert jobs_service.list_jobs(session=session, status=JobStatus.OPEN) == [open_job]


# Update
def test_update_missing_raising_error(session: Session) -> None:
    with pytest.raises(NotFoundError):
        jobs_service.update_job(
            session=session, job_id=99, changes=JobUpdate(title="New TITLE")
        )


# delete
def test_delete_job_removes_it(session: Session) -> None:
    job = make_job(session=session)
    jobs_service.delete_job(session=session, job_id=job.id)
    with pytest.raises(NotFoundError):
        jobs_service.delete_job(session=session, job_id=job.id)


def test_delete_missing_job_raises_error(session: Session) -> None:
    with pytest.raises(NotFoundError):
        jobs_service.delete_job(session=session, job_id=99)
