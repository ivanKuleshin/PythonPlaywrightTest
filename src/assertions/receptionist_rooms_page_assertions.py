"""Reusable assertions for the rooms page as a receptionist sees it."""

from playwright.sync_api import expect

from assertions.admin_rooms_page_assertions import TABLE_HEADERS
from assertions.rooms_page_assertions import RoomsPageAssertions
from pages.models.room_model import RoomRowModel
from pages.private.receptionist_rooms_page import ReceptionistRoomsPage

READ_ONLY_TABLE_HEADERS: list[str] = TABLE_HEADERS[:-1]


class ReceptionistRoomsPageAssertions(RoomsPageAssertions):
    """
    Checks on the read-only view of the rooms page
    """

    def __init__(self, rooms_page: ReceptionistRoomsPage) -> None:
        super().__init__(rooms_page)

    def has_read_only_room_row(self, room: RoomRowModel) -> None:
        """
        Check that the table row of the room shows these values and has no Actions cell
        """

        expect(self.rooms_page.get_row_cells(room.number)).to_have_count(
            len(READ_ONLY_TABLE_HEADERS)
        )
        self._has_row_model(room)

    def has_read_only_view(self) -> None:
        """
        Check what a receptionist sees: no add form, a table without the Actions column
        """

        expect(self.rooms_page.form.root).to_be_hidden()
        expect(self.rooms_page.add_button).to_be_hidden()
        expect(self.rooms_page.table_headers).to_have_text(READ_ONLY_TABLE_HEADERS)
