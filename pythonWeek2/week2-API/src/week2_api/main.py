
from itertools import count  
from fastapi import FastAPI, Request
from fastapi.exceptions import (
    RequestValidationError,
)  # error FastAPI raises for bad input
from fastapi.responses import JSONResponse  # lets us build our own JSON response
from starlette.exceptions import (
    HTTPException as StarletteHTTPException,
)  # e.g. unknown URL

from week2_api.errors import APIError  # our own error class
from week2_api.models import Job, JobCreate, JobStatus, JobUpdate  # our data shapes

# Create the app. Uvicorn runs this.
app = FastAPI(title="ATS API")


# Errors: every error has the same JSON shape 


def error_body(code: str, message: str) -> dict[str, dict[str, str]]:
    """Build the error JSON: {"error": {"code": ..., "message": ...}}."""
    return {"error": {"code": code, "message": message}}


@app.exception_handler(APIError)
# Decorator: "when any code raises APIError, run the function below."
async def handle_api_error(request: Request, exc: APIError) -> JSONResponse:
    """Runs when our code raises APIError, e.g. job not found."""
    return JSONResponse(
        status_code=exc.status_code, content=error_body(exc.code, exc.message)
    )


@app.exception_handler(RequestValidationError)
# Decorator: "when the client sends bad data, run the function below
# instead of FastAPI's default error."
async def handle_validation_error(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Runs when the client sends bad data, e.g. a missing field. Always 422."""
    # Turn each problem into text like "body.title: Field required"
    problems = [
        f"{'.'.join(str(part) for part in err['loc'])}: {err['msg']}"
        for err in exc.errors()
    ]
    return JSONResponse(
        status_code=422, content=error_body("validation_error", "; ".join(problems))
    )


@app.exception_handler(StarletteHTTPException)
# Decorator: "when FastAPI raises its own HTTP error (like a URL that
# does not exist), run the function below."
async def handle_http_error(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    """Runs for errors FastAPI raises itself, e.g. a URL that does not exist."""
    return JSONResponse(
        status_code=exc.status_code, content=error_body("http_error", str(exc.detail))
    )


# Data (kept in memory, lost when the server restarts) 

# All jobs, stored by their id: {1: job, 2: job, ...}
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

# Gives the id for the next new job: 3, then 4, then 5...
job_ids = count(start=3)


#  Helper 


def find_job(job_id: int) -> Job:
    """Return the job with this id, or raise a 404 error if it does not exist."""
    if job_id not in jobs:
        raise APIError(404, "job_not_found", f"Job {job_id} not found")
    return jobs[job_id]


# API Endpoints 


@app.get("/jobs")
# Decorator: "when a client sends GET /jobs, run the function below."
# The answer is 200 OK by default.
def list_jobs(status: JobStatus | None = None) -> list[Job]:
    """List all jobs. Add ?status=open or ?status=closed to filter."""
    if status is None:  # no filter given, so return everything
        return list(jobs.values())
    # Keep only the jobs whose status matches
    return [job for job in jobs.values() if job.status == status]


@app.get("/jobs/{job_id}")
# Decorator: "when a client sends GET /jobs/<number>, run the function below."
# {job_id} takes the number from the URL and passes it in as job_id.
def get_job(job_id: int) -> Job:
    """Return one job by its id."""
    return find_job(job_id)


@app.post("/jobs", status_code=201)
# Decorator: "when a client sends POST /jobs, run the function below."
# status_code=201 means "created" is sent back instead of the default 200.
def create_job(data: JobCreate) -> Job:
    """Create a job. The client sends title, description and location."""
    # The server adds the id and sets the status to open
    job = Job(id=next(job_ids), status=JobStatus.OPEN, **data.model_dump())
    jobs[job.id] = job  # save it
    return job


@app.patch("/jobs/{job_id}")
# Decorator: "when a client sends PATCH /jobs/<number>, run the function below."
# PATCH means "change some fields". The answer is 200 OK by default.
def update_job(job_id: int, changes: JobUpdate) -> Job:
    """Change some fields of a job. Fields not sent stay the same."""
    job = find_job(job_id)
    # Keep only the fields the client actually sent, and ignore any set to null
    sent = changes.model_dump(exclude_unset=True, exclude_none=True)
    updated = job.model_copy(update=sent)  # a copy of the job with those changes
    jobs[job_id] = updated  # save it
    return updated


@app.delete("/jobs/{job_id}", status_code=204)
# Decorator: "when a client sends DELETE /jobs/<number>, run the function below."
# status_code=204 means "done, nothing to send back", so the function returns None.
def delete_job(job_id: int) -> None:
    """Delete a job."""
    find_job(job_id)  # raises 404 first if the job does not exist
    del jobs[job_id]
