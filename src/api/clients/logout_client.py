"""Client for POST /api/auth/logout."""

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.responses.logout_response import LogoutResponse


class LogoutClient(BaseClient):
    """
    Revoke a token through the logout endpoint
    """

    def logout(self, token: str) -> LogoutResponse:
        """
        Send the token as a cookie and return the validated response
        """

        response = self._check(
            self._request.post(Endpoints.LOGOUT, headers={"Cookie": f"token={token}"})
        )
        return LogoutResponse.model_validate(response.json())
