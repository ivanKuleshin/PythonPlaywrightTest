from playwright.sync_api import Page, expect


def test_login(page: Page):
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
    expect(page).to_have_title("OrangeHRM")

    page.get_by_placeholder("Username").fill("Admin")
    page.get_by_placeholder("Password").fill("admin123")
    page.get_by_role("button", name="Login").click()

    # CSS alternative: expect(page.locator("img.oxd-userdropdown-img")).to_be_visible()
    expect(page.locator("//img[@class='oxd-userdropdown-img']")).to_be_visible()