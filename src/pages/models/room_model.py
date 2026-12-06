"""Typed data read from the Hotel app pages."""

from dataclasses import dataclass
from enum import StrEnum


class RoomColumn(StrEnum):
    """
    The header texts of the rooms table
    """

    NUMBER = "Number"
    TYPE = "Type"
    PRICE = "Price"
    ACCESSIBLE = "Accessible"
    ACTIONS = "Actions"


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
    def from_dict(cls, row: dict[str, str]) -> RoomRowModel:
        """
        Build a row from the cell texts keyed by column header, in any column order
        """

        return cls(
            number=row[RoomColumn.NUMBER],
            type=row[RoomColumn.TYPE],
            price=row[RoomColumn.PRICE],
            accessible=Accessible(row[RoomColumn.ACCESSIBLE]),
            actions=row[RoomColumn.ACTIONS],
        )
