# BUG-002: A double click on "Book now" sends two booking requests

| Field | Value |
|---|---|
| Severity | Medium |
| Status | Open |
| Found in | Hotel app at commit `1d1a66a` |
| Reproduced | 2027-01-01, Chromium and WebKit |
| Manual case | TC-DETAILS-014, [room-details-TC.md](../test_cases/room-details-TC.md) |

## Preconditions

Not signed in. A room is free for the chosen dates. Open `/rooms/{number}`.

## Steps to reproduce

1. Enter a guest name, check-in and check-out.
2. Hold `POST /api/bookings` (intercept it, so it gets no answer yet).
3. Double-click "Book now".

## Expected result

One request is sent and "Book now" is disabled while it is pending.

## Actual result

Two `POST /api/bookings` requests can be sent, and the button stays enabled while the first one is pending.

## Automated check

`test_double_click_on_book_now_sends_one_booking` in `tests/ui/bookings_page/test_booking_flow.py`. It is a strict `xfail`, so it starts failing the run once the defect
is fixed. To see the failure now:

```sh
uv run pytest tests/ui/bookings_page/test_booking_flow.py -k test_double_click_on_book_now_sends_one_booking --runxfail
```
