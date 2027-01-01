"""Mocks of /api/auth."""

from http import HTTPMethod

from api.constants.endpoints import Endpoints
from api.mocks.clients.base_mock_client import BaseMockClient
from api.mocks.route_mock import RouteMock


class AuthMockClient(BaseMockClient):
    """
    Sign-in
    """

    def block_login(self) -> RouteMock:
        """
        Fail sign-in as if the network were down
        """

        return self._block(HTTPMethod.POST, Endpoints.LOGIN)

    def block_session_check(self) -> RouteMock:
        """
        Fail the check of who is signed in
        """

        return self._block(HTTPMethod.GET, Endpoints.ME)
