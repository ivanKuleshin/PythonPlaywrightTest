"""Date filter component of the rooms page."""

from playwright.sync_api import Locator


class RoomDateFilter:
    """
    The "Filter by date" form above the rooms table
    """

    def __init__(self, root: Locator) -> None:
        self.root: Locator = root
        self.checkin_input: Locator = root.get_by_label("Check-in")
        self.checkout_input: Locator = root.get_by_label("Check-out")
        self.filter_button: Locator = root.get_by_role("button", name="Filter")
        self.show_all_button: Locator = root.get_by_role("button", name="Show all")

    # actions

    def fill(self, checkin: str, checkout: str) -> None:
        """
        Set both dates as "YYYY-MM-DD"; an empty string clears a date
        """

        self.checkin_input.fill(checkin)
        self.checkout_input.fill(checkout)
