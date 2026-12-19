"""UI tests for the staff header, which every staff page shows."""

from urllib.parse import urljoin

import pytest
from playwright.sync_api import Page, expect

from assertions.header_assertions import PrivateHeaderAssertions
from assertions.rooms_page_assertions import RoomsPageAssertions
from config import settings
from data_builders.user_builder import ADMIN_ROLE_LABEL
from pages.private.bookings_page import BookingsPage
from pages.private.rooms_page import RoomsPage
from pages.private.users_page import UsersPage


@pytest.mark.smoke
def test_staff_header_shows_bookings_users_and_the_signed_in_user(rooms_page: RoomsPage) -> None:
    """
    Test that an admin sees the "Bookings" and "Users" links and who is signed in
    """

    # Then
    header_checks: PrivateHeaderAssertions = PrivateHeaderAssertions(rooms_page.header)
    header_checks.has_bookings_and_users_links()
    header_checks.has_current_user(settings.admin_username, ADMIN_ROLE_LABEL)


@pytest.mark.regression
def test_bookings_link_opens_the_bookings_page(rooms_page: RoomsPage, page: Page) -> None:
    """
    Test that the "Bookings" link opens the bookings page
    """

    # When
    rooms_page.header.open_bookings()

    # Then
    expect(page).to_have_url(urljoin(settings.base_url, BookingsPage.PATH))


@pytest.mark.regression
def test_users_link_opens_the_users_page(rooms_page: RoomsPage, page: Page) -> None:
    """
    Test that the "Users" link opens the users page for an admin
    """

    # When
    rooms_page.header.open_users()

    # Then
    expect(page).to_have_url(urljoin(settings.base_url, UsersPage.PATH))


@pytest.mark.regression
def test_rooms_link_opens_the_rooms_page_from_another_staff_page(
    rooms_page: RoomsPage, page: Page
) -> None:
    """
    Test that the "Rooms" link opens the rooms page when another staff page is open
    """

    # Given
    rooms_page.header.open_bookings()
    expect(page).to_have_url(urljoin(settings.base_url, BookingsPage.PATH))

    # When
    rooms_page.header.open_rooms()

    # Then
    expect(page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))
    RoomsPageAssertions(rooms_page).has_table()
