# BUG-001: A failed guest booking shows no error

| Field | Value |
|---|---|
| Severity | High |
| Status | Open |
| Found in | Hotel app at commit `1d1a66a` |
| Reproduced | 2027-01-01, Chromium and WebKit |
| Manual case | TC-DETAILS-013, [room-details-TC.md](../test_cases/room-details-TC.md) |

## Preconditions

Not signed in. A room is free for the chosen dates. Open `/rooms/{number}`.

## Steps to reproduce

1. Enter a guest name, check-in and check-out.
2. Block `POST /api/bookings` (DevTools request blocking).
3. Click "Book now".

## Expected result

A visible error says the booking failed; the values stay and "Book now" is enabled.

## Actual result

The request fails, the entered values stay, and no error message is shown. The console reports the failed request.

## Automated check

`test_failed_guest_booking_shows_an_error` in `tests/ui/bookings_page/test_booking_flow.py`. It is a strict `xfail`, so it starts failing the run once the defect
is fixed. To see the failure now:

```sh
uv run pytest tests/ui/bookings_page/test_booking_flow.py -k test_failed_guest_booking_shows_an_error --runxfail
```
