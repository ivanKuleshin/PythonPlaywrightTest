"""Page object for the users page as an admin sees it."""

from urllib.parse import urljoin

from playwright.sync_api import Locator, Page, Response

from api.constants.endpoints import Endpoints
from config import settings
from pages.private.users_page import UsersPage


class AdminUsersPage(UsersPage):
    """
    The "Add user" form and the users table with the "Active" switches and "Delete" buttons
    """

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.username_input: Locator = page.get_by_label("Username")
        self.password_input: Locator = page.get_by_label("Password")
        self.receptionist_radio: Locator = page.get_by_role("radio", name="Receptionist")
        self.add_button: Locator = page.get_by_role("button", name="Add user")
        self.status: Locator = page.get_by_role("status")
        self.error: Locator = page.get_by_role("alert")
        self.table: Locator = page.get_by_role("table")

    # actions

    def add_user(self, username: str, password: str) -> None:
        """
        Fill in the "Add user" form with the default role (Receptionist) and submit it
        """

        self.fill_user(username, password)
        self.add_button.click()

    def fill_user(self, username: str, password: str) -> None:
        """
        Fill in the "Add user" form without sending it
        """

        self.username_input.fill(username)
        self.password_input.fill(password)

    def set_active(self, username: str, active: bool) -> None:
        """
        Turn the "Active" switch of the user on or off and wait for the table to be reloaded
        """

        # the switch flips at once; only the reloaded list shows what the server saved
        with self.page.expect_response(self._is_user_list_response):
            self.get_active_switch(username).set_checked(active)

    def delete_user(self, username: str) -> None:
        """
        Click "Delete" in the user's row and accept the confirmation
        """

        self.page.once("dialog", lambda dialog: dialog.accept())
        self.get_delete_button(username).click()

    # getters

    def get_row(self, username: str) -> Locator:
        """
        Return the table row of this user (matches nothing if absent)
        """

        return self.table.get_by_role("row").filter(
            has=self.page.get_by_role("cell", name=username, exact=True)
        )

    def get_delete_button(self, username: str) -> Locator:
        """
        Return the "Delete" button in the user's row
        """

        return self.get_row(username).get_by_role("button", name="Delete")

    def get_active_switch(self, username: str) -> Locator:
        """
        Return the "Active" switch in the user's row
        """

        return self.get_row(username).get_by_role("switch", name="Active")

    @staticmethod
    def _is_user_list_response(response: Response) -> bool:
        return response.request.method == "GET" and response.url == urljoin(
            settings.base_url, Endpoints.USERS
        )
