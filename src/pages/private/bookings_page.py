"""Page object for the Hotel app bookings page (/admin/bookings)."""

from playwright.sync_api import Dialog, Locator, Page

from pages.components.edit_booking_dialog import EditBookingDialog
from pages.models.booking_form_model import BookingForm
from pages.private.private_page import PrivatePage


class BookingsPage(PrivatePage):
    """
    The bookings page of the staff area
    """

    PATH: str = "/admin/bookings"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading: Locator = page.get_by_role("heading", name="Bookings")

        # CSS: #booking-form. The Edit dialog repeats these labels, so the form scopes them.
        self.form: Locator = page.locator("//form[@id='booking-form']")
        self.room_select: Locator = self.form.get_by_label("Room")
        self.guest_input: Locator = self.form.get_by_label("Guest name")
        self.checkin_input: Locator = self.form.get_by_label("Check-in")
        self.checkout_input: Locator = self.form.get_by_label("Check-out")
        self.add_button: Locator = self.form.get_by_role("button", name="Add booking")
        # CSS: #error
        self.error: Locator = page.locator("//p[@id='error']")
        self.status: Locator = page.get_by_role("status")
        self.table: Locator = page.get_by_role("table")
        self.filter_select: Locator = page.get_by_label("Filter by room")
        self.edit_dialog: EditBookingDialog = EditBookingDialog(page)

    # actions

    def add_booking(self, booking: BookingForm) -> None:
        """
        Fill in the "Add booking" form and submit it
        """

        self.fill_booking(booking)
        self.add_button.click()

    def fill_booking(self, booking: BookingForm) -> None:
        """
        Fill in the "Add booking" form without sending it
        """

        self.room_select.select_option(label=booking.room)
        self.guest_input.fill(booking.guest)
        self.checkin_input.fill(booking.checkin)
        self.checkout_input.fill(booking.checkout)

    def filter_by_room(self, room_label: str) -> None:
        """
        Pick a room in "Filter by room" ("All rooms" shows every booking)
        """

        self.filter_select.select_option(label=room_label)

    def open_editor(self, guest: str) -> None:
        """
        Click "Edit" in the guest's row
        """

        self.get_row(guest).get_by_role("button", name="Edit").click()

    def cancel_booking(self, guest: str, *, accept: bool = True) -> str:
        """
        Click "Cancel booking" in the guest's row, answer the confirm and return its text
        """

        return self._click_and_answer(guest, "Cancel booking", accept=accept)

    def delete_booking(self, guest: str) -> str:
        """
        Click "Delete" in a cancelled booking's row, accept the confirm and return its text
        """

        return self._click_and_answer(guest, "Delete", accept=True)

    # getters

    def get_row(self, guest: str) -> Locator:
        """
        Return the table row of the guest (matches nothing if absent)
        """

        return self.table.get_by_role("row").filter(
            has=self.page.get_by_role("cell", name=guest, exact=True)
        )

    def get_row_cells(self, guest: str) -> Locator:
        """
        Return the cells in the guest's row
        """

        return self.get_row(guest).get_by_role("cell")

    def _click_and_answer(self, guest: str, button: str, *, accept: bool) -> str:
        messages: list[str] = []

        def answer(dialog: Dialog) -> None:
            messages.append(dialog.message)
            if accept:
                dialog.accept()
            else:
                dialog.dismiss()

        self.page.once("dialog", answer)
        self.get_row(guest).get_by_role("button", name=button).click()
        return messages[0]
