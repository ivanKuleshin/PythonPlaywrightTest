"""Case-insensitive lookup of a room from its public page and API."""

import pytest
from playwright.sync_api import APIRequestContext, Page, Response, expect

from api.clients.get_room_by_number_client import GetRoomByNumberClient
from api.models.responses.room_response import RoomResponse
from pages.public.room_details_page import RoomDetailsPage


@pytest.mark.regression
def test_public_room_page_accepts_number_in_another_case(
    existing_room: RoomResponse, page: Page, api_request: APIRequestContext
) -> None:
    """
    Test that the public page and API find a room by a case variant of its number
    """

    # Given
    room_details_page: RoomDetailsPage = RoomDetailsPage(page)

    # When
    response: Response | None = room_details_page.open_room(existing_room.number.swapcase())
    found: RoomResponse = GetRoomByNumberClient(api_request).get_room(
        existing_room.number.swapcase()
    )

    # Then
    assert response is not None
    assert response.status == 200
    expect(room_details_page.heading).to_have_text(f"Room {existing_room.number}")
    assert found == existing_room
