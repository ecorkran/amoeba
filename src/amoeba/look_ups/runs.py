"""The look-up on Squadron's runs and reviews (slice 322, D2)."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from fnmatch import fnmatchcase
from functools import partial
from pathlib import Path
from typing import Final

from amoeba.config.home import squadron_runs_dir
from amoeba.look_ups import programs
from amoeba.look_ups.models import Found, LookUpRepo, LookUpSources, NotKnown, NotValid
from amoeba.look_ups.programs import checkout, require_live
from amoeba.look_ups.readable import Files
from amoeba.look_ups.words import counted
from amoeba.upstream.squadron.review_file import ReviewProblem, read_review
from amoeba.upstream.squadron.run_file import RunFacts, read_run_facts
from amoeba.upstream.squadron.run_list import ListedRun, RunListProblem, list_runs

#: How many are given when none is named.
_NEWEST: Final = 10
_REVIEWS: Final = "project-documents/user/reviews"
#: The most reviews of one slice that are read, and how many at a time: each is a start
#: of ``sq``, of about a second.
_REVIEWS_READ: Final = 12
_AT_A_TIME: Final = 4
_NO_TIME: Final = datetime.min.replace(tzinfo=UTC)


def runs(
    sources: LookUpSources,
    repo: LookUpRepo | None,
    *,
    run: str | None = None,
    slice_number: int | None = None,
) -> Found:
    """One run of the repo, its newest runs, or the verdicts of a slice's reviews."""
    if run is not None and slice_number is not None:
        raise NotValid("give a run's id or a slice's number, and not both")
    require_live(sources)
    root = checkout(repo)
    if slice_number is not None:
        return _reviews(root, slice_number)
    listed = list_runs(timeout_seconds=programs.PROGRAM_SECONDS)
    if isinstance(listed, RunListProblem):
        raise NotKnown("`sq` could not list its runs")
    if run is not None:
        return _one(listed, root, run.strip())
    ours = sorted(
        (one for one in listed if _started_in(one, root)),
        key=lambda one: one.started_at or _NO_TIME,
        reverse=True,
    )
    if not ours:
        text = "Squadron has no run that was started in this checkout."
        return Found(text, "no run was started in this checkout")
    newest = ours[:_NEWEST]
    fact = f"the newest is {_line(newest[0])}"
    return Found("\n".join(_line(one) for one in newest), fact)


# --- runs -------------------------------------------------------------------------


def _started_in(run: ListedRun, root: Path) -> bool:
    started = run.working_directory
    return started is not None and started.resolve().is_relative_to(root)


def _line(run: ListedRun) -> str:
    """The run, its state and its step. No text that an agent wrote."""
    step = run.active_step
    if step is None and run.checkpoint is not None:
        step = run.checkpoint.step
    at_step = f" at the step {step}" if step else ""
    started = run.started_at
    day = f", started {started.astimezone(UTC):%Y-%m-%d %H:%M} UTC" if started else ""
    return f"{run.run_id} ({run.pipeline}): {run.status}{at_step}{day}"


def _one(listed: list[ListedRun], root: Path, asked: str) -> Found:
    run = next((one for one in listed if one.run_id == asked), None)
    if run is None:
        return Found("Squadron has no run of that id.", "there is no run of that id")
    if not _started_in(run, root):
        raise NotKnown("that run was not started in this repo's checkout")
    line = _line(run)
    if run.checkpoint is None:
        return Found(f"{line}.", line)
    lines = [f"{line}.", f"Why it paused: {run.checkpoint.kind or 'not said'}."]
    if run.checkpoint.reason:
        lines.append(f"Squadron's reason: {run.checkpoint.reason}")
    if run.checkpoint.question:
        lines.append(f"What the agent asked, or its end: {run.checkpoint.question}")
    facts = read_run_facts(squadron_runs_dir(), run.run_id)
    is_read = isinstance(facts, RunFacts)
    if not is_read:
        lines.append("More on why it paused is not known: its record cannot be read.")
    elif facts.stopped_because:
        lines.append(f"What stopped it: {facts.stopped_because}")
    return Found("\n".join(lines), line, known=is_read)


# --- reviews ----------------------------------------------------------------------


def _reviews(root: Path, number: int) -> Found:
    files, pattern = Files(root), f"{_REVIEWS}/{number}-review.*.md"
    named = [name for name in files.under(_REVIEWS) if fnmatchcase(name, pattern)]
    if not named:
        return Found(f"There is no review of slice {number}.", "it has no review")
    read, unread = named[:_REVIEWS_READ], named[_REVIEWS_READ:]
    with ThreadPoolExecutor(_AT_A_TIME) as pool:
        verdicts = list(pool.map(partial(_verdict, files), read))
    lines = [
        f"{Path(name).name}: {verdict or 'not known, because ' + why}"
        for name, (verdict, why) in zip(read, verdicts, strict=True)
    ]
    if unread:
        lines.append(f"{counted(len(unread), 'more review')}, not read.")
    fact = "; ".join(verdict for verdict, _ in verdicts if verdict)
    known = not unread and all(verdict for verdict, _ in verdicts)
    return Found("\n".join(lines), fact, known=known)


def _verdict(files: Files, name: str) -> tuple[str, str]:
    """The review's kind and verdict; or an empty text, and why it is not known."""
    place = files.real_place(name)
    if place is None:
        return "", "that file may not be read"
    review = read_review(place, timeout_seconds=programs.PROGRAM_SECONDS)
    if isinstance(review, ReviewProblem):
        return "", review.value
    return f"{review.kind} {review.verdict or 'without a verdict'}", ""
