# BUG-005: A failed "Add user" shows no error

| Field | Value |
|---|---|
| Severity | High |
| Status | Open |
| Found in | Hotel app at commit `1d1a66a` |
| Reproduced | 2027-01-01, Chromium and WebKit |
| Manual case | TC-USERS-013, [users-TC.md](../test_cases/users-TC.md) |

## Preconditions

Signed in as admin. Open `/admin/users`.

## Steps to reproduce

1. Enter an unused username and a valid password.
2. Block `POST /api/users`.
3. Click "Add user".

## Expected result

A visible error says adding failed; the username stays and "Add user" is enabled.

## Actual result

The request fails, the entered values stay, and no error message is shown.

## Automated check

`test_failed_add_user_shows_an_error` in `tests/ui/users_page/test_users.py`. It is a strict `xfail`, so it starts failing the run once the defect
is fixed. To see the failure now:

```sh
uv run pytest tests/ui/users_page/test_users.py -k test_failed_add_user_shows_an_error --runxfail
```
