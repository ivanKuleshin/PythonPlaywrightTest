# BUG-003: A failed "Add booking" shows no error

| Field | Value |
|---|---|
| Severity | Medium |
| Status | Open |
| Found in | Hotel app at commit `1d1a66a` |
| Reproduced | 2027-01-01, Chromium and WebKit |
| Manual case | TC-BOOKINGS-020, [bookings-TC.md](../test_cases/bookings-TC.md) |

## Preconditions

Signed in as staff. A room is free for the chosen dates. Open `/admin/bookings`.

## Steps to reproduce

1. Fill in the "Add booking" form.
2. Block `POST /api/bookings`.
3. Click "Add booking".

## Expected result

A visible error says the booking failed, and no success message is shown.

## Actual result

The request fails, the entered values stay, and no error message is shown.

## Automated check

`test_failed_add_booking_shows_an_error` in `tests/ui/bookings_page/test_bookings.py`. It is a strict `xfail`, so it starts failing the run once the defect
is fixed. To see the failure now:

```sh
uv run pytest tests/ui/bookings_page/test_bookings.py -k test_failed_add_booking_shows_an_error --runxfail
```
