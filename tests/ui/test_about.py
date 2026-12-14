"""UI tests for the About page."""

from urllib.parse import urljoin

import pytest
from playwright.sync_api import Page, expect

from assertions.login_page_assertions import LoginPageAssertions
from assertions.public_page_assertions import PublicPageAssertions
from config import settings
from pages.private.rooms_page import RoomsPage
from pages.public.about_page import AboutPage
from pages.public.login_page import LoginPage

_ABOUT_US_HEADING: str = "About us"


@pytest.mark.smoke
def test_signed_in_user_sees_logout_and_rooms_on_about_page(
    logged_in_about_page: AboutPage,
) -> None:
    """
    Test that a signed-in user sees "Log out" and "Rooms", not "Sign-in",
    on the about page
    """

    # When/Then
    expect(logged_in_about_page.heading).to_have_text(_ABOUT_US_HEADING)
    PublicPageAssertions(logged_in_about_page).has_signed_in_header()


@pytest.mark.regression
def test_logout_on_about_page_keeps_the_page_and_restores_the_signed_out_header(
    logged_in_about_page: AboutPage,
) -> None:
    """
    Test that "Log out" on the about page stays on that page and shows the signed-out
    header
    """

    # When
    logged_in_about_page.header.logout()

    # Then
    expect(logged_in_about_page.page).to_have_url(urljoin(settings.base_url, AboutPage.PATH))
    PublicPageAssertions(logged_in_about_page).has_signed_out_header()


@pytest.mark.regression
def test_rooms_page_redirects_after_logout_on_about_page(
    logged_in_about_page: AboutPage,
) -> None:
    """
    Test that after "Log out" on the about page the rooms page redirects to sign in
    """

    # Given
    page: Page = logged_in_about_page.page
    logged_in_about_page.header.logout()
    PublicPageAssertions(logged_in_about_page).has_signed_out_header()

    # When
    RoomsPage(page).open()

    # Then
    LoginPageAssertions(LoginPage(page)).is_shown_for_next(RoomsPage.PATH)


@pytest.mark.smoke
def test_signed_out_visitor_sees_sign_in_on_about_page(page: Page) -> None:
    """
    Test that a signed-out visitor sees only "Sign-in" on the about page
    """

    # When
    about_page: AboutPage = AboutPage(page)
    about_page.open()

    # Then
    expect(about_page.heading).to_have_text(_ABOUT_US_HEADING)
    PublicPageAssertions(about_page).has_signed_out_header()


@pytest.fixture
def logged_in_about_page(login_page: LoginPage) -> AboutPage:
    """
    Open the about page as a signed-in user and verify it is ready
    """

    login_page.login()
    expect(login_page.page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))
    about_page: AboutPage = AboutPage(login_page.page)
    about_page.open()
    expect(about_page.heading).to_have_text(_ABOUT_US_HEADING)
    return about_page
