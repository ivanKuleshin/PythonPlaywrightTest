"""Edit booking dialog component."""

from playwright.sync_api import Locator, Page


class EditBookingDialog:
    """
    The modal "Edit booking" dialog. It exists only while open, so its locators match nothing
    before.
    """

    def __init__(self, page: Page) -> None:
        self.root: Locator = page.get_by_role("dialog", name="Edit booking")
        self.room_select: Locator = self.root.get_by_label("Room")
        self.guest_input: Locator = self.root.get_by_label("Guest name")
        self.checkin_input: Locator = self.root.get_by_label("Check-in")
        self.checkout_input: Locator = self.root.get_by_label("Check-out")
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
