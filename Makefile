.DEFAULT_GOAL := check
.PHONY: check fix

# Default target: run all static checks (stops at the first failure).
check:
	uv run ruff format --check .
	uv run ruff check .
	uv run pip-audit
	env -u VIRTUAL_ENV uv run --directory hotel_app pip-audit

# Apply formatting and auto-fixable lint changes.
fix:
	uv run ruff format .
	uv run ruff check --fix .
