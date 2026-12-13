"""UI tests for the rooms page."""

import pytest

from assertions.rooms_page_assertions import RoomsPageAssertions
from pages.private.rooms_page import RoomsPage


@pytest.mark.smoke
def test_rooms_page_shows_main_elements_on_start(rooms_page: RoomsPage) -> None:
    """
    Test that the freshly opened rooms page shows the header, an empty add-room form and the table
    """

    # Then
    rooms: RoomsPageAssertions = RoomsPageAssertions(rooms_page)
    rooms.has_header()
    rooms.has_empty_form()
    rooms.has_no_messages()
    rooms.has_table()
