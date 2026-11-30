---
paths:
  - "src/pages/**/*.py"
---

# Page objects

- Page objects must not contain assertions: no `expect(...)` and no `assert` statements. They describe the page (locators, actions, and methods that return values). Assertions belong in tests or in fixtures.
- Keep navigation-only methods such as `open()` free of checks. Do not add a title or visibility check there.
- Put the "page is ready" check (for example `expect(page).to_have_title(...)`) in a fixture in the target's `conftest.py`, such as `login_page` in `tests/orangehrm/conftest.py`. Tests request the fixture and do not repeat the check.
- Do not repeat the same check in several tests. If a check is needed in many places, move it into a fixture.

**Why:** a failing assertion inside a page object is reported from the page object, not from the test that caused it, and every caller gets the check whether it wants it or not. A fixture keeps the check in one place, and pytest reports failures in fixtures as setup errors.
