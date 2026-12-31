"""SQLAlchemy models: one class per database table."""

from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    ARRAY,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from ats_api.embedding import DIMENSIONS


class Base(DeclarativeBase):
    """Every table class inherits from this, so Alembic can find them all"""


class JobRow(Base):
    """A row in the jobs table"""

    __tablename__ = "jobs"
    __table_args__ = (
        CheckConstraint(
            "char_length(title) BETWEEN 1 AND 100", name="ck_jobs_title_length"
        ),
        CheckConstraint("description <> ''", name="ck_jobs_description_not_empty"),
        CheckConstraint("location <> ''", name="ck_jobs_location_not_empty"),
        CheckConstraint("status IN ('open', 'closed')", name="ck_jobs_status"),
    )

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    title: Mapped[str] = mapped_column(Text)
    description: Mapped[str] = mapped_column(Text)
    location: Mapped[str] = mapped_column(Text)
    salary_range: Mapped[str | None] = mapped_column(Text)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(DIMENSIONS))
    status: Mapped[str] = mapped_column(Text, server_default="open")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # One job has many applications.
    applications: Mapped[list[ApplicationRow]] = relationship(
        back_populates="job", passive_deletes="all"
    )


class CandidateRow(Base):
    """A row in the candidates table"""

    __tablename__ = "candidates"
    __table_args__ = (
        CheckConstraint(
            "char_length(name) BETWEEN 1 AND 100", name="ck_candidates_name_length"
        ),
        CheckConstraint("profile <> ''", name="ck_candidates_profile_not_empty"),
        UniqueConstraint("email", name="uq_candidates_email"),
    )

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    email: Mapped[str] = mapped_column(Text)
    profile: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(DIMENSIONS))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # One candidate has many applications.
    applications: Mapped[list[ApplicationRow]] = relationship(
        back_populates="candidate", passive_deletes="all"
    )


class ApplicationRow(Base):
    """A row in the applications table: links one candidate to one job"""

    __tablename__ = "applications"
    __table_args__ = (
        CheckConstraint(
            "stage IN ('applied', 'screening', 'interview',"
            " 'offer', 'hired', 'rejected')",
            name="ck_applications_stage",
        ),
        # A candidate cannot apply to the same job twice.
        UniqueConstraint(
            "candidate_id", "job_id", name="uq_applications_candidate_job"
        ),
    )

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    # index=True creates ix_applications_job_id.
    job_id: Mapped[int] = mapped_column(
        ForeignKey("jobs.id", name="fk_applications_job", ondelete="RESTRICT"),
        index=True,
    )
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey(
            "candidates.id", name="fk_applications_candidate", ondelete="RESTRICT"
        )
    )
    stage: Mapped[str] = mapped_column(Text, server_default="applied")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # The job and candidate this application points to.
    job: Mapped[JobRow] = relationship(back_populates="applications")
    candidate: Mapped[CandidateRow] = relationship(back_populates="applications")


class UserRow(Base):
    """A row in the users table: someone who can log in"""

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('recruiter', 'candidate')", name="ck_users_role"),
        # A candidate user has a profile, and a recruiter does not.
        CheckConstraint(
            "(role = 'candidate') = (candidate_id IS NOT NULL)",
            name="ck_users_candidate_link",
        ),
        UniqueConstraint("email", name="uq_users_email"),
        UniqueConstraint("candidate_id", name="uq_users_candidate"),
    )

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    email: Mapped[str] = mapped_column(Text)
    password_hash: Mapped[str] = mapped_column(Text)
    role: Mapped[str] = mapped_column(Text)
    # Deleting a candidate profile also deletes its login.
    candidate_id: Mapped[int | None] = mapped_column(
        ForeignKey("candidates.id", name="fk_users_candidate", ondelete="CASCADE")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    candidate: Mapped[CandidateRow | None] = relationship()


class ScreeningRow(Base):
    """A row in the screenings table: what Claude said about one application"""

    __tablename__ = "screenings"
    __table_args__ = (
        CheckConstraint("fit_score BETWEEN 1 AND 5", name="ck_screenings_fit_score"),
        # An application is never screened twice.
        UniqueConstraint("application_id", name="uq_screenings_application"),
    )

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    # Deleting an application also deletes its screening.
    application_id: Mapped[int] = mapped_column(
        ForeignKey(
            "applications.id", name="fk_screenings_application", ondelete="CASCADE"
        )
    )
    fit_score: Mapped[int]
    summary: Mapped[str] = mapped_column(Text)
    strengths: Mapped[list[str]] = mapped_column(ARRAY(Text))
    gaps: Mapped[list[str]] = mapped_column(ARRAY(Text))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
