"""Steps that prepare bookings."""

from playwright.sync_api import APIRequestContext

from api.clients.bookings.cancel_booking_client import CancelBookingClient
from api.clients.bookings.create_booking_client import CreateBookingClient
from api.models.requests.create_booking_request import CreateBookingRequest
from api.models.responses.booking_response import BookingResponse
from data_builders.booking_builder import BookingBuilder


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

        return CreateBookingClient(self._request).create_booking(
            booking or BookingBuilder(room_id).build()
        )

    def cancel_booking(self, reference: str) -> None:
        """
        Cancel the booking as its guest
        """

        CancelBookingClient(self._request).cancel_booking(reference)
