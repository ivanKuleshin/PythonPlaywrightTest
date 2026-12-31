"""UI tests for the public About and Contact pages, which behave the same way."""

import pytest
from playwright.sync_api import Page, expect

from assertions.public_page_assertions import PublicPageAssertions
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.public.about_page import AboutPage
from pages.public.contact_page import ContactPage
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
    api_admin_rooms_page: AdminRoomsPage, info_page_case: tuple[type[PublicPage], str]
) -> PublicPage:
    """
    Open the page as a signed-in user and verify it is ready
    """

    page_class, heading = info_page_case
    info_page: PublicPage = page_class(api_admin_rooms_page.page)
    info_page.open()
    expect(info_page.heading).to_have_text(heading)
    return info_page


@pytest.mark.smoke
def test_signed_in_user_sees_logout_and_rooms_on_info_page(
    logged_in_info_page: PublicPage,
) -> None:
    """
    Test that a signed-in user sees "Log out" and "Rooms", not "Sign-in"
    """

    # Then
    PublicPageAssertions(logged_in_info_page).has_signed_in_header()


@pytest.mark.smoke
def test_signed_out_visitor_sees_sign_in_on_info_page(
    page: Page, info_page_case: tuple[type[PublicPage], str]
) -> None:
    """
    Test that a signed-out visitor sees only "Sign-in"
    """

    # When
    page_class, heading = info_page_case
    info_page: PublicPage = page_class(page)
    info_page.open()

    # Then
    expect(info_page.heading).to_have_text(heading)
    PublicPageAssertions(info_page).has_signed_out_header()
