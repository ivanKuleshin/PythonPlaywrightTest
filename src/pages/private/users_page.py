"""Page object for the Hotel app users page (/admin/users)."""

from pages.private.private_page import PrivatePage


class UsersPage(PrivatePage):
    """
    The users page of the staff area, for admins only
    """

    PATH: str = "/admin/users"
