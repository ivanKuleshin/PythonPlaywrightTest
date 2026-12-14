"""Edit room dialog component."""

from playwright.sync_api import Locator, Page

from pages.components.room_form import RoomFormFields


class EditRoomDialog(RoomFormFields):
    """
    The modal "Edit room" dialog. It exists only while open, so its locators match nothing before.
    """

    def __init__(self, page: Page) -> None:
        super().__init__(page.get_by_role("dialog", name="Edit room"))
        self.save_button: Locator = self.root.get_by_role("button", name="Save")
        self.cancel_button: Locator = self.root.get_by_role("button", name="Cancel")
        self.error: Locator = self.root.get_by_role("alert")

    # actions

    def save(self) -> None:
        """
        Click "Save"
        """

        self.save_button.click()

    def cancel(self) -> None:
        """
        Click "Cancel"
        """

        self.cancel_button.click()
