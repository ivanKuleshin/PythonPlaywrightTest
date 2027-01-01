"""Register the fixture modules; pytest allows `pytest_plugins` only in the root conftest."""

pytest_plugins: list[str] = [
    "tests.fixtures.api_fixtures",
    "tests.fixtures.mock_fixtures",
    "tests.fixtures.pages_fixtures",
]
