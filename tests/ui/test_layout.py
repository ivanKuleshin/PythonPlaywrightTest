"""UI tests for the page layout: no page scrolls sideways, on desktop or on a phone."""

import pytest
from playwright.sync_api import Page, expect

from api.models.responses.booking_response import BookingResponse
from api.models.responses.room_response import RoomResponse
from assertions.common_assertions import assert_no_horizontal_scroll
from models.user_model import UserModel
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.admin_users_page import AdminUsersPage
from pages.private.bookings_page import BookingsPage
from pages.private.receptionist_rooms_page import ReceptionistRoomsPage
from pages.private.receptionist_users_page import ReceptionistUsersPage
from pages.public.about_page import AboutPage
from pages.public.booking_confirmation_page import BookingConfirmationPage
from pages.public.contact_page import ContactPage
from pages.public.home_page import HomePage
from pages.public.login_page import LoginPage
from pages.public.public_page import PublicPage
from pages.public.room_details_page import RoomDetailsPage


@pytest.mark.regression
@pytest.mark.parametrize(
    "page_class",
    [
        pytest.param(AboutPage, id="about"),
        pytest.param(ContactPage, id="contact"),
        pytest.param(LoginPage, id="login"),
    ],
)
def test_static_public_page_has_no_horizontal_scroll(
    page: Page, page_class: type[PublicPage]
) -> None:
    """
    Test that the About, Contact and Sign-in pages do not scroll sideways
    """

    # Given
    public_page: PublicPage = page_class(page)

    # When
    public_page.open()
    expect(public_page.heading).to_be_visible()

    # Then
    assert_no_horizontal_scroll(public_page)


@pytest.mark.regression
def test_home_page_has_no_horizontal_scroll(api_room: RoomResponse, page: Page) -> None:
    """
    Test that the home page with search results does not scroll sideways
    """

    # Given
    home_page: HomePage = HomePage(page)

    # When
    home_page.open()
    expect(home_page.get_room_card(api_room.number)).to_be_visible()

    # Then
    assert_no_horizontal_scroll(home_page)


@pytest.mark.regression
def test_room_page_has_no_horizontal_scroll(api_room: RoomResponse, page: Page) -> None:
    """
    Test that the room page with the booking form does not scroll sideways
    """

    # Given
    room_page: RoomDetailsPage = RoomDetailsPage(page)

    # When
    room_page.open_room(api_room.number)
    expect(room_page.book_button).to_be_visible()

    # Then
    assert_no_horizontal_scroll(room_page)


@pytest.mark.regression
def test_confirmation_page_has_no_horizontal_scroll(
    api_booking: BookingResponse, page: Page
) -> None:
    """
    Test that the booking confirmation page does not scroll sideways
    """

    # Given
    confirmation_page: BookingConfirmationPage = BookingConfirmationPage(page)

    # When
    confirmation_page.open_booking(api_booking.reference)
    expect(confirmation_page.guest).to_have_text(api_booking.guest_name)

    # Then
    assert_no_horizontal_scroll(confirmation_page)


@pytest.mark.regression
def test_rooms_page_has_no_horizontal_scroll(
    api_room: RoomResponse, api_admin_rooms_page: AdminRoomsPage
) -> None:
    """
    Test that the rooms page with its table does not scroll sideways
    """

    # When
    expect(api_admin_rooms_page.get_row(api_room.number)).to_have_count(1)

    # Then
    assert_no_horizontal_scroll(api_admin_rooms_page)


@pytest.mark.regression
def test_bookings_page_has_no_horizontal_scroll(
    api_booking: BookingResponse, api_admin_bookings_page: BookingsPage
) -> None:
    """
    Test that the bookings page with its table does not scroll sideways
    """

    # When
    expect(api_admin_bookings_page.get_row(api_booking.guest_name)).to_have_count(1)

    # Then
    assert_no_horizontal_scroll(api_admin_bookings_page)


@pytest.mark.regression
def test_users_page_has_no_horizontal_scroll(
    api_receptionist: UserModel, api_admin_users_page: AdminUsersPage
) -> None:
    """
    Test that the users page with its table does not scroll sideways
    """

    # When
    expect(api_admin_users_page.get_row(api_receptionist.username)).to_have_count(1)

    # Then
    assert_no_horizontal_scroll(api_admin_users_page)


@pytest.mark.regression
def test_access_denied_page_has_no_horizontal_scroll(
    api_receptionist_rooms_page: ReceptionistRoomsPage,
) -> None:
    """
    Test that the "Access denied" page does not scroll sideways
    """

    # Given
    users_page: ReceptionistUsersPage = ReceptionistUsersPage(api_receptionist_rooms_page.page)

    # When
    users_page.open()
    expect(users_page.heading).to_be_visible()

    # Then
    assert_no_horizontal_scroll(users_page)
