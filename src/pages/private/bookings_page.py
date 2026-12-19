"""Page object for the Hotel app bookings page (/admin/bookings)."""

from playwright.sync_api import Locator, Page

from pages.private.private_page import PrivatePage


class BookingsPage(PrivatePage):
    """
    The bookings page of the staff area
    """

    PATH: str = "/admin/bookings"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading: Locator = page.get_by_role("heading", name="Bookings")
