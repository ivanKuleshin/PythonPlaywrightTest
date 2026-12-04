"""HTML pages and static files (the UI is plain HTML in static/)."""

from pathlib import Path

from fastapi import APIRouter, HTTPException, Request, Response, status
from fastapi.responses import FileResponse, RedirectResponse

from hotel_app.config import STATIC_DIR
from hotel_app.security import has_valid_cookie

router: APIRouter = APIRouter()


@router.get("/")
def home() -> RedirectResponse:
    return RedirectResponse("/admin/rooms")


@router.get("/login")
def login_page() -> FileResponse:
    return FileResponse(STATIC_DIR / "login.html")


@router.get("/admin/rooms")
def rooms_page(request: Request) -> Response:
    if not has_valid_cookie(request):
        return RedirectResponse("/login?next=/admin/rooms")
    # no-store: after logout the browser must not show this page from its cache.
    return FileResponse(STATIC_DIR / "rooms.html", headers={"Cache-Control": "no-store"})


@router.get("/favicon.ico")
def favicon() -> FileResponse:
    # Browsers ask for /favicon.ico by default, so serve the same SVG icon there.
    return FileResponse(STATIC_DIR / "favicon.svg", media_type="image/svg+xml")


@router.get("/static/{name}")
def static_file(name: str) -> FileResponse:
    path: Path = (STATIC_DIR / name).resolve()
    if path.parent != STATIC_DIR.resolve() or not path.is_file():
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    return FileResponse(path)
