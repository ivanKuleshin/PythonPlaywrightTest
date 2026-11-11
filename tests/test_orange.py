from playwright.sync_api import Page, expect

_MAIN_URL = "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"


def test_login(page: Page):
    page.goto(_MAIN_URL)
    expect(page).to_have_title("OrangeHRM")

    page.get_by_placeholder("Username").fill("Admin")
    page.get_by_placeholder("Password").fill("admin123")
    page.get_by_role("button", name="Login").click()

    # CSS alternative: expect(page.locator("img.oxd-userdropdown-img")).to_be_visible()
    expect(page.locator("//img[@class='oxd-userdropdown-img']")).to_be_visible()


def test_forgot_password(page: Page):
    page.goto(_MAIN_URL)
    expect(page).to_have_title("OrangeHRM")

    page.locator("//div[@class='orangehrm-login-forgot']/p").click()
    expect(page).to_have_url(
        "https://opensource-demo.orangehrmlive.com/web/index.php/auth/requestPasswordResetCode"
    )
    expect(
        page.locator("//div[@class='orangehrm-card-container']//h6").filter(
            has_text="Reset Password"
        )
    ).to_be_visible()

    # go back to login page
    page.go_back()

    expect(page.locator("//img[@alt='company-branding']")).to_be_visible()
