"""Which branch is the main one (slice 322, D4)."""

from __future__ import annotations

import pytest

from amoeba.upstream.main_branch import main_branch, main_ref

MAIN = "refs/heads/main"
MASTER = "refs/heads/master"
COPY = "refs/remotes/origin/main"


@pytest.mark.parametrize(
    ("origin_head", "branches", "expected"),
    [
        ("refs/remotes/origin/trunk", {MAIN}, "trunk"),
        ("refs/remotes/origin/a/b", {MAIN}, "a/b"),
        (None, {MAIN, MASTER}, "main"),
        (None, {MASTER, "refs/heads/x"}, "master"),
        (None, {COPY, MASTER}, "main"),
        (None, {"refs/heads/work"}, None),
        (None, set[str](), None),
    ],
)
def test_the_main_branch(
    origin_head: str | None, branches: set[str], expected: str | None
) -> None:
    assert main_branch(origin_head, branches) == expected


def test_its_ref_is_the_repos_own_before_the_copy_of_the_remotes() -> None:
    assert main_ref("main", {MAIN, COPY}) == MAIN
    assert main_ref("main", {COPY}) == COPY
    assert main_ref("main", {MASTER}) is None
    assert main_ref(None, {MAIN}) is None
