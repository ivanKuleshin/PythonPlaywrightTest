import pytest
from playwright.sync_api import Locator, Page, expect

_BASE_URL = "https://practice-automation.com/tables/"


def _simple_table_to_dicts(table: Locator) -> list[dict[str, str]]:
    # list of row Locators
    rows: list[Locator] = table.locator("tr").all()

    # first row = headers
    headers = rows[0].locator("td").all_inner_texts()

    # zip pairs each header with the cell in the same column, dict makes {header: cell}
    # one dict per data row (rows[1:] skips the header row)
    return [
        dict(zip(headers, row.locator("td").all_inner_texts(), strict=True)) for row in rows[1:]
    ]


def _sortable_table_to_dicts(table: Locator) -> list[dict[str, str]]:
    # headers are in thead, data rows are in tbody
    headers = table.locator("thead th").all_inner_texts()
    rows: list[Locator] = table.locator("tbody tr").all()

    return [dict(zip(headers, row.locator("td").all_inner_texts(), strict=True)) for row in rows]


def test_simple_table(page: Page):
    """
    Test the simple table on the page.
    """

    page.goto(_BASE_URL)

    simple_table: Locator = page.locator("table").first
    expect(simple_table.locator("tr")).to_have_count(4)

    my_table: list[dict[str, str]] = _simple_table_to_dicts(simple_table)
    print("Test table data: " + str(my_table))

    # compare item -> price for the whole table at once
    expected = {"Oranges": "$3.99", "Laptop": "$1200.00", "Marbles": "$1.25"}
    actual = {row["Item"]: row["Price"] for row in my_table}
    assert actual == expected


def test_sortable_table_population_desc(page: Page):
    """
    Test the sortable table on the page, sorted by population in descending order.
    """

    page.goto(_BASE_URL)

    sortable_table: Locator = page.locator("table").last
    sortable_table.scroll_into_view_if_needed()

    my_table: list[dict[str, str]] = _sortable_table_to_dicts(sortable_table)
    print("Test table data: " + str(my_table))

    assert len(my_table) == 10, "Expected 10 rows in the table"

    expected_top_row = {
        "Rank": "1",
        "Country": "India",
        "Population (million)": "1,429",
    }

    assert my_table[0] == expected_top_row, (
        f"Expected top row: {expected_top_row}, but got: {my_table[0]}"
    )


@pytest.mark.regression
def test_sortable_table_country_asc(page: Page):
    """
    Test the sortable table on the page, sorted by country in ascending order.
    """

    page.goto(_BASE_URL)

    sortable_table: Locator = page.locator("table").last
    sortable_table.scroll_into_view_if_needed()

    # Click on the "Country" header to sort by country in ascending order
    sortable_table.locator("th").filter(has_text="Country").click()
    sortable_table.locator("//th[@aria-sort='ascending']").wait_for()

    my_table: list[dict[str, str]] = _sortable_table_to_dicts(sortable_table)
    print("Test table data: " + str(my_table))

    assert len(my_table) == 10, "Expected 10 rows in the table"

    expected_top_row = {
        "Rank": "8",
        "Country": "Bangladesh",
        "Population (million)": "173",
    }

    assert my_table[0] == expected_top_row, (
        f"Expected top row: {expected_top_row}, but got: {my_table[0]}"
    )
