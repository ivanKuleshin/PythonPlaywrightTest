"""Reusable assertions for the rooms page as an admin sees it."""

from playwright.sync_api import expect

from assertions.room_form_assertions import RoomFormAssertions
from assertions.rooms_page_assertions import RoomsPageAssertions
from pages.components.room_form import RoomFormFields
from pages.models.room_form_model import Amenity, RoomForm
from pages.models.room_model import RoomRowModel
from pages.private.admin_rooms_page import AdminRoomsPage

TABLE_HEADERS: list[str] = [
    "Number",
    "Type",
    "Price",
    "Accessible",
    "Max guests",
    "Amenities",
    "Actions",
]

# the Max guests default, copied from hotel_app/README.md
DEFAULT_MAX_GUESTS: str = "2"


class AdminRoomsPageAssertions(RoomsPageAssertions):
    """
    Checks on the admin view of the rooms page
    """

    def __init__(self, rooms_page: AdminRoomsPage) -> None:
        super().__init__(rooms_page)
        self.rooms_page: AdminRoomsPage = rooms_page

    def is_ready(self) -> None:
        """
        Check that the page is ready and shows the admin view
        """

        super().is_ready()
        self.has_admin_view()

    def has_admin_view(self) -> None:
        """
        Check what only an admin sees: the add form and a table with the Actions column
        """

        expect(self.rooms_page.form.root).to_be_visible()
        expect(self.rooms_page.form.number_input).to_be_editable()
        expect(self.rooms_page.add_button).to_be_visible()
        expect(self.rooms_page.add_button).to_be_enabled()
        expect(self.rooms_page.date_filter.filter_button).to_be_enabled()
        expect(self.rooms_page.table_headers).to_have_text(TABLE_HEADERS)

    def has_empty_form(self) -> None:
        """
        Check that the add-room form is usable and holds its default values
        """

        rooms_page: AdminRoomsPage = self.rooms_page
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

        expect(form.available_from_input).to_be_editable()
        expect(form.available_to_input).to_be_editable()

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
