from sqlalchemy import select
from sqlalchemy.orm import Session

from ats_api.errors import ConflictError
from ats_api.models import CandidateRow
from ats_api.schemas import Match, Role, User
from ats_api.services import candidate as candidates_service
from ats_api.services import jobs as jobs_service
from ats_api.services.permissions import require_role


def list_matches(
    *, session: Session, user: User, job_id: int, limit: int
) -> list[Match]:
    """Return the candidates closest to a job, best first."""
    require_role(user=user, role=Role.RECRUITER)
    job = jobs_service.get_job_row(session=session, job_id=job_id)

    if job.embedding is None:
        raise ConflictError(
            code="job_has_no_embedding", message=f"Job {job_id} has no embedding yet"
        )

    # Distance is small when the meaning is close, so the best match comes first.
    distance = CandidateRow.embedding.cosine_distance(job.embedding)
    query = (
        select(CandidateRow, distance)
        .where(CandidateRow.embedding.is_not(None))
        .order_by(distance, CandidateRow.id)
        .limit(limit)
    )
    return [
        Match(candidate=candidates_service.to_candidate(row=row), score=1 - gap)
        for row, gap in session.execute(query)
    ]
