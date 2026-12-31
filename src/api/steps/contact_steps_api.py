"""Steps that remove contact messages after a test."""

from playwright.sync_api import APIRequestContext

from api.clients.contact.delete_contact_message_client import DeleteContactMessageClient
from api.clients.contact.get_contact_messages_client import GetContactMessagesClient
from api.constants.exceptions import NotFound
from api.models.responses.contact_message_response import ContactMessageResponse


class ContactStepsApi:
    """
    Track the contact messages of one test and delete them with `cleanup()`
    """

    def __init__(self, request: APIRequestContext, token: str) -> None:
        self._request: APIRequestContext = request
        self._token: str = token
        self._sender_names: list[str] = []

    def track_message(self, sender_name: str) -> None:
        """
        Register a message the test sends through the UI
        """

        self._sender_names.append(sender_name)

    def cleanup(self) -> None:
        """
        Delete the messages of the tracked senders
        """

        if not self._sender_names:
            return

        messages: list[ContactMessageResponse] = GetContactMessagesClient(
            self._request
        ).get_contact_messages(self._token)

        for message in messages:
            if message.name in self._sender_names:
                try:
                    DeleteContactMessageClient(self._request).delete_contact_message(
                        message.id,
                        self._token,
                    )
                except NotFound:
                    continue
