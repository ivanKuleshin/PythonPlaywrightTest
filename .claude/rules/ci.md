---
paths:
  - ".github/workflows/**"
  - ".github/actions/**"
---

# CI conventions

- Keep the main CI stages in order: build the standalone Hotel app packages, run static checks, then run UI tests. Start the app only for the UI tests. The UI job uses one app: it runs the `empty_state` tests first and alone, then the parallel run, then merges the two HTML reports. Both runs use one browser, chosen by the `browser` workflow input (default `chromium`); pass it through an env var, never inline in the script.
- Run jobs on the same explicitly versioned GitHub-hosted Ubuntu runner. Pin Python and uv versions, install dependencies from the lockfiles, and pin actions to full commit SHAs with version comments.
- Give the workflow only the permissions it needs. Do not persist checkout credentials, interpolate untrusted GitHub context values into shell scripts, or put secrets in workflow files or logs.
- Run the existing Python static checks and use both actionlint for workflow correctness and zizmor for workflow security. Pin and checksum their binaries. Do not disable findings without a specific documented reason.
- Keep the Hotel app independent: install it from its own project and reach it over HTTP. The UI job starts the app, waits for readiness, runs Chromium headlessly, and stops the app even on failure.
- Upload the app logs, HTML report, and Playwright failure diagnostics as separate short-lived GitHub Actions artifacts (the HTML report is the merged one). Never commit generated reports, traces, screenshots, or app logs.
