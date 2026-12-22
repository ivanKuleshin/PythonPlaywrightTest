"""UI tests for the theme switcher in the page header."""

import pytest
from playwright.sync_api import Page, expect

from pages.public.home_page import HomePage

_AUTO: str = "Theme: Auto"
_LIGHT: str = "Theme: Light"
_DARK: str = "Theme: Dark"


@pytest.fixture
def home_page(page: Page) -> HomePage:
    """
    Open the home page with the default theme
    """

    home_page: HomePage = HomePage(page)
    home_page.open()
    expect(home_page.header.theme_toggle).to_have_text(_AUTO)
    return home_page


@pytest.mark.regression
@pytest.mark.parametrize(
    ("clicks_before", "start_label", "next_label", "next_theme"),
    [
        pytest.param(0, _AUTO, _LIGHT, "light", id="auto-to-light"),
        pytest.param(1, _LIGHT, _DARK, "dark", id="light-to-dark"),
    ],
)
def test_theme_switcher_moves_to_the_next_theme(
    home_page: HomePage, clicks_before: int, start_label: str, next_label: str, next_theme: str
) -> None:
    """
    Test that a click moves the theme from Auto to Light and from Light to Dark
    """

    # Given
    for _ in range(clicks_before):
        home_page.header.theme_toggle.click()
    expect(home_page.header.theme_toggle).to_have_text(start_label)

    # When
    home_page.header.theme_toggle.click()

    # Then
    expect(home_page.header.theme_toggle).to_have_text(next_label)
    expect(home_page.page_root).to_have_attribute("data-theme", next_theme)


@pytest.mark.regression
def test_theme_switcher_returns_to_auto_after_dark(home_page: HomePage) -> None:
    """
    Test that a click on the Dark theme goes back to Auto
    """

    # Given
    home_page.header.theme_toggle.click()
    home_page.header.theme_toggle.click()
    expect(home_page.header.theme_toggle).to_have_text(_DARK)

    # When
    home_page.header.theme_toggle.click()

    # Then
    expect(home_page.header.theme_toggle).to_have_text(_AUTO)
    expect(home_page.page_root).not_to_have_attribute("data-theme", "light")
    expect(home_page.page_root).not_to_have_attribute("data-theme", "dark")


@pytest.mark.regression
def test_chosen_theme_is_kept_after_reload(home_page: HomePage) -> None:
    """
    Test that the chosen theme is saved and still applied after the page is reloaded
    """

    # Given
    home_page.header.theme_toggle.click()
    expect(home_page.header.theme_toggle).to_have_text(_LIGHT)

    # When
    home_page.page.reload()

    # Then
    expect(home_page.header.theme_toggle).to_have_text(_LIGHT)
    expect(home_page.page_root).to_have_attribute("data-theme", "light")
