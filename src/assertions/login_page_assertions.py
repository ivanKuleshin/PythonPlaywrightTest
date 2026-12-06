"""Reusable assertions for the login page."""

from playwright.sync_api import expect

from pages.login_page import LoginPage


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

        login: LoginPage = self.login_page
        expect(login.page).to_have_title("Hotel app - Sign in")

        expect(login.username_input).to_be_visible()
        expect(login.username_input).to_be_editable()

        expect(login.password_input).to_be_visible()
        expect(login.password_input).to_be_editable()

        expect(login.sign_in_button).to_be_visible()
        expect(login.sign_in_button).to_be_enabled()
