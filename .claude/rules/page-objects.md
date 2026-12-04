---
paths:
  - "src/pages/**/*.py"
---

# Page objects

## Structure

- Page objects own all locators. Nothing outside `src/pages/` contains a selector.
- Expose intent-level methods (`login(username, password)`, `add_room(room)`), not one method per click. Methods that read the page return values (`room_numbers() -> list[str]`).
- Reusable widgets (the rooms table, the add-room form, the header with the theme switcher and logout) are components in `src/pages/components/`. A component takes a root `Locator` and builds its locators from that root, so it never matches elements outside itself.
- Take test data as typed models from `src/data/`, not long lists of strings.

## Locators

- Order of preference: `get_by_role(...)`, then `get_by_label(...)`, then `get_by_test_id(...)`, then XPath (`page.locator("//...")`). The Hotel app wraps its inputs in `<label>`, so `get_by_label("Number")` works for form fields.
- Use XPath when no role or label identifies the element, for example a table row by the room number in one of its cells. Keep the equivalent CSS selector as a comment when it helps.
- Never rely on position (`nth`, `first`, `//tr[3]`) when another test's data can shift the position: under parallel runs the rooms table holds other workers' rooms.

## No assertions

- Page objects must not contain assertions: no `expect(...)` and no `assert` statements. They describe the page (locators, actions, and methods that return values). Assertions belong in tests or in fixtures.
- Keep navigation-only methods such as `open()` free of checks. Do not add a title or visibility check there.
- Put the "page is ready" check (for example `expect(page).to_have_title(...)`) in a fixture in `tests/conftest.py` or the folder's `conftest.py`, such as a `rooms_page` fixture. Tests request the fixture and do not repeat the check.
- Do not repeat the same check in several tests. If a check is needed in many places, move it into a fixture.

**Why:** a failing assertion inside a page object is reported from the page object, not from the test that caused it, and every caller gets the check whether it wants it or not. A fixture keeps the check in one place, and pytest reports failures in fixtures as setup errors.
