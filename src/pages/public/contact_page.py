"""Page object for the public contact page (/contact)."""

from pages.public.public_page import PublicPage


class ContactPage(PublicPage):
    """
    The public contact page
    """

    PATH: str = "/contact"
