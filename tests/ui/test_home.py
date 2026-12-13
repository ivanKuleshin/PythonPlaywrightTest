"""UI tests for the Home page."""

from urllib.parse import urljoin

import pytest
from playwright.sync_api import Page, expect

from assertions.login_page_assertions import LoginPageAssertions
from assertions.public_page_assertions import PublicPageAssertions
from config import settings
from pages.private.rooms_page import RoomsPage
from pages.public.home_page import HomePage
from pages.public.login_page import LoginPage

_HOME_HEADING: str = "Hotel Demo"


@pytest.mark.smoke
@pytest.mark.usefixtures("rooms_page")
def test_signed_in_user_sees_logout_and_rooms_on_home_page(page: Page) -> None:
    """
    Test that a signed-in user sees "Log out" and "Rooms", not "Sign-in", on the home page
    """

    # When
    home: HomePage = HomePage(page)
    home.open()

    # Then
    expect(home.heading).to_have_text(_HOME_HEADING)
    PublicPageAssertions(home).has_signed_in_header()


@pytest.mark.regression
@pytest.mark.usefixtures("rooms_page")
def test_logout_on_home_page_keeps_the_page_and_restores_the_signed_out_header(
    page: Page,
) -> None:
    """
    Test that "Log out" on the home page stays on that page and shows the signed-out header
    """

    # Given
    home: HomePage = HomePage(page)
    home.open()

    # When
    home.header.logout()

    # Then
    expect(page).to_have_url(urljoin(settings.base_url, HomePage.PATH))
    PublicPageAssertions(home).has_signed_out_header()


@pytest.mark.regression
def test_rooms_page_redirects_after_logout_on_home_page(rooms_page: RoomsPage, page: Page) -> None:
    """
    Test that after "Log out" on the home page the rooms page redirects to sign in
    """

    # Given
    home: HomePage = HomePage(page)
    home.open()
    home.header.logout()

    # When
    rooms_page.open()

    # Then
    LoginPageAssertions(LoginPage(page)).is_shown_for_next(RoomsPage.PATH)


@pytest.mark.smoke
def test_signed_out_visitor_sees_sign_in_on_home_page(page: Page) -> None:
    """
    Test that a signed-out visitor sees only "Sign-in" on the home page
    """

    # When
    home: HomePage = HomePage(page)
    home.open()

    # Then
    expect(home.heading).to_have_text(_HOME_HEADING)
    PublicPageAssertions(home).has_signed_out_header()


@pytest.mark.smoke
def test_staff_home_link_opens_the_public_home_page(rooms_page: RoomsPage, page: Page) -> None:
    """
    Test that "Home" in the staff header opens the public home page, still signed in
    """

    # When
    rooms_page.header.open_home()

    # Then
    expect(page).to_have_url(urljoin(settings.base_url, HomePage.PATH))
    PublicPageAssertions(HomePage(page)).has_signed_in_header()
