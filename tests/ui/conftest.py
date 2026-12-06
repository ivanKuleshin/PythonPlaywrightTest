"""Fixtures for the browser UI tests."""

import pytest
from playwright.sync_api import Page, expect

from pages.login_page import LoginPage


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    """
    Open the login page and check that it is ready
    """

    login: LoginPage = LoginPage(page)
    login.open()
    expect(page).to_have_title("Hotel app - Sign in")
    # check username input
    expect(login.username_input).to_be_visible()
    expect(login.username_input).to_be_editable()

    # check password input
    expect(login.password_input).to_be_visible()
    expect(login.password_input).to_be_editable()

    # check sign-in button
    expect(login.sign_in_button).to_be_visible()
    expect(login.sign_in_button).to_be_enabled()
    return login
