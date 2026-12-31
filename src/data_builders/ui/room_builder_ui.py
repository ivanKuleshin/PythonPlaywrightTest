"""Builder of valid rooms for the room form."""

from typing import Self

from api.models.requests.create_room_request import CreateRoomRequest
from api.models.responses.room_response import RoomResponse
from constants.room_constants import DEFAULT_MAX_GUESTS, DEFAULT_ROOM_PRICE
from data_builders.base.base_builder import unique_room_number
from data_builders.ui.base_ui_builder import BaseUiBuilder
from pages.models.room_form_model import Amenity, RoomForm, RoomType


class RoomBuilderUi(BaseUiBuilder[RoomForm]):
    """
    Build a room as the values typed into a room form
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

    @classmethod
    def from_room(cls, room: CreateRoomRequest | RoomResponse) -> Self:
        """
        Return a builder that holds the values of this room, its number included
        """

        return (
            cls()
            .with_number(room.number)
            .with_type(RoomType(room.type))
            .with_price(room.price)
            .with_accessible(room.accessible)
            .with_description(room.description)
            .with_max_guests(room.max_guests)
            .with_amenities(*(Amenity(amenity) for amenity in room.amenities))
            .with_availability(room.available_from or "", room.available_to or "")
        )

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

    def build(self) -> RoomForm:
        """
        Return the room as the values typed into a room form
        """

        return RoomForm(
            number=self._number,
            type=self._type,
            price=str(self._price),
            accessible=self._accessible,
            description=self._description,
            max_guests=str(self._max_guests),
            amenities=tuple(self._amenities),
            available_from=self._available_from,
            available_to=self._available_to,
        )
