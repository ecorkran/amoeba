"""``status`` says what the calling directory is: a member, a project in no program,
or no Context Forge project, like ``cf status`` does for its own projects."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

import pytest
from store.decision_support import CORE, TRADING, seed_programs
from store_open import open_local_store
from user_configs import user_config

from amoeba.cli.render.waiting import render_waiting
from amoeba.operations.status import StatusResult
from amoeba.operations.status_models import HereEntry, HereKind
from amoeba.store.store import Store
from operations.status_placed import status
from operations.status_support import CfAnswer, FakeCf, status_deps

NOW = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)
HOME = Path("/home/pm")


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        seed_programs(opened)
        yield opened


def _here(store: Store, tmp_path: Path, answer: str | CfAnswer) -> StatusResult:
    directory = tmp_path / "repo"
    directory.mkdir()
    cf = FakeCf({directory: answer})
    deps = status_deps(tmp_path, cf=cf, runs=[])
    return status(store, user_config(), {}, directory=directory, deps=deps)


def test_a_members_checkout_names_the_member_and_its_program(
    store: Store, tmp_path: Path
) -> None:
    result = _here(store, tmp_path, CORE)

    assert result.here is not None
    assert result.here.kind is HereKind.MEMBER
    assert result.here.programs == (TRADING,)
    assert result.here.member is not None


def test_a_project_in_no_program_says_so(store: Store, tmp_path: Path) -> None:
    result = _here(store, tmp_path, "project-not-in-any-program")

    assert result.here == HereEntry(kind=HereKind.NOT_IN_PROGRAM)


def test_a_directory_outside_every_project_says_so(
    store: Store, tmp_path: Path
) -> None:
    result = _here(store, tmp_path, CfAnswer.NOT_A_PROJECT)

    assert result.here == HereEntry(kind=HereKind.NOT_A_PROJECT)


@pytest.mark.parametrize(
    ("entry", "expected"),
    [
        (
            HereEntry(
                kind=HereKind.MEMBER,
                member_id=CORE,
                member="core",
                programs=("trading",),
            ),
            "Here: core, a member of program trading",
        ),
        (
            HereEntry(kind=HereKind.NOT_IN_PROGRAM),
            "Here: not in any program; `amoeba add` registers this repo",
        ),
        (
            HereEntry(kind=HereKind.NOT_A_PROJECT),
            "Here: not a Context Forge project",
        ),
    ],
)
def test_the_text_opens_with_the_here_line(entry: HereEntry, expected: str) -> None:
    result = StatusResult.model_validate({"outcome": "listed", "here": entry})

    assert render_waiting(result, now=NOW, home=HOME).splitlines()[0] == expected
