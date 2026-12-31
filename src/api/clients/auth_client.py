"""Client for /api/auth."""

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.requests.login_request import LoginRequest
from api.models.responses.login_response import LoginResponse
from api.models.responses.logout_response import LogoutResponse


class AuthClient(BaseClient):
    """
    Sign in and sign out
    """

    def login(self, username: str, password: str) -> LoginResponse:
        """
        Call POST /api/auth/login and return the validated response

        Raises Unauthorized for wrong credentials and Forbidden for a disabled account.
        """

        body: LoginRequest = LoginRequest(username=username, password=password)
        response = self._check(self._request.post(Endpoints.LOGIN, data=body.model_dump()))
        return LoginResponse.model_validate(response.json())

    def logout(self, token: str) -> LogoutResponse:
        """
        Send the token as a cookie and return the validated response
        """

        response = self._check(
            self._request.post(Endpoints.LOGOUT, headers={"Cookie": f"token={token}"})
        )
        return LogoutResponse.model_validate(response.json())
