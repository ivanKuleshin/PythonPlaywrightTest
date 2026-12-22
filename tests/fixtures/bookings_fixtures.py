"""Booking data fixtures."""

import pytest

from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from steps.hotel_steps import HotelSteps


@pytest.fixture
def api_booking(hotel: HotelSteps, api_room: RoomResponse) -> BookingResponse:
    """
    A booking of `api_room` that exists before the pages are opened
    """

    return hotel.create_booking(api_room.id)
