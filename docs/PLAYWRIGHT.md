# Playwright cheat sheet

Playwright drives a real browser from Python. Tests use it through the `page`
argument, as in `../tests/playwright_dev/test_first_example.py`.

## Table of contents

- [What is a page?](#what-is-a-page)
- [Finding elements with locators](#finding-elements-with-locators)
- [Acting on elements](#acting-on-elements)
- [Checking results](#checking-results)
- [API requests](#api-requests)
- [Networking](#networking)
  - [How request interception works](#how-request-interception-works)
  - [Requests and responses](#requests-and-responses)
  - [Monitor traffic](#monitor-traffic)
  - [Wait for a response](#wait-for-a-response)
  - [Mock a response](#mock-a-response)
  - [Modify a request](#modify-a-request)
  - [Modify a response](#modify-a-response)
  - [Block requests](#block-requests)
  - [URL patterns](#url-patterns)
  - [Gotchas](#gotchas)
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

## Networking

The browser sends **requests** to a server and gets **responses** back. Playwright
can watch these and change them, which is useful when a page calls an API. The
official guide is at <https://playwright.dev/python/docs/network>.

- **Request**: what the browser asks for (URL, method such as `GET` or `POST`,
  headers, body).
- **Response**: what the server answers (status code, headers, body).
- **Route**: a rule that catches requests whose URL matches a pattern. Your
  function (the **handler**) gets each matching request and must decide what
  happens to it.

A handler ends with one of these calls:

| Call | What happens | Use it to |
| --- | --- | --- |
| `route.continue_()` | The request goes to the server, optionally changed | Modify a request |
| `route.fulfill()` | You send the answer; the server is never called | Mock a response |
| `route.abort()` | The request fails, as if offline | Block images, tracking, and so on |
| `route.fetch()` | The request goes to the server and you get its real answer to edit | Modify a response |

If a handler calls none of these, the request waits and the test times out.

### How request interception works

![Sequence diagram: a request goes from the page to Playwright, through the route handler and the network stack, to the server, and the response comes back the same way](images/playwright-network-structure.png)

Playwright sits between the page and the browser's network stack. Each request
follows these steps (see the diagram above):

1. The page makes a request. Playwright sees it first.
2. Your route handler runs and chooses what to do.
3. `route.continue_()` hands the request to the network stack. Just before
   sending, the stack adds headers such as `Cookie`, `Host`, `Content-Length`,
   `Accept-Encoding` and `Sec-Fetch-*`.
4. The server answers. The network stack saves any cookies from the response.
5. Playwright gives the response back to the page.

`route.fulfill()` skips steps 3 and 4: the server is never contacted.
`route.abort()` fails the request at the start.

### Requests and responses

```python
request = response.request  # the request that produced this response
request.url  # "http://127.0.0.1:8765/api/rooms"
request.method  # "GET", "POST", ...
request.headers  # dict of request headers
request.post_data  # body as text, or None for GET
request.post_data_json  # body parsed as JSON, or None

response.status  # 200, 404, ...
response.ok  # True for status 200-299
response.headers  # dict of response headers
response.json()  # body parsed as JSON
response.text()  # body as text
```

### Monitor traffic

`page.on("request", ...)` and `page.on("response", ...)` call your function for
every request and response. Use them to log or record traffic.

```python
def test_log_api_calls(page: Page):
    page.on("request", lambda request: print(">>", request.method, request.url))
    page.on("response", lambda response: print("<<", response.status, response.url))

    page.goto("http://127.0.0.1:8765/")  # pytest -s shows the prints
```

### Wait for a response

Use `expect_response` to wait for one specific response after an action. It is
better than a fixed sleep, because the test continues as soon as the response
arrives.

```python
def test_room_list_request(page: Page):
    with page.expect_response("**/api/rooms") as response_info:  # glob pattern
        page.goto("http://127.0.0.1:8765/")

    response = response_info.value
    assert response.status == 200
```

A regex or a function also works:

```python
with page.expect_response(re.compile(r"/api/rooms/\d+$")) as info:  # regex
    page.get_by_role("link", name="Room 101").click()

with page.expect_response(lambda r: r.request.method == "DELETE") as info:  # function
    page.get_by_role("button", name="Delete").click()
```

### Mock a response

A **mock** is a fake answer. The request never reaches the server, so the
data in the app stays the same. This is the easiest way to test an empty list,
an error message, or a slow answer.

The examples below show Playwright itself. Tests in this repository do not call
`page.route`: they use the mock clients in `src/api/mocks/clients/`
(see [the mock rules](../.claude/rules/mocks.md)).

```python
def test_empty_room_list(page: Page):
    page.route("**/api/rooms", lambda route: route.fulfill(status=200, json=[]))
    page.goto("http://127.0.0.1:8765/")  # set the route before the request starts
    # ... check that the "no rooms" message is shown


def test_server_error_message(page: Page):
    page.route("**/api/rooms", lambda route: route.fulfill(status=500, body="Server error"))
    page.goto("http://127.0.0.1:8765/")
    # ... check the error message
```

- `fulfill(json=...)` sets the body and the `Content-Type` header for you.
- `page.unroute("**/api/rooms")` removes the rule.
- `page.context.route(...)` applies to every page in the browser context, including
  pages opened by links or `window.open`.

### Modify a request

`route.continue_()` sends the request on. You can change it first. Here an extra
header is added:

```python
def test_request_gets_extra_header(page: Page):
    def add_header(route: Route) -> None:
        route.continue_(headers={**route.request.headers, "x-test-run": "demo"})

    page.route("**/api/**", add_header)
    page.goto("http://127.0.0.1:8765/")
```

`continue_()` also takes `method=` and `post_data=`. The browser sets some
headers itself (such as `Cookie` and `Host`), and `continue_()` cannot change
them.

### Modify a response

`route.fetch()` sends the request to the real server. You can then change the
answer and send it back with `fulfill()`:

```python
def test_only_first_room_is_shown(page: Page):
    def first_room_only(route: Route) -> None:
        response = route.fetch()  # call the real server
        rooms = response.json()  # the real list of rooms
        route.fulfill(response=response, json=rooms[:1])  # send back only the first

    page.route("**/api/rooms", first_room_only)
    page.goto("http://127.0.0.1:8765/")
```

### Block requests

`route.abort()` fails the request. This speeds up a test by skipping files you
do not need:

```python
page.route("**/*.{png,jpg,jpeg,gif}", lambda route: route.abort())  # no images
```

To decide by type, check `route.request.resource_type`:

```python
def block_images(route: Route) -> None:
    if route.request.resource_type == "image":
        route.abort()
    else:
        route.continue_()


page.route("**/*", block_images)
```

### URL patterns

`page.route()` and `expect_response()` take a glob pattern, or a regex. The
glob must match the whole URL, so start with `**/` unless you want an exact
address.

| Pattern | Matches | Does not match |
| --- | --- | --- |
| `**/api/rooms` | `http://127.0.0.1:8765/api/rooms` | `/api/rooms/1` |
| `**/api/**` | Any URL with `/api/` in it, at any depth | `/rooms` |
| `**/*.{png,jpg,jpeg}` | Image files | `/image/list` |
| `**/*.js` | `/app.js` | `/static/js/app.js` (`*` does not cross `/`) |
| `re.compile(r"/api/rooms/\d+$")` | `/api/rooms/12` | `/api/rooms` |

- `*` matches any characters except `/`. `**` matches everything, including `/`.
- For complex matching, use a regex from `re`.

### Gotchas

- Set the route **before** the action that makes the request (before `goto()`
  or `click()`). A route set later does not see the earlier request.
- Every handler must call `continue_()`, `fulfill()`, `abort()`, or `fetch()`.
- Redirects count as one request. The handler runs once, for the first URL.
  `response.request` gives the last request in the chain.
- If routes seem to miss requests, a service worker may be answering them. Create
  the context with `browser.new_context(service_workers="block")`.
- Mocks hide the real server. Use them for the case you are testing, and keep
  some tests that use the real API.
- For HAR files (recorded traffic) and WebSocket mocking, see the
  [mock guide](https://playwright.dev/python/docs/mock).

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
.venv/bin/pytest --tracing=on \
  tests/ui/test_info_pages.py -k "signed_in_user_sees or signed_out_visitor_sees"
```

The tests run headless. `-k` selects tests by name.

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
| `page.route(pattern, handler)` | Catch matching requests and mock, change, or block them |
| `page.unroute(pattern)` | Remove a route set with `page.route()` |
| `page.expect_response(pattern)` | Wait for a matching response after an action |
| `page.on("request", handler)` | Run a function for every request (monitoring) |
