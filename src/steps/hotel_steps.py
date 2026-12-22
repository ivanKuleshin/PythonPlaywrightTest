"""Steps that prepare rooms and bookings in the app and remove them after a test."""

import contextlib

from playwright.sync_api import APIRequestContext

from api.clients.bookings.create_booking_client import CreateBookingClient
from api.clients.bookings.delete_booking_client import DeleteBookingClient
from api.clients.bookings.get_bookings_client import GetBookingsClient
from api.clients.rooms.create_room_client import CreateRoomClient
from api.clients.rooms.delete_room_client import DeleteRoomClient
from api.clients.rooms.get_room_by_number_client import GetRoomByNumberClient
from api.constants.exceptions import NotFound, ValidationFailed
from api.models.requests.create_room_request import CreateRoomRequest
from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from data_builders.booking_builder import BookingBuilder
from data_builders.room_builder import RoomBuilder


class HotelSteps:
    """
    Create rooms and bookings for one test and delete them all with `cleanup()`
    """

    def __init__(self, request: APIRequestContext, token: str) -> None:
        self._request: APIRequestContext = request
        self._token: str = token
        self._room_numbers: list[str] = []

    @property
    def room_numbers(self) -> list[str]:
        """
        Numbers of the rooms this test owns
        """

        return self._room_numbers

    def create_room(self, room: CreateRoomRequest | None = None) -> RoomResponse:
        """
        Create the given room, or a default one.

        An admin page that is already open does not show the new room until it is reloaded.
        """

        created: RoomResponse = CreateRoomClient(self._request).create_room(
            room or RoomBuilder().build_request(), self._token
        )
        self.track_room(created.number)
        return created

    def track_room(self, number: str) -> None:
        """
        Register a room the test creates through the UI, so it is deleted too
        """

        self._room_numbers.append(number)

    def create_booking(self, room_id: int) -> BookingResponse:
        """
        Book a room; the booking is deleted together with its room
        """

        return CreateBookingClient(self._request).create_booking(BookingBuilder(room_id).build())

    def cleanup(self) -> None:
        """
        Delete the tracked rooms and every booking of them, including ones made through the UI
        """

        for number in self._room_numbers:
            # the test may have deleted the room, or typed a number the app rejects with 422
            with contextlib.suppress(NotFound, ValidationFailed):
                room: RoomResponse = GetRoomByNumberClient(self._request).get_room(number)
                self._delete_bookings(room.id)
                DeleteRoomClient(self._request).delete_room(room.id, self._token)

    def _delete_bookings(self, room_id: int) -> None:
        # a room with bookings answers 409, so they go first
        bookings: list[BookingResponse] = GetBookingsClient(self._request).get_bookings(
            room_id, self._token
        )
        for booking in bookings:
            with contextlib.suppress(NotFound):
                DeleteBookingClient(self._request).delete_booking(booking.id, self._token)
