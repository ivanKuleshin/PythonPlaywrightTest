"""Page object for the public contact page (/contact)."""

from playwright.sync_api import Locator, Page

from pages.models.contact_form_model import ContactForm
from pages.public.public_page import PublicPage


class ContactPage(PublicPage):
    """
    The public contact page with the "Send a message" form
    """

    PATH: str = "/contact"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

        self.name_input: Locator = page.get_by_label("Name")
        self.email_input: Locator = page.get_by_label("Email", exact=True)
        self.topic_select: Locator = page.get_by_label("Topic")
        self.message_input: Locator = page.get_by_label("Message")
        self.send_button: Locator = page.get_by_role("button", name="Send message")
        # CSS: #error
        self.error: Locator = page.locator("//p[@id='error']")
        self.status: Locator = page.get_by_role("status")

    # actions

    def send_message(self, form: ContactForm) -> None:
        """
        Fill in the form and click "Send message"
        """

        self.fill(form)
        self.send_button.click()

    def fill(self, form: ContactForm) -> None:
        """
        Fill in every field of the form
        """

        self.name_input.fill(form.name)
        self.email_input.fill(form.email)
        # an empty topic selects the placeholder "Choose a topic"
        self.topic_select.select_option(form.topic)
        self.message_input.fill(form.message)

    # getters

    def get_field_error(self, field_id: str) -> Locator:
        """
        Return the inline error under the field with this id (name, email, topic or message)
        """

        # CSS: #<field_id>-error
        return self.page.locator(f"//span[@id='{field_id}-error']")

    def get_field(self, field_id: str) -> Locator:
        """
        Return the field with this id (name, email, topic or message)
        """

        # CSS: #<field_id>
        return self.page.locator(f"//*[@id='{field_id}']")
