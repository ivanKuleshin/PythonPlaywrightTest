"""Booking data fixtures."""

import contextlib
from collections.abc import Callable, Iterator

import pytest
from playwright.sync_api import APIRequestContext

from api.clients.create_booking_client import CreateBookingClient
from api.clients.delete_booking_client import DeleteBookingClient
from api.clients.get_bookings_client import GetBookingsClient
from api.constants.exceptions import NotFound
from api.models.requests.create_booking_request import CreateBookingRequest
from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from data_builders.booking_builder import BookingBuilder
from fixtures.rooms_fixtures import CreateRoom

type CreateBooking = Callable[[int], BookingResponse]


@pytest.fixture
def api_create_booking(
    api_request: APIRequestContext, auth_token: str, created_room_numbers: list[str]
) -> Iterator[CreateBooking]:
    """
    Return a function that books a room through the API; the bookings are deleted after the test.

    `created_room_numbers` is requested only for ordering: its cleanup runs after the bookings
    are deleted, because a room with bookings answers 409.
    """

    created_ids: list[int] = []

    def _create(room_id: int) -> BookingResponse:
        booking_request: CreateBookingRequest = BookingBuilder(room_id).build()
        booking: BookingResponse = CreateBookingClient(api_request).create_booking(booking_request)
        created_ids.append(booking.id)
        return booking

    yield _create

    for booking_id in created_ids:
        with contextlib.suppress(NotFound):
            DeleteBookingClient(api_request).delete_booking(booking_id, auth_token)


@pytest.fixture
def api_booking(api_create_booking: CreateBooking, api_room: RoomResponse) -> BookingResponse:
    """
    Book the existing room through the API; the booking is deleted after the test
    """

    return api_create_booking(api_room.id)


@pytest.fixture
def room_bookings_cleanup(
    api_request: APIRequestContext, auth_token: str, api_room: CreateRoom
) -> Iterator[None]:
    """
    After the test, delete every booking made for `api_room`, such as one made through the UI,
    so the room itself can be deleted (a room with bookings answers 409)
    """

    yield

    bookings: list[BookingResponse] = GetBookingsClient(api_request).get_bookings(
        api_room.id, auth_token
    )
    for booking in bookings:
        with contextlib.suppress(NotFound):
            DeleteBookingClient(api_request).delete_booking(booking.id, auth_token)
