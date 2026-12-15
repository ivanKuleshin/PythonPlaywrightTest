"""Base class shared by all endpoint clients."""

from playwright.sync_api import APIRequestContext, APIResponse

from api.constants.exceptions import (
    ApiError,
    Conflict,
    Forbidden,
    NotFound,
    Unauthorized,
    ValidationFailed,
)

_ERRORS: dict[int, type[ApiError]] = {
    401: Unauthorized,
    403: Forbidden,
    404: NotFound,
    409: Conflict,
    422: ValidationFailed,
}


class BaseClient:
    """
    Holds the request context and turns error statuses into exceptions.

    The context is passed in and owned by the caller, who disposes it. The client holds no token.
    """

    def __init__(self, request: APIRequestContext) -> None:
        self._request: APIRequestContext = request

    @staticmethod
    def _check(response: APIResponse) -> APIResponse:
        """
        Return the response if it succeeded, otherwise raise the exception for its status
        """

        if response.ok:
            return response
        error: type[ApiError] = _ERRORS.get(response.status, ApiError)
        raise error(response.text())
