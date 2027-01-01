"""UI tests for the Home page."""

from collections.abc import Callable
from datetime import date, timedelta
from urllib.parse import urljoin

import pytest
from playwright.sync_api import Page, expect

from api.mocks.clients.room_mock_client import RoomMockClient
from api.mocks.held_route_mock import HeldRouteMock
from api.mocks.route_mock import RouteMock
from api.models.responses.room_response import RoomResponse
from assertions.home_page_assertions import HomePageAssertions
from assertions.public_page_assertions import PublicPageAssertions
from config import settings
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.public.home_page import HomePage

_SEARCHING: str = "Searching…"
_NETWORK_ERROR: str = "Network error"


@pytest.mark.smoke
def test_signed_in_user_sees_logout_and_rooms_on_home_page(
    api_admin_rooms_page: AdminRoomsPage,
) -> None:
    """
    Test that a signed-in user sees "Log out" and "Rooms", not "Sign-in", on the home page
    """

    # When
    home_page: HomePage = HomePage(api_admin_rooms_page.page)
    home_page.open()

    # Then
    HomePageAssertions(home_page).is_ready()
    PublicPageAssertions(home_page).has_signed_in_header()


@pytest.mark.smoke
def test_signed_out_visitor_sees_sign_in_on_home_page(home_page: HomePage) -> None:
    """
    Test that a signed-out visitor sees only "Sign-in" on the home page
    """

    # Then
    HomePageAssertions(home_page).is_ready()
    PublicPageAssertions(home_page).has_signed_out_header()


@pytest.mark.smoke
def test_staff_home_link_opens_the_public_home_page(api_admin_rooms_page: AdminRoomsPage) -> None:
    """
    Test that "Home" in the staff header opens the public home page, still signed in
    """

    # When
    api_admin_rooms_page.header.open_home()

    # Then
    home_page: HomePage = HomePage(api_admin_rooms_page.page)
    expect(api_admin_rooms_page.page).to_have_url(urljoin(settings.base_url, HomePage.PATH))
    HomePageAssertions(home_page).is_ready()
    PublicPageAssertions(home_page).has_signed_in_header()


@pytest.mark.smoke
def test_search_on_home_page_shows_the_number_of_available_rooms(home_page: HomePage) -> None:
    """
    Test that "Search" on the home page shows how many rooms are available
    """

    # When
    home_page.search()

    # Then
    HomePageAssertions(home_page).has_search_result()


@pytest.mark.regression
@pytest.mark.parametrize(
    "submit",
    [
        pytest.param(lambda home: home.search_button.dblclick(), id="double-click-search"),
        pytest.param(lambda home: home.submit_with_enter(3), id="enter-three-times-in-guests"),
    ],
)
def test_repeated_submit_shows_loading_and_sends_one_search(
    api_room: RoomResponse,
    home_page: HomePage,
    room_mock: RoomMockClient,
    submit: Callable[[HomePage], None],
) -> None:
    """
    Test that a running search shows "Searching…", disables "Search", removes the old cards
    and is sent only once
    """

    # Given
    expect(home_page.get_room_card(api_room.number)).to_be_visible()
    search: HeldRouteMock = room_mock.hold_search()

    # When
    with search.expect_request():
        submit(home_page)

    # Then
    expect(home_page.search_status).to_have_text(_SEARCHING)
    expect(home_page.search_button).to_be_disabled()
    expect(home_page.cards).to_have_count(0)
    assert search.count == 1


@pytest.mark.regression
def test_answered_search_shows_the_rooms_again(
    api_room: RoomResponse, home_page: HomePage, room_mock: RoomMockClient
) -> None:
    """
    Test that the count and the cards replace "Searching…" when the answer arrives
    """

    # Given
    search: HeldRouteMock = room_mock.hold_search()
    with search.expect_request():
        home_page.click_search()
    expect(home_page.search_status).to_have_text(_SEARCHING)

    # When
    search.release()

    # Then
    expect(home_page.get_room_card(api_room.number)).to_be_visible()
    expect(home_page.search_button).to_be_enabled()
    HomePageAssertions(home_page).has_search_result()


@pytest.mark.regression
def test_failed_search_shows_a_network_error_and_keeps_the_values(
    api_room: RoomResponse, home_page: HomePage, room_mock: RoomMockClient
) -> None:
    """
    Test that a blocked search shows "Network error" instead of results and keeps the form
    """

    # Given
    checkin: str = (date.today() + timedelta(days=30)).isoformat()
    checkout: str = (date.today() + timedelta(days=32)).isoformat()
    home_page.checkin_input.fill(checkin)
    home_page.checkout_input.fill(checkout)
    expect(home_page.get_room_card(api_room.number)).to_be_visible()
    search: RouteMock = room_mock.block_search()

    # When
    with search.expect_failure():
        home_page.click_search()

    # Then
    expect(home_page.error).to_have_text(_NETWORK_ERROR)
    expect(home_page.search_status).to_be_empty()
    expect(home_page.cards).to_have_count(0)
    expect(home_page.search_button).to_be_enabled()
    expect(home_page.checkin_input).to_have_value(checkin)
    expect(home_page.checkout_input).to_have_value(checkout)


@pytest.mark.regression
def test_search_works_again_after_a_failed_search(
    api_room: RoomResponse, home_page: HomePage, room_mock: RoomMockClient
) -> None:
    """
    Test that a new search after a network error removes the error and shows the rooms
    """

    # Given
    search: RouteMock = room_mock.block_search()
    with search.expect_failure():
        home_page.click_search()
    expect(home_page.error).to_have_text(_NETWORK_ERROR)
    search.remove()

    # When
    home_page.search()

    # Then
    expect(home_page.error).to_be_empty()
    expect(home_page.get_room_card(api_room.number)).to_be_visible()
    HomePageAssertions(home_page).has_search_result()


@pytest.mark.regression
def test_failed_search_on_page_load_shows_a_network_error(
    page: Page, room_mock: RoomMockClient
) -> None:
    """
    Test that a blocked search on page load shows "Network error" with the default form
    """

    # Given
    today: date = date.today()
    home_page: HomePage = HomePage(page)
    search: RouteMock = room_mock.block_search()

    # When
    with search.expect_failure():
        home_page.open()

    # Then
    expect(home_page.error).to_have_text(_NETWORK_ERROR)
    expect(home_page.search_status).to_be_empty()
    expect(home_page.cards).to_have_count(0)
    expect(home_page.search_button).to_be_enabled()
    expect(home_page.checkin_input).to_have_value(today.isoformat())
    expect(home_page.checkout_input).to_have_value((today + timedelta(days=1)).isoformat())
    expect(home_page.room_type_select).to_have_value("")
    expect(home_page.guests_input).to_have_value("2")
