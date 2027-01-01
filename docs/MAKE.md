# make and the Makefile

`make` is a command-line tool that runs named tasks defined in a file called
`Makefile`. It was created in the 1970s to compile C programs. Today it is also a
common way to give project commands short names. Python and `uv` have no built-in
task runner (like `npm run`), so this project uses `make` for that.

## Commands

Run these from the repository root:

```sh
make          # same as `make check` (the default task)
make check    # run all static checks; stops at the first failure
make fix      # apply formatting and auto-fixable lint changes
make -n check # dry run: print the commands without running them

make setup    # install dependencies and both browsers
make app-start # start the Hotel app
make app-stop  # stop it

# Test runs (run `make setup` once and start the app first)
make test                  # desktop Chromium
make test-webkit           # desktop WebKit
make test-pixel            # Pixel 7 on Chromium
make test-iphone           # iPhone 15 on WebKit
make test-iphone-chromium  # iPhone 15 on Chromium
make test-all              # all five runs; stops at the first failed run
make test ARGS="-m smoke"  # extra pytest options
```

Each test run writes `resources/reports/<target>.html` and keeps failure files in
`resources/playwright-results/<target>/`.

`make` ships with the Xcode command-line tools on macOS (`xcode-select --install`).

## How the Makefile works

```make
.DEFAULT_GOAL := check
.PHONY: check fix  # plus the other targets

check:
	uv run ruff format --check .
	uv run ruff check .
	uv run python scripts/check_test_layers.py
	uv run python scripts/check_playwright_image.py
	uv run pip-audit
	env -u VIRTUAL_ENV uv run --directory hotel_app pip-audit
```

- **Target**: `check:` is a task name. `make check` runs it.
- **Recipe**: the indented lines below a target are shell commands, run in order.
  If one fails, `make` stops and reports an error.
- **Tabs, not spaces**: recipe lines must start with a real tab character.
  Spaces cause a `missing separator` error.
- **`.DEFAULT_GOAL`**: the target that runs when you type plain `make`.
  Without it, `make` runs the first target in the file.
- **`.PHONY`**: marks names as tasks rather than files. Normally `make` assumes a
  target is a file to build and skips it if that file already exists. `.PHONY`
  makes it always run the task.

## What the checks do

| Command | Purpose |
| --- | --- |
| `ruff format --check .` | Fails if any file is not formatted; changes nothing |
| `ruff check .` | Lints Python rules (rules are set in `pyproject.toml`) |
| `python scripts/check_test_layers.py` | Fails if a file in `tests/` uses a raw selector, a raw HTTP call or a raw mock (`page.route`) |
| `python scripts/check_playwright_image.py` | Fails if the CI Playwright image and `playwright` in `uv.lock` have different versions |
| `pip-audit` | Looks for known vulnerabilities in installed dependencies (needs network) |

`make fix` runs `ruff format .` and `ruff check --fix .`, which rewrite files.
Review the changes with `git diff` afterwards.

## Good to know

- Original `make` also tracks file timestamps to rebuild only what changed.
  This project does not use that; it only uses `make` to run named tasks.
- `make` is not part of the Python toolchain. Every `make` task can also be run
  by typing the `uv run ...` commands directly.
