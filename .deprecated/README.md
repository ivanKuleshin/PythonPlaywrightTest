# Deprecated: the legacy framework

This is the earlier, standalone version of the framework, built while getting familiar
with Playwright and pytest. It is **not related to the Hotel app** and does not follow the
new framework's architecture. It is kept as a working reference (locators, fixtures,
markers, API requests, browser context, downloads, new tabs, and so on). Do not extend it.

```text
.deprecated/
├── pytest.ini     # its own pytest configuration (headed, HTML report, xdist loadfile)
├── conftest.py    # anchors the HTML report to .deprecated/resources/reports/
├── src/           # its helpers and page objects (on pythonpath via pytest.ini)
└── tests/         # the tests, grouped by target site
```

It uses its own `pytest.ini`, so run it from the repository root by pointing at
`.deprecated/tests`. The default `uv run pytest` does not touch it.

```sh
uv run pytest .deprecated/tests
uv run pytest .deprecated/tests/saucedemo
uv run pytest .deprecated/tests -n auto -o addopts=--dist=loadfile   # parallel, headless
```

Notes:

- The tests run against public practice sites and a public API, so results depend on those
  services. At the last check (2026-12-04) the OrangeHRM demo returned `503`, which fails
  the `orangehrm` tests.
- The GoREST tests read `MY_TOKEN` from `.deprecated/tests/.env` (git-ignored). Without that
  file they error with `FileNotFoundError`.
- `test_file_downloading` can fail under heavy parallel load and passes when run alone.
- Generated files go to `.deprecated/resources/` (git-ignored).

The former project description and repository instructions are kept in
[README.legacy.md](README.legacy.md) and [AGENTS.md](AGENTS.md) in this folder.
