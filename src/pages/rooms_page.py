"""Page object for the Hotel app rooms page (/admin/rooms)."""

from playwright.sync_api import Locator, Page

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
        self.logout_button: Locator = page.get_by_role("button", name="Log out")

        # add-room form
        self.number_input: Locator = page.get_by_label("Number")
        self.type_select: Locator = page.get_by_label("Type")
        self.price_input: Locator = page.get_by_label("Price")
        self.accessible_checkbox: Locator = page.get_by_label("Accessible")
        self.add_button: Locator = page.get_by_role("button", name="Add room")
        self.error: Locator = page.get_by_role("alert")
        self.status: Locator = page.get_by_role("status")

        # reservation table
        self.table: Locator = page.get_by_role("table")

    def open(self) -> None:
        """
        Open the rooms page
        """

        self.page.goto(self.PATH)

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

    def get_row(self, number: str) -> Locator:
        """
        Return the table row of the room with this number (matches nothing if absent)
        """

        return self.table.get_by_role("row").filter(
            has=self.page.get_by_role("cell", name=number, exact=True)
        )

    def read_row(self, number: str) -> RoomRowModel:
        """
        Return the room with this number as shown in the table (does not wait for the row)
        """

        cells: list[str] = self.get_row(number).get_by_role("cell").all_inner_texts()
        return RoomRowModel.from_cells(cells)

    def read_rows(self) -> list[RoomRowModel]:
        """
        Return all rows of the table as shown now (does not wait)
        """

        data_rows: Locator = self.table.get_by_role("row").filter(has=self.page.get_by_role("cell"))
        return [
            RoomRowModel.from_cells(row.get_by_role("cell").all_inner_texts())
            for row in data_rows.all()
        ]

    def get_delete_button(self, number: str) -> Locator:
        """
        Return the "Delete" button in the row of the room with this number
        """

        return self.get_row(number).get_by_role("button", name="Delete")

    def delete_room(self, number: str) -> None:
        """
        Click "Delete" in the row of the room with this number
        """

        self.get_delete_button(number).click()

    def logout(self) -> None:
        """
        Click "Log out"
        """

        self.logout_button.click()
