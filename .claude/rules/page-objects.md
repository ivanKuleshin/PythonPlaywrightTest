---
paths:
  - "src/pages/**/*.py"
---

# Page objects

## Structure

- Page objects own all locators. Nothing outside `src/pages/` contains a selector.
- Name every variable that holds a page object after its page with the `_page` suffix (`about_page`, `home_page`, `login_page`, `rooms_page`), never a bare `about` or `rooms`. A bare `page` means Playwright's `Page`.
- A page that differs by role has a shared base and one subclass per role (`RoomsPage`, `AdminRoomsPage`, `ReceptionistRoomsPage`), with assertion classes split the same way. A test takes the role from its own setup and never detects it from the page or branches on it.
- Expose intent-level methods (`login(username, password)`, `add_room(room)`), not one method per click. Methods that retrieve something from the page start with `get_` (`get_row`, `get_all_row_models`) and return values (`get_room_numbers() -> list[str]`).
- Reusable widgets (the rooms table, the add-room form, the header with the theme switcher and logout) are components in `src/pages/components/`. A component takes a root `Locator` and builds its locators from that root, so it never matches elements outside itself.
- Expose locators as public attributes (`self.error`, `self.username_input`) so tests can use web-first assertions: `expect(login_page.error).to_have_text(...)` waits until the text appears. A method that reads data returns it once without waiting, so wait for the relevant page state before reading it, including for model comparisons.
- **Model structured page data.** Describe data for page components such as forms, rows and cards with typed models rather than passing unstructured strings or lists of cell texts between page objects, tests and assertions. Collections can be lists of models. Components own locators and actions; models describe their data.
- Models are plain data (no logic, no builders): what the page shows is a `<Thing>Model`, what a test types in is an input model such as `RoomForm`. Both live in `src/pages/models/` and inherit `BaseUiModel`; builders that make them live in `src/data_builders/` (see `test-data.md`).
- Data read from a page (such as a table row) is a frozen dataclass in `src/pages/models/`, named `<Thing>Model` (`RoomRowModel`), with one field per column. Keep the text as the page shows it (`price: str` holds `"$150"`), and turn a column with a fixed set of values into a `StrEnum` in the same file (`Accessible.YES == "Yes"`). Build the model with a `from_dict` classmethod from the cell texts keyed by the column header (header texts are a `StrEnum`, such as `RoomColumn`), so the column order does not matter and a missing required column fails with a `KeyError`. The Actions field is `None` when the read-only table has no Actions column. Page methods that return models (`get_row_model`, `get_all_row_models`) do not wait.
- Pages share a base class by area: `PublicPage` (home, about, contact, login) and `PrivatePage` (staff pages such as rooms), both on `BasePage` (`page`, `PATH`, `open()`). A new page inherits the base of its area, sets its own `PATH`, and lives in `src/pages/public/` or `src/pages/private/` to match. `BasePage`, `components/` and `models/` stay in `src/pages/`.
- The header is a component in `src/pages/components/header.py` (`PublicHeader`, `PrivateHeader`, both on `Header`), exposed as `page.header`. Tests and assertions use `rooms_page.header.logout()`, `public_page.header.sign_in_link`. Keep a locator that several pages repeat in the base class or component, not in each page. `Header.logout()` is shared and only clicks "Log out": it never waits for the server. Tests check the result on the page, with `HeaderAssertions` (public header) or `LoginPageAssertions` (staff page redirected to `/login`). The page changes only after the server has answered, so these checks also cover the logout request. Header checks belong in `src/assertions/header_assertions.py` (`HeaderAssertions`), not in the header.
- Order a page object's methods in two sections marked by the comments `# actions` (methods that navigate or click, such as `open`, `add_room`, `delete_room`) and `# getters` (methods that return locators, rows or models, plus private helpers). Do not mix them.
- Take input data as typed UI models, not long lists of strings. They live in `src/pages/models/` too: the values typed into a form are a frozen dataclass (`RoomForm` in `room_form_model.py`), with its fixed value sets as `StrEnum`s in the same file (`RoomType`, `Amenity`). Tests build them with the builders in `src/data_builders/`; `src/pages/` never imports `src/data_builders/`.

## Locators

- Order of preference: `get_by_role(...)`, then `get_by_label(...)`, then `get_by_test_id(...)`, then XPath (`page.locator("//...")`). The Hotel app wraps its inputs in `<label>`, so `get_by_label("Number")` works for form fields.
- Use XPath when no role or label identifies the element, for example a table row by the room number in one of its cells. Keep the equivalent CSS selector as a comment when it helps.
- Do not comment locators that are clear from the code, such as why `get_by_label` works or what an element is. Comment only when the locator is surprising: an XPath with its CSS equivalent, or a workaround for a quirk of the app.
- Never rely on position (`nth`, `first`, `//tr[3]`) when another test's data can shift the position: under parallel runs the rooms table holds other workers' rooms.

## Explore the page first

- Before writing or changing a page object, start the Hotel app (`run-hotel-app` skill) and explore the real page with the Playwright MCP (`browser_navigate`, `browser_snapshot`). Do not build locators from the HTML source alone.
- Take the role, name and label of each element from the snapshot. Check that every locator matches exactly one element (strict mode) before saving it in the page object.
- Also exercise the states the page object will read, such as the error message after a failed login, to confirm the real text and the locators that show it.
- Close the MCP browser (`browser_close`) when done.

## No assertions

- Page objects must not contain assertions: no `expect(...)` and no `assert` statements. They describe the page (locators, actions, and methods that return values). Assertions belong in tests or in fixtures.
- Keep navigation-only methods such as `open()` free of checks. Do not add a title or visibility check there.
- Put the "page is ready" check in a fixture in `tests/fixtures/pages_fixtures.py`, or in the test file when only that file uses it, such as an `admin_rooms_page` fixture. The fixture calls the page's assertion class (`AdminRoomsPageAssertions(admin_rooms_page).is_ready()`, see `assertions.md`) instead of listing `expect(...)` calls. Tests request the fixture and do not repeat the check.
- A title check alone is not enough to call a page ready: the title can be right while the form is still missing or broken. Ready means the page's main elements are usable: inputs are visible and editable (`to_be_visible()`, `to_be_editable()`), and the main buttons are visible and enabled (`to_be_visible()`, `to_be_enabled()`). A title or URL check may be added on top, never instead. Find which elements are main by exploring the page with the Playwright MCP (see "Explore the page first").
- Do not repeat the same check in several tests. If a check is needed in many places, move it into a fixture.

**Why:** a failing assertion inside a page object is reported from the page object, not from the test that caused it, and every caller gets the check whether it wants it or not. A fixture keeps the check in one place, and pytest reports failures in fixtures as setup errors.
