"""Page object for the rooms page as an admin sees it."""

from playwright.sync_api import Dialog, Locator, Page, Response

from api.constants.endpoints import Endpoints
from pages.components.edit_room_dialog import EditRoomDialog
from pages.models.room_form_model import RoomForm
from pages.private.rooms_page import RoomsPage


class AdminRoomsPage(RoomsPage):
    """
    The rooms page with the "Add room" form and the Edit and Delete actions
    """

    def __init__(self, page: Page) -> None:
        super().__init__(page)

        self.edit_dialog: EditRoomDialog = EditRoomDialog(page)

    # actions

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

    # '*' makes every parameter after it keyword-only
    def delete_room(self, number: str, *, accept: bool = True, expected_status: int = 204) -> str:
        """
        Click "Delete", answer the confirm and return its text; wait for the expected HTTP status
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
        # wait for the exact server result, so status and UI changes cannot get out of sync
        with self.page.expect_response(
            lambda response: (
                self._is_delete_room_response(response) and response.status == expected_status
            )
        ):
            self.get_delete_button(number).click()
        return messages[0]

    # getters

    def get_edit_button(self, number: str) -> Locator:
        """
        Return the "Edit" button in the row of the room with this number
        """

        return self.get_row(number).get_by_role("button", name="Edit")

    def get_delete_button(self, number: str) -> Locator:
        """
        Return the "Delete" button in the row of the room with this number
        """

        return self.get_row(number).get_by_role("button", name="Delete")

    @staticmethod
    def _is_delete_room_response(response: Response) -> bool:
        return response.request.method == "DELETE" and Endpoints.ROOMS in response.url
