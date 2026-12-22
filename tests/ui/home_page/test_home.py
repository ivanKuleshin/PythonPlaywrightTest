"""UI tests for the Home page."""

from urllib.parse import urljoin

import pytest
from playwright.sync_api import Page, expect

from assertions.home_page_assertions import HomePageAssertions
from assertions.login_page_assertions import LoginPageAssertions
from assertions.public_page_assertions import PublicPageAssertions
from config import settings
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.rooms_page import RoomsPage
from pages.public.home_page import HomePage
from pages.public.login_page import LoginPage


@pytest.mark.smoke
def test_signed_in_user_sees_logout_and_rooms_on_home_page(
    admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that a signed-in user sees "Log out" and "Rooms", not "Sign-in", on the home page
    """

    # When
    home_page: HomePage = HomePage(admin_rooms_page.page)
    home_page.open()

    # Then
    HomePageAssertions(home_page).is_ready()
    PublicPageAssertions(home_page).has_signed_in_header()


@pytest.mark.regression
def test_logout_on_home_page_keeps_the_page_and_restores_the_signed_out_header(
    admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that "Log out" on the home page stays on that page and shows the signed-out header
    """

    # Given
    home_page: HomePage = HomePage(admin_rooms_page.page)
    home_page.open()

    # When
    home_page.header.logout()

    # Then
    expect(admin_rooms_page.page).to_have_url(urljoin(settings.base_url, HomePage.PATH))
    PublicPageAssertions(home_page).has_signed_out_header()


@pytest.mark.regression
def test_rooms_page_redirects_after_logout_on_home_page(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that after "Log out" on the home page the rooms page redirects to sign in
    """

    # Given
    home_page: HomePage = HomePage(admin_rooms_page.page)
    home_page.open()
    home_page.header.logout()
    PublicPageAssertions(home_page).has_signed_out_header()

    # When
    admin_rooms_page.open()

    # Then
    LoginPageAssertions(LoginPage(admin_rooms_page.page)).is_shown_for_next(RoomsPage.PATH)


@pytest.mark.smoke
def test_signed_out_visitor_sees_sign_in_on_home_page(page: Page) -> None:
    """
    Test that a signed-out visitor sees only "Sign-in" on the home page
    """

    # When
    home_page: HomePage = HomePage(page)
    home_page.open()

    # Then
    HomePageAssertions(home_page).is_ready()
    PublicPageAssertions(home_page).has_signed_out_header()


@pytest.mark.smoke
def test_staff_home_link_opens_the_public_home_page(admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that "Home" in the staff header opens the public home page, still signed in
    """

    # When
    admin_rooms_page.header.open_home()

    # Then
    home_page: HomePage = HomePage(admin_rooms_page.page)
    expect(admin_rooms_page.page).to_have_url(urljoin(settings.base_url, HomePage.PATH))
    HomePageAssertions(home_page).is_ready()
    PublicPageAssertions(home_page).has_signed_in_header()


@pytest.mark.smoke
def test_search_on_home_page_shows_the_number_of_available_rooms(page: Page) -> None:
    """
    Test that "Search" on the home page shows how many rooms are available
    """

    # Given
    home_page: HomePage = HomePage(page)
    home_page.open()

    # When
    home_page.search()

    # Then
    HomePageAssertions(home_page).has_search_result()
