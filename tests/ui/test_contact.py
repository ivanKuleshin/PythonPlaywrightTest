"""UI tests for the Contact page."""

from urllib.parse import urljoin

import pytest
from playwright.sync_api import Page, expect

from assertions.login_page_assertions import LoginPageAssertions
from assertions.public_page_assertions import PublicPageAssertions
from config import settings
from pages.private.rooms_page import RoomsPage
from pages.public.contact_page import ContactPage
from pages.public.login_page import LoginPage

_CONTACT_US_HEADING: str = "Contact us"


@pytest.mark.smoke
@pytest.mark.usefixtures("rooms_page")
def test_signed_in_user_sees_logout_and_rooms_on_contact_page(page: Page) -> None:
    """
    Test that a signed-in user sees "Log out" and "Rooms", not "Sign-in", on the contact page
    """

    # When
    contact_page: ContactPage = ContactPage(page)
    contact_page.open()

    # Then
    expect(contact_page.heading).to_have_text(_CONTACT_US_HEADING)
    PublicPageAssertions(contact_page).has_signed_in_header()


@pytest.mark.regression
@pytest.mark.usefixtures("rooms_page")
def test_logout_on_contact_page_keeps_the_page_and_restores_the_signed_out_header(
    page: Page,
) -> None:
    """
    Test that "Log out" on the contact page stays on that page and shows the signed-out header
    """

    # Given
    contact_page: ContactPage = ContactPage(page)
    contact_page.open()

    # When
    contact_page.header.logout()

    # Then
    expect(page).to_have_url(urljoin(settings.base_url, ContactPage.PATH))
    PublicPageAssertions(contact_page).has_signed_out_header()


@pytest.mark.regression
def test_rooms_page_redirects_after_logout_on_contact_page(
    rooms_page: RoomsPage, page: Page
) -> None:
    """
    Test that after "Log out" on the contact page the rooms page redirects to sign in
    """

    # Given
    contact_page: ContactPage = ContactPage(page)
    contact_page.open()
    contact_page.header.logout()

    # When
    rooms_page.open()

    # Then
    LoginPageAssertions(LoginPage(page)).is_shown_for_next(RoomsPage.PATH)


@pytest.mark.smoke
def test_signed_out_visitor_sees_sign_in_on_contact_page(page: Page) -> None:
    """
    Test that a signed-out visitor sees only "Sign-in" on the contact page
    """

    # When
    contact_page: ContactPage = ContactPage(page)
    contact_page.open()

    # Then
    expect(contact_page.heading).to_have_text(_CONTACT_US_HEADING)
    PublicPageAssertions(contact_page).has_signed_out_header()
