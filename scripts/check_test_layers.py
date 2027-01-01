"""Fail when a test uses a raw selector, a raw HTTP call or a raw mock."""

import ast
import sys
from pathlib import Path

_SELECTOR_METHODS: frozenset[str] = frozenset(
    {"locator", "frame_locator", "query_selector", "query_selector_all"}
)
_HTTP_METHODS: frozenset[str] = frozenset(
    {"get", "post", "put", "patch", "delete", "head", "fetch"}
)

_MOCK_METHODS: frozenset[str] = frozenset({"route", "unroute", "unroute_all", "route_from_har"})


def main() -> int:
    errors: list[str] = []
    for path in sorted(Path("tests").rglob("*.py")):
        errors.extend(_check_file(path))
    for error in errors:
        print(error)
    # a non-zero exit code makes `make check` fail
    return 1 if errors else 0


def _check_file(path: Path) -> list[str]:
    errors: list[str] = []
    tree: ast.Module = ast.parse(path.read_text(encoding="utf-8"))

    for node in ast.walk(tree):
        # only method calls, such as `something.name(...)`
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue

        method: str = node.func.attr
        # the code before the dot: "page", "api_request", "page.request"
        target: str = ast.unparse(node.func.value)
        if method.startswith("get_by_") or method in _SELECTOR_METHODS:
            errors.append(f"{path}:{node.lineno}: raw selector `{target}.{method}()`")
        elif method in _HTTP_METHODS and target.endswith("request"):
            errors.append(f"{path}:{node.lineno}: raw HTTP call `{target}.{method}()`")
        elif method in _MOCK_METHODS:
            errors.append(
                f"{path}:{node.lineno}: raw mock `{target}.{method}()`, "
                "use a client from src/api/mocks/clients/"
            )

    return errors


if __name__ == "__main__":
    sys.exit(main())
