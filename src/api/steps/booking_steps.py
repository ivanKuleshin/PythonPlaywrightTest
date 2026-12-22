"""Steps that prepare bookings."""

from playwright.sync_api import APIRequestContext

from api.clients.bookings.create_booking_client import CreateBookingClient
from api.models.responses.booking_response import BookingResponse
from data_builders.booking_builder import BookingBuilder


class BookingSteps:
    """
    Create bookings; `RoomSteps` deletes them together with their room, so book only its rooms
    """

    def __init__(self, request: APIRequestContext) -> None:
        self._request: APIRequestContext = request

    def create_booking(self, room_id: int) -> BookingResponse:
        """
        Book a room for the default dates
        """

        return CreateBookingClient(self._request).create_booking(BookingBuilder(room_id).build())
