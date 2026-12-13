"""UI tests for the header of the public pages."""

from urllib.parse import urljoin

import pytest
from _pytest.mark.structures import ParameterSet
from playwright.sync_api import Page, expect

from assertions.login_page_assertions import LoginPageAssertions
from assertions.public_page_assertions import PublicPageAssertions
from config import settings
from pages.private.rooms_page import RoomsPage
from pages.public.about_page import AboutPage
from pages.public.contact_page import ContactPage
from pages.public.home_page import HomePage
from pages.public.login_page import LoginPage
from pages.public.public_page import PublicPage

_PUBLIC_PAGES: list[ParameterSet] = [
    pytest.param(HomePage, id="home"),
    pytest.param(AboutPage, id="about"),
    pytest.param(ContactPage, id="contact"),
]


@pytest.mark.smoke
@pytest.mark.parametrize("page_cls", _PUBLIC_PAGES)
def test_signed_in_user_sees_logout_and_rooms_on_public_pages(
    rooms_page: RoomsPage, page: Page, page_cls: type[PublicPage]
) -> None:
    """
    Test that a signed-in user gets "Log out" and a "Rooms" link instead of "Sign-in"
    """

    # When
    public: PublicPage = page_cls(page)
    public.open()

    # Then
    PublicPageAssertions(public).has_signed_in_header()


@pytest.mark.regression
@pytest.mark.parametrize("page_cls", _PUBLIC_PAGES)
def test_logout_on_public_page_keeps_the_page_and_restores_the_signed_out_header(
    rooms_page: RoomsPage, page: Page, page_cls: type[PublicPage]
) -> None:
    """
    Test that "Log out" on a public page stays on that page and shows the signed-out header
    """

    # Given
    public: PublicPage = page_cls(page)
    public.open()

    # When
    public.header.logout()

    # Then
    expect(page).to_have_url(urljoin(settings.base_url, page_cls.PATH))
    PublicPageAssertions(public).has_signed_out_header()


@pytest.mark.regression
@pytest.mark.parametrize("page_cls", _PUBLIC_PAGES)
def test_rooms_page_redirects_after_logout_on_public_page(
    rooms_page: RoomsPage, page: Page, page_cls: type[PublicPage]
) -> None:
    """
    Test that after "Log out" on a public page the rooms page redirects to sign in
    """

    # Given
    public: PublicPage = page_cls(page)
    public.open()
    public.header.logout()

    # When
    rooms_page.open()

    # Then
    LoginPageAssertions(LoginPage(page)).is_shown_for_next(RoomsPage.PATH)


@pytest.mark.smoke
@pytest.mark.parametrize("page_cls", _PUBLIC_PAGES)
def test_signed_out_visitor_sees_sign_in_on_public_pages(
    page: Page, page_cls: type[PublicPage]
) -> None:
    """
    Test that a signed-out visitor sees "Sign-in", with no "Log out" and no "Rooms" link
    """

    # When
    public: PublicPage = page_cls(page)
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
