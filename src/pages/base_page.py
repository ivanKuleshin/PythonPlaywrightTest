"""Base class of all page objects."""

from typing import cast

from playwright.sync_api import Page, ViewportSize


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

    def get_viewport_width(self) -> int:
        """
        Return the width of the browser viewport (the device screen on a mobile run)
        """

        size: ViewportSize = cast(ViewportSize, self.page.viewport_size)
        return size["width"]

    def get_layout_width(self) -> int:
        """
        Return the width the page is laid out in
        """

        return self.page.evaluate("document.documentElement.clientWidth")

    def get_content_width(self) -> int:
        """
        Return the width of the page content; wider than the layout means sideways scrolling
        """

        return self.page.evaluate("document.documentElement.scrollWidth")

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
