"""Builder of valid rooms, for the API and for the room form."""

from typing import Self
from uuid import uuid4

from api.models.requests.room_request import RoomRequest
from api.models.responses.room_response import RoomResponse
from pages.models.room_form_model import Amenity, RoomForm, RoomType

_NUMBER_PREFIX: str = "R-"
_DEFAULT_PRICE: int = 100
_DEFAULT_MAX_GUESTS: int = 2


def unique_room_number(length: int = 8) -> str:
    """
    Return a room number that no other test uses (10 characters by default, the maximum)
    """

    return _NUMBER_PREFIX + uuid4().hex[:length]


class RoomBuilder:
    """
    Build a valid room; the number is made unique once per builder, so build() and
    build_form() of one builder describe the same room
    """

    def __init__(self) -> None:
        self._number: str = unique_room_number()
        self._type: RoomType = RoomType.DOUBLE
        self._price: int = _DEFAULT_PRICE
        self._accessible: bool = False
        self._description: str = ""
        self._max_guests: int = _DEFAULT_MAX_GUESTS
        self._amenities: list[Amenity] = []

    @classmethod
    def from_room(cls, room: RoomRequest | RoomResponse) -> Self:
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

    def build(self) -> RoomRequest:
        """
        Return the room as the body of POST /api/rooms
        """

        return RoomRequest(
            number=self._number,
            type=self._type,
            price=self._price,
            accessible=self._accessible,
            description=self._description,
            max_guests=self._max_guests,
            amenities=list(self._amenities),
        )

    def build_form(self) -> RoomForm:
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
        )
