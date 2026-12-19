"""Reusable assertions for the users page as a receptionist sees it."""

from playwright.sync_api import expect

from pages.private.receptionist_users_page import ReceptionistUsersPage

_ACCESS_DENIED_MESSAGE: str = "You do not have permission to view this page."


class ReceptionistUsersPageAssertions:
    """
    Checks on the "Access denied" page
    """

    def __init__(self, users_page: ReceptionistUsersPage) -> None:
        self.users_page: ReceptionistUsersPage = users_page

    def has_access_denied_view(self) -> None:
        """
        Check the heading, the message and the link back to Rooms
        """

        expect(self.users_page.heading).to_be_visible()
        expect(self.users_page.content).to_contain_text(_ACCESS_DENIED_MESSAGE)
        expect(self.users_page.back_to_rooms_link).to_be_visible()
