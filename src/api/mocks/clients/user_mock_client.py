"""Mocks of /api/users."""

from api.constants.endpoints import Endpoints
from api.mocks.clients.base_mock_client import BaseMockClient
from api.mocks.held_route_mock import HeldRouteMock
from api.mocks.route_mock import RouteMock


class UserMockClient(BaseMockClient):
    """
    Users
    """

    def block_create(self) -> RouteMock:
        """
        Fail new users as if the network were down
        """

        return self._block("POST", Endpoints.USERS)

    def hold_create(self) -> HeldRouteMock:
        """
        Hold requests that add a user
        """

        return self._hold("POST", Endpoints.USERS)
