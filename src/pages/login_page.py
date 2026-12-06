"""Page object for the Hotel app sign-in page (/login)."""

from playwright.sync_api import Locator, Page


class LoginPage:
    """
    The sign-in form: username, password, "Sign in" button and the error message
    """

    PATH: str = "/login"

    def __init__(self, page: Page) -> None:
        self.page: Page = page
        self.username_input: Locator = page.get_by_label("Username")
        self.password_input: Locator = page.get_by_label("Password")
        self.sign_in_button: Locator = page.get_by_role("button", name="Sign in")
        self.error: Locator = page.get_by_role("alert")

    def open(self) -> None:
        """
        Open the login page
        """

        self.page.goto(self.PATH)

    def login(self, username: str, password: str) -> None:
        """
        Fill in the form and submit it
        """

        self.username_input.fill(username)
        self.password_input.fill(password)
        self.sign_in_button.click()

    def get_error_message(self) -> str:
        """
        Return the current error text ("" when there is none)
        """

        return self.error.inner_text()
