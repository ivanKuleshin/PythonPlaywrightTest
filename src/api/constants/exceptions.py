"""Errors raised by the API clients, one per error status."""


class ApiError(Exception):
    """
    Base class for every API error; keeps the status and the response text for the failure message
    """

    status: int = 0

    def __init__(self, detail: str) -> None:
        super().__init__(f"{self.status}: {detail}")
        self.detail: str = detail


class ValidationFailed(ApiError):
    """422: the request body or query did not pass validation"""

    status = 422


class Unauthorized(ApiError):
    """401: no token, or an unknown or revoked one; also wrong login credentials"""

    status = 401


class Forbidden(ApiError):
    """403: signed in, but the role is not allowed (or the account is disabled)"""

    status = 403


class NotFound(ApiError):
    """404: the entity does not exist"""

    status = 404


class Conflict(ApiError):
    """409: the request clashes with existing data, such as a duplicate room number"""

    status = 409
