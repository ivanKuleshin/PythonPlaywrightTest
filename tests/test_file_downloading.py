from pathlib import Path

from playwright.sync_api import Download, Locator, Page


def test_file_downloading(page: Page, tmp_path: Path):
    page.goto("https://practice-automation.com/file-download/")

    media_blocks: Locator = page.locator("//div[@class='media']")
    pdf_block: Locator = media_blocks.filter(has_text="Sandbox Download Form - .pdf")

    # using exact=True ensures that we only match the "Download" link,
    # because there is also a "View" link in the same block
    pdf_download_button: Locator = pdf_block.get_by_role(
        "link", name="Download", exact=True
    )

    with page.expect_download() as download_info:
        pdf_download_button.click()

    # the Download object is in .value once the download has started
    download: Download = download_info.value
    # tmp_path is a temporary folder that pytest cleans up after the run
    file_path: Path = tmp_path / download.suggested_filename
    download.save_as(file_path)

    assert download.suggested_filename == "test.pdf", (
        "Actual filename does not match expected"
    )

    # every PDF file starts with the bytes "%PDF"
    assert file_path.read_bytes().startswith(b"%PDF"), "File content is not a PDF"

    file_size_bytes: int = file_path.stat().st_size

    # convert bytes to kilobytes
    file_size_kb: float = round(file_size_bytes / 1024, 2)

    # the size text sits next to the icon, so read the whole "text-muted" div
    size_text: str = pdf_block.locator(
        "xpath=.//div[contains(@class, 'text-muted')]"
    ).inner_text()
    assert size_text.endswith(f"{file_size_kb} KB"), (
        "Actual file size does not match expected"
    )
