"""Client for POST /api/users."""

from playwright.sync_api import APIResponse

from api.base_api import BaseApi
from api.constants.endpoints import Endpoints
from api.models.requests.user_request import UserRequest
from api.models.responses.user_response import UserResponse


class CreateUserApi(BaseApi):
    """
    Create a staff user as an admin
    """

    def create_user(self, user: UserRequest, token: str) -> UserResponse:
        """
        Call POST /api/users and return the validated user

        Raises Conflict for a duplicate username.
        """

        response: APIResponse = self._check(
            self._request.post(
                Endpoints.USERS,
                data=user.model_dump(),
                headers={"Authorization": f"Bearer {token}"},
            )
        )
        return UserResponse.model_validate(response.json())
