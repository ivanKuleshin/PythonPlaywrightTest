"""Header components: the part of the page shared by all public pages or all staff pages."""

from urllib.parse import urljoin

from playwright.sync_api import Locator

from api.constants.endpoints import Endpoints
from config import settings

LOGIN_PATH: str = "/login"


class Header:
    """
    What both headers have: the theme toggle and the "Log out" button
    """

    def __init__(self, root: Locator) -> None:
        self.root: Locator = root
        self.theme_toggle: Locator = root.get_by_role("button", name="Theme")
        self.logout_button: Locator = root.get_by_role("button", name="Log out")


class PublicHeader(Header):
    """
    The header of the public pages: "Sign-in" when signed out, "Rooms" and "Log out" when signed in
    """

    def __init__(self, root: Locator) -> None:
        super().__init__(root)
        self.sign_in_link: Locator = root.get_by_role("link", name="Sign-in")
        self.rooms_link: Locator = root.get_by_role("link", name="Rooms")

    # actions

    def logout(self) -> None:
        """
        Click "Log out" and wait until the server has answered the logout request

        A public page stays open; only its header changes.
        """

        with self.root.page.expect_response(urljoin(settings.base_url, Endpoints.LOGOUT)):
            self.logout_button.click()


class PrivateHeader(Header):
    """
    The header of the staff pages: the "Home" link and "Log out"
    """

    def __init__(self, root: Locator) -> None:
        super().__init__(root)
        self.home_link: Locator = root.get_by_role("link", name="Home")

    # actions

    def open_home(self) -> None:
        """
        Click the "Home" link
        """

        self.home_link.click()

    def logout(self) -> None:
        """
        Click "Log out" and wait until the sign-in page is open
        """

        self.logout_button.click()
        self.root.page.wait_for_url(f"**{LOGIN_PATH}")
