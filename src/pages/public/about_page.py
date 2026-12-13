"""Page object for the public about page (/about)."""

from pages.public.public_page import PublicPage


class AboutPage(PublicPage):
    """
    The public about page
    """

    PATH: str = "/about"
