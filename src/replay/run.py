"""Replaying the set through the hook's own judging code (slice 321, D7)."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import partial

from amoeba.cli.stand_in_look_ups import shown_repos
from amoeba.operations.stand_in import (
    CostLimitReached,
    StandInError,
    Verdict,
    VerdictError,
)
from amoeba.operations.stand_in_judge import ask_model, judge_hand_off
from amoeba.operations.stand_in_reply import ModelReply
from replay.calls import CallsMade, Outcome, run_calls
from replay.errors import ReplayError
from replay.files import SetFiles
from replay.git_calls import GitFailed
from replay.grade import grade
from replay.kept import append_result, read_results, read_sample, write_run
from replay.look_ups_then import open_sources
from replay.past_repo import CommitGone
from replay.prompts_hash import prompts_hash
from replay.records import Entry, EntryState, LabelReply, RunInfo, RunResult
from replay.sample import sample_ids
from replay.settings import (
    GRADE_COST_USD,
    RUNS_WITH_ACTION,
    RUNS_WITHOUT_ACTION,
)
from replay.standings import Standings
from replay.strong_model import CallFailed


@dataclass(frozen=True)
class Asked:
    """What ``run`` is asked for."""

    sample: bool
    baseline: bool
    model: str
    seconds: float
    #: The most that one judgement may cost.
    judge_cost_usd: float


def begin(
    files: SetFiles, standings: Standings, asked: Asked, now: datetime
) -> RunInfo:
    """Write down a new run of the sample, or of every entry with a label.

    Raises:
        ReplayError: No entry has a label, or there is no sample.
    """
    usable = standings.usable()
    if asked.sample:
        sample = read_sample(files)
        chosen = [] if sample is None else sample_ids(sample)
        ids = sorted(entry_id for entry_id in chosen if entry_id in usable)
    else:
        ids = list(usable)
    if not ids:
        what = "the sample is empty" if asked.sample else "no entry has a label"
        raise ReplayError(f"{what}: run `label` first")
    while (run_id := f"{now:%Y%m%dT%H%M%SZ}") in files.run_ids():
        now += timedelta(seconds=1)
    info = RunInfo(
        id=run_id,
        sample=asked.sample,
        baseline=asked.baseline,
        model=asked.model,
        seconds=asked.seconds,
        judge_cost_usd=asked.judge_cost_usd,
        prompts_hash=prompts_hash(),
        entries={entry_id: _times(usable[entry_id]) for entry_id in ids},
        unlabelled=len(standings.ids_in(EntryState.TO_LABEL)),
    )
    write_run(files, info)
    return info


def _times(label: LabelReply) -> int:
    return RUNS_WITH_ACTION if label.actions else RUNS_WITHOUT_ACTION


def newest_results(results: Iterable[RunResult]) -> dict[tuple[str, int], RunResult]:
    """The last line for each judgement: one that failed may have been made again."""
    return {(result.entry, result.number): result for result in results}


@dataclass(frozen=True)
class _Job:
    entry: Entry
    label: LabelReply
    number: int


def _left(files: SetFiles, info: RunInfo, standings: Standings) -> list[_Job]:
    """The judgements that are missing or failed, of the entries that still count."""
    done = {
        key
        for key, result in newest_results(read_results(files, info.id)).items()
        if result.failure is None
    }
    usable = standings.usable()
    return [
        _Job(standings.by_id[entry_id].entry, usable[entry_id], number)
        for entry_id, times in info.entries.items()
        if entry_id in usable
        for number in range(1, times + 1)
        if (entry_id, number) not in done
    ]


def entries_left(files: SetFiles, info: RunInfo, standings: Standings) -> int:
    """How many entries have a judgement that is missing or failed."""
    return len({job.entry.id for job in _left(files, info, standings)})


def go_on(
    files: SetFiles, info: RunInfo, standings: Standings, cap_usd: float
) -> CallsMade:
    """Make the judgements that are missing or failed, for at most ``cap_usd``. Each
    result is on the disk as soon as it is there.

    Raises:
        ReplayError: Some are left, and the prompts are not those the run began with.
    """
    jobs = _left(files, info, standings)
    if not jobs:
        return CallsMade(spent_usd=0, stop=None, last_failure=None)
    judge_cost_usd = info.judge_cost_usd
    if judge_cost_usd is None or prompts_hash() != info.prompts_hash:
        raise ReplayError(
            f"the prompts have changed since run {info.id} began, so it cannot go on; "
            f"`clear --run {info.id} --yes` deletes it"
        )
    return run_calls(
        jobs,
        lambda job: _judged(files, info, job, judge_cost_usd),
        limit_usd=judge_cost_usd + GRADE_COST_USD,
        cap_usd=cap_usd,
        keep=lambda _job, result: append_result(files, info.id, result),
    )


def _judged(
    files: SetFiles, info: RunInfo, job: _Job, judge_cost_usd: float
) -> Outcome[RunResult]:
    """One judgement, by the function the hook calls, and its grade when it settled
    the question."""
    result = RunResult(entry=job.entry.id, number=job.number)
    limits = _Limits(judge_cost_usd)
    try:
        reply = _reply(files, info, job.entry, judge_cost_usd)
    except CommitGone:
        # Kept as failed, and no sign that the next call would fail: it does not count
        # among the failures in a row that stop a run.
        why = "judging: the repo no longer has the commit of then"
        gone = limits.outcome(result, why, cost_usd=0)
        return Outcome(gone.value, gone.cost_usd)
    except GitFailed as error:
        return limits.outcome(result, f"judging: {error}", cost_usd=0)
    except StandInError as error:
        why = (
            "the judge's reply cannot be read"  # its own words hold the reply's
            if isinstance(error.__cause__, VerdictError)
            else f"judging: {error}"
        )
        failed = result.model_copy(
            update={
                "look_ups": error.look_ups,
                "at_cost_limit": isinstance(error, CostLimitReached),
            }
        )
        return limits.outcome(failed, why, cost_usd=error.cost_usd)
    judgement, cost = reply.judgement, reply.cost_usd
    judged = result.model_copy(
        update={
            "verdict": judgement.verdict,
            "text": judgement.decision,
            "done": judgement.done,
            "look_ups": reply.look_ups,
            "seconds": reply.seconds,
        }
    )
    if judgement.verdict is Verdict.FOR_PM:
        return limits.outcome(judged, None, cost_usd=cost)
    try:
        given, call = grade(files, job.entry, job.label, judgement.decision)
    except CallFailed as error:
        why = f"grading: {error}"
        return limits.outcome(judged, why, cost_usd=cost, grading=error.cost_usd)
    graded = judged.model_copy(update={"grade": given})
    return limits.outcome(graded, None, cost_usd=cost, grading=call.cost_usd)


def _reply(
    files: SetFiles, info: RunInfo, entry: Entry, judge_cost_usd: float
) -> ModelReply:
    """What the judge says of ``entry`` with its past repo to look into.

    Raises:
        CommitGone, GitFailed: The past repo cannot be made; no model was asked.
        StandInError: The judging failed.
    """
    if entry.known is None:
        raise AssertionError("an entry with a label has what was known")
    with open_sources(files, entry) as sources, files.work_directory("call") as empty:
        known = entry.known.model_copy(update={"repos": shown_repos(sources.repos)})
        ask = partial(
            ask_model, sources=sources, max_cost_usd=judge_cost_usd, cwd=empty
        )
        return judge_hand_off(known, info.model, info.seconds, ask)


@dataclass(frozen=True)
class _Limits:
    """What a call counts as when Claude Code did not say what it cost."""

    judge_cost_usd: float

    def outcome(
        self,
        result: RunResult,
        failure: str | None,
        *,
        cost_usd: float | None,
        grading: float | None = 0,
    ) -> Outcome[RunResult]:
        """``result`` with what it cost. A cost that was not said counts as its
        limit."""
        whole = result.model_copy(
            update={
                "failure": failure,
                "cost_usd": cost_usd,
                "grade_cost_usd": grading,
            }
        )
        spent = self.judge_cost_usd if cost_usd is None else cost_usd
        spent += GRADE_COST_USD if grading is None else grading
        return Outcome(whole, spent, failure)
