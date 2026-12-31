from enum import Enum

from pydantic import BaseModel, EmailStr, Field, SecretStr


class JobStatus(str, Enum):
    OPEN = "open"
    CLOSED = "closed"


class JobCreate(BaseModel):
    """What client sends to create a job"""

    title: str = Field(max_length=100, min_length=1)
    description: str = Field(min_length=1)
    location: str = Field(min_length=1)


class JobUpdate(BaseModel):
    """What client needs to change a job, every field is optional"""

    title: str | None = Field(default=None, max_length=100, min_length=1)
    description: str | None = Field(default=None, min_length=1)
    location: str | None = Field(default=None, min_length=1)
    status: JobStatus | None = None


class Job(BaseModel):
    """A job as api"""

    id: int
    title: str
    description: str
    location: str
    status: JobStatus


class CandidateCreate(BaseModel):
    """What the client sends to register a candidate"""

    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    profile: str = Field(min_length=1)


class CandidateUpdate(BaseModel):
    """What the client sends to change a candidate, every field is optional"""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    profile: str | None = Field(default=None, min_length=1)


class Candidate(BaseModel):
    """A candidate as the API returns it"""

    id: int
    name: str
    email: EmailStr
    profile: str


class Stage(str, Enum):
    APPLIED = "applied"
    SCREENING = "screening"
    INTERVIEW = "interview"
    OFFER = "offer"
    HIRED = "hired"
    REJECTED = "rejected"


class ApplicationCreate(BaseModel):
    """What the client sends to apply for a job"""

    job_id: int
    candidate_id: int


class ApplicationUpdate(BaseModel):
    """What the client sends to move an application to a new stage"""

    stage: Stage


class Application(BaseModel):
    """An application as the API returns it"""

    id: int
    job_id: int
    candidate_id: int
    stage: Stage


class Match(BaseModel):
    """A candidate and how close their profile is to a job"""

    candidate: Candidate
    score: float


class Role(str, Enum):
    RECRUITER = "recruiter"
    CANDIDATE = "candidate"


class SignUp(BaseModel):
    """What the client sends to create an account"""

    email: EmailStr
    # SecretStr shows ********** if it is ever printed or logged.
    password: SecretStr = Field(min_length=8, max_length=128)
    name: str = Field(min_length=1, max_length=100)
    profile: str = Field(min_length=1)


class User(BaseModel):
    """A user as the API returns it. It has no password and no hash."""

    id: int
    email: EmailStr
    role: Role
    candidate_id: int | None


class Token(BaseModel):
    """What login returns. The client sends access_token with every request."""

    access_token: str
    token_type: str = "bearer"


class ScreeningResult(BaseModel):
    fit_score: int = Field(ge=1, le=5)
    summary: str
    strengths: list[str]
    gaps: list[str]
