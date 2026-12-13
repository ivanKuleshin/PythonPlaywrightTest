"""Base class of all page objects."""

from playwright.sync_api import Page


class BasePage:
    """
    A page of the Hotel app that has an address
    """

    PATH: str = "/"

    def __init__(self, page: Page) -> None:
        self.page: Page = page

    # actions

    def open(self) -> None:
        """
        Open the page by its address
        """

        self.page.goto(self.PATH)
