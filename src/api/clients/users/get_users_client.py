"""Client for GET /api/users."""

from playwright.sync_api import APIResponse

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.responses.user_response import UserResponse


class GetUsersClient(BaseClient):
    """
    List the staff users as an admin
    """

    def get_users(self, token: str) -> list[UserResponse]:
        """
        Call GET /api/users and return the validated users
        """

        response: APIResponse = self._check(
            self._request.get(Endpoints.USERS, headers={"Authorization": f"Bearer {token}"})
        )
        return [UserResponse.model_validate(user) for user in response.json()]
