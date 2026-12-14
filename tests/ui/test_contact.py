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
def test_signed_in_user_sees_logout_and_rooms_on_contact_page(
    logged_in_contact_page: ContactPage,
) -> None:
    """
    Test that a signed-in user sees "Log out" and "Rooms", not "Sign-in",
    on the contact page
    """

    # Then
    expect(logged_in_contact_page.heading).to_have_text(_CONTACT_US_HEADING)
    PublicPageAssertions(logged_in_contact_page).has_signed_in_header()


@pytest.mark.regression
def test_logout_on_contact_page_keeps_the_page_and_restores_the_signed_out_header(
    logged_in_contact_page: ContactPage,
) -> None:
    """
    Test that "Log out" on the contact page stays on that page and shows the signed-out
    header
    """

    # When
    logged_in_contact_page.header.logout()

    # Then
    expect(logged_in_contact_page.page).to_have_url(urljoin(settings.base_url, ContactPage.PATH))
    PublicPageAssertions(logged_in_contact_page).has_signed_out_header()


@pytest.mark.regression
def test_rooms_page_redirects_after_logout_on_contact_page(
    logged_in_contact_page: ContactPage,
) -> None:
    """
    Test that after "Log out" on the contact page the rooms page redirects to sign in
    """

    # Given
    page: Page = logged_in_contact_page.page
    logged_in_contact_page.header.logout()
    PublicPageAssertions(logged_in_contact_page).has_signed_out_header()

    # When
    RoomsPage(page).open()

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


@pytest.fixture
def logged_in_contact_page(login_page: LoginPage) -> ContactPage:
    """
    Open the contact page as a signed-in user and verify it is ready
    """

    login_page.login()
    expect(login_page.page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))
    contact_page: ContactPage = ContactPage(login_page.page)
    contact_page.open()
    expect(contact_page.heading).to_have_text(_CONTACT_US_HEADING)
    return contact_page
