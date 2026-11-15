from pathlib import Path

import pytest

from utils import get_env_variable


# scope="session" means the fixture is created once per test session, not per test function
@pytest.fixture(scope="session")
def api_token() -> str:
    # This file is in tests/gorest/, so the shared tests/.env is one folder up
    env_file: Path = Path(__file__).parents[1] / ".env"
    return get_env_variable("MY_TOKEN", env_file)
