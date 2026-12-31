"""Steps that prepare bookings."""

from playwright.sync_api import APIRequestContext

from api.clients.booking_client import BookingClient
from api.models.requests.create_booking_request import CreateBookingRequest
from api.models.responses.booking_response import BookingResponse
from data_builders.api.booking_builder_api import BookingBuilderApi


class BookingStepsApi:
    """
    Create and cancel bookings; `RoomStepsApi` deletes them with their room, so book only its rooms
    """

    def __init__(self, request: APIRequestContext) -> None:
        self._request: APIRequestContext = request

    def create_booking(
        self, room_id: int, booking: CreateBookingRequest | None = None
    ) -> BookingResponse:
        """
        Create the given booking, or book the room for the default dates
        """

        return BookingClient(self._request).create_booking(
            booking or BookingBuilderApi(room_id).build()
        )

    def cancel_booking(self, reference: str) -> None:
        """
        Cancel the booking as its guest
        """

        BookingClient(self._request).cancel_booking(reference)
