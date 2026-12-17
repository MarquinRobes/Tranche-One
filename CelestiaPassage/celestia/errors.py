"""Exceptions that the API layer turns into clean JSON error responses."""


class AppError(Exception):
    status = 400

    def __init__(self, message, field=None):
        super().__init__(message)
        self.message = message
        self.field = field


class ValidationError(AppError):
    status = 400


class AuthError(AppError):
    status = 401


class ForbiddenError(AppError):
    status = 403


class NotFoundError(AppError):
    status = 404


class ConflictError(AppError):
    status = 409


class RateLimitError(AppError):
    status = 429
