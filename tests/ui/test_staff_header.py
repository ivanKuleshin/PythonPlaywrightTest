"""UI tests for the staff header, which every staff page shows."""

from urllib.parse import urljoin

import pytest
from playwright.sync_api import expect

from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from assertions.header_assertions import PrivateHeaderAssertions
from config import settings
from data_builders.user_builder import ADMIN_ROLE_LABEL
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.bookings_page import BookingsPage
from pages.private.rooms_page import RoomsPage
from pages.private.users_page import UsersPage


@pytest.mark.smoke
def test_staff_header_shows_bookings_users_and_the_signed_in_user(
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that an admin sees the "Bookings" and "Users" links and who is signed in
    """

    # Then
    header_checks: PrivateHeaderAssertions = PrivateHeaderAssertions(api_admin_rooms_page.header)
    header_checks.has_bookings_and_users_links()
    header_checks.has_current_user(settings.admin_username, ADMIN_ROLE_LABEL)


@pytest.mark.regression
def test_bookings_link_opens_the_bookings_page(api_admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that the "Bookings" link opens the bookings page
    """

    # When
    api_admin_rooms_page.header.open_bookings()

    # Then
    expect(BookingsPage(api_admin_rooms_page.page).heading).to_be_visible()
    expect(api_admin_rooms_page.page).to_have_url(urljoin(settings.base_url, BookingsPage.PATH))


@pytest.mark.regression
def test_users_link_opens_the_users_page(api_admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that the "Users" link opens the users page for an admin
    """

    # When
    api_admin_rooms_page.header.open_users()

    # Then
    expect(UsersPage(api_admin_rooms_page.page).heading).to_be_visible()
    expect(api_admin_rooms_page.page).to_have_url(urljoin(settings.base_url, UsersPage.PATH))


@pytest.mark.regression
def test_rooms_link_opens_the_rooms_page_from_another_staff_page(
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that the "Rooms" link opens the rooms page when another staff page is open
    """

    # Given
    api_admin_rooms_page.header.open_bookings()
    expect(api_admin_rooms_page.page).to_have_url(urljoin(settings.base_url, BookingsPage.PATH))

    # When
    api_admin_rooms_page.header.open_rooms()

    # Then
    expect(api_admin_rooms_page.page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))
    AdminRoomsPageAssertions(api_admin_rooms_page).has_admin_view()
