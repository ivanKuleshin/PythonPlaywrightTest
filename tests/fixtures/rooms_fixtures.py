"""Room data fixtures."""

import pytest

from api.models.responses.room_response import RoomResponse
from steps.hotel_steps import HotelSteps


@pytest.fixture
def api_room(hotel: HotelSteps) -> RoomResponse:
    """
    A room that exists before the pages are opened
    """

    return hotel.create_room()
