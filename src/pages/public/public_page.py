"""Base class of the public pages (/, /about, /contact, /login)."""

from urllib.parse import urljoin

from playwright.sync_api import Locator, Page

from api.constants.endpoints import Endpoints
from config import settings
from pages.base_page import BasePage
from pages.components.header import PublicHeader


class PublicPage(BasePage):
    """
    A page open to everyone, with the public header
    """

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.header: PublicHeader = PublicHeader(page.get_by_role("banner"))
        self.heading: Locator = page.get_by_role("heading", level=1)
        # the theme switcher sets its data-theme attribute on the <html> element
        self.page_root: Locator = page.locator("html")

    # actions

    def open(self) -> None:
        """
        Open the page and wait until the header has asked the server whether the user is signed in
        """

        # "Log out" is added after this answer, so a check for its absence needs the answer first
        with self.page.expect_response(urljoin(settings.base_url, Endpoints.ME)):
            super().open()

    def open_without_session_check(self) -> None:
        """
        Open the page without waiting for the sign-in check, which may never get an answer
        """

        # BasePage.open, not self.open: subclasses may add their own waits to it
        BasePage.open(self)
