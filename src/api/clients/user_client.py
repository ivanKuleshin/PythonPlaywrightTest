"""Client for /api/users."""

from playwright.sync_api import APIResponse

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.requests.create_user_request import CreateUserRequest
from api.models.requests.update_user_request import UpdateUserRequest
from api.models.responses.user_response import UserResponse


class UserClient(BaseClient):
    """
    Staff users
    """

    def get_users(self, token: str) -> list[UserResponse]:
        """
        Call GET /api/users and return the validated users
        """

        response: APIResponse = self._check(
            self._request.get(Endpoints.USERS, headers={"Authorization": f"Bearer {token}"})
        )
        return [UserResponse.model_validate(user) for user in response.json()]

    def create_user(self, user: CreateUserRequest, token: str) -> UserResponse:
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

    def update_user(self, user_id: int, changes: UpdateUserRequest, token: str) -> UserResponse:
        """
        Call PATCH /api/users/{id} and return the validated user (disabling revokes the tokens)

        Raises NotFound when the user is gone.
        """

        response: APIResponse = self._check(
            self._request.patch(
                Endpoints.USER.format(id=user_id),
                data=changes.model_dump(exclude_none=True),
                headers={"Authorization": f"Bearer {token}"},
            )
        )
        return UserResponse.model_validate(response.json())

    def delete_user(self, user_id: int, token: str) -> None:
        """
        Call DELETE /api/users/{id}

        Raises NotFound when the user is gone.
        """

        self._check(
            self._request.delete(
                Endpoints.USER.format(id=user_id),
                headers={"Authorization": f"Bearer {token}"},
            )
        )
