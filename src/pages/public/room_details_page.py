"""Public room details page."""

from playwright.sync_api import Response

from pages.public.public_page import PublicPage


class RoomDetailsPage(PublicPage):
    """
    The public details page for a room, opened by its number
    """

    PATH: str = "/rooms"

    # actions

    def open_room(self, number: str) -> Response | None:
        """
        Open the room details page and return the navigation response
        """

        return self.page.goto(f"{self.PATH}/{number}")
