"""Whether two paths are in one checkout (slice 382, D3). Slices 383 and 384 use it.

The hub holds the paths and never reads a client's disk, so the rule compares text and
nothing here touches the filesystem. Every path must have been resolved on the machine
it came from before it was sent.
"""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import PurePosixPath


def checkout_of(path: str, registered: Iterable[str]) -> str:
    """The longest of the ``registered`` checkout paths that is ``path`` or above it, by
    whole path parts; with none, ``path`` itself."""
    given = PurePosixPath(path)
    holding = [
        checkout
        for checkout in map(PurePosixPath, registered)
        if given.is_relative_to(checkout)
    ]
    return str(max(holding, key=lambda checkout: len(checkout.parts), default=given))


def same_checkout(a: str, b: str, registered: Iterable[str]) -> bool:
    """Whether both paths have one checkout among those ``registered``."""
    known = tuple(registered)
    return checkout_of(a, known) == checkout_of(b, known)
