"""Register the fixture modules; pytest allows `pytest_plugins` only in the root conftest."""

pytest_plugins: list[str] = [
    "tests.fixtures.api_fixtures",
    "tests.fixtures.bookings_fixtures",
    "tests.fixtures.contact_fixtures",
    "tests.fixtures.pages_fixtures",
    "tests.fixtures.rooms_fixtures",
    "tests.fixtures.steps_fixtures",
    "tests.fixtures.users_fixtures",
]
