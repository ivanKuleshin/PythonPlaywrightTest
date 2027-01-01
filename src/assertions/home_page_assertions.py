"""Reusable assertions for the public home page."""

import re

from playwright.sync_api import expect

from pages.public.home_page import HomePage

HOME_HEADING: str = "Hotel Demo"
NETWORK_ERROR: str = "Network error"
# "3 rooms available", "1 room available" or "No rooms available for these dates"
SEARCH_RESULT_PATTERN: re.Pattern[str] = re.compile(
    r"^(\d+ rooms? available|No rooms available.*)$"
)


class HomePageAssertions:
    """
    Web-first checks on the home page
    """

    def __init__(self, home: HomePage) -> None:
        self.home: HomePage = home

    def is_ready(self) -> None:
        """
        Check that the heading, the "Find a room" form and its "Search" button are shown
        """

        expect(self.home.heading).to_have_text(HOME_HEADING)
        expect(self.home.search_form).to_be_visible()
        expect(self.home.search_button).to_be_visible()
        expect(self.home.search_button).to_be_enabled()

    def has_search_result(self) -> None:
        """
        Check that the search finished and the status shows how many rooms are available
        """

        expect(self.home.search_status).to_have_text(SEARCH_RESULT_PATTERN)

    def has_network_error(self) -> None:
        """
        Check that a failed search shows the error and no results, and can be started again
        """

        expect(self.home.error).to_have_text(NETWORK_ERROR)
        expect(self.home.search_status).to_be_empty()
        expect(self.home.cards).to_have_count(0)
        expect(self.home.search_button).to_be_enabled()
