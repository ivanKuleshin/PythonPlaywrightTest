"""Mocks of /api/contact."""

from http import HTTPMethod

from api.constants.endpoints import Endpoints
from api.mocks.clients.base_mock_client import BaseMockClient
from api.mocks.held_route_mock import HeldRouteMock


class ContactMockClient(BaseMockClient):
    """
    Contact messages
    """

    def hold_send(self) -> HeldRouteMock:
        """
        Hold sent messages
        """

        return self._hold(HTTPMethod.POST, Endpoints.CONTACT)
