"""Public room details page."""

from playwright.sync_api import Locator, Page, Response

from pages.public.public_page import PublicPage


class RoomDetailsPage(PublicPage):
    """
    The public details page for a room, opened by its number
    """

    PATH: str = "/rooms"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.guest_input: Locator = page.get_by_label("Guest name")
        self.checkin_input: Locator = page.get_by_label("Check-in")
        self.checkout_input: Locator = page.get_by_label("Check-out")
        self.book_button: Locator = page.get_by_role("button", name="Book now")
        # CSS: #error
        self.error: Locator = page.locator("//p[@id='error']")

    # actions

    def open_room(self, number: str, query: str = "") -> Response | None:
        """
        Open the room details page, with an optional query string such as "checkin=2030-01-10"
        """

        suffix: str = f"?{query}" if query else ""
        return self.page.goto(f"{self.PATH}/{number}{suffix}")

    def book(self, guest: str, checkin: str, checkout: str) -> None:
        """
        Fill in the "Book this room" form and click "Book now"
        """

        self.fill_booking(guest, checkin, checkout)
        self.book_button.click()

    def fill_booking(self, guest: str, checkin: str, checkout: str) -> None:
        """
        Fill in the "Book this room" form without sending it
        """

        self.guest_input.fill(guest)
        self.checkin_input.fill(checkin)
        self.checkout_input.fill(checkout)
