"""Reusable assertions for the public contact page."""

from playwright.sync_api import expect

from pages.models.contact_form_model import ContactForm
from pages.public.contact_page import ContactPage


class ContactPageAssertions:
    """
    Web-first checks on the contact page
    """

    def __init__(self, contact_page: ContactPage) -> None:
        self.contact_page: ContactPage = contact_page

    def has_field_error(self, field_id: str, text: str) -> None:
        """
        Check the inline error under the field and that the field is marked invalid
        """

        expect(self.contact_page.get_field_error(field_id)).to_have_text(text)
        expect(self.contact_page.get_field(field_id)).to_have_attribute("aria-invalid", "true")

    def has_empty_form(self) -> None:
        """
        Check that every field is back to its empty value
        """

        expect(self.contact_page.name_input).to_have_value("")
        expect(self.contact_page.email_input).to_have_value("")
        expect(self.contact_page.topic_select).to_have_value("")
        expect(self.contact_page.message_input).to_have_value("")

    def has_thank_you(self, form: ContactForm, text: str) -> None:
        """
        Check the thank-you message
        """

        expect(self.contact_page.status).to_have_text(text.format(name=form.name))
