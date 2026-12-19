"""Page object for the Hotel app rooms page (/admin/rooms)."""

from playwright.sync_api import Dialog, Locator, Page, Response

from api.constants.endpoints import Endpoints
from pages.components.edit_room_dialog import EditRoomDialog
from pages.components.room_form import RoomFormFields
from pages.models.room_form_model import RoomForm
from pages.models.room_model import RoomRowModel
from pages.private.private_page import PrivatePage


class RoomsPage(PrivatePage):
    """
    The rooms page: the heading, the "Add room" form and the rooms table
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
        self.edit_dialog: EditRoomDialog = EditRoomDialog(page)

        # rooms table
        self.table: Locator = page.get_by_role("table")
        self.table_headers: Locator = self.table.get_by_role("columnheader")
        self.empty_cell: Locator = self.table.get_by_role("cell", name="No rooms yet", exact=True)
        self.rows: Locator = self.table.get_by_role("row")

    # actions

    def open(self, query: str = "") -> None:
        """
        Open the rooms page, with an optional query string such as "x=1"
        """

        self.page.goto(f"{self.PATH}?{query}" if query else self.PATH)

    def add_room(self, form: RoomForm) -> None:
        """
        Fill in the add-room form and submit it
        """

        self.form.fill(form)
        self.add_button.click()

    def open_editor(self, number: str) -> None:
        """
        Click "Edit" in the row of the room with this number
        """

        self.get_edit_button(number).click()

    def edit_room(self, number: str, form: RoomForm) -> None:
        """
        Open the Edit dialog of the room, set every field to the form and click "Save"
        """

        self.open_editor(number)
        self.edit_dialog.fill(form)
        self.edit_dialog.save()

    def delete_room(self, number: str, *, accept: bool = True) -> str:
        """
        Click "Delete" in the row of the room, answer the browser confirm and return its text
        """

        messages: list[str] = []

        def answer(dialog: Dialog) -> None:
            messages.append(dialog.message)
            if accept:
                dialog.accept()
            else:
                dialog.dismiss()

        self.page.once("dialog", answer)
        if not accept:
            self.get_delete_button(number).click()
            return messages[0]
        # wait for the server's answer, so a following step cannot overtake the request
        with self.page.expect_response(self._is_delete_room_response):
            self.get_delete_button(number).click()
        return messages[0]

    # getters

    def get_row(self, number: str) -> Locator:
        """
        Return the table row of the room with this number (matches nothing if absent)
        """

        return self.table.get_by_role("row").filter(
            has=self.page.get_by_role("cell", name=number, exact=True)
        )

    def get_edit_button(self, number: str) -> Locator:
        """
        Return the "Edit" button in the row of the room with this number
        """

        return self.get_row(number).get_by_role("button", name="Edit")

    def get_row_cells(self, number: str) -> Locator:
        """
        Return the cells in the row of the room with this number
        """

        return self.get_row(number).get_by_role("cell")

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

    @staticmethod
    def _is_delete_room_response(response: Response) -> bool:
        return response.request.method == "DELETE" and Endpoints.ROOMS in response.url

    def _get_table_headers(self) -> list[str]:
        return self.table_headers.all_inner_texts()

    @staticmethod
    def _to_model(headers: list[str], row: Locator) -> RoomRowModel:
        # map cells to columns by header text, so the column order does not matter
        cells: list[str] = row.get_by_role("cell").all_inner_texts()
        return RoomRowModel.from_dict(dict(zip(headers, cells, strict=True)))
