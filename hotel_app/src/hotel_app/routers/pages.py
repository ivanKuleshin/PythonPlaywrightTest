"""HTML pages and static files (the UI is plain HTML in static/)."""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response, status
from fastapi.responses import FileResponse, RedirectResponse

from hotel_app.config import STATIC_DIR
from hotel_app.models import User
from hotel_app.security import cookie_user
from hotel_app.store import store

router: APIRouter = APIRouter()

type Access = Literal["public", "staff", "admin"]


@dataclass(frozen=True)
class PageSpec:
    file: str
    access: Access


# Every page of the app, planned ones included: a page whose file is not written yet
# answers 404. To add a page, create its file in static/ (and add a row here if it is new).
PAGES: dict[str, PageSpec] = {
    "/": PageSpec("home.html", "public"),
    "/login": PageSpec("login.html", "public"),
    "/about": PageSpec("about.html", "public"),
    "/contact": PageSpec("contact.html", "public"),
    "/admin/rooms": PageSpec("rooms.html", "staff"),
    "/admin/bookings": PageSpec("bookings.html", "staff"),
    "/admin/users": PageSpec("users.html", "admin"),
}


@router.get("/rooms/{number}")
def room_page(number: str) -> FileResponse:
    code: int = 200 if store.find_room_by_number(number) else status.HTTP_404_NOT_FOUND
    return FileResponse(
        STATIC_DIR / "room.html", status_code=code, headers={"Cache-Control": "no-store"}
    )


@router.get("/booking/{reference}")
def confirmation_page(reference: str) -> FileResponse:
    known: bool = any(b.reference == reference for b in store.bookings.values())
    code: int = 200 if known else status.HTTP_404_NOT_FOUND
    return FileResponse(
        STATIC_DIR / "confirmation.html", status_code=code, headers={"Cache-Control": "no-store"}
    )


def _page_handler(path: str, spec: PageSpec) -> Callable[[Request], Response]:
    def serve(request: Request) -> Response:
        file: Path = STATIC_DIR / spec.file
        if not file.is_file():
            raise HTTPException(status.HTTP_404_NOT_FOUND)
        if path == "/login" and cookie_user(request) is not None:
            # Already signed in: the form would only confuse. A fixed target, never `next`.
            return RedirectResponse("/admin/rooms", headers={"Cache-Control": "no-store"})
        if spec.access != "public":
            user: User | None = cookie_user(request)
            if user is None:
                return RedirectResponse(f"/login?next={path}")
            if spec.access == "admin" and user.role != "admin":
                return FileResponse(
                    STATIC_DIR / "forbidden.html",
                    status_code=status.HTTP_403_FORBIDDEN,
                    headers={"Cache-Control": "no-store"},
                )
        # no-store: after logout the browser must not show a staff page from its cache.
        return FileResponse(file, headers={"Cache-Control": "no-store"})

    return serve


for _path, _spec in PAGES.items():
    router.add_api_route(_path, _page_handler(_path, _spec), methods=["GET"])


@router.get("/favicon.ico")
def favicon() -> FileResponse:
    # Browsers ask for /favicon.ico by default, so serve the same SVG icon there.
    return FileResponse(STATIC_DIR / "favicon.svg", media_type="image/svg+xml")


@router.get("/static/{name}")
def static_file(name: str) -> FileResponse:
    path: Path = (STATIC_DIR / name).resolve()
    if path.parent != STATIC_DIR.resolve() or not path.is_file():
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    # no-cache: the browser revalidates (ETag) on every load, so CSS/JS changes show at once.
    return FileResponse(path, headers={"Cache-Control": "no-cache"})
