import pytest
from user_keys import UserKey


@pytest.fixture
def standard_user_credentials() -> dict[str, str]:
    # saucedemo.com accepts 'standard_user' with the shared password 'secret_sauce'
    return {"username": "standard_user", "password": "secret_sauce"}


@pytest.fixture
def visual_user_credentials() -> dict[str, str]:
    # saucedemo.com accepts 'visual_user' with the same shared password 'secret_sauce'
    return {"username": "visual_user", "password": "secret_sauce"}


@pytest.fixture
def saucedemo_users(
    standard_user_credentials: dict[str, str],
    visual_user_credentials: dict[str, str],
) -> dict[UserKey, dict[str, str]]:
    # map of user key -> login values, built from the single-user fixtures above
    return {
        UserKey.STANDARD_USER: standard_user_credentials,
        UserKey.VISUAL_USER: visual_user_credentials,
    }
