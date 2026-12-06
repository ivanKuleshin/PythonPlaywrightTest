"""Typed data read from the Hotel app pages."""

from dataclasses import dataclass
from enum import StrEnum


class Accessible(StrEnum):
    """
    The values of the Accessible column
    """

    YES = "Yes"
    NO = "No"


@dataclass(frozen=True)
class RoomRowModel:
    """
    One row of the rooms table, one field per column
    """

    number: str
    type: str
    price: str
    accessible: Accessible

    # the text of the Actions cell, which holds the "Delete" button
    actions: str

    @classmethod
    def from_cells(cls, cells: list[str]) -> RoomRowModel:
        """
        Build a row from the cell texts, for example ["R-1", "Suite", "$150", "Yes", "Delete"]
        """

        number, room_type, price, accessible, actions = cells
        return cls(
            number=number,
            type=room_type,
            price=price,
            accessible=Accessible(accessible),
            actions=actions,
        )
