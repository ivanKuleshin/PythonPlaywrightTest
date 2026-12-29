.DEFAULT_GOAL := check
.PHONY: check fix setup app-start app-stop test test-webkit test-pixel test-iphone \
	test-iphone-chromium test-all

# Default target: run all static checks (stops at the first failure).
check:
	uv run ruff format --check .
	uv run ruff check .
	uv run python scripts/check_test_layers.py
	uv run python scripts/check_playwright_image.py
	uv run pip-audit
	env -u VIRTUAL_ENV uv run --directory hotel_app pip-audit

# Apply formatting and auto-fixable lint changes.
fix:
	uv run ruff format .
	uv run ruff check --fix .

# Install the dependencies of the framework and the app, and both browsers.
setup:
	uv sync --all-extras --all-groups
	uv run playwright install chromium webkit
	env -u VIRTUAL_ENV uv sync --directory hotel_app

app-start:
	uv run python .claude/skills/run-hotel-app/driver.py start

app-stop:
	uv run python .claude/skills/run-hotel-app/driver.py stop

# Test runs. Start the app first (`make app-start`). Pass extra pytest options in ARGS,
# for example: make test ARGS="-m smoke"
# Each target writes its own report and failure folder, named after the target ($@).
PYTEST = uv run pytest -n auto --html=resources/reports/$@.html \
	--output=resources/playwright-results/$@ $(ARGS)

test:
	$(PYTEST) --browser chromium

test-webkit:
	$(PYTEST) --browser webkit

test-pixel:
	$(PYTEST) --browser chromium --device "Pixel 7"

test-iphone:
	$(PYTEST) --browser webkit --device "iPhone 15"

test-iphone-chromium:
	$(PYTEST) --browser chromium --device "iPhone 15"

# All five runs, one after another; stops at the first failed run.
test-all: test test-webkit test-pixel test-iphone test-iphone-chromium
