"""Client for PATCH /api/users/{id}."""

from playwright.sync_api import APIResponse

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.requests.update_user_request import UpdateUserRequest
from api.models.responses.user_response import UserResponse


class UpdateUserClient(BaseClient):
    """
    Change the role or the active state of a user as an admin
    """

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
