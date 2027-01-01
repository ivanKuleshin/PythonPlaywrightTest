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
        self.error: Locator = page.get_by_role("alert")
        self.room_type_select: Locator = self.search_form.get_by_label("Room type")
        self.guests_input: Locator = self.search_form.get_by_label("Guests")
        self.checkin_input: Locator = self.search_form.get_by_label("Check-in")
        self.checkout_input: Locator = self.search_form.get_by_label("Check-out")
        self.results: Locator = page.get_by_role("region", name="Available rooms")
        self.cards: Locator = self.results.get_by_role("article")

    # actions

    def search(self) -> None:
        """
        Click "Search" with the dates and guests that the form has by default and wait for
        the availability response that this click triggers
        """

        # one search also runs on page load: wait until it is over (the button is disabled while
        # it runs), so its response is not taken for the response to this click
        self.search_button.click(trial=True)
        with self.page.expect_response(self._is_availability_response):
            self.search_button.click()

    def click_search(self) -> None:
        """
        Click "Search" without waiting for a response, for a search that is held or fails
        """

        self.search_button.click()

    def submit_with_enter(self, times: int) -> None:
        """
        Press Enter in "Guests" this many times in a row, without waiting for a response
        """

        for _ in range(times):
            self.guests_input.press("Enter")

    def search_dates(self, checkin: str, checkout: str) -> None:
        """
        Set both dates as "YYYY-MM-DD" and search
        """

        self.checkin_input.fill(checkin)
        self.checkout_input.fill(checkout)
        self.search()

    # getters

    def get_room_card(self, number: str) -> Locator:
        """
        Return the result card of the room with this number (matches nothing if absent)
        """

        return self.results.get_by_role("article").filter(
            has=self.page.get_by_role("heading", name=f"Room {number}", exact=True)
        )

    @staticmethod
    def _is_availability_response(response: Response) -> bool:
        return Endpoints.AVAILABILITY in response.url and response.request.method == "GET"
