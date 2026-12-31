"""Client for /api/contact."""

from playwright.sync_api import APIResponse

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.responses.contact_message_response import ContactMessageResponse


class ContactClient(BaseClient):
    """
    Contact messages
    """

    def get_contact_messages(self, token: str) -> list[ContactMessageResponse]:
        """
        Call GET /api/contact and return the validated messages
        """

        response: APIResponse = self._check(
            self._request.get(Endpoints.CONTACT, headers={"Authorization": f"Bearer {token}"})
        )
        return [ContactMessageResponse.model_validate(item) for item in response.json()]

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
