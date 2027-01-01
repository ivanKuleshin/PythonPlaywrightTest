"""Mocks of the booking endpoints."""

from http import HTTPMethod

from api.constants.endpoints import Endpoints
from api.mocks.clients.base_mock_client import BaseMockClient
from api.mocks.held_route_mock import HeldRouteMock
from api.mocks.route_mock import RouteMock


class BookingMockClient(BaseMockClient):
    """
    Bookings
    """

    def block_create(self) -> RouteMock:
        """
        Fail new bookings as if the network were down
        """

        return self._block(HTTPMethod.POST, Endpoints.BOOKINGS)

    def hold_create(self) -> HeldRouteMock:
        """
        Hold requests that add a booking
        """

        return self._hold(HTTPMethod.POST, Endpoints.BOOKINGS)

    def block_cancel(self, reference: str) -> RouteMock:
        """
        Fail the guest's cancellation as if the network were down
        """

        return self._block(
            HTTPMethod.POST, Endpoints.PUBLIC_BOOKING_CANCEL.format(reference=reference)
        )

    def fail_cancel(self, reference: str) -> RouteMock:
        """
        Answer the guest's cancellation with a server error
        """

        return self._fail(
            HTTPMethod.POST, Endpoints.PUBLIC_BOOKING_CANCEL.format(reference=reference)
        )

    def hold_cancel(self, reference: str) -> HeldRouteMock:
        """
        Hold the guest's cancellation
        """

        return self._hold(
            HTTPMethod.POST, Endpoints.PUBLIC_BOOKING_CANCEL.format(reference=reference)
        )
