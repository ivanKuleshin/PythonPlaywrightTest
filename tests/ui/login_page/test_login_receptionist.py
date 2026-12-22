"""UI tests for signing in and out as a receptionist, and for what that role may open."""

from urllib.parse import urljoin

import pytest
from playwright.sync_api import Page, expect
from tests.fixtures.pages_fixtures import OpenLoginPage

from assertions.admin_rooms_page_assertions import AdminRoomsPageAssertions
from assertions.admin_users_page_assertions import AdminUsersPageAssertions
from assertions.bookings_page_assertions import BookingsPageAssertions
from assertions.header_assertions import PrivateHeaderAssertions
from assertions.login_page_assertions import LoginPageAssertions
from assertions.receptionist_rooms_page_assertions import ReceptionistRoomsPageAssertions
from assertions.receptionist_users_page_assertions import ReceptionistUsersPageAssertions
from assertions.rooms_page_assertions import RoomsPageAssertions
from config import settings
from data_builders.user_builder import (
    ACCOUNT_DISABLED_MESSAGE,
    INVALID_CREDENTIALS_MESSAGE,
    RECEPTIONIST_ROLE_LABEL,
    WRONG_PASSWORD,
)
from models.user_model import UserModel
from pages.private.admin_rooms_page import AdminRoomsPage
from pages.private.admin_users_page import AdminUsersPage
from pages.private.bookings_page import BookingsPage
from pages.private.receptionist_rooms_page import ReceptionistRoomsPage
from pages.private.receptionist_users_page import ReceptionistUsersPage
from pages.private.rooms_page import RoomsPage
from pages.private.users_page import UsersPage
from pages.public.login_page import LoginPage


@pytest.fixture
def new_admin_users_page(
    api_receptionist: UserModel, open_login_page: OpenLoginPage
) -> AdminUsersPage:
    """
    Sign in as admin in a second browser session and open the users page.

    It is loaded once, so request it after the fixtures that change the receptionist.
    """

    session_page: LoginPage = open_login_page()
    session_page.login()
    AdminRoomsPageAssertions(AdminRoomsPage(session_page.page)).is_ready()

    new_admin_users_page: AdminUsersPage = AdminUsersPage(session_page.page)
    new_admin_users_page.open()
    users_page_assertions: AdminUsersPageAssertions = AdminUsersPageAssertions(new_admin_users_page)
    users_page_assertions.is_ready()
    users_page_assertions.has_user(api_receptionist.username)
    return new_admin_users_page


@pytest.mark.smoke
def test_receptionist_signs_in(api_receptionist: UserModel, login_page: LoginPage) -> None:
    """
    Test that a receptionist's credentials open the rooms page under the receptionist's name
    """

    # When
    login_page.login(api_receptionist.username, api_receptionist.password)

    # Then
    ReceptionistRoomsPageAssertions(
        ReceptionistRoomsPage(login_page.page)
    ).has_signed_in_receptionist(api_receptionist.username, RECEPTIONIST_ROLE_LABEL)


@pytest.mark.regression
def test_receptionist_wrong_password_is_rejected(
    api_receptionist: UserModel, login_page: LoginPage
) -> None:
    """
    Test that a receptionist's wrong password shows an error and keeps the sign-in page
    """

    # When
    login_page.login(api_receptionist.username, WRONG_PASSWORD)

    # Then
    LoginPageAssertions(login_page).has_rejected_login(INVALID_CREDENTIALS_MESSAGE)


@pytest.mark.regression
def test_receptionist_wrong_password_does_not_grant_access(
    api_receptionist: UserModel, login_page: LoginPage
) -> None:
    """
    Test that after a receptionist's failed login the rooms page still asks to sign in
    """

    # Given
    login_page.login(api_receptionist.username, WRONG_PASSWORD)
    LoginPageAssertions(login_page).has_error(INVALID_CREDENTIALS_MESSAGE)

    # When
    RoomsPage(login_page.page).open()

    # Then
    LoginPageAssertions(login_page).is_shown_for_next(RoomsPage.PATH)


@pytest.mark.regression
def test_disabled_receptionist_cannot_sign_in(
    api_disabled_receptionist: UserModel, login_page: LoginPage
) -> None:
    """
    Test that a disabled account with the correct password shows "account is disabled"
    """

    # When
    login_page.login(
        api_disabled_receptionist.username,
        api_disabled_receptionist.password,
    )

    # Then
    LoginPageAssertions(login_page).has_rejected_login(ACCOUNT_DISABLED_MESSAGE)


@pytest.mark.regression
def test_disabled_receptionist_gets_no_access(
    api_disabled_receptionist: UserModel, login_page: LoginPage
) -> None:
    """
    Test that after a disabled receptionist's login attempt the rooms page still asks to sign in
    """

    # Given
    login_page.login(
        api_disabled_receptionist.username,
        api_disabled_receptionist.password,
    )
    LoginPageAssertions(login_page).has_error(ACCOUNT_DISABLED_MESSAGE)

    # When
    RoomsPage(login_page.page).open()

    # Then
    LoginPageAssertions(login_page).is_shown_for_next(RoomsPage.PATH)


@pytest.mark.regression
def test_re_enabled_receptionist_can_sign_in(
    api_disabled_receptionist: UserModel,
    login_page: LoginPage,
    new_admin_users_page: AdminUsersPage,
) -> None:
    """
    Test that the same filled form signs in once an admin turns the account on again
    """

    # Given
    username: str = api_disabled_receptionist.username
    login_page.login(username, api_disabled_receptionist.password)
    LoginPageAssertions(login_page).has_error(ACCOUNT_DISABLED_MESSAGE)

    # re-enable the receptionist user
    new_admin_users_page.set_active(username, True)
    assert api_disabled_receptionist.read_active() == True
    AdminUsersPageAssertions(new_admin_users_page).has_active_state(username, True)

    # When
    login_page.sign_in_button.click()

    # Then
    ReceptionistRoomsPageAssertions(
        ReceptionistRoomsPage(login_page.page)
    ).has_signed_in_receptionist(username, RECEPTIONIST_ROLE_LABEL)


@pytest.mark.regression
def test_disabling_a_receptionist_revokes_the_session(
    api_receptionist: UserModel,
    receptionist_rooms_page: ReceptionistRoomsPage,
    new_admin_users_page: AdminUsersPage,
) -> None:
    """
    Test that a signed-in receptionist whom an admin disables is asked to sign in after a reload
    """

    # Given
    new_admin_users_page.set_active(api_receptionist.username, False)
    AdminUsersPageAssertions(new_admin_users_page).has_active_state(
        api_receptionist.username, False
    )

    # When
    receptionist_rooms_page.page.reload()

    # Then
    LoginPageAssertions(LoginPage(receptionist_rooms_page.page)).is_shown_for_next(RoomsPage.PATH)


@pytest.mark.regression
def test_re_enabling_does_not_restore_a_revoked_session(
    api_receptionist: UserModel,
    receptionist_rooms_page: ReceptionistRoomsPage,
    new_admin_users_page: AdminUsersPage,
) -> None:
    """
    Test that the old session stays revoked after an admin turns the account on again
    """

    # Given
    users: AdminUsersPageAssertions = AdminUsersPageAssertions(new_admin_users_page)
    new_admin_users_page.set_active(api_receptionist.username, False)
    users.has_active_state(api_receptionist.username, False)
    new_admin_users_page.set_active(api_receptionist.username, True)
    users.has_active_state(api_receptionist.username, True)

    # When
    receptionist_rooms_page.open()

    # Then
    LoginPageAssertions(LoginPage(receptionist_rooms_page.page)).is_shown_for_next(RoomsPage.PATH)


@pytest.mark.regression
@pytest.mark.parametrize(
    "page_class",
    [
        pytest.param(UsersPage, id="users"),
        pytest.param(BookingsPage, id="bookings"),
    ],
)
def test_signed_out_visitor_of_a_staff_page_is_sent_to_login(
    page: Page, page_class: type[UsersPage] | type[BookingsPage]
) -> None:
    """
    Test that the users and bookings pages redirect a signed-out visitor to the sign-in page
    """

    # Given
    staff_page: UsersPage | BookingsPage = page_class(page)

    # When
    staff_page.open()

    # Then
    LoginPageAssertions(LoginPage(page)).is_shown_for_next(staff_page.PATH)


@pytest.mark.regression
def test_receptionist_is_denied_the_users_page(
    api_receptionist: UserModel, login_page: LoginPage
) -> None:
    """
    Test that signing in from the users page redirect shows "Access denied" to a receptionist
    """

    # Given
    users_page: ReceptionistUsersPage = ReceptionistUsersPage(login_page.page)
    users_page.open()
    LoginPageAssertions(login_page).is_shown_for_next(UsersPage.PATH)

    # When
    login_page.login(api_receptionist.username, api_receptionist.password)

    # Then
    ReceptionistUsersPageAssertions(users_page).has_access_denied_view()
    header: PrivateHeaderAssertions = PrivateHeaderAssertions(users_page.header)
    # the name goes first: "Users" is also hidden while the role is unknown
    header.has_current_user(api_receptionist.username, RECEPTIONIST_ROLE_LABEL)
    header.has_bookings_link_only()
    expect(login_page.page).to_have_url(urljoin(settings.base_url, UsersPage.PATH))


@pytest.mark.regression
def test_receptionist_goes_back_to_rooms_from_access_denied(
    receptionist_rooms_page: ReceptionistRoomsPage,
) -> None:
    """
    Test that "Back to Rooms" on the "Access denied" page opens the rooms page
    """

    # Given
    users_page: ReceptionistUsersPage = ReceptionistUsersPage(receptionist_rooms_page.page)
    users_page.open()
    ReceptionistUsersPageAssertions(users_page).has_access_denied_view()

    # When
    users_page.back_to_rooms()

    # Then
    expect(users_page.page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))
    RoomsPageAssertions(receptionist_rooms_page).has_header()


@pytest.mark.regression
def test_receptionist_returns_to_bookings_after_sign_in(
    api_receptionist: UserModel, login_page: LoginPage
) -> None:
    """
    Test that signing in after the redirect from the bookings page opens the bookings page
    """

    # Given
    bookings_page: BookingsPage = BookingsPage(login_page.page)
    bookings_page.open()
    LoginPageAssertions(login_page).is_shown_for_next(BookingsPage.PATH)

    # When
    login_page.login(api_receptionist.username, api_receptionist.password)

    # Then
    BookingsPageAssertions(bookings_page).has_signed_in_user(
        api_receptionist.username, RECEPTIONIST_ROLE_LABEL
    )


@pytest.mark.regression
def test_receptionist_logout_opens_the_login_page(
    receptionist_rooms_page: ReceptionistRoomsPage,
) -> None:
    """
    Test that "Log out" takes a receptionist to the sign-in page
    """

    # When
    receptionist_rooms_page.header.logout()

    # Then
    LoginPageAssertions(LoginPage(receptionist_rooms_page.page)).has_usable_form()
    expect(receptionist_rooms_page.page).to_have_url(urljoin(settings.base_url, LoginPage.PATH))


@pytest.mark.regression
def test_receptionist_back_after_logout_shows_the_login_page(
    receptionist_rooms_page: ReceptionistRoomsPage,
) -> None:
    """
    Test that the Back button after a receptionist's logout does not show the rooms
    """

    # Given
    login_page: LoginPage = LoginPage(receptionist_rooms_page.page)
    receptionist_rooms_page.header.logout()
    LoginPageAssertions(login_page).has_usable_form()

    # When
    receptionist_rooms_page.page.go_back()

    # Then
    LoginPageAssertions(login_page).is_shown_for_next(RoomsPage.PATH)
    expect(receptionist_rooms_page.table).to_have_count(0)


@pytest.mark.regression
def test_receptionist_cannot_open_bookings_after_logout(
    receptionist_rooms_page: ReceptionistRoomsPage,
) -> None:
    """
    Test that the bookings page asks to sign in after a receptionist's logout
    """

    # Given
    login_page: LoginPage = LoginPage(receptionist_rooms_page.page)
    receptionist_rooms_page.header.logout()
    LoginPageAssertions(login_page).has_usable_form()

    # When
    BookingsPage(receptionist_rooms_page.page).open()

    # Then
    LoginPageAssertions(login_page).is_shown_for_next(BookingsPage.PATH)


@pytest.mark.regression
def test_deleting_a_receptionist_revokes_the_session(
    api_receptionist: UserModel,
    receptionist_rooms_page: ReceptionistRoomsPage,
    new_admin_users_page: AdminUsersPage,
) -> None:
    """
    Test that a signed-in receptionist whom an admin deletes is asked to sign in
    """

    # Given
    new_admin_users_page.delete_user(api_receptionist.username)
    AdminUsersPageAssertions(new_admin_users_page).has_deleted_user(api_receptionist.username)

    # When
    receptionist_rooms_page.open()

    # Then
    LoginPageAssertions(LoginPage(receptionist_rooms_page.page)).is_shown_for_next(RoomsPage.PATH)


@pytest.mark.regression
def test_deleted_receptionist_cannot_sign_in_again(
    api_receptionist: UserModel,
    receptionist_rooms_page: ReceptionistRoomsPage,
    new_admin_users_page: AdminUsersPage,
) -> None:
    """
    Test that the former credentials of a deleted receptionist are rejected
    """

    # Given
    login_page: LoginPage = LoginPage(receptionist_rooms_page.page)
    new_admin_users_page.delete_user(api_receptionist.username)
    AdminUsersPageAssertions(new_admin_users_page).has_deleted_user(api_receptionist.username)
    receptionist_rooms_page.open()
    LoginPageAssertions(login_page).is_shown_for_next(RoomsPage.PATH)

    # When
    login_page.login(api_receptionist.username, api_receptionist.password)

    # Then
    login: LoginPageAssertions = LoginPageAssertions(login_page)
    login.has_error(INVALID_CREDENTIALS_MESSAGE)
    login.is_shown_for_next(RoomsPage.PATH)
