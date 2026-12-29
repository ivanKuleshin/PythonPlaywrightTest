---
paths:
  - ".github/workflows/**"
  - ".github/actions/**"
---

# CI conventions

- Keep the main CI stages in order: build the standalone Hotel app packages, run static checks, then run UI tests. Start the app only for the UI tests. The UI job runs the smoke and regression suites in parallel against one app per job, including `empty_state` tests. A `browser` matrix (`chromium`, `webkit`) runs one job per browser, with `fail-fast: false`; the manual `browser` input (default `all`) excludes the others; pass the browser through an env var, never inline in the script, and put it in artifact names. The `device` input (default `desktop`) is passed the same way; keep its options, the browser check and the matrix `exclude` in line with `tests/conftest.py`, and keep input descriptions free of device names.
- Run jobs on the same explicitly versioned GitHub-hosted Ubuntu runner. Pin Python and uv versions, install dependencies from the lockfiles, and pin actions to full commit SHAs with version comments.
- Run the UI job in the official `mcr.microsoft.com/playwright/python` image, pinned by version tag and digest. The version must equal `playwright` in `uv.lock`, which `scripts/check_playwright_image.py` checks. Do not install browsers or system libraries on top of it.
- Give the workflow only the permissions it needs. Do not persist checkout credentials, interpolate untrusted GitHub context values into shell scripts, or put secrets in workflow files or logs.
- Run the existing Python static checks and use both actionlint for workflow correctness and zizmor for workflow security. Pin and checksum their binaries. Do not disable findings without a specific documented reason.
- Keep the Hotel app independent: install it from its own project and reach it over HTTP. The UI job starts the app, waits for readiness, runs its browser headlessly, and stops the app even on failure.
- Upload the app logs, HTML report, and Playwright failure diagnostics as separate short-lived GitHub Actions artifacts. Never commit generated reports, traces, screenshots, or app logs.
