"""Header components: the part of the page shared by all public pages or all staff pages."""

from playwright.sync_api import Locator

LOGIN_PATH: str = "/login"


class Header:
    """
    What both headers have: the "Home" and "Rooms" links, the theme toggle and "Log out"
    """

    def __init__(self, root: Locator) -> None:
        self.root: Locator = root
        self.home_link: Locator = root.get_by_role("link", name="Home")
        self.rooms_link: Locator = root.get_by_role("link", name="Rooms")
        self.theme_toggle: Locator = root.get_by_role("button", name="Theme")
        self.logout_button: Locator = root.get_by_role("button", name="Log out")

    # actions

    def open_home(self) -> None:
        """
        Click the "Home" link
        """

        self.home_link.click()

    def logout(self) -> None:
        """
        Click "Log out"

        The click returns at once. Check the result on the page (see HeaderAssertions and
        LoginPageAssertions), because the page changes only after the server has answered.
        """

        self.logout_button.click()


class PublicHeader(Header):
    """
    The header of the public pages: "Sign-in" when signed out, "Rooms" and "Log out" when signed in
    """

    def __init__(self, root: Locator) -> None:
        super().__init__(root)
        self.sign_in_link: Locator = root.get_by_role("link", name="Sign-in")


class PrivateHeader(Header):
    """
    The header of the staff pages: the staff links, "Signed in as" and "Log out"
    """

    def __init__(self, root: Locator) -> None:
        super().__init__(root)
        self.bookings_link: Locator = root.get_by_role("link", name="Bookings")
        # hidden for a receptionist, so only an admin sees it
        self.users_link: Locator = root.get_by_role("link", name="Users")
        # added after /api/auth/me answers; CSS: #current-user
        self.current_user: Locator = root.locator("//span[@id='current-user']")

    # actions

    def open_rooms(self) -> None:
        """
        Click the "Rooms" link
        """

        self.rooms_link.click()

    def open_bookings(self) -> None:
        """
        Click the "Bookings" link
        """

        self.bookings_link.click()

    def open_users(self) -> None:
        """
        Click the "Users" link
        """

        self.users_link.click()
