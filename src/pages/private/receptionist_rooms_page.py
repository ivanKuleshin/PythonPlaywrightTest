"""Page object for the rooms page as a receptionist sees it."""

from pages.private.rooms_page import RoomsPage


class ReceptionistRoomsPage(RoomsPage):
    """
    The read-only rooms page: no "Add room" form and no Actions column
    """
