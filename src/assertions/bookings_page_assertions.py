"""Reusable assertions for the bookings page."""

from urllib.parse import urljoin

from playwright.sync_api import expect

from assertions.header_assertions import PrivateHeaderAssertions
from config import settings
from pages.private.bookings_page import BookingsPage


class BookingsPageAssertions:
    """
    Checks on the bookings page
    """

    def __init__(self, bookings_page: BookingsPage) -> None:
        self.bookings_page: BookingsPage = bookings_page

    def has_signed_in_user(self, username: str, role_label: str) -> None:
        """
        Check the "Bookings" heading, "Signed in as <username> (<role>)" and the address
        """

        # the heading goes first: the URL check alone passes at once while the page is still /login
        expect(self.bookings_page.heading).to_be_visible()
        PrivateHeaderAssertions(self.bookings_page.header).has_current_user(username, role_label)
        expect(self.bookings_page.page).to_have_url(urljoin(settings.base_url, BookingsPage.PATH))
