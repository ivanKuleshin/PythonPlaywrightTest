"""Page object for the public home page (/)."""

from playwright.sync_api import Locator, Page, Response

from api.constants.endpoints import Endpoints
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
        Click "Search" with the dates and guests that the form has by default and wait for
        the availability response that this click triggers
        """

        # one search also runs on page load, so wait for the response to this click
        with self.page.expect_response(self._is_availability_response):
            self.search_button.click()

    # getters

    @staticmethod
    def _is_availability_response(response: Response) -> bool:
        return Endpoints.AVAILABILITY in response.url and response.request.method == "GET"
