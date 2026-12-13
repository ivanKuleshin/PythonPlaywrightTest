"""Page object for the shared header of the public pages (/, /about, /contact, /login)."""

from urllib.parse import urljoin

from playwright.sync_api import Locator, Page

from api.constants.endpoints import Endpoints
from config import settings

HOME_PATH: str = "/"
ABOUT_PATH: str = "/about"
CONTACT_PATH: str = "/contact"


class PublicPage:
    """
    A public page seen through its header: theme toggle, "Sign-in" (signed out),
    "Rooms" and "Log out" (signed in)
    """

    def __init__(self, page: Page, path: str) -> None:
        self.page: Page = page
        self.path: str = path
        self.theme_toggle: Locator = page.get_by_role("button", name="Theme")
        self.sign_in_link: Locator = page.get_by_role("link", name="Sign-in")
        self.rooms_link: Locator = page.get_by_role("link", name="Rooms")
        self.logout_button: Locator = page.get_by_role("button", name="Log out")

    # actions

    def open(self) -> None:
        """
        Open the page and wait until the header has asked the server whether the user is signed in
        """

        # "Log out" is added after this answer, so a check for its absence needs the answer first
        with self.page.expect_response(urljoin(settings.base_url, Endpoints.ME)):
            self.page.goto(self.path)

    def logout_if_signed_in(self) -> None:
        """
        Open the page and click "Log out" only when the server says the user is signed in
        """

        with self.page.expect_response(urljoin(settings.base_url, Endpoints.ME)) as response_info:
            self.page.goto(self.path)
        # the button is added after this answer, so the click waits for it
        if response_info.value.ok:
            self.logout()

    def logout(self) -> None:
        """
        Click "Log out" and wait until the server has answered the logout request

        A public page stays open; only its header changes.
        """

        with self.page.expect_response(urljoin(settings.base_url, Endpoints.LOGOUT)):
            self.logout_button.click()
