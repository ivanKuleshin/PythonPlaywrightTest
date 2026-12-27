"""Hooks and browser fixtures shared by all framework tests."""

from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import BrowserContext, expect
from pytest_playwright.pytest_playwright import CreateContextCallback

from config import settings

# Test folders whose name is also a marker registered in pyproject.toml.
_LAYER_MARKERS: tuple[str, ...] = ("api", "ui", "e2e")

# The relative defaults from `addopts` in pyproject.toml; `pytest_configure` moves only these.
_DEFAULT_HTML: str = "resources/reports/pytest-report.html"
_DEFAULT_OUTPUT: str = "resources/playwright-results"

# The emulated devices (`--device`) and the browsers each one runs on. Without `--device` the run
# is desktop. Android ships no Safari engine, so Pixel 7 has no WebKit run.
_DEVICE_BROWSERS: dict[str, tuple[str, ...]] = {
    "Pixel 7": ("chromium",),
    "iPhone 15": ("chromium", "webkit"),
}

# Runs once when pytest loads this file; applies to every expect(...) in the session.
expect.set_options(timeout=settings.expect_timeout_ms)


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config: pytest.Config) -> None:
    """
    Anchor the HTML report and the failure artifacts to the project root.

    The paths in pyproject.toml are relative to the working directory, and an IDE runs tests
    from the test's folder. Without this, a run from the IDE writes a stray `tests/resources/`.
    A path given on the command line (`--html`, `--output`) is kept, so parallel CI jobs can
    write to separate folders; only the default values are moved.

    Also stop a run with a device and browser that we do not support.
    """

    _check_device(config)

    resources: Path = config.rootpath / "resources"
    if config.option.htmlpath and str(config.option.htmlpath) == _DEFAULT_HTML:
        config.option.htmlpath = str(resources / "reports" / "pytest-report.html")
    if config.option.output and str(config.option.output) == _DEFAULT_OUTPUT:
        config.option.output = str(resources / "playwright-results")


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """
    Mark each test with its layer (`api`, `ui` or `e2e`) from the folder it lives in
    """

    tests_dir: Path = config.rootpath / "tests"
    for item in items:
        if not item.path.is_relative_to(tests_dir):
            continue
        # tests/ui/login_page/test_login.py -> "ui"
        layer: str = item.path.relative_to(tests_dir).parts[0]
        if layer in _LAYER_MARKERS:
            item.add_marker(layer)


@pytest.fixture(scope="session")
def base_url() -> str:
    """
    Override pytest-playwright's base_url so page.goto("/login") opens the Hotel app
    """

    return settings.base_url


@pytest.fixture
def new_context(new_context: CreateContextCallback) -> CreateContextCallback:
    """
    Wrap pytest-playwright's context factory, which also builds `context`, to shorten the
    action timeout of every browser session
    """

    def _new_context(*args: Any, **kwargs: Any) -> BrowserContext:
        context: BrowserContext = new_context(*args, **kwargs)
        context.set_default_timeout(settings.action_timeout_ms)
        return context

    return _new_context


def _check_device(config: pytest.Config) -> None:
    device: str | None = config.getoption("--device")
    if device is None:
        return
    if device not in _DEVICE_BROWSERS:
        supported: str = ", ".join(f'"{name}"' for name in _DEVICE_BROWSERS)
        raise pytest.UsageError(f'Unsupported --device "{device}". Use one of: {supported}.')
    # pytest-playwright ignores the device's own browser: without --browser it is Chromium
    for browser in config.getoption("--browser") or ["chromium"]:
        if browser not in _DEVICE_BROWSERS[device]:
            allowed: str = " or ".join(_DEVICE_BROWSERS[device])
            raise pytest.UsageError(
                f'--device "{device}" does not support --browser {browser}. Use {allowed}.'
            )
