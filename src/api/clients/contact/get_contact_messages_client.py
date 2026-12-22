"""Client for GET /api/contact."""

from playwright.sync_api import APIResponse

from api.clients.base_client import BaseClient
from api.constants.endpoints import Endpoints
from api.models.responses.contact_message_response import ContactMessageResponse


class GetContactMessagesClient(BaseClient):
    """
    List the contact messages as an admin
    """

    def get_contact_messages(self, token: str) -> list[ContactMessageResponse]:
        """
        Call GET /api/contact and return the validated messages
        """

        response: APIResponse = self._check(
            self._request.get(Endpoints.CONTACT, headers={"Authorization": f"Bearer {token}"})
        )
        return [ContactMessageResponse.model_validate(item) for item in response.json()]
