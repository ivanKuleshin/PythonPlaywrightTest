"""Mocks of /api/rooms and the availability search."""

from collections.abc import Callable
from http import HTTPMethod

from playwright.sync_api import APIResponse, Route

from api.constants.endpoints import Endpoints
from api.mocks.clients.base_mock_client import BaseMockClient
from api.mocks.held_route_mock import HeldRouteMock
from api.mocks.route_mock import RouteMock


class RoomMockClient(BaseMockClient):
    """
    Rooms
    """

    def show_only(self, get_numbers: Callable[[], list[str]]) -> RouteMock:
        """
        Show the page only these rooms of the real room list.

        `get_numbers` is called for every request, so rooms registered later are shown too.
        """

        def answer(route: Route) -> None:
            response: APIResponse = route.fetch()
            # for example a late request after sign-out: pass the error on unchanged
            if not response.ok:
                route.fulfill(response=response)
                return
            numbers: list[str] = get_numbers()
            route.fulfill(
                response=response,
                json=[room for room in response.json() if room["number"] in numbers],
            )

        return self._answer_with(HTTPMethod.GET, Endpoints.ROOMS, answer)

    def hold_list(self, *, first_only: bool = False) -> HeldRouteMock:
        """
        Hold requests for the room list, or only the first one
        """

        return self._hold(HTTPMethod.GET, Endpoints.ROOMS, first_only=first_only)

    def hold_create(self) -> HeldRouteMock:
        """
        Hold requests that add a room
        """

        return self._hold(HTTPMethod.POST, Endpoints.ROOMS)

    def block_search(self) -> RouteMock:
        """
        Fail the availability search as if the network were down
        """

        return self._block(HTTPMethod.GET, Endpoints.AVAILABILITY)

    def hold_search(self) -> HeldRouteMock:
        """
        Hold availability searches
        """

        return self._hold(HTTPMethod.GET, Endpoints.AVAILABILITY)
