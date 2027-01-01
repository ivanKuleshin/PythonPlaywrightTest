# BUG-006: A double click on "Add user" sends two requests

| Field | Value |
|---|---|
| Severity | Medium |
| Status | Open |
| Found in | Hotel app at commit `1d1a66a` |
| Reproduced | 2027-01-01, Chromium and WebKit |
| Manual case | TC-USERS-014, [users-TC.md](../test_cases/users-TC.md) |

## Preconditions

Signed in as admin. Open `/admin/users`.

## Steps to reproduce

1. Enter an unused username and a valid password.
2. Hold `POST /api/users`.
3. Double-click "Add user".

## Expected result

One request is sent and "Add user" is disabled while it is pending.

## Actual result

Two `POST /api/users` requests can be sent, and the button stays enabled while the first one is pending.

## Automated check

`test_double_click_on_add_user_sends_one_request` in `tests/ui/users_page/test_users.py`. It is a strict `xfail`, so it starts failing the run once the defect
is fixed. To see the failure now:

```sh
uv run pytest tests/ui/users_page/test_users.py -k test_double_click_on_add_user_sends_one_request --runxfail
```
