from enum import Enum
from pydantic import BaseModel, Field,EmailStr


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
