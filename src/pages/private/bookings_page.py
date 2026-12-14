"""Page object for the Hotel app bookings page (/admin/bookings)."""

from pages.private.private_page import PrivatePage


class BookingsPage(PrivatePage):
    """
    The bookings page of the staff area
    """

    PATH: str = "/admin/bookings"
