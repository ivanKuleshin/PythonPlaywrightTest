# BUG-007: A blocked sign-in shows no error

| Field | Value |
|---|---|
| Severity | Medium |
| Status | Open |
| Found in | Hotel app at commit `1d1a66a` |
| Reproduced | 2027-01-01, Chromium and WebKit |
| Manual case | none (suspected defect in the file), [login-TC.md](../test_cases/login-TC.md) |

## Preconditions

Not signed in. Open `/login`.

## Steps to reproduce

1. Enter a valid username and password.
2. Block `POST /api/auth/login`.
3. Click "Sign in".

## Expected result

A message says that sign-in failed (judgment: the spec does not describe this case).

## Actual result

The request fails, the entered values stay, and no error message is shown.

## Automated check

`test_blocked_sign_in_shows_an_error` in `tests/ui/login_page/test_login.py`. It is a strict `xfail`, so it starts failing the run once the defect
is fixed. To see the failure now:

```sh
uv run pytest tests/ui/login_page/test_login.py -k test_blocked_sign_in_shows_an_error --runxfail
```
