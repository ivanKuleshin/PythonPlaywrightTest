# Playwright cheat sheet

Playwright drives a real browser from Python. Tests use it through the `page`
argument, as in `../tests/playwright_dev/test_first_example.py`.

## Table of contents

- [What is a page?](#what-is-a-page)
- [Finding elements with locators](#finding-elements-with-locators)
- [Acting on elements](#acting-on-elements)
- [Checking results](#checking-results)
- [API requests](#api-requests)
- [Traces](#traces)
- [Timeouts](#timeouts)
- [Quick reference](#quick-reference)

## What is a page?

A **page** is one browser tab. It has an address, shows a web site, and is the
object you call methods on. Tests get a fresh `page` for each test function.

```python
def test_has_title(page: Page):
    page.goto("https://playwright.dev/")  # open a URL in this tab
```

## Finding elements with locators

A **locator** is a saved way to find an element on the page. Playwright looks
it up again each time you use it, so it always targets the current element.

- `page.get_by_role()` locates by explicit and implicit accessibility attributes.
- `page.get_by_text()` locates by text content.
- `page.get_by_label()` locates a form control by its associated label's text.
- `page.get_by_placeholder()` locates an input by its placeholder.
- `page.get_by_alt_text()` locates an element, usually an image, by its text alternative.
- `page.get_by_title()` locates an element by its title attribute.
- `page.get_by_test_id()` locates an element by its `data-testid` attribute (other attributes can be configured).

```python
# XPath: //a[normalize-space()="Get started"]
page.get_by_role(
    "link", name="Get started"
)  # by role and accessible name (links, buttons, headings...)

# XPath: //*[contains(text(), "Installation")]
page.get_by_text("Installation")  # by visible text content

# XPath: //label[normalize-space()="Email"]/following::input[1]
page.get_by_label("Email")  # form control by its label's text

# XPath: //input[@placeholder="Search"]
page.get_by_placeholder("Search")  # input by its placeholder text

# XPath: //img[@alt="Playwright logo"]
page.get_by_alt_text("Playwright logo")  # image by its alt text

# XPath: //*[@title="Close"]
page.get_by_title("Close")  # element by its title attribute

# XPath: //*[@data-testid="submit-button"]
page.get_by_test_id("submit-button")  # element by its data-testid attribute
```

- `get_by_test_id` reads `data-testid` by default. Other attribute names can be
  configured.
- `get_by_role` matches explicit roles (`role="button"`) and implicit ones (a
  `<button>` tag) by their accessible name.

## Acting on elements

```python
page.get_by_role("link", name="Get started").click()  # click
page.get_by_label("Email").fill("me@example.com")  # type into a text box (replaces text)
page.get_by_label("I agree").check()  # tick a checkbox
```

## Checking results

Assertions come from `expect`. They retry for a short time until the condition
holds, so you don't need manual sleeps.

```python
from playwright.sync_api import expect

expect(page).to_have_title(re.compile("Playwright"))
expect(page.get_by_role("heading", name="Installation")).to_be_visible()
```

## API requests

Playwright can also call an HTTP API without a browser, through an `APIRequestContext`.
It is a small HTTP client with a base URL.

```python
request: APIRequestContext = playwright.request.new_context(base_url="http://127.0.0.1:8765")
response: APIResponse = request.post("/api/auth/login", data={"username": "admin", "password": "x"})
response.ok  # True for status 200-299
response.status  # 401, for example
response.json()  # the body as a dict
request.dispose()  # free the context when done
```

- `request.get`, `post`, `put`, `patch` and `delete` work the same way. `data=` sends JSON.
- The context stores cookies from responses, like a browser. A stored cookie is sent on later
  calls, so dispose the context after a login if you want to be sure it cannot sign you in again.
- In pytest the `playwright` fixture (session scope) gives you `playwright.request`.

## Traces

A **trace** is a `.zip` file that records a test run: every action, a DOM
snapshot and screenshot at each step, the console log, and network requests.
Open it with the Playwright viewer to step through what happened.

```python
def test_has_title(context: BrowserContext, page: Page):
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    page.goto("https://playwright.dev/")
    expect(page).to_have_title(re.compile("Playwright"))
    context.tracing.stop(path="trace.zip")  # save the trace to a file
```

```sh
uv run playwright show-trace trace.zip        # open the trace viewer
```

- Stop tracing with `context.tracing.stop()` (or it is saved on failure with
  the pytest option below). Tracing without `path=` discards the data.
- With pytest, use the `--tracing` flag. The plugin defaults to `off`, although
  a project can change that default.

```sh
uv run pytest --tracing=on                  # keep a trace for every test
uv run pytest --tracing=retain-on-failure   # keep a trace only for failed tests
uv run pytest --tracing=retain-on-failure --output=test-results   # choose the folder
```

- `retain-on-failure` records every test but deletes the trace of passing
  tests, so you only get files for failures. This is the usual choice for CI.

### Run tests and view traces

After setup and starting the Hotel app (see `AGENTS.md`), run two tests and
keep their traces:

```sh
.venv/bin/pytest -o addopts= --tracing=on \
  tests/ui/test_about.py -k "signed_in_user_sees or signed_out_visitor_sees"
```

`-o addopts=` clears the configured options, so the tests run headlessly.
`-k` selects tests by name.

Find a trace and replace the path below with one from the output:

```sh
find resources/playwright-results -name trace.zip
.venv/bin/playwright show-trace path/to/trace.zip
```

Each test has a separate trace. Open traces one at a time or in separate
viewer windows; Trace Viewer does not list all pytest runs like TypeScript UI mode.

## Timeouts

A **timeout** is how long Playwright waits before it gives up and fails. Each
kind of wait has its own limit.

| Timeout | Applies to | Default |
| --- | --- | --- |
| Test timeout | The whole test function (`@pytest.mark.timeout(60)`, needs `pytest-timeout`) | 30s in Playwright's own runner; none in pytest |
| Action timeout | `click`, `fill`, `check`, ... (one call: `click(timeout=5_000)`; all: `page.set_default_timeout()`) | 30s |
| Navigation timeout | `goto`, `reload`, `go_back` (`page.set_default_navigation_timeout()`) | 30s |
| Expect timeout | `expect(...)` assertions, such as `to_be_visible()` | 5s |
| Page timeout | Default for all page methods, including navigation (`page.set_default_timeout()`) | none |
| Explicit wait | `page.wait_for_timeout(ms)`, a fixed sleep | none |

Which timeout wins (most specific first):

| Priority | Level | Example | Result |
| --- | --- | --- | --- |
| 1 (wins) | Per-call option | `click(timeout=10000)` | 10s for that click |
| 2 | Page level | `page.set_default_timeout(15000)` | 15s for the page's calls |
| 3 | Context / conftest | `context.set_default_navigation_timeout(10_000)` | 10s for navigation |
| 4 (fallback) | Playwright built-in | none | 30s (action / navigation), 5s (expect) |

- Pass `timeout=` (in milliseconds) to one call to change it, for example
  `locator.click(timeout=10_000)`.
- `page.set_default_timeout(ms)` changes the default for every method that
  takes a `timeout`, including navigation. The navigation-only setting wins over
  it, so use `page.set_default_navigation_timeout(ms)` to change just navigation:

```python
page.set_default_timeout(10_000)  # clicks, fills, and navigation: 10 s
page.set_default_navigation_timeout(10_000)  # navigation only: 10 s
```

For an action timeout on one call, pass `timeout=` to the action:

```python
page.get_by_role("button", name="Save").click(timeout=5_000)  # this click: 5 s
page.get_by_label("Email").fill("me@example.com", timeout=5_000)  # this fill: 5 s
```
- Avoid explicit waits such as `page.wait_for_timeout(2000)`. They always wait
  the full time, and the test is still flaky. Use `expect(...)` instead, since
  it stops as soon as the condition holds.

## Quick reference

| Command | Purpose |
| --- | --- |
| `page.goto(url)` | Open a URL in the page |
| `page.get_by_role(role, name=...)` | Find by role and accessible name |
| `page.get_by_text(text)` | Find by visible text |
| `page.get_by_label(text)` | Find a form control by its label |
| `page.get_by_placeholder(text)` | Find an input by its placeholder |
| `page.get_by_alt_text(text)` | Find an image by its alt text |
| `page.get_by_title(text)` | Find an element by its title attribute |
| `page.get_by_test_id(id)` | Find an element by its `data-testid` |
| `locator.click()` | Click the element |
| `locator.fill(text)` | Replace the text in an input |
| `locator.check()` | Tick a checkbox |
| `expect(locator).to_be_visible()` | Assert the element is visible |
| `expect(page).to_have_title(text)` | Assert the page title |
