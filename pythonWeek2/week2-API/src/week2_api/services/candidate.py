from week2_api.errors import ConflictError, NotFoundError
from week2_api.models import Candidate, CandidateCreate, CandidateUpdate
from week2_api.store import store


def list_candidates() -> list[Candidate]:
    """Return all candidates."""
    return list(store.candidates.values())


def get_candidate(*, candidate_id: int) -> Candidate:
    """Return one candidate. Raise NotFoundError if it does not exist."""
    if candidate_id not in store.candidates:
        raise NotFoundError(
            code="candidate_not_found", message=f"Candidate {candidate_id} not found"
        )
    return store.candidates[candidate_id]


def check_email_is_free(*, email: str, ignore_id: int | None = None) -> None:
    """Raise ConflictError if another candidate already uses this email."""
    for candidate in store.candidates.values():
        if candidate.email == email and candidate.id != ignore_id:
            raise ConflictError(
                code="email_taken",
                message=f"A candidate with email {email} already exists",
            )


def create_candidate(*, data: CandidateCreate) -> Candidate:
    """Register a candidate. Two candidates cannot share an email."""
    check_email_is_free(email=data.email)
    candidate = Candidate(id=store.next_candidate_id(), **data.model_dump())
    store.candidates[candidate.id] = candidate
    return candidate


def update_candidate(*, candidate_id: int, changes: CandidateUpdate) -> Candidate:
    """Change only the fields that were sent."""
    candidate = get_candidate(candidate_id=candidate_id)
    if changes.email is not None:
        check_email_is_free(email=changes.email, ignore_id=candidate_id)
    sent = changes.model_dump(exclude_unset=True, exclude_none=True)
    updated = candidate.model_copy(update=sent)
    store.candidates[candidate_id] = updated
    return updated


def delete_candidate(*, candidate_id: int) -> None:
    """Delete a candidate. Raise NotFoundError if it does not exist."""
    get_candidate(candidate_id=candidate_id)

    if any(app.candidate_id == candidate_id for app in store.applications.values()):
        raise ConflictError(
            code="candidate_has_applications",
            message=f"Candidate {candidate_id} has applications",
        )
    del store.candidates[candidate_id]
