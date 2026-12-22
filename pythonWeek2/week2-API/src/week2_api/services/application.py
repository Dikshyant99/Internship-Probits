from week2_api.errors import ConflictError, NotFoundError
from week2_api.models import (
    Application,
    ApplicationCreate,
    ApplicationUpdate,
    JobStatus,
    Stage,
)
from week2_api.services import candidate as candidates_service
from week2_api.services import jobs as jobs_service
from week2_api.store import store

# For each stage, the stages an application may move to next.
NEXT_STAGES: dict[Stage, set[Stage]] = {
    Stage.APPLIED: {Stage.SCREENING, Stage.REJECTED},
    Stage.SCREENING: {Stage.INTERVIEW, Stage.REJECTED},
    Stage.INTERVIEW: {Stage.OFFER, Stage.REJECTED},
    Stage.OFFER: {Stage.HIRED, Stage.REJECTED},
    Stage.HIRED: set(),
    Stage.REJECTED: set(),
}


def get_application(*, application_id: int) -> Application:
    """Return one application. Raise NotFoundError if it does not exist."""
    if application_id not in store.applications:
        raise NotFoundError(
            code="application_not_found",
            message=f"Application {application_id} not found",
        )
    return store.applications[application_id]


def list_applications_for_job(*, job_id: int) -> list[Application]:
    """Return a job's applications. Raise NotFoundError if the job does not exist."""
    jobs_service.get_job(job_id=job_id)
    return [app for app in store.applications.values() if app.job_id == job_id]


def create_application(*, data: ApplicationCreate) -> Application:
    """Apply for a job. New applications always start at applied."""
    # Rule 1: the job and the candidate must exist
    job = jobs_service.get_job(job_id=data.job_id)
    candidates_service.get_candidate(candidate_id=data.candidate_id)

    # Rule 2: the job must be open
    if job.status == JobStatus.CLOSED:
        raise ConflictError(code="job_closed", message=f"Job {job.id} is closed")

    # Rule 3: one application per candidate per job
    for existing in store.applications.values():
        if (
            existing.job_id == data.job_id
            and existing.candidate_id == data.candidate_id
        ):
            raise ConflictError(
                code="already_applied",
                message=f"Candidate {data.candidate_id} already applied to job {data.job_id}",
            )

    application = Application(
        id=store.next_application_id(), stage=Stage.APPLIED, **data.model_dump()
    )
    store.applications[application.id] = application
    return application


def move_application(*, application_id: int, changes: ApplicationUpdate) -> Application:
    """Move an application to its next stage. Stages cannot be skipped."""
    application = get_application(application_id=application_id)
    if changes.stage not in NEXT_STAGES[application.stage]:
        raise ConflictError(
            code="invalid_stage_change",
            message=f"Cannot move from {application.stage.value} to {changes.stage.value}",
        )
    updated = application.model_copy(update={"stage": changes.stage})
    store.applications[application_id] = updated
    return updated
