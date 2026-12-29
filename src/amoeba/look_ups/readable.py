"""Which files of a checkout the judge may read (slice 322, D3).

A file may be read when git lists it, its name does not say that it holds a secret, and
its real place is such a file too. Every look-up that reads one asks :class:`Files`.
"""

from __future__ import annotations

import os
import posixpath
from dataclasses import dataclass
from fnmatch import fnmatchcase
from functools import cached_property
from pathlib import Path, PurePosixPath
from typing import Final

from amoeba.look_ups.models import LookUpRepo, NotKnown, NotValid
from amoeba.look_ups.programs import git_text
from amoeba.upstream.git_read import list_files_args

#: Names of files that hold secrets, in lower case. Matched in any case, and left out
#: whatever git says of them.
SECRET_NAMES: Final = (
    ".env",
    ".env.*",
    "*.pem",
    "*.key",
    "*.p12",
    "id_rsa*",
    "id_ed25519*",
    "credentials",
    "credentials.json",
    ".netrc",
    ".npmrc",
    ".pypirc",
)
MAY_NOT_BE_READ: Final = (
    "that is not a file that may be read: git does not list it, its name says that it "
    "holds a secret, or it leads somewhere else"
)


def _holds_a_secret(name: str) -> bool:
    last = posixpath.basename(name).casefold()
    return any(fnmatchcase(last, pattern) for pattern in SECRET_NAMES)


def path_in(repo: LookUpRepo | None, root: Path, asked: str) -> str:
    """``asked`` as a path from the root of the checkout; empty for the root itself.
    Decided by the text alone, so an answer never says what is outside.

    Raises:
        NotKnown: It leads out of the checkout.
        NotValid: It is no path.
    """
    if "\0" in asked or "\n" in asked:
        raise NotValid("a path is one line of text")
    path = PurePosixPath(posixpath.normpath(asked.strip() or "."))
    if path.is_absolute():
        shown = repo.path if repo else None
        for top in (shown, str(root)):
            if top is not None and path.is_relative_to(top):
                path = path.relative_to(top)
                break
    if path.is_absolute() or ".." in path.parts:
        raise NotKnown("that path is outside the checkout")
    return "" if str(path) == "." else str(path)


@dataclass(frozen=True)
class Files:
    """The files of a checkout that may be read."""

    root: Path

    @cached_property
    def names(self) -> frozenset[str]:
        """What git lists and is still there, less the names that say they hold a
        secret. A repo inside this one is listed by its directory alone."""
        listed = git_text(self.root, list_files_args()).split("\0")
        return frozenset(
            name.rstrip("/")
            for name in listed
            if name and not _holds_a_secret(name) and os.path.lexists(self.root / name)
        )

    def real_place(self, name: str) -> Path | None:
        """Where the file ``name`` really is; ``None`` when it may not be read."""
        if name not in self.names:
            return None
        try:
            real = (self.root / name).resolve()
        except (OSError, RuntimeError):
            return None  # a link that leads to itself has no real place
        if not real.is_relative_to(self.root):
            return None
        listed = real.relative_to(self.root).as_posix() in self.names
        return real if listed and real.is_file() else None

    def is_missing(self, name: str) -> bool:
        """Whether nothing is at ``name``, which no link leads to and no secret's name
        is: then, and only then, an answer may say so."""
        place = self.root / name
        try:
            direct = place.parent.resolve() == place.parent
            return (
                direct
                and not _holds_a_secret(name)
                and not place.is_symlink()
                and (not place.exists())
            )
        except (OSError, RuntimeError):
            return False  # not a path that this machine can look at

    def under(self, directory: str) -> list[str]:
        """The names in ``directory`` and below, or that file itself, in order."""
        if not directory:
            return sorted(self.names)
        inside = f"{directory}/"
        return sorted(
            name for name in self.names if name == directory or name.startswith(inside)
        )

    def require(self, directory: str) -> bool:
        """Whether anything that may be read is in ``directory``; false when there is
        no such directory.

        Raises:
            NotKnown: There is one, and nothing of it may be read, or it is a link or
                a repo of its own.
        """
        inside = self.under(directory)
        if inside == [directory]:
            place = self.root / directory
            if place.is_file() and not place.is_symlink():
                return True
        elif inside or not directory:
            return True
        elif self.is_missing(directory):
            return False
        raise NotKnown(MAY_NOT_BE_READ)
