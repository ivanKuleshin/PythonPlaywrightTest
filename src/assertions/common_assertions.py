"""Checks shared by multiple pages."""

from playwright.sync_api import Locator, expect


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
