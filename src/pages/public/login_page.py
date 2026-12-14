"""Page object for the Hotel app sign-in page (/login)."""

from urllib.parse import quote

from playwright.sync_api import Locator, Page

from config import settings
from pages.components.header import LOGIN_PATH
from pages.public.public_page import PublicPage


class LoginPage(PublicPage):
    """
    The sign-in form: username, password, "Sign in" button and the error message
    """

    PATH: str = LOGIN_PATH

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.username_input: Locator = page.get_by_label("Username")
        self.password_input: Locator = page.get_by_label("Password")
        self.sign_in_button: Locator = page.get_by_role("button", name="Sign in")
        self.error: Locator = page.get_by_role("alert")

    # actions

    def open(self, next_path: str | None = None) -> None:
        """
        Open the login page, with a `next` address in the query when one is given ("" means empty)
        """

        if next_path is None:
            self.page.goto(self.PATH)
        else:
            self.page.goto(f"{self.PATH}?next={quote(next_path, safe='')}")

    def login(
        self,
        username: str = settings.admin_username,
        password: str = settings.admin_password,
    ) -> None:
        """
        Fill in the form and submit it, as the admin when no credentials are given
        """

        self.username_input.fill(username)
        self.password_input.fill(password)
        self.sign_in_button.click()

    # getters

    def get_error_message(self) -> str:
        """
        Return the current error text ("" when there is none)
        """

        return self.error.inner_text()
