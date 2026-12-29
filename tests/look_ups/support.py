"""What the tests of the look-ups share: sources and a repo to look at."""

from __future__ import annotations

from pathlib import Path

import pytest

from amoeba.look_ups.models import LookUpRepo, LookUpSources, NotKnown, NotValid

#: Nothing answers here: a test that asks a registry starts one of its own.
NO_REGISTRY = "http://127.0.0.1:9"


def repo_at(place: Path | None, name: str = "amoeba") -> LookUpRepo:
    path = str(place) if place else None
    return LookUpRepo(
        name=name, project_id="p1" if place else None, path=path, place=path
    )


def sources_of(
    *repos: LookUpRepo, live: bool = True, not_known: tuple[str, ...] = ()
) -> LookUpSources:
    return LookUpSources(
        repos=repos, live=live, not_known=not_known, pypi=NO_REGISTRY, npm=NO_REGISTRY
    )


def why_unknown(caught: pytest.ExceptionInfo[NotKnown]) -> str:
    assert not isinstance(caught.value, NotValid)
    return caught.value.why
