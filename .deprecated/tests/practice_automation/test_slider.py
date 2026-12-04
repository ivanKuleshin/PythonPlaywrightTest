from playwright.sync_api import FloatRect, Locator, Page, expect


def _verify_slider_value(slider: Locator, slider_value: Locator, expected: str) -> None:
    # the input's value and the "Current value" text must both match
    expect(slider).to_have_value(expected)
    expect(slider_value).to_have_text(expected)


def test_slider(page: Page):
    page.goto("https://practice-automation.com/slider/")

    slider: Locator = page.locator("//input[@id='slideMe']")
    expect(slider).to_be_visible()
    slider_value: Locator = (
        page.locator("//div[@class='coolslider']/p")
        .filter(has_text="Current value:")
        .locator("//span")
    )
    _verify_slider_value(slider, slider_value, "25")

    slider.fill("80")
    _verify_slider_value(slider, slider_value, "80")

    # Drag the slider thumb to the far right with the mouse

    # get the slider's position and size on the page, in pixels.
    # x grows to the right, y grows downwards, (0, 0) is the top-left of the page:
    #
    # (0,0) ──────────────────────────────► x
    #   │
    #   │   (x, y)
    #   │      ┌────────────────────────────┐
    #   │      │           slider           │  height
    #   │      └────────────────────────────┘
    #   │                 width
    #   ▼
    #   y
    #
    # e.g. {"x": 15, "y": 296, "width": 1170, "height": 25}
    # returns None if the slider is not visible

    box: FloatRect | None = slider.bounding_box()
    assert box is not None, "Slider is not visible on the page"

    # the right edge is the left edge plus the width: 15 + 1170 = 1185
    # the vertical middle is the top plus half the height: 296 + 25 / 2 = 308.5
    right_x: float = box["x"] + box["width"]
    middle_y: float = box["y"] + box["height"] / 2

    # move the mouse onto the middle of the slider
    slider.hover()
    # press and hold the left button
    page.mouse.down()
    # move to the right edge: the slider reaches its max
    page.mouse.move(right_x, middle_y)
    # release the button
    page.mouse.up()

    _verify_slider_value(slider, slider_value, "100")

    # move slider left to 0
    slider.hover()
    page.mouse.down()
    page.mouse.move(box["x"], middle_y)
    page.mouse.up()

    _verify_slider_value(slider, slider_value, "0")
