from typing import Annotated
import logging
from fastapi import Depends, FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

from ats_api.db import get_session
from ats_api.errors import (
    AppError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
    BadAnswerError,
    UnavailableError
)
from ats_api.schemas import (
    Application,
    ApplicationCreate,
    ApplicationUpdate,
    Candidate,
    CandidateCreate,
    CandidateUpdate,
    Job,
    JobCreate,
    JobStatus,
    JobUpdate,
    Match,
    SignUp,
    Token,
    User,
    ScreeningResult
)
from ats_api.services import application as applications_service
from ats_api.services import auth as auth_service
from ats_api.services import candidate as candidates_service
from ats_api.services import jobs as jobs_service
from ats_api.services import matches as matches_service
from ats_api.screening import screen
from ats_api.services import screenings as screenings_service


# Show our INFO messages in the terminal, such as how many tokens Claude used.

logging.basicConfig(level=logging.INFO)
app = FastAPI(title="ATS API")

# Each request gets its own database session.
SessionDep = Annotated[Session, Depends(get_session)]

# Reads the token from the request, and adds the Authorize button to /docs.
# auto_error=False means a missing token gives None, so we send our own error.
token_reader = OAuth2PasswordBearer(tokenUrl="auth/login", auto_error=False)


def get_current_user(
    session: SessionDep, token: Annotated[str | None, Depends(token_reader)]
) -> User:
    """Return the user who sent the request, or raise a 401."""
    if token is None:
        raise UnauthorizedError(code="not_logged_in", message="Log in first")
    return auth_service.get_user_from_token(session=session, token=token)


# Any endpoint that asks for this needs a valid token.
CurrentUser = Annotated[User, Depends(get_current_user)]


# ---------- Errors: every error has the same JSON shape ----------


def error_body(*, code: str, message: str) -> dict[str, dict[str, str]]:
    """Build the error JSON: {"error": {"code": ..., "message": ...}}."""
    return {"error": {"code": code, "message": message}}


def status_for(*, exc: AppError) -> int:
    """Decide the HTTP status for a business error. Only this file knows HTTP."""
    if isinstance(exc, UnauthorizedError):
        return 401
    if isinstance(exc, ForbiddenError):
        return 403
    if isinstance(exc, NotFoundError):
        return 404
    if isinstance(exc,BadAnswerError):
        return 502
    if isinstance(exc,UnavailableError):
        return 503
    if isinstance(exc, ConflictError):
        return 409
    return 400


@app.exception_handler(AppError)
# Decorator: "when the business logic raises any AppError, run the function below."
async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=status_for(exc=exc),
        content=error_body(code=exc.code, message=exc.message),
        # The HTTP standard asks for this header on every 401.
        headers={"WWW-Authenticate": "Bearer"}
        if isinstance(exc, UnauthorizedError)
        else None,
    )


@app.exception_handler(RequestValidationError)
# Decorator: "when the client sends bad data, run the function below."
async def handle_validation_error(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    # Turn each problem into text like "body.title: Field required"
    problems = [
        f"{'.'.join(str(part) for part in err['loc'])}: {err['msg']}"
        for err in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content=error_body(code="validation_error", message="; ".join(problems)),
    )


@app.exception_handler(StarletteHTTPException)
# Decorator: "when FastAPI raises its own HTTP error, e.g. an unknown URL,
# run the function below."
async def handle_http_error(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=error_body(code="http_error", message=str(exc.detail)),
    )


# ---------- Endpoints: each one passes the work to the service ----------
@app.get("/jobs")
# Decorator: "when a client sends GET /jobs, run the function below."
def list_jobs(
    *, session: SessionDep, user: CurrentUser, status: JobStatus | None = None
) -> list[Job]:
    return jobs_service.list_jobs(session=session, status=status)


@app.get("/jobs/{job_id}")
# Decorator: "when a client sends GET /jobs/<number>, run the function below."
def get_job(*, session: SessionDep, user: CurrentUser, job_id: int) -> Job:
    return jobs_service.get_job(session=session, job_id=job_id)


@app.post("/jobs", status_code=201)
# Decorator: "when a client sends POST /jobs, run the function below. Answer 201."
def create_job(*, session: SessionDep, user: CurrentUser, data: JobCreate) -> Job:
    return jobs_service.create_job(session=session, user=user, data=data)


@app.patch("/jobs/{job_id}")
# Decorator: "when a client sends PATCH /jobs/<number>, run the function below."
def update_job(
    *, session: SessionDep, user: CurrentUser, job_id: int, changes: JobUpdate
) -> Job:
    return jobs_service.update_job(
        session=session, user=user, job_id=job_id, changes=changes
    )


@app.delete("/jobs/{job_id}", status_code=204)
# Decorator: "when a client sends DELETE /jobs/<number>, run the function below.
# Answer 204 with no body."
def delete_job(*, session: SessionDep, user: CurrentUser, job_id: int) -> None:
    jobs_service.delete_job(session=session, user=user, job_id=job_id)


# ---------- Candidates ----------


@app.get("/candidates")
def list_candidates(*, session: SessionDep, user: CurrentUser) -> list[Candidate]:
    return candidates_service.list_candidates(session=session, user=user)


@app.get("/candidates/{candidate_id}")
def get_candidate(
    *, session: SessionDep, user: CurrentUser, candidate_id: int
) -> Candidate:
    return candidates_service.get_candidate(
        session=session, user=user, candidate_id=candidate_id
    )


@app.post("/candidates", status_code=201)
def create_candidate(
    *, session: SessionDep, user: CurrentUser, data: CandidateCreate
) -> Candidate:
    return candidates_service.create_candidate(session=session, user=user, data=data)


@app.patch("/candidates/{candidate_id}")
def update_candidate(
    *,
    session: SessionDep,
    user: CurrentUser,
    candidate_id: int,
    changes: CandidateUpdate,
) -> Candidate:
    return candidates_service.update_candidate(
        session=session, user=user, candidate_id=candidate_id, changes=changes
    )


@app.delete("/candidates/{candidate_id}", status_code=204)
# Decorator: "when a client sends DELETE /candidates/<number>, run the function below.
# Answer 204 with no body."
def delete_candidate(
    *, session: SessionDep, user: CurrentUser, candidate_id: int
) -> None:
    candidates_service.delete_candidate(
        session=session, user=user, candidate_id=candidate_id
    )


# ---------- Applications ----------


@app.post("/applications", status_code=201)
def create_application(
    *, session: SessionDep, user: CurrentUser, data: ApplicationCreate
) -> Application:
    return applications_service.create_application(
        session=session, user=user, data=data
    )


@app.get("/applications/{application_id}")
def get_application(
    *, session: SessionDep, user: CurrentUser, application_id: int
) -> Application:
    return applications_service.get_application(
        session=session, user=user, application_id=application_id
    )


@app.patch("/applications/{application_id}")
def move_application(
    *,
    session: SessionDep,
    user: CurrentUser,
    application_id: int,
    changes: ApplicationUpdate,
) -> Application:
    return applications_service.move_application(
        session=session, user=user, application_id=application_id, changes=changes
    )


@app.get("/jobs/{job_id}/applications")
def list_applications_for_job(
    *, session: SessionDep, user: CurrentUser, job_id: int
) -> list[Application]:
    return applications_service.list_applications_for_job(
        session=session, user=user, job_id=job_id
    )


# ---------- Matches ----------


@app.get("/jobs/{job_id}/matches")
# Decorator: "when a client sends GET /jobs/<number>/matches, run the function below."
def list_matches(
    *,
    session: SessionDep,
    user: CurrentUser,
    job_id: int,
    limit: Annotated[int, Query(ge=1, le=50)] = 5,
) -> list[Match]:
    return matches_service.list_matches(
        session=session, user=user, job_id=job_id, limit=limit
    )
# ---------- Screening ----------


def get_screen() -> screenings_service.Screener:
    """Return the real screen(). The tests replace this with a fake."""
    return screen


@app.post("/applications/{application_id}/screening")
# Decorator: "when a client sends POST /applications/<number>/screening, run this."
def screen_application(
    *,
    session: SessionDep,
    user: CurrentUser,
    application_id: int,
    screen: Annotated[screenings_service.Screener, Depends(get_screen)],
) -> ScreeningResult:
    return screenings_service.screen_application(
        session=session, user=user, application_id=application_id, screen=screen
    )

# ---------- Accounts ----------


@app.post("/auth/signup", status_code=201)
# Decorator: "when a client sends POST /auth/signup, run the function below."
def sign_up(*, session: SessionDep, data: SignUp) -> User:
    return auth_service.sign_up(session=session, data=data)


@app.post("/auth/login")
# Decorator: "when a client sends POST /auth/login, run the function below."
def log_in(
    *, session: SessionDep, form: Annotated[OAuth2PasswordRequestForm, Depends()]
) -> Token:
    # The login standard calls this field "username". We put the email in it.
    return auth_service.log_in(
        session=session, email=form.username, password=form.password
    )


@app.get("/me")
# Decorator: "when a client sends GET /me, run the function below."
def get_me(*, user: CurrentUser) -> User:
    return user
