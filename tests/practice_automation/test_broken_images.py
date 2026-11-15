from urllib.parse import urljoin

from playwright.sync_api import Locator, Page


def test_broken_images(page: Page):
    page.goto("https://practice-automation.com/broken-images/")

    image_list: list[Locator] = page.locator("//div[@class='entry-content']//img").all()

    broken_images = []

    for i in range(len(image_list)):
        src_attribute = image_list[i].get_attribute("src")

        if src_attribute:
            image_url = urljoin(page.url, src_attribute)
            response = page.request.get(image_url)
            if response.status != 200:
                broken_images.append(image_url)
            # or just throw an assertion error if the response is not ok
            # expect(response).to_be_ok()
        else:
            raise AssertionError("Image src attribute is missing")

    print("Broken images found:", broken_images)

    assert len(broken_images) == 2, (
        f"2 broken images are expected, but found {len(broken_images)}. "
        f"Broken images: {broken_images}"
    )
