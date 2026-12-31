class AppError(Exception):
    """An error the client should hear about. Knows nothing about HTTP."""

    def __init__(self, *, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code  # short name for programs, e.g. "job_not_found"
        self.message = message  # explanation for people


class UnauthorizedError(AppError):
    """We do not know who the client is."""


class ForbiddenError(AppError):
    """We know who the client is, and they may not do this."""


class NotFoundError(AppError):
    """Something the client asked for does not exist."""


class ConflictError(AppError):
    """The request is valid but breaks a business rule."""
    
class BadAnswerError(AppError):
    """Another service answered, but we cannot use the answer."""


class UnavailableError(AppError):
    """Another service we need did not answer."""
