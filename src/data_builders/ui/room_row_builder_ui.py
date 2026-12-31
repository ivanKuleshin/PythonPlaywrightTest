"""Builder of the expected rows of the rooms table."""

from typing import Self

from data_builders.ui.base_ui_builder import BaseUiBuilder
from pages.models.room_form_model import RoomForm
from pages.models.room_model import Accessible, RoomRowModel

_NO_AMENITIES: str = "—"
# The two buttons are adjacent; their spacing comes from CSS, not text.
_ACTIONS_TEXT: str = "EditDelete"


class RoomRowBuilderUi(BaseUiBuilder[RoomRowModel]):
    """
    Build the expected table row for values entered in a room form
    """

    def __init__(self, form: RoomForm) -> None:
        self._form: RoomForm = form
        self._read_only: bool = False

    def with_read_only(self) -> Self:
        """
        Expect the receptionist's table, which has no Actions column
        """

        self._read_only = True
        return self

    def build(self) -> RoomRowModel:
        """
        Return the expected row
        """

        form: RoomForm = self._form
        return RoomRowModel(
            number=form.number,
            type=form.type,
            price=f"${form.price}",
            accessible=Accessible.YES if form.accessible else Accessible.NO,
            max_guests=form.max_guests,
            amenities=", ".join(form.amenities) if form.amenities else _NO_AMENITIES,
            actions=None if self._read_only else _ACTIONS_TEXT,
        )
