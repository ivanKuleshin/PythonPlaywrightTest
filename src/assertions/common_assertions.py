"""Checks shared by multiple pages."""

from playwright.sync_api import Locator, expect

from pages.base_page import BasePage


class FocusAssertionError(AssertionError):
    """A visible control did not receive the expected focus."""


def assert_focused(locator: Locator) -> None:
    """
    Check focus while keeping a missing or hidden control distinct from a focus mismatch
    """

    locator.wait_for(state="visible")
    try:
        expect(locator).to_be_focused()
    except AssertionError as error:
        raise FocusAssertionError(str(error)) from error


def assert_no_horizontal_scroll(base_page: BasePage) -> None:
    """
    Check that the page does not scroll sideways. Reads once, so wait for the content first
    """

    viewport: int = base_page.get_viewport_width()
    layout: int = base_page.get_layout_width()
    content: int = base_page.get_content_width()
    # a phone lays out a page without a viewport meta tag wider than its screen
    assert layout <= viewport, f"page is laid out {layout}px wide in a {viewport}px viewport"
    assert content <= layout, f"page content is {content}px wide in a {layout}px layout"
