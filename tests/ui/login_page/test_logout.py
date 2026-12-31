"""UI tests for "Log out" on the public pages, signed in through the form."""

from urllib.parse import urljoin

import pytest
from playwright.sync_api import Page, expect

from assertions.login_page_assertions import LoginPageAssertions
from assertions.public_page_assertions import PublicPageAssertions
from config import settings
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.rooms_page import RoomsPage
from pages.public.about_page import AboutPage
from pages.public.contact_page import ContactPage
from pages.public.home_page import HomePage
from pages.public.login_page import LoginPage
from pages.public.public_page import PublicPage

# one case per page: its page object class and its heading
_PAGES: list[object] = [
    pytest.param((AboutPage, "About us"), id="about"),
    pytest.param((ContactPage, "Contact us"), id="contact"),
]


@pytest.fixture(params=_PAGES)
def info_page_case(request: pytest.FixtureRequest) -> tuple[type[PublicPage], str]:
    """
    The page class and heading of the page under test
    """

    case: tuple[type[PublicPage], str] = request.param
    return case


@pytest.fixture
def logged_in_info_page(
    login_page: LoginPage, info_page_case: tuple[type[PublicPage], str]
) -> PublicPage:
    """
    Open the page as a signed-in user and verify it is ready
    """

    page_class, heading = info_page_case
    login_page.login()
    expect(login_page.page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))
    info_page: PublicPage = page_class(login_page.page)
    info_page.open()
    expect(info_page.heading).to_have_text(heading)
    return info_page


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


@pytest.mark.regression
def test_logout_on_info_page_keeps_the_page_and_restores_the_signed_out_header(
    logged_in_info_page: PublicPage,
) -> None:
    """
    Test that "Log out" stays on the same page and shows the signed-out header
    """

    # When
    logged_in_info_page.header.logout()

    # Then
    expect(logged_in_info_page.page).to_have_url(
        urljoin(settings.base_url, logged_in_info_page.PATH)
    )
    PublicPageAssertions(logged_in_info_page).has_signed_out_header()


@pytest.mark.regression
def test_rooms_page_redirects_after_logout_on_info_page(
    logged_in_info_page: PublicPage,
) -> None:
    """
    Test that after "Log out" the rooms page redirects to sign in
    """

    # Given
    page: Page = logged_in_info_page.page
    logged_in_info_page.header.logout()
    PublicPageAssertions(logged_in_info_page).has_signed_out_header()

    # When
    RoomsPage(page).open()

    # Then
    LoginPageAssertions(LoginPage(page)).is_shown_for_next(RoomsPage.PATH)
