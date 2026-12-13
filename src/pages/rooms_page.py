"""Page object for the Hotel app rooms page (/admin/rooms)."""

from playwright.sync_api import Locator, Page

from pages.login_page import LoginPage
from pages.models.room_model import RoomRowModel


class RoomsPage:
    """
    The rooms page: header actions, the "Add room" form and the rooms table
    """

    PATH: str = "/admin/rooms"

    def __init__(self, page: Page) -> None:
        self.page: Page = page

        # header
        self.heading: Locator = page.get_by_role("heading", name="Rooms")
        self.theme_toggle: Locator = page.get_by_role("button", name="Theme")
        self.home_link: Locator = page.get_by_role("link", name="Home")
        self.logout_button: Locator = page.get_by_role("button", name="Log out")

        # add-room form
        self.number_input: Locator = page.get_by_label("Number")
        self.type_select: Locator = page.get_by_label("Type")
        self.price_input: Locator = page.get_by_label("Price")
        self.accessible_checkbox: Locator = page.get_by_label("Accessible")
        self.description_input: Locator = page.get_by_label("Description")
        self.max_guests_input: Locator = page.get_by_label("Max guests")
        self.amenities_group: Locator = page.get_by_role("group", name="Amenities")
        self.amenity_checkboxes: Locator = self.amenities_group.get_by_role("checkbox")
        self.add_button: Locator = page.get_by_role("button", name="Add room")
        self.error: Locator = page.get_by_role("alert")
        self.status: Locator = page.get_by_role("status")

        # reservation table
        self.table: Locator = page.get_by_role("table")

    # actions

    def open(self, query: str = "") -> None:
        """
        Open the rooms page, with an optional query string such as "x=1"
        """

        self.page.goto(f"{self.PATH}?{query}" if query else self.PATH)

    def add_room(
        self, number: str, room_type: str, price: int | str, *, accessible: bool = False
    ) -> None:
        """
        Fill in the add-room form and submit it
        """

        self.number_input.fill(number)
        self.type_select.select_option(room_type)
        self.price_input.fill(str(price))
        self.accessible_checkbox.set_checked(accessible)
        self.add_button.click()

    def delete_room(self, number: str) -> None:
        """
        Click "Delete" in the row of the room with this number
        """

        self.get_delete_button(number).click()

    def open_home(self) -> None:
        """
        Click the "Home" link in the header
        """

        self.home_link.click()

    def logout(self) -> None:
        """
        Click "Log out" and wait until the sign-in page is open
        """

        self.logout_button.click()
        self.page.wait_for_url(f"**{LoginPage.PATH}")

    # getters

    def get_row(self, number: str) -> Locator:
        """
        Return the table row of the room with this number (matches nothing if absent)
        """

        return self.table.get_by_role("row").filter(
            has=self.page.get_by_role("cell", name=number, exact=True)
        )

    def get_amenity_checkbox(self, amenity: str) -> Locator:
        """
        Return the checkbox of this amenity in the add-room form
        """

        return self.amenities_group.get_by_role("checkbox", name=amenity, exact=True)

    def get_delete_button(self, number: str) -> Locator:
        """
        Return the "Delete" button in the row of the room with this number
        """

        return self.get_row(number).get_by_role("button", name="Delete")

    def get_row_model(self, number: str) -> RoomRowModel:
        """
        Return the room with this number as shown in the table (does not wait for the row)
        """

        return self._to_model(self._get_table_headers(), self.get_row(number))

    def get_all_row_models(self) -> list[RoomRowModel]:
        """
        Return all rows of the table as shown now (does not wait)
        """

        headers: list[str] = self._get_table_headers()
        data_rows: Locator = self.table.get_by_role("row").filter(has=self.page.get_by_role("cell"))
        return [self._to_model(headers, row) for row in data_rows.all()]

    def _get_table_headers(self) -> list[str]:
        return self.table.get_by_role("columnheader").all_inner_texts()

    @staticmethod
    def _to_model(headers: list[str], row: Locator) -> RoomRowModel:
        # map cells to columns by header text, so the column order does not matter
        cells: list[str] = row.get_by_role("cell").all_inner_texts()
        return RoomRowModel.from_dict(dict(zip(headers, cells, strict=True)))
