---
paths:
  - "src/assertions/**/*.py"
---

# Reusable assertions

- One class per page, in `src/assertions/<page>_assertions.py` (`RoomsPageAssertions`). It takes the page object in `__init__` and checks it with web-first `expect(...)` only.
- Methods are named for what they check (`has_header`, `has_empty_form`, `has_table`) and group related checks. `is_ready()` is the "page is ready" check that the fixture calls.
- A check needed in more than one place (a fixture and a test, or two tests) goes here. Do not copy `expect(...)` blocks between files.
- No selectors: use the locators of the page object. No clicks or navigation: assertion classes only read.
- Expected texts that other files need (such as `TABLE_HEADERS`) are module constants here.
- Keep assertion classes as instances bound to one page object, not static methods: a test then makes several checks without repeating the page. Name the local variable after the page with the `_page` suffix (`rooms_page`, `login_page`), never `page`, which means Playwright's `Page`.
- A check shared by several pages (the header on every page, a visible-and-enabled button) goes in one place, not in each page's class: a function in `src/assertions/common_assertions.py`, or an assertion class for the component (`HeaderAssertions`) that the page classes use. Page classes call it instead of repeating the `expect(...)` lines.
- Fixtures call `is_ready()`; tests call the specific checks. A new test that needs a check which exists in a fixture or another test reuses the method rather than writing a second copy.
