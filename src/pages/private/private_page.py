"""Base class of the staff pages (/admin/...)."""

from playwright.sync_api import Page

from pages.base_page import BasePage
from pages.components.header import PrivateHeader


class PrivatePage(BasePage):
    """
    A page for signed-in staff, with the staff header
    """

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.header: PrivateHeader = PrivateHeader(page.get_by_role("banner"))
