#!/bin/sh

# Validate before syncing so a typo cannot install the wrong browser.
case "${1:-chromium}" in
    chromium|webkit) ;;
    *)
        printf 'Unsupported browser: %s. Use chromium or webkit.\n' "$1" >&2
        return 1
        ;;
esac

# --all-extras installs all optional dependencies in [project.optional-dependencies].
# --all-groups installs all [dependency-groups], such as dev or lint tools.
# These flags add nothing when their respective sections are not defined.
uv sync --all-extras --all-groups || return $?

if [ ! -f .venv/bin/activate ]; then
    printf '%s\n' 'Virtual environment not found after uv sync. Run this script from the repository root.' >&2
    return 1
fi

. ./.venv/bin/activate

# Download the selected browser build for this Playwright version. Re-run after an upgrade.
playwright install "${1:-chromium}" || return $?
