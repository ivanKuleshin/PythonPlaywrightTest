from playwright.sync_api import Locator, Page, expect


def test_new_tab(page: Page):
    page.goto("https://practice-automation.com/window-operations/")

    new_tab_button: Locator = page.get_by_role("button", name="New Tab")
    expect(new_tab_button).to_be_visible()

    with page.expect_popup() as new_tab_context:
        new_tab_button.click()

    new_tab_page: Page = new_tab_context.value

    expect(new_tab_page).to_have_url("https://automatenow.io/")

    # Check if Cookie Consent dialog is visible on the new tab page
    expect(new_tab_page.locator("//div[@class='fc-dialog-container']")).to_be_visible()
