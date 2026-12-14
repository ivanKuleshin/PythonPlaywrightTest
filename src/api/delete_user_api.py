"""Client for DELETE /api/users/{id}."""

from api.base_api import BaseApi
from api.constants.endpoints import Endpoints


class DeleteUserApi(BaseApi):
    """
    Delete a user as an admin (this also revokes the user's tokens)
    """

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
