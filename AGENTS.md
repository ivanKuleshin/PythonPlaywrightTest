# Repository instructions

## Communication

- Keep responses concise and use simple language. Explain basic Python and Playwright concepts when they come up; the user is learning. Give more detail if asked.

## Purpose

- See `README.md` for the project overview. Tests and framework code are in `tests/` and `src/`.
- Test only the in-house **Hotel app** in `hotel_app/`, including custom and negative cases. The framework must not depend on public web resources.
- Do not add unit tests for helpers; verify them through tests of the app.

## Hotel app

- Read `hotel_app/README.md` before writing tests; it specifies the pages, API, business rules, settings and start command.
- Data is in memory and lost when the app stops. Tests must create and clean up their own data.
- The app is a **standalone uv project** with its own `pyproject.toml`, `uv.lock` and `.venv`. Keep it movable: never make it depend on the framework or add its dependencies to the root `pyproject.toml`. Run commands inside `hotel_app/` or with `env -u VIRTUAL_ENV uv run --directory hotel_app ...`.
- Black-box testing: tests and `src/` reach the app only over HTTP, never through imports (ruff `TID251` enforces this). Copy spec values from `hotel_app/README.md` instead.

## Project structure and architecture

- Folder layout (paths are relative to the repository root):

  ```text
  .
  ├── .claude/
  │   ├── rules/                   # File-specific development rules
  │   └── skills/                  # Hotel app and manual test-case skills
  ├── .deprecated/                 # Legacy framework: own pytest.ini, src/, tests/ (see its README)
  ├── .github/workflows/ci.yml     # GitHub Actions pipeline
  ├── docs/                        # Learning materials and tool command references
  │   ├── test_cases/              # Manual test cases
  │   └── bug_reports/             # One report per app defect, with an index
  ├── hotel_app/                   # Standalone application under test
  │   ├── README.md                # App specification and start command
  │   ├── pyproject.toml           # App dependencies and configuration
  │   └── src/hotel_app/           # App implementation, routers and static files
  ├── resources/                   # Runtime-generated, git-ignored (reports, traces, browser state, app logs)
  │   ├── browserstates/
  │   ├── reports/
  │   ├── run-hotel-app/           # App log and pid file from the run-hotel-app skill
  │   └── playwright-results/      # Traces and screenshots of failed tests
  ├── scripts/                     # Scripts run by `make check`
  ├── src/                         # Framework code
  │   ├── config.py                # Framework settings
  │   ├── api/
  │   │   ├── clients/             # Base client and one client per business area
  │   │   ├── constants/           # endpoints.py and exceptions.py
  │   │   ├── mocks/               # Mock handles (RouteMock, HeldRouteMock)
  │   │   │   └── clients/         # Base mock client and one mock client per business area
  │   │   ├── steps/               # API steps that create test data and clean it up
  │   │   └── models/
  │   │       ├── requests/        # API request models, one class per file
  │   │       └── responses/       # API response models, one class per file
  │   ├── assertions/              # Reusable checks, one class per page or component
  │   ├── constants/               # Spec values and messages copied from the app spec
  │   ├── data_builders/           # Builders that make test data: api/, ui/ and base/
  │   ├── models/                  # Test models that are neither API nor UI
  │   └── pages/
  │       ├── base_page.py         # Shared page behavior
  │       ├── components/          # Reusable UI components
  │       ├── models/              # UI models and enums
  │       ├── private/             # Staff page objects
  │       └── public/              # Public page objects
  ├── tests/
  │   ├── conftest.py              # Shared fixtures and pytest configuration
  │   ├── fixtures/                # Shared fixtures, one module per domain
  │   └── ui/
  │       ├── about_page/          # About page tests
  │       ├── bookings_page/       # Booking tests
  │       ├── contact_page/        # Contact page tests
  │       ├── home_page/           # Home page tests
  │       ├── login_page/          # Login tests
  │       ├── rooms_page/          # Room tests
  │       ├── users_page/          # Users page tests
  │       ├── test_info_pages.py   # Tests covering About and Contact
  │       ├── test_layout.py       # No sideways scrolling on any page
  │       ├── test_staff_header.py # Staff navigation tests
  │       └── test_theme.py        # Theme switcher tests
  ├── conftest.py                  # Registers the fixture modules (pytest_plugins)
  ├── activate.sh                  # Required framework setup
  ├── Makefile                     # Setup, app, test and check commands
  ├── pyproject.toml               # Framework dependencies and tool configuration
  └── uv.lock                      # Locked framework dependencies
  ```

- API and end-to-end test folders are planned; the current tests are in `tests/ui/`, grouped by page or domain in folders named with a `_page` suffix. Cross-page and shared-feature tests stay directly in `tests/ui/`. Shared fixtures are in `tests/fixtures/`, `api_fixtures.py` for every API fixture (context, token, steps and preconditions), `mock_fixtures.py` for the mock clients and `pages_fixtures.py` for fixtures that open pages (the `_fixtures` suffix avoids clashing with `src/` package names), registered in the root `conftest.py`; add a new module to its `pytest_plugins`. Every fixture that opens a page is in `pages_fixtures.py`, even if only one test file uses it, so tests can find and reuse it. Any other fixture used by one test file stays in that file. To create or clean up data inside a test, use the steps fixtures (`room_steps_api`, `booking_steps_api`, `user_steps_api`, `contact_steps_api`; classes in `src/api/steps/`, see `.claude/rules/tests.md`, Steps). Generated `resources/` subfolders may not exist until they are used.
- The new framework is being built. Tests call page objects and API clients, not raw selectors or HTTP calls; data comes from builders in `src/data_builders/` (see `.claude/rules/test-data.md`). API clients (`src/api/clients/`, one per business area, such as `RoomClient`) are a facade: a test calls `RoomClient(request).create_room(room, token)` and does not see HTTP details. They use Playwright's `APIRequestContext`, one method per endpoint, with paths in `src/api/constants/endpoints.py` (see `.claude/rules/api-client.md`). Do not use `requests` or `httpx`.
- **Mock clients** (`src/api/mocks/clients/`) are the same kind of facade for the page's requests: a test calls `room_mock.block_search()` or `booking_mock.hold_create()` and never calls `page.route` (see `.claude/rules/mocks.md`).
- **Models and test data.** Models describe a shape and hold no logic; builders make instances of them.
  - API models (`CreateRoomRequest`, `RoomResponse`, ...) are in `src/api/models/`. UI models (`RoomForm`, `RoomRowModel`, and the enums `RoomType` and `Amenity`) are in `src/pages/models/`.
  - Test models (`UserModel`) are in `src/models/`: dataclasses that describe neither the API nor the UI, only what a test needs to know.
  - Builders are in `src/data_builders/`, fully separate for the API (`api/`, inheriting `BaseApiBuilder`, building Pydantic `BaseModel` models) and the UI (`ui/`, inheriting `BaseUiBuilder`, building `BaseUiModel` models). `build()` returns the model, and `with_*` changes one value of the valid defaults. Spec limits, messages and invalid values are named constants in `src/constants/`.
  - Dependency direction: `data_builders/` imports the model folders and `constants/`; `api/` may use the builders (the steps in `api/steps/` do); `pages/` and `assertions/` never import `data_builders/`. Tests, fixtures and steps use the builders. Steps create the data in the app and clean it up.
  - Details: `.claude/rules/test-data.md`, `page-objects.md` and `api-client.md`.
- API exceptions live in `src/api/constants/exceptions.py`. Request and response models are one class per file in `src/api/models/requests/` and `src/api/models/responses/`. Name request models after the client method, for example `from api.models.requests.create_room_request import CreateRoomRequest`. Response names describe the returned data, for example `RoomResponse`.
- `.deprecated/` is a self-contained legacy framework against public sites and GoREST. Do not extend it. See `.deprecated/AGENTS.md`; run it with `uv run pytest .deprecated/tests`. The default `uv run pytest` skips it.
- `.deprecated/tests/.env` holds the legacy `MY_TOKEN`; `login_state.json` holds browser login state. Both are git-ignored. Never commit or print secrets.
- `pyproject.toml` is the configuration and build source of truth. Python 3.14 is also pinned in `.python-version`. Its old `[project.scripts]` entry and `uv_build` layout settings no longer match the code; ask before changing them.

## Setup (required)

Before running tests or static checks, and again after changing dependencies or the Playwright version, run this from the repository root:

```sh
source activate.sh               # Chromium (default)
source activate.sh webkit        # WebKit instead
source activate.sh --no-browser  # Static checks only; skip browser installation
```

It must be sourced, not run with `sh`, because it uses `return` and activates the current shell. It stops at the first failure:

1. `uv sync --all-extras --all-groups` installs framework dependencies, including dev tools, into the root `.venv`. Install the Hotel app separately with `env -u VIRTUAL_ENV uv sync --directory hotel_app`.
2. Activates `.venv`; it fails if `.venv/bin/activate` is missing.
3. `playwright install` installs the selected browser for the pinned Playwright version. Supported browser arguments are `chromium` and `webkit`; an omitted argument selects Chromium. `--no-browser` skips this step without changing any installed browsers. Re-run browser setup after a Playwright upgrade.

Requires `uv` to be installed.

`make setup` is the shortcut for everything: framework and app dependencies plus both browsers. It
does not activate `.venv`, which `make` targets and `uv run` do not need. Use `activate.sh` when you
want an activated shell or only one browser.

## Tests and linting

`make` or `make check` runs these checks; `make fix` applies formatting and auto-fixable lint changes (see `docs/MAKE.md`).
`scripts/check_test_layers.py` fails on raw selectors, raw HTTP calls and raw mocks (`page.route`) in
`tests/` (it matches method names).
`scripts/check_playwright_image.py` fails when the Playwright Docker image in `ci.yml` and
`playwright` in `uv.lock` have different versions. Ruff is configured in `pyproject.toml`; tools are in the `dev` group.

```sh
uv run ruff format --check .
uv run ruff check .
uv run python scripts/check_test_layers.py
uv run python scripts/check_playwright_image.py
uv run pip-audit
env -u VIRTUAL_ENV uv run --directory hotel_app pip-audit   # the Hotel app's own dependencies
```

`make app-start` and `make app-stop` control the app. `make test`, `make test-webkit` and the mobile
targets run the tests, `make test-all` runs all of them, and `ARGS` passes extra pytest options.

Run `uv run pytest` from the repository root. Browsers run headless by default; add `--headed` to watch them. For parallel runs use `uv run pytest -n auto`; `--dist=loadfile` keeps each file on one worker. See `docs/PYTEST.md` and `docs/PLAYWRIGHT.md`.

`pytest_configure` in `tests/conftest.py` anchors report and output paths to the root `resources/`, including when pytest runs from an IDE.

- Tests must be parallel-safe: all xdist workers share one running Hotel app. The rules are in `.claude/rules/tests.md` (Parallel safety).
- Markers are strict. `api`, `ui` and `e2e` come from the test folder; `smoke` and `regression` are set by hand. The empty room table tests also get `@pytest.mark.empty_state` (a decorator on each test). They isolate the room list in their browser page and can run in parallel with other tests. Select them with `uv run pytest -m empty_state`.
- On failure, traces and screenshots go to `resources/playwright-results/` (git-ignored, one folder per test). Never commit generated reports or test results.
- Ruff bans `time.sleep` (rule `TID251`).

## Mobile emulation

Mobile runs use the `--device` option of pytest-playwright. It sets the screen size, scale, touch,
user agent and `is_mobile` (the page is laid out like on a phone) for every browser session. It is
emulation in a desktop browser, not a real phone.

| Target | Options |
| --- | --- |
| Desktop (default) | `--browser chromium` or `--browser webkit` |
| Android | `--browser chromium --device "Pixel 7"` |
| iPhone, Safari's engine | `--browser webkit --device "iPhone 15"` |
| iPhone screen on Chromium | `--browser chromium --device "iPhone 15"` |

- Always pass `--browser`: `--device` does not choose it (the default is Chromium, also for iPhone).
- `tests/conftest.py` stops the run for other devices and for Pixel 7 on WebKit.
- `make test-pixel`, `make test-iphone` and `make test-iphone-chromium` run the three mobile targets;
  `make test-all` runs them and both desktop browsers (see `docs/MAKE.md`).
- Every test runs on every target. Do not branch on the device inside a test.
- Test ids name the browser, not the device.
- `tests/ui/test_layout.py` checks that no page scrolls sideways; add new pages to it.
- To add or change a device, update `_DEVICE_BROWSERS` in `tests/conftest.py`, the `device` options
  (and the browser check and matrix `exclude`) in `.github/workflows/ci.yml`, the `Makefile` targets and the docs.

## GitHub Actions CI

`.github/workflows/ci.yml` runs on pushes and pull requests targeting `main`, or manually from the **Actions** tab. Its jobs run in order; each requires the previous one to pass:

1. Build the Hotel app's wheel and source package.
2. Set up the framework without downloading browsers, then run `make check`, actionlint (workflow correctness) and zizmor (workflow security).
3. The `ui` job is a matrix: one copy for Chromium and one for WebKit. The `browser` input of a manual run (`all` by default, `chromium` or `webkit`) can limit it to one copy. Each starts its own app and runs `smoke or regression` with `-n auto`, including the `empty_state` tests. `fail-fast` is off, so both copies finish; no test is tied to one browser. The `device` input
   (`desktop` by default, `Pixel 7` or `iPhone 15`) emulates a phone; pushes and pull requests are
   desktop. A Pixel 7 run has only the Chromium copy, and the first job fails at once for Pixel 7 with `webkit`. Each copy writes its own HTML report and failure artifacts.

**Cross-browser strategy.** We support Chromium (default) and WebKit (Safari's engine). Every test runs on every supported browser, and each pytest run uses exactly one browser. Known browser-specific failures may be documented as strict expected failures until fixed.

- CI: pushes and pull requests test both browsers; a manual run tests both unless one is picked. The `ui` job passes `matrix.browser` to `source activate.sh "$BROWSER"` and to pytest as `--browser "$BROWSER"`, and uses only that browser. The browser comes through an env var, never inline in the script.
- Locally: install WebKit with `make setup` or `source activate.sh webkit`, then run `make test-webkit` or `uv run pytest --browser webkit`. The default browser is Chromium.
- No test is tied to one browser. Do not use `@pytest.mark.only_browser(...)` or `skip_browser`, and do not branch on `browser_name` inside a test. Prefer fixing browser-specific failures; a documented `xfail` keeps a known failure visible while still running the test.
- Test ids contain the browser (`[chromium-...]`, `[webkit-...]`), so reports and failures name it.
- `src/api/constants/known_issues.py` also has strict `xfail` markers for app defects on every browser
  (`SILENT_FAILURE`, `NO_PENDING_STATE`).
- `src/api/constants/known_issues.py` defines strict `xfail` markers for the observed macOS WebKit Tab and
  edit-dialog focus findings. Only the affected tests or parameter cases use them. They run
  normally on Chromium and on other operating systems. The markers expect a specific focus
  assertion failure; other failures still fail the test. An unexpected pass (`XPASS`) also
  fails the run, so investigate and remove the marker if the finding no longer applies.
- These markers check the selected browser and rely on the one-browser-per-run rule. macOS
  keyboard settings can affect Tab behavior, so an `XPASS` may reflect a settings difference
  rather than an app fix.

The `ui` job runs inside the official Playwright image
(`mcr.microsoft.com/playwright/python:v<version>-noble`, pinned by digest), which already has the
browsers and their system libraries. uv still installs the pinned Python and the locked packages.
To upgrade Playwright, change `pyproject.toml`, `uv.lock` and the image tag and digest together.

Jobs use `ubuntu-24.04`, pinned tool and action versions, and locked dependencies. GitHub can still update the runner image; dependency audits and zizmor's online checks can change over time.

Each UI job uploads separate `hotel-app-logs`, `pytest-html-report` and `playwright-test-artifacts` artifacts, with the browser name as a suffix, when those files exist. Playwright artifacts contain failure traces and screenshots. Artifacts may contain test data and are kept for seven days. Workflow rules: `.claude/rules/ci.md`.

## Diagrams

The source of the diagrams is the [Miro board](https://miro.com/app/board/uXjVEBVDzcI=/), with the
frames **CI workflow** (`docs/images/ci-workflow.jpg`) and **TAF architecture**
(`docs/images/taf-architecture.jpg`).

- **Edit the board only with the user's approval.** If a diagram is outdated, suggest the change.
- After an edit, ask the user to export the frame and replace the image. Do not swap it for Mermaid.

## Locators

- Order of preference: `page.get_by_role(...)`, `page.get_by_label(...)`, `page.get_by_test_id(...)`, then XPath (`page.locator("//...")`) when none of those identifies the element.
- Keep the equivalent CSS selector as a comment next to an XPath when it is useful for reference.
- Selectors live only in page objects (`src/pages/`); see `.claude/rules/page-objects.md`.

## Repository conventions

- Never add an AI coding agent signature to commit messages, pull request titles or descriptions: no `Co-Authored-By` trailer for an agent and no "Generated with ..." line. This overrides the agent tool's default attribution.
- By design, use the project's subagents in `.claude/agents/` for daily work: `ui-automation-test-writer` to automate test cases, `ui-automation-test-reviewer` to review tests and page objects.
- File-specific rules live in `.claude/rules/`: `tests.md` (everything under `tests/`), `page-objects.md` (`src/pages/`), `assertions.md` (`src/assertions/`), `api-client.md` (`src/api/`), `mocks.md` (`src/api/mocks/` and `tests/`), `test-data.md` (`src/data_builders/`), `config.md` (`src/config.py`), `python-style.md` (all Python files), and `ci.md` (GitHub workflows and actions).
- Keep importable helper code under `src/`. `pytest` puts `src/` on the import path (`pythonpath = ["src"]`), so import as `from config import settings` and `from pages.public.login_page import LoginPage`, not `from src....`.
- `docs/` is for learning materials, general explanations of tools and concepts, and command references. Describe how this repository works, including its CI and setup, in `AGENTS.md` instead; keep the Hotel app's specification in `hotel_app/README.md`.
- Python basics used in the project (dunder methods, decorators, dataclasses, variable scope) are explained in `docs/PYTHON.md`; Pydantic models in `docs/PYDANTIC.md`.
- Keep Python-version requirements consistent between `pyproject.toml` and `.python-version`.
- Use `uv` for environment synchronization and project builds; the activation workflow is in the Setup section above.
