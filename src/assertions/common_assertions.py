"""Checks shared by multiple pages."""

import re

from playwright.sync_api import Locator, expect

from pages.base_page import BasePage


class FocusAssertionError(AssertionError):
    """A visible control did not receive the expected focus."""


class SilentFailureError(AssertionError):
    """A failed action showed no error message."""


class NoPendingStateError(AssertionError):
    """A button stayed enabled while its request was running."""


def assert_focused(locator: Locator) -> None:
    """
    Check focus while keeping a missing or hidden control distinct from a focus mismatch
    """

    locator.wait_for(state="visible")
    try:
        expect(locator).to_be_focused()
    except AssertionError as error:
        raise FocusAssertionError(str(error)) from error


def assert_error_shown(locator: Locator) -> None:
    """
    Check for an error text while keeping a missing error area distinct from an empty one
    """

    # attached, not visible: an empty message element has no size
    locator.wait_for(state="attached")
    try:
        expect(locator).to_have_text(re.compile(r"\S"))
    except AssertionError as error:
        raise SilentFailureError(str(error)) from error


def assert_disabled_while_sending(locator: Locator) -> None:
    """
    Check that a button is disabled, keeping a missing or hidden button distinct from an enabled one
    """

    locator.wait_for(state="visible")
    try:
        expect(locator).to_be_disabled()
    except AssertionError as error:
        raise NoPendingStateError(str(error)) from error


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
