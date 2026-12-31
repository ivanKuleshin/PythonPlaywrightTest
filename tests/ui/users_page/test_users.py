"""UI tests for the admin users page."""

from urllib.parse import urljoin

import pytest
from playwright.sync_api import expect

from api.models.requests.create_user_request import CreateUserRequest
from api.steps.user_steps_api import UserStepsApi
from assertions.admin_users_page_assertions import AdminUsersPageAssertions
from assertions.receptionist_users_page_assertions import ReceptionistUsersPageAssertions
from assertions.rooms_page_assertions import RoomsPageAssertions
from config import settings
from data_builders.api.user_builder_api import UserBuilderApi
from pages.private.admin_users_page import AdminUsersPage
from pages.private.receptionist_rooms_page import ReceptionistRoomsPage
from pages.private.receptionist_users_page import ReceptionistUsersPage
from pages.private.rooms_page import RoomsPage

_MESSAGE_ADDED: str = "User {username} added"
_ERROR_DUPLICATE: str = "user {username} already exists"


@pytest.mark.smoke
def test_added_user_shows_in_the_table(
    api_admin_users_page: AdminUsersPage, user_steps_api: UserStepsApi
) -> None:
    """
    Test that a user added through the form shows in the table, with a message
    """

    # Given
    new_user: CreateUserRequest = UserBuilderApi().build()
    user: str = new_user.username
    user_steps_api.track_user(user)

    # When
    api_admin_users_page.add_user(user, new_user.password)

    # Then
    expect(api_admin_users_page.error).to_be_empty()
    expect(api_admin_users_page.status).to_have_text(_MESSAGE_ADDED.format(username=user))

    users_checks: AdminUsersPageAssertions = AdminUsersPageAssertions(api_admin_users_page)
    users_checks.has_user(user)
    users_checks.has_active_state(user, active=True)


@pytest.mark.regression
def test_duplicate_username_is_rejected(
    api_admin_users_page: AdminUsersPage, user_steps_api: UserStepsApi
) -> None:
    """
    Test that adding a username that already exists shows an error and keeps one row
    """

    # Given
    new_user: CreateUserRequest = UserBuilderApi().build()
    user: str = new_user.username
    user_steps_api.track_user(user)
    api_admin_users_page.add_user(user, new_user.password)
    expect(api_admin_users_page.status).to_have_text(_MESSAGE_ADDED.format(username=user))

    # When
    api_admin_users_page.add_user(user, new_user.password)

    # Then
    expect(api_admin_users_page.error).to_have_text(_ERROR_DUPLICATE.format(username=user))
    expect(api_admin_users_page.get_row(user)).to_have_count(1)


@pytest.mark.regression
def test_deleted_user_leaves_the_table(
    api_admin_users_page: AdminUsersPage, user_steps_api: UserStepsApi
) -> None:
    """
    Test that deleting a user removes the row and shows the "deleted" message
    """

    # Given
    new_user: CreateUserRequest = UserBuilderApi().build()
    user: str = new_user.username
    user_steps_api.track_user(user)
    api_admin_users_page.add_user(user, new_user.password)
    AdminUsersPageAssertions(api_admin_users_page).has_user(user)

    # When
    api_admin_users_page.delete_user(user)

    # Then
    AdminUsersPageAssertions(api_admin_users_page).has_deleted_user(user)


@pytest.mark.regression
def test_own_account_cannot_be_deactivated_or_deleted(
    api_admin_users_page: AdminUsersPage,
) -> None:
    """
    Test that the signed-in admin's own row has a disabled switch and Delete button
    """

    # Given
    own_username: str = settings.admin_username

    # Then
    expect(api_admin_users_page.get_active_switch(own_username)).to_be_disabled()
    expect(api_admin_users_page.get_delete_button(own_username)).to_be_disabled()


@pytest.mark.regression
def test_receptionist_goes_back_to_rooms_from_access_denied(
    api_receptionist_rooms_page: ReceptionistRoomsPage,
) -> None:
    """
    Test that "Back to Rooms" on the "Access denied" page opens the rooms page
    """

    # Given
    users_page: ReceptionistUsersPage = ReceptionistUsersPage(api_receptionist_rooms_page.page)
    users_page.open()
    ReceptionistUsersPageAssertions(users_page).has_access_denied_view()

    # When
    users_page.back_to_rooms()

    # Then
    expect(users_page.page).to_have_url(urljoin(settings.base_url, RoomsPage.PATH))
    RoomsPageAssertions(api_receptionist_rooms_page).has_header()
