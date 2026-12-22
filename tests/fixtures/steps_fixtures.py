"""Fixtures that give a test its steps objects."""

from collections.abc import Iterator

import pytest
from playwright.sync_api import APIRequestContext

from steps.hotel_steps import HotelSteps


@pytest.fixture
def hotel(api_request: APIRequestContext, auth_token: str) -> Iterator[HotelSteps]:
    """
    Steps that create rooms and bookings; everything is deleted after the test
    """

    steps: HotelSteps = HotelSteps(api_request, auth_token)
    yield steps
    steps.cleanup()
