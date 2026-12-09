
from itertools import count
from fastapi import FastAPI, HTTPException
from week2_api.models import Job, JobCreate, JobStatus, JobUpdate

app = FastAPI(title="ATS API")

jobs: dict[int, Job] = {
    1: Job(
        id=1,
        title="Backend Engineer",
        description="Build and maintain our APIs",
        location="Kathmandu",
        status=JobStatus.OPEN,
    ),
    2: Job(
        id=2,
        title="Frontend Engineer",
        description="Build our web app",
        location="Remote",
        status=JobStatus.CLOSED,
    ),
}
job_ids = count(start=3)


def find_job(job_id: int) -> Job:
    """Return a job or stop with 404 if id doesnt exist"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail=f"job{job_id}not found")
    return jobs[job_id]


@app.get("/jobs")
def list_jobs(status: JobStatus | None = None) -> list[Job]:
    if status is None:
        return list(jobs.values())
    return [Job for job in jobs.values() if job.status == status]


@app.get("/jobs/{job_id}")
def get_job(job_id: int) -> Job:
    return find_job(job_id)


@app.post("/jobs", status_code=201)
def create_job(data: JobCreate) -> Job:
    job = job(id=next(job_ids), status=JobStatus.OPEN, **data.model_dump())
    jobs[job.id] = job
    return job


@app.patch("/jobs/{job_id}", status_code=204)
def update_job(job_id: int, changes: JobUpdate) -> Job:
    job = find_job(job_id)
    sent = changes.model_dump(exclude_unset=True, exclude_none=True)
    updated = job.model_copy(update=sent)
    jobs[job_id] = updated
    return updated


@app.delete("/jobs/{job_id}", status_code=204)
def delete_job(job_id: int) -> None:
    find_job[job_id]
    del jobs[job_id]
