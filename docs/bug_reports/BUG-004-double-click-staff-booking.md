# BUG-004: A double click on "Add booking" sends two requests

| Field | Value |
|---|---|
| Severity | Medium |
| Status | Open |
| Found in | Hotel app at commit `1d1a66a` |
| Reproduced | 2027-01-01, Chromium and WebKit |
| Manual case | TC-BOOKINGS-021, [bookings-TC.md](../test_cases/bookings-TC.md) |

## Preconditions

Signed in as staff. A room is free for the chosen dates. Open `/admin/bookings`.

## Steps to reproduce

1. Fill in the "Add booking" form.
2. Hold `POST /api/bookings`.
3. Double-click "Add booking".

## Expected result

One request is sent and the button is disabled while it is pending.

## Actual result

Two `POST /api/bookings` requests can be sent, and the button stays enabled while the first one is pending.

## Automated check

`test_double_click_on_add_booking_sends_one_request` in `tests/ui/bookings_page/test_bookings.py`. It is a strict `xfail`, so it starts failing the run once the defect
is fixed. To see the failure now:

```sh
uv run pytest tests/ui/bookings_page/test_bookings.py -k test_double_click_on_add_booking_sends_one_request --runxfail
```
