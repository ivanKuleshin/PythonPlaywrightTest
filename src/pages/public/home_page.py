"""Page object for the public home page (/)."""

from playwright.sync_api import Locator, Page

from pages.public.public_page import PublicPage


class HomePage(PublicPage):
    """
    The public home page
    """

    PATH: str = "/"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.search_form: Locator = page.get_by_role("form", name="Find a room")
        self.search_button: Locator = self.search_form.get_by_role("button", name="Search")
        self.search_status: Locator = page.get_by_role("status")

    # actions

    def search(self) -> None:
        """
        Click "Search" with the dates and guests that the form has by default
        """

        self.search_button.click()
