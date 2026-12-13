"""Reusable assertions for the header of the public pages."""

from playwright.sync_api import expect

from pages.public_page import PublicPage


class PublicPageAssertions:
    """
    Web-first checks on the header of a public page
    """

    def __init__(self, public_page: PublicPage) -> None:
        self.public_page: PublicPage = public_page

    def has_logout_button(self) -> None:
        """
        Check that "Log out" is visible and enabled
        """

        expect(self.public_page.logout_button).to_be_visible()
        expect(self.public_page.logout_button).to_be_enabled()

    def has_no_logout_button(self) -> None:
        """
        Check that there is no "Log out" button and the "Staff sign-in" link is shown
        """

        expect(self.public_page.logout_button).to_have_count(0)
        expect(self.public_page.staff_sign_in_link).to_be_visible()
