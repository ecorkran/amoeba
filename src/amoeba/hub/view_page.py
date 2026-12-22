"""The page's files: ``GET /view/`` and ``GET /view/assets/...`` (slice 380).

``PageFiles`` serves ``index.html`` and the files under ``assets/`` of one directory,
by name only: a path that leaves ``assets/``, by ``..`` or a link, is a 404. With no
built ``index.html`` the page answers 503 naming the build command; a hub that runs
from a checkout and was never built says so, where a 404 would say nothing. Every
reply carries the page's headers; ``index.html`` is ``no-cache``, because after an
upgrade an old copy would name files that are gone.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from starlette.responses import FileResponse, PlainTextResponse, Response

#: ``hub/page/`` beside this module: where ``pnpm --dir page build`` writes the page.
PAGE_DIRECTORY: Final = Path(__file__).resolve().parent / "page"
INDEX_NAME: Final = "index.html"
ASSETS_NAME: Final = "assets"
#: The same command the browser tests and the wheel build name: a checkout with no
#: ``node_modules`` is the one that is unbuilt, so it installs first.
BUILD_COMMAND: Final = "pnpm --dir page install && pnpm --dir page build"

NOT_BUILT_MESSAGE: Final = (
    f"the page has not been built: run `{BUILD_COMMAND}` in the source tree"
)
NOT_FOUND_MESSAGE: Final = "no such file"

CONTENT_SECURITY_POLICY: Final = "; ".join(
    (
        "default-src 'none'",
        "script-src 'self'",
        "style-src 'self'",
        "font-src 'self'",
        "img-src 'self'",
        "connect-src 'self'",
        "frame-ancestors 'none'",
        "base-uri 'none'",
        "form-action 'self'",
    )
)
#: On every reply under ``/view/``: the files and the replies to ``POST``s.
SECURITY_HEADERS: Final = {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": CONTENT_SECURITY_POLICY,
}
INDEX_HEADERS: Final = {**SECURITY_HEADERS, "Cache-Control": "no-cache"}
#: Replies to ``POST``s: a sign-in or a read is never kept by a cache.
POST_HEADERS: Final = {**SECURITY_HEADERS, "Cache-Control": "no-store"}
#: Built files carry a hash in their name, so they may be kept.
ASSET_HEADERS: Final = {
    **SECURITY_HEADERS,
    "Cache-Control": "public, max-age=31536000, immutable",
}


class PageFiles:
    """The files of one built page."""

    def __init__(self, directory: Path = PAGE_DIRECTORY) -> None:
        self._directory = directory

    def index(self) -> Response:
        path = self._directory / INDEX_NAME
        if not path.is_file():
            return PlainTextResponse(
                NOT_BUILT_MESSAGE, status_code=503, headers=dict(INDEX_HEADERS)
            )
        return FileResponse(path, media_type="text/html", headers=dict(INDEX_HEADERS))

    def asset(self, name: str) -> Response:
        """The file ``assets/<name>``; anything that resolves outside is a 404."""
        root = (self._directory / ASSETS_NAME).resolve()
        path = (root / name).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            return PlainTextResponse(
                NOT_FOUND_MESSAGE, status_code=404, headers=dict(SECURITY_HEADERS)
            )
        return FileResponse(path, headers=dict(ASSET_HEADERS))
