"""Reusable assertions for the header of the public pages."""

from playwright.sync_api import expect

from pages.public.public_page import PublicPage


class PublicPageAssertions:
    """
    Web-first checks on the header of a public page
    """

    def __init__(self, public_page: PublicPage) -> None:
        self.public_page: PublicPage = public_page

    def has_signed_in_header(self) -> None:
        """
        Check that "Log out" and the "Rooms" link are shown and "Sign-in" is not
        """

        expect(self.public_page.header.logout_button).to_be_visible()
        expect(self.public_page.header.logout_button).to_be_enabled()
        expect(self.public_page.header.rooms_link).to_be_visible()
        expect(self.public_page.header.sign_in_link).to_have_count(0)
        expect(self.public_page.header.sign_in_link).not_to_be_visible()

    def has_signed_out_header(self) -> None:
        """
        Check that "Sign-in" is shown and "Log out" and the "Rooms" link are not
        """

        expect(self.public_page.header.sign_in_link).to_be_visible()
        expect(self.public_page.header.logout_button).to_have_count(0)
        expect(self.public_page.header.rooms_link).to_have_count(0)
