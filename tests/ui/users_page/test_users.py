"""UI tests for the admin users page."""

import pytest
from playwright.sync_api import expect

from api.models.requests.create_user_request import CreateUserRequest
from api.steps.user_steps import UserSteps
from assertions.admin_users_page_assertions import AdminUsersPageAssertions
from config import settings
from data_builders.user_builder import UserBuilder
from pages.private.admin_users_page import AdminUsersPage

_MESSAGE_ADDED: str = "User {username} added"
_ERROR_DUPLICATE: str = "user {username} already exists"


@pytest.mark.smoke
def test_added_user_shows_in_the_table(
    signed_in_admin_users_page: AdminUsersPage, user_steps: UserSteps
) -> None:
    """
    Test that a user added through the form shows in the table, with a message
    """

    # Given
    new_user: CreateUserRequest = UserBuilder().build()
    user: str = new_user.username
    user_steps.track_user(user)

    # When
    signed_in_admin_users_page.add_user(user, new_user.password)

    # Then
    expect(signed_in_admin_users_page.error).to_be_empty()
    expect(signed_in_admin_users_page.status).to_have_text(_MESSAGE_ADDED.format(username=user))

    users_checks: AdminUsersPageAssertions = AdminUsersPageAssertions(signed_in_admin_users_page)
    users_checks.has_user(user)
    users_checks.has_active_state(user, active=True)


@pytest.mark.regression
def test_duplicate_username_is_rejected(
    signed_in_admin_users_page: AdminUsersPage, user_steps: UserSteps
) -> None:
    """
    Test that adding a username that already exists shows an error and keeps one row
    """

    # Given
    new_user: CreateUserRequest = UserBuilder().build()
    user: str = new_user.username
    user_steps.track_user(user)
    signed_in_admin_users_page.add_user(user, new_user.password)
    expect(signed_in_admin_users_page.status).to_have_text(_MESSAGE_ADDED.format(username=user))

    # When
    signed_in_admin_users_page.add_user(user, new_user.password)

    # Then
    expect(signed_in_admin_users_page.error).to_have_text(_ERROR_DUPLICATE.format(username=user))
    expect(signed_in_admin_users_page.get_row(user)).to_have_count(1)


@pytest.mark.regression
def test_deleted_user_leaves_the_table(
    signed_in_admin_users_page: AdminUsersPage, user_steps: UserSteps
) -> None:
    """
    Test that deleting a user removes the row and shows the "deleted" message
    """

    # Given
    new_user: CreateUserRequest = UserBuilder().build()
    user: str = new_user.username
    user_steps.track_user(user)
    signed_in_admin_users_page.add_user(user, new_user.password)
    AdminUsersPageAssertions(signed_in_admin_users_page).has_user(user)

    # When
    signed_in_admin_users_page.delete_user(user)

    # Then
    AdminUsersPageAssertions(signed_in_admin_users_page).has_deleted_user(user)


@pytest.mark.regression
def test_own_account_cannot_be_deactivated_or_deleted(
    signed_in_admin_users_page: AdminUsersPage,
) -> None:
    """
    Test that the signed-in admin's own row has a disabled switch and Delete button
    """

    # Given
    own_username: str = settings.admin_username

    # Then
    expect(signed_in_admin_users_page.get_active_switch(own_username)).to_be_disabled()
    expect(signed_in_admin_users_page.get_delete_button(own_username)).to_be_disabled()
