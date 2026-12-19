"""Page object for the users page as a receptionist sees it: "Access denied"."""

from playwright.sync_api import Locator, Page

from pages.private.users_page import UsersPage


class ReceptionistUsersPage(UsersPage):
    """
    The page that the app shows instead of the users page to a receptionist
    """

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading: Locator = page.get_by_role("heading", name="Access denied")
        self.content: Locator = page.get_by_role("main")
        self.back_to_rooms_link: Locator = self.content.get_by_role("link", name="Back to Rooms")

    # actions

    def back_to_rooms(self) -> None:
        """
        Click "Back to Rooms"
        """

        self.back_to_rooms_link.click()
