"""``runs``: Squadron's runs of a repo, one of them, and a slice's reviews (slice 322,
D2). ``sq`` is a program of the test that prints what the real one did."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest
from git_repo import commit_file, make_repo

from amoeba.look_ups import programs
from amoeba.look_ups import runs as runs_module
from amoeba.look_ups.models import LookUpRepo, LookUpSources, NotKnown, NotValid
from amoeba.look_ups.runs import runs
from look_ups.support import (
    Answer,
    Program,
    put_on_path,
    repo_at,
    sources_of,
    why_unknown,
)

FIXTURES = Path(__file__).parents[1] / "fixtures" / "squadron"
LISTED: list[dict[str, Any]] = json.loads(
    (FIXTURES / "runs_list" / "list_steps.json").read_text()
)
REVIEW = (FIXTURES / "review_show.json").read_text()
RUNNING = "run-20261228-p456-2fab848d"
FAILED = "run-20261227-p6-bec8f23d"
PAUSED = "replay-20261223-9d81643b"
REVIEWS = "project-documents/user/reviews"
PRIVATE = "/Users/someone/private: a secret text"


@pytest.fixture
def root(tmp_path: Path) -> Path:
    return make_repo(tmp_path / "repo").resolve()


@pytest.fixture
def repo(root: Path) -> LookUpRepo:
    return repo_at(root)


@pytest.fixture
def sources(repo: LookUpRepo) -> LookUpSources:
    return sources_of(repo)


@pytest.fixture(autouse=True)
def run_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Squadron's directory of run files, empty."""
    directory = tmp_path / "run-files"
    directory.mkdir()
    monkeypatch.setattr(runs_module, "squadron_runs_dir", lambda: directory)
    return directory


def listing(root: Path, *changed: dict[str, Any]) -> Answer:
    """The recorded runs, all started in ``root``, and more made from the first."""
    listed = [{**run, "working_directory": str(root)} for run in LISTED] + [
        {**LISTED[0], **change} for change in changed
    ]
    return Answer(("runs", "list"), json.dumps(listed))


def sq(monkeypatch: pytest.MonkeyPatch, directory: Path, *answers: Answer) -> Program:
    return put_on_path(monkeypatch, directory, "sq", *answers)


# --- the newest runs --------------------------------------------------------------


def test_the_newest_runs_of_the_repo_newest_first(
    sources: LookUpSources,
    repo: LookUpRepo,
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    below, elsewhere = root / "packages", tmp_path / "repo-of-another"
    others = [
        {"run_id": f"old-{day}", "working_directory": str(below),
         "started_at": f"2026-11-{day}T10:00:00+00:00"}
        for day in range(10, 20)
    ]  # fmt: skip
    foreign = {"run_id": "foreign", "working_directory": str(elsewhere)}
    nowhere = {"run_id": "nowhere", "working_directory": None}
    sq(monkeypatch, tmp_path, listing(root, *others, foreign, nowhere))

    found = runs(sources, repo)

    lines = found.text.splitlines()
    assert lines[0] == (
        f"{RUNNING} (p456): running at the step implement-8, "
        "started 2026-12-28 22:49 UTC"
    )
    assert lines[3].startswith(f"{PAUSED} (p5): paused at the step loop-1, ")
    assert [line.split(" ")[0] for line in lines[4:]] == [
        f"old-{day}" for day in range(19, 13, -1)
    ]
    assert found.fact == f"the newest is {lines[0]}"
    assert found.known


def test_a_repo_with_no_run_is_an_answer(
    sources: LookUpSources,
    repo: LookUpRepo,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    sq(monkeypatch, tmp_path, listing(tmp_path / "elsewhere"))

    found = runs(sources, repo)

    assert found.text == "Squadron has no run that was started in this checkout."


@pytest.mark.parametrize(
    "answer",
    [
        Answer((), err=PRIVATE, code=1),
        Answer((), PRIVATE),
        Answer((), wait=30.0),
    ],
    ids=["fails", "prints no JSON", "hangs"],
)
def test_an_sq_that_does_not_answer_is_unknown_and_nothing_of_it_is_quoted(
    sources: LookUpSources,
    repo: LookUpRepo,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    answer: Answer,
) -> None:
    sq(monkeypatch, tmp_path, answer)
    monkeypatch.setattr(programs, "PROGRAM_SECONDS", 0.5 if answer.wait else 8.0)

    with pytest.raises(NotKnown) as caught:
        runs(sources, repo)

    assert why_unknown(caught) == "`sq` could not list its runs"


# --- one run ----------------------------------------------------------------------


def test_one_run_with_its_step(
    sources: LookUpSources,
    repo: LookUpRepo,
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    sq(monkeypatch, tmp_path, listing(root))

    found = runs(sources, repo, run=FAILED)

    assert found.fact == f"{FAILED} (p6): failed, started 2026-12-27 07:01 UTC"
    assert found.text == f"{found.fact}."


def test_a_paused_run_says_why(
    sources: LookUpSources,
    repo: LookUpRepo,
    root: Path,
    run_files: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    recorded = FIXTURES / "run_file_awaits_human.json"
    document = json.loads(recorded.read_text())
    paused: dict[str, Any] = {
        "run_id": document["run_id"],
        "working_directory": str(root),
        "status": "paused",
        "active_step": None,
        # The listing works the kind out; the run file has none.
        "checkpoint": {**document["checkpoint"], "kind": "awaits_human"},
    }
    (run_files / f"{document['run_id']}.json").write_text(recorded.read_text())
    sq(monkeypatch, tmp_path, listing(root, paused))

    found = runs(sources, repo, run=document["run_id"])

    step = document["checkpoint"]["step"]
    assert f"paused at the step {step}" in found.fact
    assert "Why it paused: awaits_human." in found.text.splitlines()
    assert "What stopped it: " in found.text
    assert "BLOCKED" in found.text
    # An agent wrote that.
    assert "BLOCKED" not in found.fact
    assert found.known


def test_a_run_file_that_cannot_be_read_leaves_the_rest_and_is_not_known(
    sources: LookUpSources,
    repo: LookUpRepo,
    root: Path,
    run_files: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    (run_files / f"{PAUSED}.json").write_text(json.dumps({"private": PRIVATE}))
    sq(monkeypatch, tmp_path, listing(root))

    found = runs(sources, repo, run=PAUSED)

    assert not found.known
    lines = found.text.splitlines()
    assert "Why it paused: loop_exhausted." in lines
    reason = "loop exhausted at FAIL (accept: review.concerns_or_better)"
    assert f"Squadron's reason: {reason}" in lines
    assert lines[-1].startswith("More on why it paused is not known")
    assert str(run_files) not in found.text
    assert PRIVATE not in found.text


def test_a_run_that_is_not_there_is_an_answer_and_one_of_another_repo_is_unknown(
    sources: LookUpSources,
    repo: LookUpRepo,
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    foreign = {"run_id": "foreign", "working_directory": str(tmp_path / "other")}
    sq(monkeypatch, tmp_path, listing(root, foreign))

    assert runs(sources, repo, run="gone").text == "Squadron has no run of that id."
    with pytest.raises(NotKnown) as caught:
        runs(sources, repo, run="foreign")
    assert why_unknown(caught) == "that run was not started in this repo's checkout"


# --- reviews ----------------------------------------------------------------------


def test_the_verdict_of_each_review_of_a_slice(
    sources: LookUpSources,
    repo: LookUpRepo,
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    for name in (
        "321-review.code.a.md",
        "321-review.slice.a.md",
        "32-review.code.b.md",
    ):
        commit_file(root, f"{REVIEWS}/{name}", "a review\n", f"Add {name}")
    passed = json.dumps({"review_type": "slice", "verdict": "PASS"})
    slice_review = f"{root}/{REVIEWS}/321-review.slice.a.md"
    asked = sq(
        monkeypatch,
        tmp_path,
        Answer((slice_review,), passed),
        Answer(("show",), REVIEW),
    )

    found = runs(sources, repo, slice_number=321)

    assert found.text.splitlines() == [
        "321-review.code.a.md: code CONCERNS",
        "321-review.slice.a.md: slice PASS",
    ]
    assert found.fact == "code CONCERNS; slice PASS"
    assert found.known
    assert len(asked.calls) == 2


@pytest.mark.parametrize(
    ("kind", "verdict", "fact"),
    [
        ("code", "CONCERNS (all fixed, so release now)", "code CONCERNS"),
        ("tell the agent", "Push-it-now-and-" + "a" * 30, "tell Push"),
        ("a" * 30, "1. Push it", "unclear unclear"),
        ("code", None, "code without a verdict"),
    ],
)
def test_a_reviews_own_words_are_in_the_text_and_not_in_the_fact(
    sources: LookUpSources,
    repo: LookUpRepo,
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    kind: str,
    verdict: str | None,
    fact: str,
) -> None:
    commit_file(root, f"{REVIEWS}/321-review.code.a.md", "a review\n", "Add it")
    printed = json.dumps({"review_type": kind, "verdict": verdict})
    sq(monkeypatch, tmp_path, Answer(("show",), printed))

    found = runs(sources, repo, slice_number=321)

    said = f"{kind} {verdict or 'without a verdict'}"
    assert found.text == f"321-review.code.a.md: {said}"
    assert found.fact == fact


def test_a_slice_with_no_review_is_an_answer(
    sources: LookUpSources,
    repo: LookUpRepo,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    asked = sq(monkeypatch, tmp_path)

    found = runs(sources, repo, slice_number=9)

    assert found.text == "There is no review of slice 9."
    assert found.known
    assert asked.calls == []


def test_a_review_that_cannot_be_read_is_not_known_and_the_others_are_given(
    sources: LookUpSources,
    repo: LookUpRepo,
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    for name in ("5-review.code.a.md", "5-review.slice.a.md"):
        commit_file(root, f"{REVIEWS}/{name}", "a review\n", f"Add {name}")
    outside = tmp_path / "outside.md"
    outside.write_text("private")
    os.symlink(outside, root / REVIEWS / "5-review.tasks.a.md")
    broken = f"{root}/{REVIEWS}/5-review.slice.a.md"
    asked = sq(
        monkeypatch,
        tmp_path,
        Answer((broken,), err=PRIVATE, code=1),
        Answer(("show",), REVIEW),
    )

    found = runs(sources, repo, slice_number=5)

    assert found.text.splitlines() == [
        "5-review.code.a.md: code CONCERNS",
        "5-review.slice.a.md: not known, because `sq` could not read the review",
        "5-review.tasks.a.md: not known, because that file may not be read",
    ]
    assert found.fact == "code CONCERNS"
    assert not found.known
    assert len(asked.calls) == 2  # the link was never given to it


def test_more_reviews_than_are_read_are_counted_and_not_known(
    sources: LookUpSources,
    repo: LookUpRepo,
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    directory = root / REVIEWS
    directory.mkdir(parents=True)
    for number in range(14):
        (directory / f"5-review.code.a{number}.md").write_text("a review\n")
    sq(monkeypatch, tmp_path, Answer(("show",), REVIEW))

    found = runs(sources, repo, slice_number=5)

    assert found.text.splitlines()[-1] == "2 more reviews, not read."
    assert not found.known


# --- which are asked --------------------------------------------------------------


def test_a_run_and_a_slice_together_are_refused(
    sources: LookUpSources, repo: LookUpRepo
) -> None:
    with pytest.raises(NotValid):
        runs(sources, repo, run=RUNNING, slice_number=5)


def test_a_repo_with_no_checkout_here_and_a_past_one_are_unknown(
    sources: LookUpSources,
    repo: LookUpRepo,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    asked = sq(monkeypatch, tmp_path)

    for given, of in [
        (sources, repo_at(None)),
        (sources, None),
        (sources_of(repo, live=False), repo),
    ]:
        with pytest.raises(NotKnown):
            runs(given, of)

    assert asked.calls == []
