class AppError(Exception):
    """An error the client should hear about. Knows nothing about HTTP."""

    def __init__(self, *, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code  # short name for programs, e.g. "job_not_found"
        self.message = message  # explanation for people


class UnauthorizedError(AppError):
    """We do not know who the client is."""


class NotFoundError(AppError):
    """Something the client asked for does not exist."""


class ConflictError(AppError):
    """The request is valid but breaks a business rule."""
