"""Reusable assertions for the header component, shared by the public and staff pages."""

from playwright.sync_api import expect

from pages.components.header import Header, PrivateHeader


class HeaderAssertions:
    """
    Web-first checks on the controls that the public and the staff header both have
    """

    def __init__(self, header: Header) -> None:
        self.header: Header = header

    def has_home_link(self) -> None:
        """
        Check that the "Home" link is shown
        """

        expect(self.header.home_link).to_be_visible()

    def has_theme_toggle(self) -> None:
        """
        Check that the theme toggle is shown and can be clicked
        """

        expect(self.header.theme_toggle).to_be_visible()
        expect(self.header.theme_toggle).to_be_enabled()

    def has_logout_button(self) -> None:
        """
        Check that "Log out" is shown and can be clicked
        """

        expect(self.header.logout_button).to_be_visible()
        expect(self.header.logout_button).to_be_enabled()

    def has_no_logout_button(self) -> None:
        """
        Check that "Log out" is not on the page at all
        """

        expect(self.header.logout_button).to_have_count(0)


class PrivateHeaderAssertions:
    """
    Web-first checks on the staff links and the signed-in label of the staff header
    """

    def __init__(self, header: PrivateHeader) -> None:
        self.header: PrivateHeader = header

    def has_bookings_and_users_links(self) -> None:
        """
        Check that the "Bookings" and "Users" links are shown (an admin sees both)
        """

        expect(self.header.bookings_link).to_be_visible()
        expect(self.header.users_link).to_be_visible()

    def has_bookings_link_only(self) -> None:
        """
        Check that "Bookings" is shown and "Users" is hidden (a receptionist).
        Call it after has_current_user: "Users" is also hidden while the role is unknown.
        """

        expect(self.header.bookings_link).to_be_visible()
        expect(self.header.users_link).to_be_hidden()

    def has_current_user(self, username: str, role_label: str) -> None:
        """
        Check the "Signed in as <username> (<role>)" text in the header
        """

        expect(self.header.current_user).to_have_text(f"Signed in as {username} ({role_label})")
