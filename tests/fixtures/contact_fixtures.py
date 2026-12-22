"""Contact message fixtures."""

import contextlib
from collections.abc import Iterator

import pytest
from playwright.sync_api import APIRequestContext

from api.clients.contact.delete_contact_message_client import DeleteContactMessageClient
from api.clients.contact.get_contact_messages_client import GetContactMessagesClient
from api.constants.exceptions import NotFound
from api.models.responses.contact_message_response import ContactMessageResponse


@pytest.fixture
def created_contact_names(api_request: APIRequestContext, auth_token: str) -> Iterator[list[str]]:
    """
    Collect the sender names of contact messages a test sends through the UI and delete them
    afterwards
    """

    names: list[str] = []

    yield names

    messages: list[ContactMessageResponse] = GetContactMessagesClient(
        api_request
    ).get_contact_messages(auth_token)
    for message in messages:
        if message.name in names:
            with contextlib.suppress(NotFound):
                DeleteContactMessageClient(api_request).delete_contact_message(
                    message.id, auth_token
                )
