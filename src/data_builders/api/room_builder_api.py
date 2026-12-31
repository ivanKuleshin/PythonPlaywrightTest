"""Builder of valid rooms for the API."""

from typing import Self

from api.models.requests.create_room_request import CreateRoomRequest
from constants.room_constants import DEFAULT_MAX_GUESTS, DEFAULT_ROOM_PRICE
from data_builders.api.base_api_builder import BaseApiBuilder
from data_builders.base.base_builder import unique_room_number
from pages.models.room_form_model import Amenity, RoomType


class RoomBuilderApi(BaseApiBuilder[CreateRoomRequest]):
    """
    Build a room as the body of POST /api/rooms
    """

    def __init__(self) -> None:
        self._number: str = unique_room_number()
        self._type: RoomType = RoomType.DOUBLE
        self._price: int = DEFAULT_ROOM_PRICE
        self._accessible: bool = False
        self._description: str = ""
        self._max_guests: int = DEFAULT_MAX_GUESTS
        self._amenities: list[Amenity] = []
        self._available_from: str = ""
        self._available_to: str = ""

    def with_number(self, number: str) -> Self:
        self._number = number
        return self

    def with_type(self, room_type: RoomType) -> Self:
        self._type = room_type
        return self

    def with_price(self, price: int) -> Self:
        self._price = price
        return self

    def with_accessible(self, accessible: bool) -> Self:
        self._accessible = accessible
        return self

    def with_description(self, description: str) -> Self:
        self._description = description
        return self

    def with_max_guests(self, max_guests: int) -> Self:
        self._max_guests = max_guests
        return self

    def with_amenities(self, *amenities: Amenity) -> Self:
        self._amenities = list(amenities)
        return self

    def with_availability(self, available_from: str = "", available_to: str = "") -> Self:
        """
        Set the availability window as "YYYY-MM-DD"; an empty side has no limit
        """

        self._available_from = available_from
        self._available_to = available_to
        return self

    def build(self) -> CreateRoomRequest:
        """
        Return the room as the body of POST /api/rooms
        """

        return CreateRoomRequest(
            number=self._number,
            type=self._type,
            price=self._price,
            accessible=self._accessible,
            description=self._description,
            max_guests=self._max_guests,
            amenities=list(self._amenities),
            available_from=self._available_from or None,
            available_to=self._available_to or None,
        )
