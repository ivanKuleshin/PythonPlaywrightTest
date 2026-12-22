"""Page object for the public about page (/about)."""

from playwright.sync_api import Locator, Page

from pages.public.public_page import PublicPage


class AboutPage(PublicPage):
    """
    The public about page
    """

    PATH: str = "/about"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        # each FAQ entry is a <details> element, which has the role "group"
        self.faq_items: Locator = page.get_by_role("group")
        self.contact_link: Locator = page.get_by_role("main").get_by_role("link", name="Contact us")

    # actions

    def toggle_question(self, question: str) -> None:
        """
        Click the FAQ question to open or close its answer
        """

        self.page.get_by_text(question, exact=True).click()

    # getters

    def get_faq_item(self, question: str) -> Locator:
        """
        Return the FAQ entry with this question
        """

        return self.faq_items.filter(has_text=question)
