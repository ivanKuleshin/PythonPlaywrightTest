"""Reusable assertions for the rooms page."""

from playwright.sync_api import expect

from assertions.header_assertions import HeaderAssertions
from assertions.room_form_assertions import RoomFormAssertions
from pages.components.room_form import RoomFormFields
from pages.models.room_form_model import Amenity, RoomForm
from pages.models.room_model import RoomRowModel
from pages.private.rooms_page import RoomsPage

TABLE_HEADERS: list[str] = [
    "Number",
    "Type",
    "Price",
    "Accessible",
    "Max guests",
    "Amenities",
    "Actions",
]

READ_ONLY_TABLE_HEADERS: list[str] = TABLE_HEADERS[:-1]

# the Max guests default, copied from hotel_app/README.md
DEFAULT_MAX_GUESTS: str = "2"


class RoomsPageAssertions:
    """
    Checks on the rooms page, grouped by area
    """

    def __init__(self, rooms_page: RoomsPage) -> None:
        self.rooms_page: RoomsPage = rooms_page

    def has_header(self) -> None:
        """
        Check the heading, the Home link, the theme toggle and the Log out button
        """

        header: HeaderAssertions = HeaderAssertions(self.rooms_page.header)
        expect(self.rooms_page.heading).to_be_visible()
        header.has_home_link()
        header.has_theme_toggle()
        header.has_logout_button()

    def has_empty_form(self) -> None:
        """
        Check that the add-room form is usable and holds its default values
        """

        rooms_page: RoomsPage = self.rooms_page
        form: RoomFormFields = rooms_page.form
        expect(form.number_input).to_be_visible()
        expect(form.number_input).to_be_editable()
        expect(form.type_select).to_be_visible()
        expect(form.type_select).to_be_enabled()
        expect(form.price_input).to_be_visible()
        expect(form.price_input).to_be_editable()
        expect(form.accessible_checkbox).to_be_visible()
        expect(form.accessible_checkbox).to_be_enabled()
        expect(form.description_input).to_be_visible()
        expect(form.description_input).to_be_editable()
        expect(form.max_guests_input).to_be_visible()
        expect(form.max_guests_input).to_be_editable()

        # exactly these amenities, all enabled
        expect(form.amenity_checkboxes).to_have_count(len(Amenity))
        for amenity in Amenity:
            expect(form.get_amenity_checkbox(amenity)).to_be_visible()
            expect(form.get_amenity_checkbox(amenity)).to_be_enabled()

        expect(rooms_page.add_button).to_be_visible()
        expect(rooms_page.add_button).to_be_enabled()
        RoomFormAssertions(form).has_values(RoomForm(number="", max_guests=DEFAULT_MAX_GUESTS))

    def has_room_row(self, room: RoomRowModel) -> None:
        """
        Check that the table row of the room shows these values, with Edit and Delete buttons
        """

        expect(self.rooms_page.get_row_cells(room.number)).to_have_count(len(TABLE_HEADERS))
        expect(self.rooms_page.get_edit_button(room.number)).to_be_visible()
        expect(self.rooms_page.get_delete_button(room.number)).to_be_visible()

        self._has_row_model(room)

    def has_read_only_room_row(self, room: RoomRowModel) -> None:
        """
        Check that the table row of the room shows these values and has no Actions cell
        """

        expect(self.rooms_page.get_row_cells(room.number)).to_have_count(
            len(READ_ONLY_TABLE_HEADERS)
        )
        self._has_row_model(room)

    def has_no_room_row(self, number: str) -> None:
        """
        Check that the table has no row with this room number
        """

        expect(self.rooms_page.get_row(number)).to_have_count(0)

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

    def has_read_only_view(self) -> None:
        """
        Check what a receptionist sees: no add form, a table without the Actions column
        """

        expect(self.rooms_page.form.root).to_be_hidden()
        expect(self.rooms_page.add_button).to_be_hidden()
        expect(self.rooms_page.table_headers).to_have_text(READ_ONLY_TABLE_HEADERS)

    def _has_row_model(self, expected: RoomRowModel) -> None:
        expect(self.rooms_page.get_row(expected.number)).to_have_count(1)
        actual: RoomRowModel = self.rooms_page.get_row_model(expected.number)
        assert actual == expected, f"Expected room row {expected!r}, got {actual!r}"

    def has_no_messages(self) -> None:
        """
        Check that neither an error nor a status message is shown
        """

        expect(self.rooms_page.error).to_be_empty()
        expect(self.rooms_page.status).to_be_empty()

    def has_table(self) -> None:
        """
        Check that the table is visible and has all its column headers
        """

        expect(self.rooms_page.table).to_be_visible()
        expect(self.rooms_page.table_headers).to_have_text(TABLE_HEADERS)

    def is_ready(self) -> None:
        """
        Check the title and the main elements that every test on this page relies on
        """

        expect(self.rooms_page.page).to_have_title("Hotel app - Rooms")
        self.has_header()
        self.has_table()
