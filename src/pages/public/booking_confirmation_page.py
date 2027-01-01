"""Page object for the booking confirmation page (/booking/<reference>)."""

from playwright.sync_api import Dialog, Locator, Page

from pages.public.public_page import PublicPage


class BookingConfirmationPage(PublicPage):
    """
    The page a guest sees after booking a room
    """

    PATH: str = "/booking"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        # CSS: #reference
        self.reference: Locator = page.locator("//strong[@id='reference']")
        self.guest: Locator = self._get_value("Guest")
        self.room: Locator = self._get_value("Room")
        self.checkin: Locator = self._get_value("Check-in")
        self.checkout: Locator = self._get_value("Check-out")
        self.nights: Locator = self._get_value("Nights")
        self.total: Locator = self._get_value("Total")
        self.copy_button: Locator = page.get_by_role("button", name="Copy reference")
        self.status: Locator = page.get_by_role("status")
        self.error: Locator = page.get_by_role("alert")
        self.cancel_button: Locator = page.get_by_role("button", name="Cancel booking")
        self.cancellation_ended: Locator = page.get_by_text("Free cancellation has ended.")

    # actions

    def stub_clipboard(self) -> None:
        """
        Replace the browser clipboard with one that only remembers the text written to it.

        Call before opening the page. Real clipboard access needs a permission that only some
        browsers can grant, so the text is read back with `get_copied_text`.
        """

        self.page.add_init_script(
            "Object.defineProperty(navigator, 'clipboard', {configurable: true, value: "
            "{writeText: async (text) => { window.copiedText = text; }}});"
        )

    def open_booking(self, reference: str) -> None:
        """
        Open the confirmation page of this booking reference
        """

        self.page.goto(f"{self.PATH}/{reference}")

    def cancel_booking(self, *, accept: bool = True) -> str:
        """
        Click "Cancel booking", answer the confirm and return its text
        """

        messages: list[str] = []

        def answer(dialog: Dialog) -> None:
            messages.append(dialog.message)
            if accept:
                dialog.accept()
            else:
                dialog.dismiss()

        self.page.once("dialog", answer)
        self.cancel_button.click()
        return messages[0]

    # getters

    def get_copied_text(self) -> str:
        """
        Return the text written to the stubbed clipboard (empty before "Copy reference")
        """

        copied: str | None = self.page.evaluate("window.copiedText")
        return copied or ""

    def _get_value(self, term: str) -> Locator:
        # the value of a <dl> entry: the <dd> after the <dt> with this text
        return (
            self.page.get_by_role("term")
            .filter(has_text=term)
            .locator("xpath=following-sibling::*[1]")
        )
