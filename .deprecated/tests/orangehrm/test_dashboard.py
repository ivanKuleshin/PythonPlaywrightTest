import pytest
from playwright.sync_api import Locator, Page, expect


@pytest.mark.smoke
def test_dashboard_vital_elements(logged_in_page: Page) -> None:
    """
    Test that the dashboard loads with its URL, header, sidebar link and Quick Launch widget
    """

    logged_in_page.wait_for_url("**/dashboard/index")

    header: Locator = logged_in_page.locator("//h6[text()='Dashboard']")
    expect(header).to_be_visible()

    # CSS alternative: a[href='/web/index.php/dashboard/index']
    sidebar_link: Locator = logged_in_page.locator(
        "//a[normalize-space()='Dashboard' and contains(@href, '/dashboard/index')]"
    )
    expect(sidebar_link).to_be_visible()

    # Widget title shown in the dashboard body
    quick_launch: Locator = logged_in_page.locator("//p[normalize-space()='Quick Launch']")
    expect(quick_launch).to_be_visible()
