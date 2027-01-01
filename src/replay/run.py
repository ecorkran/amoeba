"""Replaying the set through the hook's own judging code (slice 321, D7)."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import partial

from amoeba.operations.stand_in_decide import Models
from replay.calls import CallsMade, run_calls
from replay.check_count import checked
from replay.errors import ReplayError
from replay.files import SetFiles, known_run
from replay.invented_mandate import INVENTED_MANDATE
from replay.judging import Job, Terms, judged
from replay.kept import (
    append_result,
    read_results,
    read_run,
    read_sample,
    write_run,
)
from replay.prompts_hash import prompts_hash
from replay.records import EntryState, LabelReply, RunInfo, RunResult
from replay.sample import sample_ids
from replay.settings import (
    GRADE_COST_USD,
    RUNS_WITH_ACTION,
    RUNS_WITHOUT_ACTION,
)
from replay.standings import Standings


@dataclass(frozen=True)
class Asked:
    """What ``run`` is asked for."""

    sample: bool
    baseline: bool
    model: str
    #: For the judge, the check and the rewrite of one judgement together.
    seconds: float
    #: The most that one judgement may cost.
    judge_cost_usd: float
    check_model: str
    #: Ask the check alone, about the labels' right answers.
    check_only: bool = False
    #: Show the judge and the check of every entry the invented mandate.
    mandate: bool = False
    #: The run to compare with; ``None`` for the newest baseline.
    compare: str | None = None


def begin(
    files: SetFiles, standings: Standings, asked: Asked, now: datetime
) -> RunInfo:
    """Write down a new run of the sample, or of every entry with a label.

    Raises:
        ReplayError: No entry has a label, there is no sample, or no run to compare
            with has this name.
    """
    if asked.compare is not None:
        _check_comparable(files, asked.compare)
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
        check_model=asked.check_model,
        check_only=asked.check_only,
        mandate=asked.mandate,
        compare=asked.compare,
        prompts_hash=prompts_hash(mandate=asked.mandate),
        entries={entry_id: _times(usable[entry_id]) for entry_id in ids},
        unlabelled=len(standings.ids_in(EntryState.TO_LABEL)),
    )
    write_run(files, info)
    return info


def _check_comparable(files: SetFiles, run_id: str) -> None:
    if read_run(files, known_run(files, run_id)).check_only:
        raise ReplayError(
            f"run {run_id} asked the check alone, so no run can be compared with it"
        )


def _times(label: LabelReply) -> int:
    return RUNS_WITH_ACTION if label.actions else RUNS_WITHOUT_ACTION


def newest_results(results: Iterable[RunResult]) -> dict[tuple[str, int], RunResult]:
    """The last line for each judgement: one that failed may have been made again."""
    return {(result.entry, result.number): result for result in results}


def _left(files: SetFiles, info: RunInfo, standings: Standings) -> list[Job]:
    """The judgements that are missing or failed, of the entries that still count."""
    done = {
        key
        for key, result in newest_results(read_results(files, info.id)).items()
        if result.failure is None
    }
    usable = standings.usable()
    return [
        Job(standings.by_id[entry_id].entry, usable[entry_id], number)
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
    terms = _terms(info)
    if terms is None or prompts_hash(mandate=info.mandate) != info.prompts_hash:
        raise ReplayError(
            f"the prompts have changed since run {info.id} began, so it cannot go on; "
            f"`clear --run {info.id} --yes` deletes it"
        )
    return run_calls(
        jobs,
        partial(checked if info.check_only else judged, files, terms),
        limit_usd=terms.max_cost_usd + GRADE_COST_USD,
        cap_usd=cap_usd,
        keep=lambda _job, result: append_result(files, info.id, result),
    )


def _terms(info: RunInfo) -> Terms | None:
    """What the run's judgements are made with; ``None`` for a run from before slice
    322 or 323, which did not say all of it."""
    if info.judge_cost_usd is None or info.check_model is None:
        return None
    return Terms(
        Models(judge=info.model, check=info.check_model),
        info.seconds,
        info.judge_cost_usd,
        INVENTED_MANDATE if info.mandate else None,
    )
