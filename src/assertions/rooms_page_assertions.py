"""Reusable assertions for the rooms page, for every role."""

from playwright.sync_api import Locator, expect

from assertions.header_assertions import HeaderAssertions
from pages.models.room_model import RoomColumn, RoomRowModel
from pages.private.rooms_page import RoomsPage

# the header row plus one data row (the empty-state row or a single room)
HEADER_AND_ONE_ROW: int = 2


class RoomsPageAssertions:
    """
    Checks on the rooms page, grouped by area
    """

    def __init__(self, rooms_page: RoomsPage) -> None:
        self.rooms_page: RoomsPage = rooms_page

    def has_header(self) -> None:
        """
        Check the heading, the Home link, the theme toggle and the Log-out button
        """

        header: HeaderAssertions = HeaderAssertions(self.rooms_page.header)
        expect(self.rooms_page.heading).to_be_visible()
        header.has_home_link()
        header.has_theme_toggle()
        header.has_logout_button()

    def has_no_room_row(self, number: str) -> None:
        """
        Check that the table has no row with this room number
        """

        expect(self.rooms_page.get_row(number)).to_have_count(0)

    def has_empty_table(self) -> None:
        """
        Check that the table holds only the header row and the "No rooms yet" row
        """

        expect(self.rooms_page.empty_cell).to_be_visible()
        expect(self.rooms_page.rows).to_have_count(HEADER_AND_ONE_ROW)

    def has_status(self, text: str) -> None:
        """
        Check the page-level status message
        """

        expect(self.rooms_page.status).to_have_text(text)

    def has_error(self, text: str) -> None:
        """
        Check the page-level error message
        """

        expect(self.rooms_page.error).to_have_text(text)

    def has_no_messages(self) -> None:
        """
        Check that neither an error nor a status message is shown
        """

        expect(self.rooms_page.error).to_be_empty()
        expect(self.rooms_page.status).to_be_empty()

    def is_ready(self) -> None:
        """
        Check the title, header and table, and wait until the page knows who is signed in
        """

        expect(self.rooms_page.page).to_have_title("Hotel app - Rooms")
        self.has_header()
        expect(self.rooms_page.table).to_be_visible()
        # both appear only after the server has answered, so later "hidden" checks mean something
        expect(self.rooms_page.header.current_user).to_be_visible()
        expect(self.rooms_page.body_rows.first).to_be_visible()

    def _has_row_model(self, expected: RoomRowModel) -> None:
        """
        Wait for the editable table values before reading the row once
        """

        row: Locator = self.rooms_page.get_row(expected.number)
        expect(row).to_have_count(1)
        # The old row can still be shown while the table reloads after a save.
        expected_cells: tuple[tuple[RoomColumn, str], ...] = (
            (RoomColumn.TYPE, expected.type),
            (RoomColumn.PRICE, expected.price),
            (RoomColumn.ACCESSIBLE, expected.accessible.value),
            (RoomColumn.MAX_GUESTS, expected.max_guests),
            (RoomColumn.AMENITIES, expected.amenities),
        )
        for column, text in expected_cells:
            cell: Locator = self.rooms_page.get_room_cell(expected.number, column)
            expect(cell, f"Room {expected.number}: {column.value}").to_have_text(text)
        actual: RoomRowModel = self.rooms_page.get_row_model(expected.number)
        assert actual == expected, f"Expected room row {expected!r}, got {actual!r}"
