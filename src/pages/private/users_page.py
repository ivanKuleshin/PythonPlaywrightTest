"""Page object for the Hotel app users page (/admin/users)."""

from playwright.sync_api import Locator, Page

from pages.private.private_page import PrivatePage


class UsersPage(PrivatePage):
    """
    The users page of the staff area, for admins only
    """

    PATH: str = "/admin/users"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading: Locator = page.get_by_role("heading", name="Users")
