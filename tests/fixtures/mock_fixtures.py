"""Mock clients for the test's own tab; every mock is removed after the test."""

from collections.abc import Iterator

import pytest
from playwright.sync_api import Page

from api.mocks.clients.auth_mock_client import AuthMockClient
from api.mocks.clients.booking_mock_client import BookingMockClient
from api.mocks.clients.contact_mock_client import ContactMockClient
from api.mocks.clients.room_mock_client import RoomMockClient
from api.mocks.clients.user_mock_client import UserMockClient


@pytest.fixture
def auth_mock(page: Page) -> Iterator[AuthMockClient]:
    """
    Mocks of the sign-in endpoints
    """

    client: AuthMockClient = AuthMockClient(page)
    yield client
    client.remove_all()


@pytest.fixture
def booking_mock(page: Page) -> Iterator[BookingMockClient]:
    """
    Mocks of the booking endpoints
    """

    client: BookingMockClient = BookingMockClient(page)
    yield client
    client.remove_all()


@pytest.fixture
def contact_mock(page: Page) -> Iterator[ContactMockClient]:
    """
    Mocks of the contact endpoints
    """

    client: ContactMockClient = ContactMockClient(page)
    yield client
    client.remove_all()


@pytest.fixture
def room_mock(page: Page) -> Iterator[RoomMockClient]:
    """
    Mocks of the room endpoints
    """

    client: RoomMockClient = RoomMockClient(page)
    yield client
    client.remove_all()


@pytest.fixture
def user_mock(page: Page) -> Iterator[UserMockClient]:
    """
    Mocks of the user endpoints
    """

    client: UserMockClient = UserMockClient(page)
    yield client
    client.remove_all()
