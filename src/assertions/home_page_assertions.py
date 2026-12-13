"""Reusable assertions for the public home page."""

import re

from playwright.sync_api import expect

from pages.public.home_page import HomePage

HOME_HEADING: str = "Hotel Demo"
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
