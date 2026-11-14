#!/bin/sh

# --all-extras installs all optional dependencies in [project.optional-dependencies].
# --all-groups installs all [dependency-groups], such as dev or lint tools.
# These flags add nothing when their respective sections are not defined.
uv sync --all-extras --all-groups || return $?

if [ ! -f .venv/bin/activate ]; then
    printf '%s\n' 'Virtual environment not found after uv sync. Run this script from the repository root.' >&2
    return 1
fi

. ./.venv/bin/activate

# Download the browser build that this Playwright version expects. Playwright does not
# download it on upgrade, so re-run this script after changing the Playwright version.
playwright install chromium || return $?
