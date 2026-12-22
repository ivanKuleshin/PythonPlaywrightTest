"""UI tests for the FAQ and the contact link on the About page."""

import pytest
from playwright.sync_api import Page, expect

from config import settings
from pages.public.about_page import AboutPage
from pages.public.contact_page import ContactPage

_FAQ_QUESTION: str = "Is parking available?"
_OTHER_QUESTION: str = "Are pets allowed?"
_FAQ_COUNT: int = 5


@pytest.fixture
def about_page(page: Page) -> AboutPage:
    """
    Open the about page
    """

    about_page: AboutPage = AboutPage(page)
    about_page.open()
    expect(about_page.heading).to_be_visible()
    return about_page


@pytest.mark.regression
def test_faq_answers_are_closed_by_default(about_page: AboutPage) -> None:
    """
    Test that the page shows five FAQ questions and none of them is open
    """

    # Then
    expect(about_page.faq_items).to_have_count(_FAQ_COUNT)
    for item in about_page.faq_items.all():
        expect(item).not_to_have_attribute("open", "")


@pytest.mark.regression
def test_clicking_a_question_opens_only_its_answer(about_page: AboutPage) -> None:
    """
    Test that clicking a question opens its own answer and no other
    """

    # When
    about_page.toggle_question(_FAQ_QUESTION)

    # Then
    expect(about_page.get_faq_item(_FAQ_QUESTION)).to_have_attribute("open", "")
    expect(about_page.get_faq_item(_OTHER_QUESTION)).not_to_have_attribute("open", "")


@pytest.mark.regression
def test_clicking_an_open_question_closes_its_answer(about_page: AboutPage) -> None:
    """
    Test that a second click on a question closes its answer
    """

    # Given
    about_page.toggle_question(_FAQ_QUESTION)
    expect(about_page.get_faq_item(_FAQ_QUESTION)).to_have_attribute("open", "")

    # When
    about_page.toggle_question(_FAQ_QUESTION)

    # Then
    expect(about_page.get_faq_item(_FAQ_QUESTION)).not_to_have_attribute("open", "")


@pytest.mark.regression
def test_contact_us_link_opens_the_contact_page(about_page: AboutPage) -> None:
    """
    Test that the "Contact us" link on the About page opens the contact page
    """

    # When
    about_page.contact_link.click()

    # Then
    expect(about_page.page).to_have_url(f"{settings.base_url}{ContactPage.PATH}")
    expect(ContactPage(about_page.page).heading).to_have_text("Contact us")
