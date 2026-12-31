"""The values of a room form (the add form or the Edit dialog), as typed on the page."""

from dataclasses import dataclass
from enum import StrEnum

from pages.models.base_model import BaseUiModel


class RoomType(StrEnum):
    """
    The room types
    """

    SINGLE = "Single"
    DOUBLE = "Double"
    TWIN = "Twin"
    FAMILY = "Family"
    SUITE = "Suite"


class Amenity(StrEnum):
    """
    The amenities, in the order the app returns them
    """

    WIFI = "Wi-Fi"
    TV = "TV"
    BALCONY = "Balcony"
    MINIBAR = "Minibar"
    SEA_VIEW = "Sea view"


@dataclass(frozen=True)
class RoomForm(BaseUiModel):
    """
    Every field is text or a flag, so a test can also type a wrong value such as an empty price
    """

    number: str
    type: str = RoomType.DOUBLE
    price: str = ""
    accessible: bool = False
    description: str = ""
    max_guests: str = "2"
    amenities: tuple[str, ...] = ()
    # "YYYY-MM-DD", or empty for no limit
    available_from: str = ""
    available_to: str = ""
