"""Reusable assertions for the users page as an admin sees it."""

from playwright.sync_api import expect

from pages.private.admin_users_page import AdminUsersPage

_USER_DELETED_MESSAGE: str = "User {username} deleted"


class AdminUsersPageAssertions:
    """
    Web-first checks on the users page
    """

    def __init__(self, users_page: AdminUsersPage) -> None:
        self.users_page: AdminUsersPage = users_page

    def is_ready(self) -> None:
        """
        Check the title, the "Add user" form, the table and the signed-in label
        """

        users: AdminUsersPage = self.users_page
        expect(users.page).to_have_title("Hotel app - Users")
        expect(users.username_input).to_be_editable()
        expect(users.password_input).to_be_editable()
        expect(users.add_button).to_be_enabled()
        expect(users.table).to_be_visible()
        expect(users.header.current_user).to_be_visible()

    def has_user(self, username: str) -> None:
        """
        Check that the table has a row for this user
        """

        expect(self.users_page.get_row(username)).to_be_visible()

    def has_active_state(self, username: str, active: bool) -> None:
        """
        Check whether the "Active" switch of the user is on or off
        """

        expect(self.users_page.get_active_switch(username)).to_be_checked(checked=active)

    def has_deleted_user(self, username: str) -> None:
        """
        Check the "User <username> deleted" message and that the user's row is gone
        """

        expect(self.users_page.status).to_have_text(_USER_DELETED_MESSAGE.format(username=username))
        expect(self.users_page.get_row(username)).to_have_count(0)
