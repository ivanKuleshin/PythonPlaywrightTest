"""Expected failures for documented cross-browser findings."""

import pytest

from assertions.common_assertions import FocusAssertionError

# Pytest evaluates this string as a condition for macOS WebKit, not as a constant:
# the project runs one browser at a time, so Chromium must not be marked in combined runs.
_MACOS_WEBKIT: str = "sys.platform == 'darwin' and config.getoption('browser') == ['webkit']"

MACOS_WEBKIT_TAB_FOCUS: pytest.MarkDecorator = pytest.mark.xfail(
    _MACOS_WEBKIT,
    reason="macOS WebKit's limited keyboard mode skips some controls when pressing Tab",
    raises=FocusAssertionError,
    strict=True,
)

MACOS_WEBKIT_DIALOG_FOCUS: pytest.MarkDecorator = pytest.mark.xfail(
    _MACOS_WEBKIT,
    reason="macOS WebKit does not restore focus to Edit after opening the dialog by mouse",
    raises=FocusAssertionError,
    strict=True,
)
