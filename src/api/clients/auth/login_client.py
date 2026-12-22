"""Client for POST /api/auth/login."""

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.requests.login_request import LoginRequest
from api.models.responses.login_response import LoginResponse


class LoginClient(BaseClient):
    """
    Sign in with a username and password
    """

    def login(self, username: str, password: str) -> LoginResponse:
        """
        Call POST /api/auth/login and return the validated response

        Raises Unauthorized for wrong credentials and Forbidden for a disabled account.
        """

        body: LoginRequest = LoginRequest(username=username, password=password)
        response = self._check(self._request.post(Endpoints.LOGIN, data=body.model_dump()))
        return LoginResponse.model_validate(response.json())
