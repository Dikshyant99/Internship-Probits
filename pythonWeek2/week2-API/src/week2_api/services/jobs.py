from week2_api.errors import ConflictError, NotFoundError
from week2_api.models import Job, JobCreate, JobStatus, JobUpdate
from week2_api.store import store


def list_jobs(*, status: JobStatus | None = None) -> list[Job]:
    """Return all jobs, or only those with the given status."""
    all_jobs = list(store.jobs.values())
    if status is None:
        return all_jobs
    return [job for job in all_jobs if job.status == status]


def get_job(*, job_id: int) -> Job:
    """Return one job. Raise NotFoundError if it does not exist."""
    if job_id not in store.jobs:
        raise NotFoundError(code="job_not_found", message=f"Job {job_id} not found")
    return store.jobs[job_id]


def create_job(*, data: JobCreate) -> Job:
    """Create a job. New jobs are always open."""
    job = Job(id=store.next_job_id(), status=JobStatus.OPEN, **data.model_dump())
    store.jobs[job.id] = job
    return job


def update_job(*, job_id: int, changes: JobUpdate) -> Job:
    """Change only the fields that were sent."""
    job = get_job(job_id=job_id)
    sent = changes.model_dump(exclude_unset=True, exclude_none=True)
    updated = job.model_copy(update=sent)
    store.jobs[job_id] = updated
    return updated


def delete_job(*, job_id: int) -> None:
    """Delete a job. Raise NotFoundError if it does not exist."""
    get_job(job_id=job_id)

    if any(app.job_id == job_id for app in store.applications.values()):
        raise ConflictError(
            code="job_has_applications", message=f"Job {job_id} has applications"
        )
    del store.jobs[job_id]
