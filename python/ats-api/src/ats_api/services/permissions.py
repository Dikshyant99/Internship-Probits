from ats_api.errors import ForbiddenError
from ats_api.schemas import Role, User


def require_role(*, user: User, role: Role) -> None:
    """Role rule: raise a 403 if the user has a different role."""
    if user.role != role:
        raise ForbiddenError(
            code="forbidden", message=f"Only a {role.value} may do this"
        )


def may_use_candidate(*, user: User, candidate_id: int) -> bool:
    """Ownership rule: recruiters may use any candidate, others only their own."""
    return user.role == Role.RECRUITER or user.candidate_id == candidate_id
