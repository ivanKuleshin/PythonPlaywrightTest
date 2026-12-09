"""
Hotel app entry point: builds the FastAPI app and plugs in the routers.

Run it from the project folder (`hotel_app/`) with `uv run uvicorn hotel_app.main:app`.
Pages, endpoints and business rules are described in the project's README.md.
"""

import asyncio
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response

from hotel_app.config import latency_ms
from hotel_app.routers import auth, bookings, contact, pages, public, rooms, users

app: FastAPI = FastAPI(title="Hotel app (system under test)")


@app.middleware("http")
async def injected_latency(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Optional API delay (HOTEL_LATENCY_MS) to prove tests have no timing assumptions."""

    delay_ms: int = latency_ms()
    if delay_ms and request.url.path.startswith("/api/"):
        await asyncio.sleep(delay_ms / 1000)
    return await call_next(request)


# Same order as the original single-file app, so /docs lists the routes the same way.
app.include_router(auth.router)
app.include_router(rooms.router)
app.include_router(bookings.router)
app.include_router(users.router)
app.include_router(contact.router)
app.include_router(public.router)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(pages.router)
