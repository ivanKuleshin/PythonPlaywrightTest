# pytest cheat sheet

Run these from the repository root. Prefix commands with `uv run` so they use
the project's `.venv` without needing `source activate.sh`.

Based on the Playwright [test runners](https://playwright.dev/python/docs/test-runners) guide.

## Table of contents

- [Concepts](#concepts)
- [Running tests](#running-tests)
- [HTML reports](#html-reports)
- [Browser options](#browser-options)
- [Debugging failures](#debugging-failures)
- [Parallel runs](#parallel-runs)
  - [Distribution modes](#distribution-modes)
- [Configuration](#configuration)
- [Hooks](#hooks)
- [Fixtures](#fixtures)
- [Marks for browsers](#marks-for-browsers)
- [Options reference](#options-reference)

## Concepts

- **pytest** finds and runs test functions. Any file named `test_*.py` whose
  functions start with `test_` is a test.
- **Fixture**: a value pytest creates for a test and passes in by parameter
  name. For example, the `page` argument in `../tests/playwright_dev/test_first_example.py` is a fixture.
- **Headed** means a browser window is visible while tests run. This project
  runs headless (no window) by default; add `--headed` to see it.

## Running tests

```sh
# Which tests to run
uv run pytest                                          # run all tests
uv run pytest tests/test_example.py                    # run one file
uv run pytest tests/test_example.py::test_has_title    # run one test (file::function)
uv run pytest -k "link"                                # run tests whose name matches "link"
uv run pytest -m smoke                                 # run tests marked @pytest.mark.smoke
uv run pytest -m "not slow"                            # skip tests marked @pytest.mark.slow
uv run pytest -m "smoke or regression"                 # run tests with either mark
uv run pytest -m "smoke and regression"                # run tests with both marks
uv run pytest --markers                                # list all available marks
uv run pytest --co                                     # list tests without running them

# Output
uv run pytest -v                                       # verbose: one line per test
uv run pytest -s                                       # show print() output while running

# Stopping and reruns
uv run pytest -x                                       # stop at the first failure
uv run pytest --lf                                     # rerun only last run's failures

# Browser mode
uv run pytest --headed                                 # show the browser window
```

- `-s` matters here: without it, pytest hides `print()` output from passing tests.
- A test can have multiple marks. Stack the decorators to run it with both
  `smoke` and `regression` filters:

```python
import pytest
from playwright.sync_api import Page


@pytest.mark.smoke
@pytest.mark.regression
def test_login(page: Page) -> None: ...
```

## HTML reports

The project configures `-v`, `--html=resources/reports/pytest-report.html`, and
`--self-contained-html` as defaults, so every pytest run shows verbose output and writes (or
replaces) a single-file report at that path. To choose another path:

```sh
uv run pytest --html=resources/reports/smoke-report.html
```

Install the plugin if it is not already in the project:

```sh
uv add --dev pytest-html
```

- `--html=PATH` writes the report to the given path.
- `--self-contained-html` embeds report assets so the HTML can be shared as one file; without
  it, pytest-html writes separate assets alongside the report.

## Browser options

```sh
uv run pytest --browser firefox                        # chromium (default), firefox, or webkit
uv run pytest --browser chromium --browser webkit      # run the same tests on several browsers
uv run pytest --browser-channel chrome                 # use installed Chrome or Edge
uv run pytest --device "iPhone 15"                     # emulate a device
uv run pytest --slowmo 500                             # wait 500 ms after each Playwright action
uv run pytest --base-url http://127.0.0.1:8765         # relative page.goto("/admin") uses this base
```

- `--browser` can be repeated to run every test once per browser.
- `--device` takes a name from Playwright's device list and sets the viewport, scale, touch, user
  agent and `is_mobile`. It does not choose the browser, so pass `--browser` too. This project
  supports these mobile runs (see "Mobile emulation" in `../AGENTS.md`):

```sh
uv run pytest --browser chromium --device "Pixel 7"     # or: make test-pixel
uv run pytest --browser webkit --device "iPhone 15"     # or: make test-iphone
uv run pytest --browser chromium --device "iPhone 15"   # or: make test-iphone-chromium
```
- Options set on the command line only apply to the default `browser`,
  `context`, and `page` fixtures. Browsers created in code with
  `browser.new_context()` ignore them.

## Debugging failures

```sh
uv run pytest --screenshot=only-on-failure     # save a screenshot when a test fails
uv run pytest --full-page-screenshot           # full page instead of viewport (needs --screenshot)
uv run pytest --video=retain-on-failure        # keep a video for failed tests
uv run pytest --tracing=retain-on-failure      # keep a trace for failed tests
uv run pytest --output=test-results            # folder for artifacts (this is the default)
```

- Add `breakpoint()` inside a test to pause in the Python debugger (pdb).
- Artifacts are written under `test-results/`.

## Parallel runs

```sh
uv run pytest --numprocesses auto              # choose the number of workers automatically
uv run pytest --numprocesses 4                 # or a fixed number
```

Setting the number too high can cause unexpected behavior.

### Distribution modes

`pytest-xdist` is already a project dependency. A **worker** is a separate process that
runs tests. The `--dist` option chooses how tests are assigned to workers:

| Mode | How tests are distributed | When to use it |
| --- | --- | --- |
| `load` | Sends pending tests to available workers, without grouping them. | Balance independent tests across workers. |
| `loadscope` | Groups test methods by class and standalone test functions by module; each group stays on one worker. | Keep tests in the same class or module together, for example when they share a scoped fixture. |
| `loadfile` | Keeps all tests from one file on the same worker. | Keep each file together; this project's configured mode. |
| `loadgroup` | Keeps tests with the same `@pytest.mark.xdist_group` name on the same worker; unmarked tests are distributed individually. | Group selected tests across files. See the compatibility warning below. |
| `worksteal` | Splits tests among workers, then moves pending tests from busy workers to idle ones. | Balance independent tests with uneven run times. |
| `each` | Runs the entire selected test suite on **every** worker. | Repeat the suite in different execution environments; it does not split the work. |
| `no` | Runs tests in the main process without distributing them. | Run tests sequentially; use `-n0` to disable workers. |

For example, override the project's `loadfile` setting for one run:

```sh
uv run pytest -n 4 --dist=worksteal -m "smoke or regression"
```

Grouping tests on one worker does not make tests independent or guarantee a global order.
All parallel tests must still be safe to run together. The `empty_state` tests isolate the
room list per browser page, so they do not need a fresh app or a separate run.

### Parallel order: one file per worker

With `-n`, tests run on several workers at once. This project sets `--dist=loadfile` in
`pyproject.toml`, so the work is split by file:

- All tests in one file run on the same worker, in file order (top to bottom).
- Different files run on different workers at the same time.
- Parallelism is per file. With 3 files and `-n 4`, only 3 workers get work. A large file
  runs on a single worker, so keep files small to keep parallel runs fast.
- Filters such as `-k`, `--lf`, or running one test alone still break a dependency between
  tests. Let the dependent test fail with a clear message when its setup is missing.

#### The first approach: `xdist_group` (not working yet)

We first tried to share one login across files with `xdist_group`. Tests with the same group
name run on the same worker, and `--dist=loadgroup` enables this:

```python
@pytest.mark.xdist_group("orange_login_state")
def test_login(page: Page): ...


@pytest.mark.xdist_group("orange_login_state")
def test_reuse_login(browser: Browser): ...
```

With pytest 9.2 and pytest-xdist 3.8.0 this silently does nothing: the tests are spread across
workers and no error is shown. Status of the bug:

- [Issue #1386](https://github.com/pytest-dev/pytest-xdist/issues/1386): bug report with a
  reproducer. pytest 9 stopped reading the node-id suffix that xdist adds for groups.
- [PR #1388](https://github.com/pytest-dev/pytest-xdist/pull/1388): fix, merged to the main
  branch on 2026-10-07.
- [Issue #1407](https://github.com/pytest-dev/pytest-xdist/issues/1407): the latest release,
  3.8.0 (July 2025), predates the fix, so a new release is needed.

Related discussions:

- [Discussion #1064](https://github.com/pytest-dev/pytest-xdist/discussions/1064): running
  tests in parallel across modules while keeping order inside each module.
- [Discussion #1316](https://github.com/pytest-dev/pytest-xdist/discussions/1316): choosing
  the file order with `--dist loadfile`.

**To go back to the first approach:** once a pytest-xdist release includes PR #1388 and works
with this project, change `--dist=loadfile` to `--dist=loadgroup` in `pyproject.toml`, add the
two `xdist_group` markers above to the test file that needs them, and check the run with `-v` (all
tests in the group should show the same `gw` number).

## Configuration

Options can be saved so you don't type them each time. This project keeps its
settings in `pyproject.toml`:

```toml
[tool.pytest.ini_options]
addopts = [
    "--dist=loadfile",
    "-v",
    "--html=resources/reports/pytest-report.html",
    "--self-contained-html",
]
```

The same `addopts` line works in a `pytest.ini` file, under a `[pytest]` section.

## Hooks

A **hook** is a function that pytest calls at a fixed point in its run. pytest moves through
steps in order: read options, configure, collect tests, run tests, finish. At each step it
calls every function registered for that step. To hook into a step, write a function with
the step's name. Hook names start with `pytest_`.

- **Where they live:** in a `conftest.py` file, or in an installed plugin such as pytest-html.
- **Fixture or hook?** A fixture prepares data for a test. A hook changes how pytest itself
  runs.
- **Common hooks:**
  - `pytest_configure(config)` runs once, after options are read and before tests are
    collected. Use it to change settings.
  - `pytest_sessionfinish(session)` runs once, after all tests finish.
- **`config.option`** holds the command-line values. For example, `config.option.htmlpath` is
  the value of `--html`.
- **`@pytest.hookimpl(tryfirst=True)`** asks pytest to run this function before other functions
  for the same hook. It is not required in this project; see "Is `tryfirst=True` needed?" below.

This project's `tests/conftest.py` uses these pieces to fix the report location (simplified):

```python
@pytest.hookimpl(tryfirst=True)
def pytest_configure(config: pytest.Config) -> None:
    if config.option.htmlpath:
        report_path: Path = config.rootpath / "resources" / "reports" / "pytest-report.html"
        config.option.htmlpath = str(report_path)
```

- `config.rootpath` is the project root, found from `pyproject.toml`.
- The `if` keeps the hook from doing anything when `--html` is not set.
- The file is at the top of `tests/`, which every run collects (`testpaths`), so pytest loads it
  before this step. A `conftest.py` deeper down can be loaded after it. The other `conftest.py`, in
  the repository root, only registers the fixture files in `tests/fixtures/`.
- `tryfirst=True`: see the next section. It is not required here.

Why the hook is needed: a relative `--html` path is resolved from the current working directory.
Without this hook, a run started inside `tests/` writes to `tests/resources/reports/`. With it,
the report always goes to `resources/reports/` at the project root.

### Is `tryfirst=True` needed? Not in this project

**Short answer: no.** The hook works without it. We keep it only to make the order explicit.

- **Why it is not needed:** pytest loads installed plugins, including pytest-html, before it
  loads `tests/conftest.py`. pluggy (pytest's hook system) calls the most recently registered
  implementation first. So our hook already runs before pytest-html's `pytest_configure`.
- **Why it is harmless:** `tryfirst=True` moves the hook to the front of the queue. It does not
  change the result here, because our hook already runs first.
- **When it would matter:** only if a plugin loaded after `conftest.py` also changed `htmlpath`
  in `pytest_configure`, and it had to run after ours or before it. Nothing in this project does
  that.
- **Why we keep it:** it states the intent in code, so a reader does not need to know pluggy's
  call order. It also guards against a future change in load order.

This order comes from pytest and pluggy internals, not a documented guarantee. Treat the
decorator as a clarity choice, not a requirement.

Full list of hooks: [pytest hook reference](https://docs.pytest.org/en/stable/reference/reference.html#hook-reference).

## Fixtures

| Fixture | Scope | What it gives you |
| --- | --- | --- |
| `page` | per test | A new page |
| `context` | per test | A new browser context |
| `new_context` | per test | Extra contexts, for multi-user tests |
| `browser` | per session | The shared browser instance |
| `browser_name` | per session | `"chromium"`, `"firefox"`, or `"webkit"` |
| `is_chromium`, `is_firefox`, `is_webkit` | per session | `True` or `False` for the current browser |
| `browser_context_args` | override | Dict of options for each new context |
| `browser_type_launch_args` | override | Dict of options for launching the browser |

Override a fixture in `conftest.py` to change settings. For example, a custom
viewport:

```python
import pytest


@pytest.fixture
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1280, "height": 720}}
```

## Marks for browsers

```python
import pytest


@pytest.mark.skip_browser("firefox")  # skip this test on Firefox
def test_skip_on_firefox(page): ...


@pytest.mark.only_browser("chromium")  # run this test only on Chromium
def test_chromium_only(page): ...
```

## Options reference

| Option | Effect |
| --- | --- |
| `-k EXPR` | Run tests whose name matches the expression |
| `-m EXPR` | Run tests whose marks match the expression |
| `--markers` | List all available marks |
| `-v` | Verbose output |
| `-s` | Show `print()` output |
| `-x` | Stop at the first failure |
| `--lf` | Rerun only the tests that failed last time |
| `--co` | Collect tests without running them |
| `--headed` | Show the browser window (off by default) |
| `--browser {chromium,firefox,webkit}` | Choose the browser (can repeat) |
| `--browser-channel NAME` | Use a branded browser such as `chrome` |
| `--device NAME` | Emulate a device |
| `--slowmo N` | Delay each Playwright action by N ms |
| `--base-url URL` | Base for relative `page.goto()` paths |
| `--numprocesses N` or `auto` | Run tests in parallel (needs pytest-xdist) |
| `--output DIR` | Artifact folder (default `test-results`) |
| `--screenshot {on,off,only-on-failure}` | Take screenshots |
| `--full-page-screenshot` | Full-page screenshots (needs `--screenshot`) |
| `--video {on,off,retain-on-failure}` | Record videos |
| `--tracing {on,off,retain-on-failure}` | Record traces |
| `--html=PATH` | Write a pytest-html report |
| `--self-contained-html` | Embed report assets in the HTML file |
| `-o addopts=` | Clear the default options from `pyproject.toml` |
