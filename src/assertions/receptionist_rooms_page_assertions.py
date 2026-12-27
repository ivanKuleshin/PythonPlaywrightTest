"""Reusable assertions for the rooms page as a receptionist sees it."""

from urllib.parse import urljoin

from playwright.sync_api import expect

from assertions.admin_rooms_page_assertions import TABLE_HEADERS
from assertions.header_assertions import PrivateHeaderAssertions
from assertions.rooms_page_assertions import RoomsPageAssertions
from config import settings
from pages.models.room_model import RoomRowModel
from pages.private.receptionist_rooms_page import ReceptionistRoomsPage

READ_ONLY_TABLE_HEADERS: list[str] = TABLE_HEADERS[:-1]


class ReceptionistRoomsPageAssertions(RoomsPageAssertions):
    """
    Checks on the read-only view of the rooms page
    """

    def __init__(self, rooms_page: ReceptionistRoomsPage) -> None:
        super().__init__(rooms_page)

    def has_signed_in_receptionist(self, username: str, role_label: str) -> None:
        """
        Check the rooms header, "Signed in as <username> (<role>)" and the rooms address
        """

        # the header goes first: the URL check alone passes at once while the page is still /login
        self.has_header()
        PrivateHeaderAssertions(self.rooms_page.header).has_current_user(username, role_label)
        expect(self.rooms_page.page).to_have_url(urljoin(settings.base_url, self.rooms_page.PATH))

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
        Check what a receptionist sees: no add form, a date filter, no Actions column
        """

        expect(self.rooms_page.form.root).to_be_hidden()
        expect(self.rooms_page.add_button).to_be_hidden()
        expect(self.rooms_page.date_filter.root).to_be_visible()
        expect(self.rooms_page.table_headers).to_have_text(READ_ONLY_TABLE_HEADERS)
