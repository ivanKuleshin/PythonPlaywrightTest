"""Reusable assertions for the login page."""

from urllib.parse import urljoin

from playwright.sync_api import expect

from config import settings
from pages.public.login_page import LoginPage


class LoginPageAssertions:
    """
    Web-first checks on the sign-in page
    """

    def __init__(self, login_page: LoginPage) -> None:
        self.login_page: LoginPage = login_page

    def is_ready(self) -> None:
        """
        Check the title, the two inputs and the Sign-in button
        """

        expect(self.login_page.page).to_have_title("Hotel app - Sign in")
        self.has_usable_form()

    def has_usable_form(self) -> None:
        """
        Check that the two inputs are editable and the Sign-in button is enabled
        """

        login: LoginPage = self.login_page
        expect(login.username_input).to_be_visible()
        expect(login.username_input).to_be_editable()

        expect(login.password_input).to_be_visible()
        expect(login.password_input).to_be_editable()

        expect(login.sign_in_button).to_be_visible()
        expect(login.sign_in_button).to_be_enabled()

    def has_error(self, message: str) -> None:
        """
        Check the error message of the sign-in form
        """

        expect(self.login_page.error).to_have_text(message)

    def has_rejected_login(self, message: str) -> None:
        """
        Check the error message and that the browser is still on the sign-in page
        """

        self.has_error(message)
        expect(self.login_page.page).to_have_url(urljoin(settings.base_url, LoginPage.PATH))

    def is_shown_for_next(self, next_path: str) -> None:
        """
        Check that the sign-in page is open with `next` set to this path, and not the page behind it
        """

        login: LoginPage = self.login_page
        expect(login.page).to_have_url(
            urljoin(settings.base_url, f"{LoginPage.PATH}?next={next_path}")
        )
        expect(login.username_input).to_be_visible()
        expect(login.sign_in_button).to_be_visible()
