"""Client for POST /api/users."""

from playwright.sync_api import APIResponse

from api.base_api import BaseApi
from api.constants.endpoints import Endpoints
from api.models.models import User, UserRequest


class CreateUserApi(BaseApi):
    """
    Create a staff user as an admin
    """

    def create_user(self, user: UserRequest, token: str) -> User:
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
        return User.model_validate(response.json())
