from pathlib import Path

import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config: pytest.Config) -> None:
    """
    Anchor the HTML report to the project root, so it does not depend on the working directory.

    tryfirst=True is not strictly needed: pytest already calls this hook before pytest-html's,
    because plugins load before the root conftest.py. The decorator makes the order explicit.
    """

    if config.option.htmlpath:
        report_path: Path = config.rootpath / "resources" / "reports" / "pytest-report.html"
        config.option.htmlpath = str(report_path)
