"""Reusable assertions for the rooms page."""

from playwright.sync_api import Locator, expect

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

# the amenities and the Max guests default, copied from hotel_app/README.md
AMENITIES: list[str] = ["Wi-Fi", "TV", "Balcony", "Minibar", "Sea view"]
DEFAULT_MAX_GUESTS: str = "2"


class RoomsPageAssertions:
    """
    Web-first checks on the rooms page, grouped by area
    """

    def __init__(self, rooms_page: RoomsPage) -> None:
        self.rooms_page: RoomsPage = rooms_page

    def has_header(self) -> None:
        """
        Check the heading, the Home link, the theme toggle and the Log out button
        """

        rooms_page: RoomsPage = self.rooms_page
        expect(rooms_page.heading).to_be_visible()
        expect(rooms_page.header.home_link).to_be_visible()
        expect(rooms_page.header.theme_toggle).to_be_visible()
        expect(rooms_page.header.theme_toggle).to_be_enabled()
        expect(rooms_page.header.logout_button).to_be_visible()
        expect(rooms_page.header.logout_button).to_be_enabled()

    def has_empty_form(self) -> None:
        """
        Check that the add-room form is usable and holds its default values
        """

        rooms_page: RoomsPage = self.rooms_page
        expect(rooms_page.number_input).to_be_visible()
        expect(rooms_page.number_input).to_be_editable()
        expect(rooms_page.number_input).to_have_value("")

        expect(rooms_page.type_select).to_be_visible()
        expect(rooms_page.type_select).to_be_enabled()
        expect(rooms_page.type_select).to_have_value("Double")

        expect(rooms_page.price_input).to_be_visible()
        expect(rooms_page.price_input).to_be_editable()
        expect(rooms_page.price_input).to_have_value("")

        expect(rooms_page.accessible_checkbox).to_be_visible()
        expect(rooms_page.accessible_checkbox).to_be_enabled()
        expect(rooms_page.accessible_checkbox).not_to_be_checked()

        expect(rooms_page.description_input).to_be_visible()
        expect(rooms_page.description_input).to_be_editable()
        expect(rooms_page.description_input).to_have_value("")

        expect(rooms_page.max_guests_input).to_be_visible()
        expect(rooms_page.max_guests_input).to_be_editable()
        expect(rooms_page.max_guests_input).to_have_value(DEFAULT_MAX_GUESTS)

        # exactly these amenities, none of them checked
        expect(rooms_page.amenity_checkboxes).to_have_count(len(AMENITIES))
        for amenity in AMENITIES:
            checkbox: Locator = rooms_page.get_amenity_checkbox(amenity)
            expect(checkbox).to_be_visible()
            expect(checkbox).to_be_enabled()
            expect(checkbox).not_to_be_checked()

        expect(rooms_page.add_button).to_be_visible()
        expect(rooms_page.add_button).to_be_enabled()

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
        expect(self.rooms_page.table.get_by_role("columnheader")).to_have_text(TABLE_HEADERS)

    def is_ready(self) -> None:
        """
        Check the title and the main elements that every test on this page relies on
        """

        expect(self.rooms_page.page).to_have_title("Hotel app - Rooms")
        self.has_header()
        self.has_table()
