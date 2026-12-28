"""Labelling the set with a stronger model (slice 321, D6 and D9)."""

from __future__ import annotations

from collections.abc import Generator, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from replay.calls import CallsMade, Outcome, run_calls
from replay.files import SetFiles
from replay.git_calls import GitFailed
from replay.kept import read_sample, write_label, write_sample
from replay.past_repo import CommitGone, open_past_repo
from replay.records import (
    Entry,
    EntryState,
    Label,
    LabelReply,
    LeftOut,
    RestsOn,
    Sample,
)
from replay.sample import filled, sample_lines
from replay.settings import (
    LABEL_ATTEMPTS,
    LABEL_COST_USD,
    LABEL_MODEL,
    LABEL_SECONDS,
    LABEL_TOOLS,
)
from replay.shown import entry_sections, instructions_of, sections
from replay.standings import Standing, Standings, read_standings
from replay.strong_model import CallFailed, ask_strong_model

INSTRUCTIONS_FILE_NAME: Final = "label_instructions.md"


def label_prompt(entry: Entry) -> str:
    """What the label model is told of ``entry``: nothing of what any judge decided."""
    material = sections(entry_sections(entry))
    return f"{instructions_of(INSTRUCTIONS_FILE_NAME)}\n{material}\n"


@dataclass(frozen=True)
class Labelled:
    """What one ``label`` did, and the set after it."""

    made: CallsMade
    #: How many entries got a label, and what those calls cost.
    labelled: int
    cost_usd: float
    standings: Standings
    sample: Sample

    @property
    def left(self) -> int:
        return len(self.standings.ids_in(EntryState.TO_LABEL))

    def lines(self) -> Iterator[str]:
        """What to print: counts and reasons."""
        average = self.cost_usd / self.labelled if self.labelled else 0
        yield (
            f"labelled: {self.labelled}, on average ${average:.2f}; "
            f"spent: ${self.made.spent_usd:.2f}"
        )
        if self.made.last_failure is not None:
            yield f"the last failure: {self.made.last_failure}"
        yield from self.standings.lines()
        yield "the sample:"
        yield from sample_lines(self.sample)


def label(files: SetFiles, before: Standings, cap_usd: float) -> Labelled:
    """Label every entry that waits for a label in ``before``, the set as it is, in the
    order of their ids and for at most ``cap_usd``, then pick or fill the sample.

    Raises:
        ReplayError: The sample cannot be read.
    """
    sample = read_sample(files)
    labelled, cost = 0, 0.0

    def keep(standing: Standing, given: Label) -> None:
        nonlocal labelled, cost
        write_label(files, standing.entry.id, given)
        if given.reply is not None:
            labelled += 1
            cost += given.cost_usd or 0

    made = run_calls(
        [before.by_id[key] for key in before.ids_in(EntryState.TO_LABEL)],
        lambda standing: _asked(files, standing),
        limit_usd=LABEL_COST_USD,
        cap_usd=cap_usd,
        keep=keep,
    )
    entries = [standing.entry for standing in before.by_id.values()]
    after = read_standings(files, entries)
    sample = filled(sample, after.usable())
    write_sample(files, sample)
    return Labelled(made, labelled, cost, after, sample)


def _asked(files: SetFiles, standing: Standing) -> Outcome[Label]:
    """The label of one entry, or its next failure."""
    entry = standing.entry
    try:
        with _directory_of(files, entry) as cwd:
            reply, result = ask_strong_model(
                label_prompt(entry),
                LabelReply,
                cwd=cwd,
                tools=LABEL_TOOLS,
                seconds=LABEL_SECONDS,
                max_cost_usd=LABEL_COST_USD,
            )
    except CommitGone:
        return Outcome(Label(model=LABEL_MODEL, left_out=LeftOut.REPO_GONE), 0)
    except GitFailed as error:
        return _failed(standing.label, str(error), 0)
    except CallFailed as error:
        return _failed(standing.label, str(error), error.cost_usd)
    given = Label(
        model=LABEL_MODEL,
        reply=reply,
        left_out=_left_out(reply),
        cost_usd=result.cost_usd,
        seconds=result.seconds,
    )
    return Outcome(given, result.cost_usd)


def _left_out(reply: LabelReply) -> LeftOut | None:
    if not reply.reply_settles:
        return LeftOut.REPLY_SAYS_NOTHING
    if reply.rests_on is RestsOn.ELSEWHERE:
        return LeftOut.NEEDS_OTHER_FACTS
    return None


def _failed(before: Label | None, why: str, cost_usd: float | None) -> Outcome[Label]:
    failures = 1 + (0 if before is None else before.failures)
    given_up = failures >= LABEL_ATTEMPTS
    given = Label(
        model=LABEL_MODEL,
        failures=failures,
        left_out=LeftOut.LABEL_FAILED if given_up else None,
        cost_usd=cost_usd,
    )
    return Outcome(given, cost_usd, why)


@contextmanager
def _directory_of(files: SetFiles, entry: Entry) -> Generator[Path]:
    """The past repo, or an empty directory for an entry in no repo.

    Raises:
        CommitGone, GitFailed: The past repo cannot be made.
    """
    if entry.repo is None:
        with files.work_directory("call") as directory:
            yield directory
    else:
        with open_past_repo(files, entry.repo) as directory:
            yield directory
