"""Empty-room-table tests, each using a separate Hotel app process."""

import contextlib
import os
import select
import shutil
import socket
import subprocess
import threading
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import APIRequestContext, Page, Playwright, expect

from api.clients.create_user_client import CreateUserClient
from api.clients.delete_user_client import DeleteUserClient
from api.clients.login_client import LoginClient
from api.clients.logout_client import LogoutClient
from api.constants.exceptions import NotFound
from api.models.requests.user_request import UserRequest
from api.models.responses.user_response import UserResponse
from assertions.header_assertions import PrivateHeaderAssertions
from assertions.login_page_assertions import LoginPageAssertions
from assertions.rooms_page_assertions import RoomsPageAssertions
from config import settings
from data_builders.room_builder import RoomBuilder
from data_builders.user_builder import UserBuilder
from pages.models.room_form_model import RoomForm
from pages.private.rooms_page import RoomsPage
from pages.public.login_page import LoginPage

_APP_DIR: Path = Path(__file__).resolve().parents[2] / "hotel_app"
_STARTUP_TIMEOUT: float = 30.0
_SHUTDOWN_TIMEOUT: float = 10.0
_STARTED: bytes = b"Uvicorn running on socket"
_EMPTY_TEXT: str = "No rooms yet"
_ADMIN_COLSPAN: str = "7"
_RECEPTIONIST_COLSPAN: str = "6"
_HEADER_AND_ONE_ROW: int = 2


def _wait_for_app(process: subprocess.Popen[bytes]) -> None:
    """
    Wait for Uvicorn's socket-ready message, or fail if it exits or times out
    """

    assert process.stdout is not None
    output: bytes = b""
    deadline: float = time.monotonic() + _STARTUP_TIMEOUT
    while _STARTED not in output:
        remaining: float = deadline - time.monotonic()
        if remaining <= 0 or not select.select([process.stdout], [], [], remaining)[0]:
            raise RuntimeError("Isolated Hotel app did not become ready")
        chunk: bytes = os.read(process.stdout.fileno(), 4096)
        if not chunk:
            details: str = output.decode(errors="replace")
            raise RuntimeError(f"Isolated Hotel app exited during startup: {details}")
        output += chunk


@pytest.fixture
def isolated_app_url(tmp_path: Path) -> Iterator[str]:
    """
    Start a fresh app on a reserved socket and always terminate that process
    """

    environment: dict[str, str] = os.environ.copy()
    environment.pop("VIRTUAL_ENV", None)
    environment.update(
        HOTEL_ADMIN_USER=settings.admin_username,
        HOTEL_ADMIN_PASSWORD=settings.admin_password,
        HOTEL_LATENCY_MS="0",
    )
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        port: int = listener.getsockname()[1]
        process: subprocess.Popen[bytes] = subprocess.Popen(
            [
                str(_APP_DIR / ".venv" / "bin" / "uvicorn"),
                "hotel_app.main:app",
                "--fd",
                str(listener.fileno()),
                "--loop",
                "asyncio",
                "--no-access-log",
            ],
            cwd=_APP_DIR,
            env=environment,
            pass_fds=(listener.fileno(),),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
    with (tmp_path / "hotel-app.log").open("wb") as log:
        log_thread: threading.Thread | None = None
        try:
            _wait_for_app(process)
            assert process.stdout is not None
            # Drain the pipe during the test so a burst of logs cannot block the app.
            log_thread = threading.Thread(
                target=shutil.copyfileobj, args=(process.stdout, log), daemon=True
            )
            log_thread.start()
            yield f"http://127.0.0.1:{port}"
        finally:
            if process.poll() is None:
                with contextlib.suppress(ProcessLookupError):
                    process.terminate()
            try:
                process.wait(timeout=_SHUTDOWN_TIMEOUT)
            except subprocess.TimeoutExpired:
                with contextlib.suppress(ProcessLookupError):
                    process.kill()
                process.wait()
            if log_thread is not None:
                log_thread.join()
            if process.stdout is not None:
                process.stdout.close()


@pytest.fixture
def browser_context_args(
    browser_context_args: dict[str, Any], isolated_app_url: str
) -> dict[str, Any]:
    """
    Keep pytest-playwright's context options while pointing this file at its own app
    """

    return {**browser_context_args, "base_url": isolated_app_url}


@pytest.fixture
def isolated_login_page(page: Page, isolated_app_url: str) -> Iterator[LoginPage]:
    """
    Open login and revoke the browser's token even if setup or a test fails
    """

    try:
        login_page: LoginPage = LoginPage(page)
        login_page.open()
        LoginPageAssertions(login_page).is_ready()
        yield login_page
    finally:
        cookies: list[dict[str, Any]] = page.context.cookies([isolated_app_url])
        if any(cookie["name"] == "token" for cookie in cookies):
            rooms_page: RoomsPage = RoomsPage(page)
            rooms_page.open()
            rooms_page.header.logout()
            LoginPageAssertions(LoginPage(page)).is_ready()


@pytest.fixture
def isolated_admin_rooms_page(isolated_login_page: LoginPage) -> RoomsPage:
    """
    Sign in to the isolated app as an admin
    """

    isolated_login_page.login()
    rooms_page: RoomsPage = RoomsPage(isolated_login_page.page)
    RoomsPageAssertions(rooms_page).is_ready()
    return rooms_page


@pytest.fixture
def isolated_receptionist(playwright: Playwright, isolated_app_url: str) -> Iterator[UserRequest]:
    """
    Create a receptionist and clean up both the user and the API admin session
    """

    login_request: APIRequestContext = playwright.request.new_context(base_url=isolated_app_url)
    try:
        token: str = (
            LoginClient(login_request).login(settings.admin_username, settings.admin_password).token
        )
    finally:
        login_request.dispose()

    request: APIRequestContext = playwright.request.new_context(base_url=isolated_app_url)
    user: UserResponse | None = None
    try:
        user_request: UserRequest = UserBuilder().build()
        user = CreateUserClient(request).create_user(user_request, token)
        yield user_request
    finally:
        try:
            if user is not None:
                with contextlib.suppress(NotFound):
                    DeleteUserClient(request).delete_user(user.id, token)
        finally:
            try:
                LogoutClient(request).logout(token)
            finally:
                request.dispose()


@pytest.fixture
def isolated_receptionist_rooms_page(
    isolated_receptionist: UserRequest, isolated_login_page: LoginPage
) -> RoomsPage:
    """
    Sign in to the isolated app as a receptionist
    """

    isolated_login_page.login(isolated_receptionist.username, isolated_receptionist.password)
    rooms_page: RoomsPage = RoomsPage(isolated_login_page.page)
    PrivateHeaderAssertions(rooms_page.header).has_current_user(
        isolated_receptionist.username, "Receptionist"
    )
    return rooms_page


@pytest.mark.regression
def test_empty_room_table_for_admin(isolated_admin_rooms_page: RoomsPage) -> None:
    """
    Test that an admin sees the empty row spanning all seven columns
    """

    # Then
    expect(isolated_admin_rooms_page.empty_cell).to_have_text(_EMPTY_TEXT)
    expect(isolated_admin_rooms_page.empty_cell).to_have_attribute("colspan", _ADMIN_COLSPAN)
    expect(isolated_admin_rooms_page.rows).to_have_count(_HEADER_AND_ONE_ROW)


@pytest.mark.regression
def test_adding_room_replaces_empty_row(isolated_admin_rooms_page: RoomsPage) -> None:
    """
    Test that adding the first room replaces the empty row
    """

    # Given
    room: RoomForm = RoomBuilder().build_form()
    expect(isolated_admin_rooms_page.empty_cell).to_be_visible()

    # When
    isolated_admin_rooms_page.add_room(room)

    # Then
    RoomsPageAssertions(isolated_admin_rooms_page).has_room_row(room)
    expect(isolated_admin_rooms_page.empty_cell).to_have_count(0)
    expect(isolated_admin_rooms_page.rows).to_have_count(_HEADER_AND_ONE_ROW)


@pytest.mark.regression
def test_tab_moves_from_add_to_first_room_action(isolated_admin_rooms_page: RoomsPage) -> None:
    """
    Test that Tab moves from Add room to the first room's Edit button
    """

    # Given
    room: RoomForm = RoomBuilder().build_form()
    isolated_admin_rooms_page.add_room(room)
    RoomsPageAssertions(isolated_admin_rooms_page).has_room_row(room)

    # When
    isolated_admin_rooms_page.add_button.focus()
    isolated_admin_rooms_page.page.keyboard.press("Tab")

    # Then
    expect(isolated_admin_rooms_page.get_edit_button(room.number)).to_be_focused()


@pytest.mark.regression
def test_deleting_last_room_restores_empty_row(isolated_admin_rooms_page: RoomsPage) -> None:
    """
    Test that deleting the last room restores the empty row after reload
    """

    # Given
    room: RoomForm = RoomBuilder().build_form()
    isolated_admin_rooms_page.add_room(room)
    RoomsPageAssertions(isolated_admin_rooms_page).has_room_row(room)

    # When
    isolated_admin_rooms_page.delete_room(room.number)
    isolated_admin_rooms_page.page.reload()

    # Then
    expect(isolated_admin_rooms_page.empty_cell).to_have_text(_EMPTY_TEXT)
    expect(isolated_admin_rooms_page.rows).to_have_count(_HEADER_AND_ONE_ROW)


@pytest.mark.regression
def test_empty_room_table_for_receptionist(
    isolated_receptionist_rooms_page: RoomsPage,
) -> None:
    """
    Test that a receptionist sees the empty row spanning the six read-only columns
    """

    # Then
    RoomsPageAssertions(isolated_receptionist_rooms_page).has_read_only_view()
    expect(isolated_receptionist_rooms_page.empty_cell).to_have_text(_EMPTY_TEXT)
    expect(isolated_receptionist_rooms_page.empty_cell).to_have_attribute(
        "colspan", _RECEPTIONIST_COLSPAN
    )
    expect(isolated_receptionist_rooms_page.rows).to_have_count(_HEADER_AND_ONE_ROW)
