"""Client for DELETE /api/contact/{id}."""

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints


class DeleteContactMessageClient(BaseClient):
    """
    Delete a contact message as an admin
    """

    def delete_contact_message(self, message_id: int, token: str) -> None:
        """
        Call DELETE /api/contact/{id}

        Raises NotFound when the message is gone.
        """

        self._check(
            self._request.delete(
                Endpoints.CONTACT_MESSAGE.format(id=message_id),
                headers={"Authorization": f"Bearer {token}"},
            )
        )
