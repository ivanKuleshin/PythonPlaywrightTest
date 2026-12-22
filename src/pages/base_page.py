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

    def reload(self) -> None:
        """
        Reload the page, so its lists show the data created after it was opened
        """

        self.page.reload()

    # getters

    def get_script_cookies(self) -> str:
        """
        Return document.cookie: the cookies that the scripts of the page can read
        """

        return self.page.evaluate("document.cookie")

    def get_web_storage(self) -> str:
        """
        Return local and session storage of the page as one JSON string
        """

        return self.page.evaluate("JSON.stringify([{...localStorage}, {...sessionStorage}])")
