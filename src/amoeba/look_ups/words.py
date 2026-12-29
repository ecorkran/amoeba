"""How the look-ups count, list names and compare versions. Pure."""

from __future__ import annotations

from collections.abc import Sequence

from amoeba.look_ups.models import Found, LookUpSources


def counted(count: int, one: str, many: str | None = None) -> str:
    """``1 file``, ``3 files``."""
    return f"{count} {one if count == 1 else many or f'{one}s'}"


def some_of(names: Sequence[str], most: int) -> str:
    """The first ``most`` names, and how many more there are."""
    listed = ", ".join(names[:most])
    more = len(names) - most
    return f"{listed} and {more} more" if more > 0 else listed


def sentence(text: str) -> str:
    """``text`` with a capital to begin with."""
    return text[:1].upper() + text[1:]


def with_what_is_not_known(sources: LookUpSources, found: Found) -> Found:
    """The answer after the sentences on what cannot be known of the repo. They come
    first, so that a cut does not lose them."""
    if not sources.not_known:
        return found
    text = "\n".join([*sources.not_known, "", found.text])
    return Found(text, found.fact, known=found.known, cut=found.cut)


def _bare(version: str) -> str:
    """A version without the ``v`` that a tag may begin with."""
    text = version.strip().casefold()
    return text[1:] if text[:1] == "v" and text[1:2].isdigit() else text


def same_version(name: str, version: str) -> bool:
    """Whether ``name`` is that version, with or without a leading ``v``."""
    return _bare(name) == _bare(version)


def near_versions(names: Sequence[str], version: str) -> list[str]:
    """Those of ``names`` that hold the version and are not it."""
    bare = _bare(version)
    return [
        name
        for name in names
        if bare and bare in name.casefold() and not same_version(name, version)
    ]
