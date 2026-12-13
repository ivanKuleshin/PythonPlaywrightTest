"""UI tests for the header of the public pages."""

from urllib.parse import urljoin

import pytest
from _pytest.mark.structures import ParameterSet
from playwright.sync_api import Page, expect

from assertions.login_page_assertions import LoginPageAssertions
from assertions.public_page_assertions import PublicPageAssertions
from config import settings
from pages.login_page import LoginPage
from pages.public_page import ABOUT_PATH, CONTACT_PATH, HOME_PATH, PublicPage
from pages.rooms_page import RoomsPage

_PUBLIC_PAGES: list[ParameterSet] = [
    pytest.param(HOME_PATH, id="home"),
    pytest.param(ABOUT_PATH, id="about"),
    pytest.param(CONTACT_PATH, id="contact"),
]


@pytest.mark.smoke
@pytest.mark.parametrize("path", _PUBLIC_PAGES)
def test_signed_in_user_sees_logout_and_rooms_on_public_pages(
    rooms_page: RoomsPage, page: Page, path: str
) -> None:
    """
    Test that a signed-in user gets "Log out" and a "Rooms" link instead of "Staff sign-in"
    """

    # When
    public: PublicPage = PublicPage(page, path)
    public.open()

    # Then
    PublicPageAssertions(public).has_signed_in_header()


@pytest.mark.regression
@pytest.mark.parametrize("path", _PUBLIC_PAGES)
def test_logout_on_public_page_opens_the_login_page(
    rooms_page: RoomsPage, page: Page, path: str
) -> None:
    """
    Test that "Log out" on a public page signs the user out and opens the sign-in page
    """

    # Given
    public: PublicPage = PublicPage(page, path)
    public.open()

    # When
    public.logout()

    # Then
    expect(page).to_have_url(urljoin(settings.base_url, LoginPage.PATH))
    LoginPageAssertions(LoginPage(page)).has_usable_form()
    PublicPageAssertions(public).has_signed_out_header()


@pytest.mark.regression
@pytest.mark.parametrize("path", _PUBLIC_PAGES)
def test_rooms_page_redirects_after_logout_on_public_page(
    rooms_page: RoomsPage, page: Page, path: str
) -> None:
    """
    Test that after "Log out" on a public page the rooms page redirects to sign in
    """

    # Given
    public: PublicPage = PublicPage(page, path)
    public.open()
    public.logout()

    # When
    rooms_page.open()

    # Then
    LoginPageAssertions(LoginPage(page)).is_shown_for_next(RoomsPage.PATH)


@pytest.mark.smoke
@pytest.mark.parametrize("path", _PUBLIC_PAGES)
def test_signed_out_visitor_sees_staff_sign_in_on_public_pages(page: Page, path: str) -> None:
    """
    Test that a signed-out visitor sees "Staff sign-in", with no "Log out" and no "Rooms" link
    """

    # When
    public: PublicPage = PublicPage(page, path)
    public.open()

    # Then
    PublicPageAssertions(public).has_signed_out_header()


@pytest.mark.regression
def test_login_page_redirects_signed_in_user_to_rooms(rooms_page: RoomsPage, page: Page) -> None:
    """
    Test that a signed-in user who opens the sign-in page lands on the rooms page
    """

    # When
    LoginPage(page).open()

    # Then
    expect(page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))
