"""Expected failures for documented app defects and cross-browser findings."""

import pytest

from assertions.common_assertions import (
    FocusAssertionError,
    NoPendingStateError,
    SilentFailureError,
)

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

SILENT_FAILURE: pytest.MarkDecorator = pytest.mark.xfail(
    reason="App defect: a failed request shows no error message",
    raises=SilentFailureError,
    strict=True,
)

NO_PENDING_STATE: pytest.MarkDecorator = pytest.mark.xfail(
    reason="App defect: the button stays enabled while its request runs",
    raises=NoPendingStateError,
    strict=True,
)
