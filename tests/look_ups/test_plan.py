"""``plan``: the initiatives, and one's slices with their tasks (slice 322, D2). ``cf``
is a program of the test that prints what the real one did."""

from __future__ import annotations

from pathlib import Path

import pytest
from git_repo import make_repo

from amoeba.look_ups import programs
from amoeba.look_ups.models import LookUpRepo, LookUpSources, NotKnown
from amoeba.look_ups.plan import plan
from look_ups.support import (
    Answer,
    Program,
    put_on_path,
    repo_at,
    sources_of,
    why_unknown,
)

FIXTURES = Path(__file__).parents[1] / "fixtures" / "cf"
INITIATIVES = Answer(
    ("initiatives",), (FIXTURES / "list_initiatives_a.json").read_text()
)
SLICES = Answer(("slices", "320"), (FIXTURES / "list_slices_320.json").read_text())
TASKS = Answer(("tasks", "320"), (FIXTURES / "list_tasks_320.json").read_text())
NO_PLAN = Answer(
    ("slices",), err=(FIXTURES / "list_slices_error.json").read_text(), code=1
)
PRIVATE = "/Users/someone/private: a secret text"


@pytest.fixture
def repo(tmp_path: Path) -> LookUpRepo:
    return repo_at(make_repo(tmp_path / "repo"))


@pytest.fixture
def sources(repo: LookUpRepo) -> LookUpSources:
    return sources_of(repo)


def cf(monkeypatch: pytest.MonkeyPatch, directory: Path, *answers: Answer) -> Program:
    return put_on_path(monkeypatch, directory, "cf", *answers)


def test_the_initiatives_each_with_its_status(
    sources: LookUpSources,
    repo: LookUpRepo,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    asked = cf(monkeypatch, tmp_path, INITIATIVES)

    found = plan(sources, repo)

    assert "120 Runner & Routing Engine: complete" in found.text.splitlines()
    assert found.fact.startswith("6 initiatives: ")
    assert found.known
    assert [call["args"] for call in asked.calls] == [
        ["list", "initiatives", "--json", "-a", "-p", "p1"]
    ]


def test_the_slices_of_one_with_their_tasks_done_and_in_all(
    sources: LookUpSources,
    repo: LookUpRepo,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    cf(monkeypatch, tmp_path, SLICES, TASKS)

    found = plan(sources, repo, initiative=320)

    lines = found.text.splitlines()
    assert lines[0] == "320 Cases: complete; 215 of 215 tasks done"
    assert lines[2] == "322 Looking Things Up: in progress; 43 of 181 tasks done"
    # Only designed or only planned: `cf list tasks` leaves it out.
    assert lines[3] == "323 The Check and the Grants: not started; no tasks"
    assert found.fact == ("12 slices of 320: 2 complete, 1 in progress, 9 not started")
    assert found.known


def test_when_the_tasks_cannot_be_read_the_slices_are_still_given(
    sources: LookUpSources,
    repo: LookUpRepo,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    cf(monkeypatch, tmp_path, SLICES, Answer(("tasks",), err=PRIVATE, code=1))

    found = plan(sources, repo, initiative=320)

    assert not found.known
    assert "323 The Check and the Grants: not started" in found.text.splitlines()
    assert found.text.startswith("How many tasks are done is not known")
    assert PRIVATE not in found.text


def test_an_initiative_with_no_slice_plan_is_an_answer(
    sources: LookUpSources,
    repo: LookUpRepo,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    cf(monkeypatch, tmp_path, NO_PLAN, INITIATIVES)

    found = plan(sources, repo, initiative=140)

    assert found.text == "Initiative 140 has no slice plan."
    assert found.known


def test_an_initiative_that_is_not_there_is_an_answer(
    sources: LookUpSources,
    repo: LookUpRepo,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    cf(monkeypatch, tmp_path, NO_PLAN, INITIATIVES)

    assert plan(sources, repo, initiative=7).text == "There is no initiative 7."


def test_a_project_with_no_initiative_is_an_answer(
    sources: LookUpSources,
    repo: LookUpRepo,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    cf(monkeypatch, tmp_path, Answer(("initiatives",), "[]"))

    assert plan(sources, repo).text == "The project has no initiative."


@pytest.mark.parametrize("initiative", [None, 320])
@pytest.mark.parametrize(
    "answer",
    [
        Answer((), err=PRIVATE, code=1),
        Answer((), PRIVATE),
        Answer((), wait=30.0),
    ],
    ids=["fails", "prints no JSON", "hangs"],
)
def test_a_cf_that_does_not_answer_is_unknown_and_nothing_of_it_is_quoted(
    sources: LookUpSources,
    repo: LookUpRepo,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    answer: Answer,
    initiative: int | None,
) -> None:
    cf(monkeypatch, tmp_path, answer)
    monkeypatch.setattr(programs, "PROGRAM_SECONDS", 0.5 if answer.wait else 8.0)

    with pytest.raises(NotKnown) as caught:
        plan(sources, repo, initiative=initiative)

    listed = "initiatives" if initiative is None else "slices"
    assert why_unknown(caught) == f"`cf` could not list the {listed}"


def test_with_no_cf_it_is_unknown(
    sources: LookUpSources,
    repo: LookUpRepo,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("PATH", str(tmp_path / "nothing"))

    with pytest.raises(NotKnown):
        plan(sources, repo)


def test_a_repo_with_no_checkout_here_and_a_past_one_are_unknown(
    sources: LookUpSources,
    repo: LookUpRepo,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    asked = cf(monkeypatch, tmp_path, INITIATIVES)

    for given, of in [
        (sources, repo_at(None)),
        (sources, None),
        (sources_of(repo, live=False), repo),
    ]:
        with pytest.raises(NotKnown):
            plan(given, of)

    assert asked.calls == []
