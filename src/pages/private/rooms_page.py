"""Page object for the Hotel app rooms page (/admin/rooms)."""

from playwright.sync_api import Locator, Page, Response

from api.constants.endpoints import Endpoints
from pages.components.room_date_filter import RoomDateFilter
from pages.components.room_form import RoomFormFields
from pages.models.room_model import RoomColumn, RoomRowModel
from pages.private.private_page import PrivatePage


class RoomsPage(PrivatePage):
    """
    What every role sees on the rooms page: the heading and the rooms table.

    The form locators are here too, so a check can say that a receptionist does not see them.
    Use AdminRoomsPage or ReceptionistRoomsPage for checks that depend on the role.
    """

    PATH: str = "/admin/rooms"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

        self.heading: Locator = page.get_by_role("heading", name="Rooms")

        # CSS: #room-form. Scoped, because the Edit dialog repeats these labels.
        self.form: RoomFormFields = RoomFormFields(page.locator("//form[@id='room-form']"))
        self.add_button: Locator = self.form.root.get_by_role("button", name="Add room")
        # CSS: #error. The open Edit dialog has its own alert, so the role alone would match twice.
        self.error: Locator = page.locator("//p[@id='error']")
        self.status: Locator = page.get_by_role("status")

        self.date_filter: RoomDateFilter = RoomDateFilter(
            page.get_by_role("form", name="Filter by date")
        )

        # rooms table
        self.table: Locator = page.get_by_role("table")
        self.table_headers: Locator = self.table.get_by_role("columnheader")
        self.empty_cell: Locator = self.table.get_by_role("cell", name="No rooms yet", exact=True)
        self.unavailable_cell: Locator = self.table.get_by_role(
            "cell", name="No rooms available for these dates", exact=True
        )
        self.rows: Locator = self.table.get_by_role("row")
        # rows with cells, so not the header row; drawn only after the page knows the role
        self.body_rows: Locator = self.rows.filter(has=page.get_by_role("cell"))

    # actions

    def open(self, query: str = "") -> None:
        """
        Open the rooms page, with an optional query string such as "x=1"
        """

        self.page.goto(f"{self.PATH}?{query}" if query else self.PATH)

    def filter_by_dates(self, checkin: str, checkout: str) -> None:
        """
        Fill in the date filter, click "Filter" and wait for the availability response
        """

        self.date_filter.fill(checkin, checkout)
        with self.page.expect_response(self._is_availability_response):
            self.date_filter.filter_button.click()

    def show_all_rooms(self) -> None:
        """
        Click "Show all" to remove the date filter
        """

        self.date_filter.show_all_button.click()

    # getters

    def get_row(self, number: str) -> Locator:
        """
        Return the table row of the room with this number (matches nothing if absent)
        """

        return self.table.get_by_role("row").filter(
            has=self.page.get_by_role("cell", name=number, exact=True)
        )

    def get_row_cells(self, number: str) -> Locator:
        """
        Return the cells in the row of the room with this number
        """

        return self.get_row(number).get_by_role("cell")

    def get_room_cell(self, number: str, column: RoomColumn) -> Locator:
        """
        Return the cell for this room and column, using the displayed header order
        """

        column_index: int = self._get_table_headers().index(column.value)
        return self.get_row_cells(number).nth(column_index)

    def get_row_model(self, number: str) -> RoomRowModel:
        """
        Return the room with this number as shown in the table (does not wait for the row)
        """

        return self._to_model(self._get_table_headers(), self.get_row(number))

    def get_all_row_models(self) -> list[RoomRowModel]:
        """
        Return all rows of the table as shown now (does not wait)
        """

        if self.empty_cell.is_visible():
            return []

        headers: list[str] = self._get_table_headers()
        return [self._to_model(headers, row) for row in self.body_rows.all()]

    def _get_table_headers(self) -> list[str]:
        return self.table_headers.all_inner_texts()

    @staticmethod
    def _is_availability_response(response: Response) -> bool:
        return Endpoints.AVAILABILITY in response.url and response.request.method == "GET"

    @staticmethod
    def _to_model(headers: list[str], row: Locator) -> RoomRowModel:
        # map cells to columns by header text, so the column order does not matter
        cells: list[str] = row.get_by_role("cell").all_inner_texts()
        return RoomRowModel.from_dict(dict(zip(headers, cells, strict=True)))
