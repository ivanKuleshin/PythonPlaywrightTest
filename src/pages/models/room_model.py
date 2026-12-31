"""Typed data read from the Hotel app pages."""

from dataclasses import dataclass
from enum import StrEnum

from pages.models.base_model import BaseUiModel


class RoomColumn(StrEnum):
    """
    The header texts of the rooms table
    """

    NUMBER = "Number"
    TYPE = "Type"
    PRICE = "Price"
    ACCESSIBLE = "Accessible"
    MAX_GUESTS = "Max guests"
    AMENITIES = "Amenities"
    ACTIONS = "Actions"


class Accessible(StrEnum):
    """
    The values of the Accessible column
    """

    YES = "Yes"
    NO = "No"


@dataclass(frozen=True)
class RoomRowModel(BaseUiModel):
    """
    One row of the rooms table, one field per column
    """

    number: str
    type: str
    price: str
    accessible: Accessible
    max_guests: str
    amenities: str
    actions: str | None

    @classmethod
    def from_dict(cls, row: dict[str, str]) -> RoomRowModel:
        """
        Build a row from cell texts keyed by header; Actions is absent in the read-only view
        """

        return cls(
            number=row[RoomColumn.NUMBER],
            type=row[RoomColumn.TYPE],
            price=row[RoomColumn.PRICE],
            accessible=Accessible(row[RoomColumn.ACCESSIBLE]),
            max_guests=row[RoomColumn.MAX_GUESTS],
            amenities=row[RoomColumn.AMENITIES],
            actions=row.get(RoomColumn.ACTIONS),
        )
