"""What an adoption upload's headers declare, checked before any body byte is read
(slice 264, D2).

Content-Length, the token, the SHA-256 and the counts (one for each record table) must
all be there and well formed; otherwise the refusal is returned, with its code.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Annotated, Final

from pydantic import Field, TypeAdapter, ValidationError
from starlette.requests import Request

from amoeba.hub.app import declared_length, peer_of
from amoeba.hub.calls import BAD_TOKEN_MESSAGE, CallRequest, token_hash_of
from amoeba.store.adoption import RECORD_TABLES
from amoeba.wire.protocol import (
    ADOPT_UPLOAD_PATH,
    HEADER_ROW_COUNTS,
    HEADER_STORE_SHA256,
    RefusalCode,
)

#: A SHA-256 as hex text; the hub stores it in the `adoption` row.
_SHA256_TEXT: Final = re.compile(r"[0-9a-f]{64}")
_COUNTS: Final = TypeAdapter(dict[str, Annotated[int, Field(strict=True, ge=0)]])


@dataclass(frozen=True)
class Declared:
    """The headers of an upload that passed every check made before the body."""

    length: int
    token_hash: str
    sha256: str
    counts: dict[str, int]


@dataclass(frozen=True)
class HeaderRefusal:
    """Why the headers are refused: the code the reply carries, and its text."""

    code: RefusalCode
    message: str


def _malformed(message: str) -> HeaderRefusal:
    return HeaderRefusal(RefusalCode.MALFORMED_CALL, message)


def _counts_of(text: str) -> dict[str, int] | None:
    """The counts header as one count for each record table, or ``None``."""
    try:
        counts = _COUNTS.validate_json(text)
    except ValidationError:
        return None
    if set(counts) != set(RECORD_TABLES):
        return None
    return {name: counts[name] for name in RECORD_TABLES}


def declare(request: Request) -> Declared | HeaderRefusal:
    """What the headers declare, or the refusal for them."""
    length = declared_length(request)
    if length is None:
        return _malformed("an upload needs a Content-Length")
    sha256 = request.headers.get(HEADER_STORE_SHA256)
    if sha256 is None or not _SHA256_TEXT.fullmatch(sha256):
        return _malformed(
            f"an upload needs {HEADER_STORE_SHA256}: the SHA-256 as 64 hex digits"
        )
    text = request.headers.get(HEADER_ROW_COUNTS)
    counts = None if text is None else _counts_of(text)
    if counts is None:
        return _malformed(
            f"an upload needs {HEADER_ROW_COUNTS}: a JSON object with one count "
            f"for each of {', '.join(RECORD_TABLES)}"
        )
    token_hash = token_hash_of(_as_call(request))
    if token_hash is None:
        return HeaderRefusal(RefusalCode.BAD_TOKEN, BAD_TOKEN_MESSAGE)
    return Declared(length, token_hash, sha256, counts)


def _as_call(request: Request) -> CallRequest:
    """The request's headers in the call door's form, for its token check."""
    return CallRequest(
        name=ADOPT_UPLOAD_PATH,
        headers=dict(request.headers),
        body=b"",
        peer=peer_of(request),
    )
