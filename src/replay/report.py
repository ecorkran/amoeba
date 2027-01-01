"""What ``run`` prints (slice 321, D8): counts, costs, times and ids, and no text of a
hand-off."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator, Mapping

from amoeba.operations.stand_in import Verdict
from amoeba.store.case_values import CaseNeeds
from replay.check_count import (
    action_lines,
    check_result_lines,
    check_results,
    held_lines,
)
from replay.count import Comparison, Result, compared, counts, results_by_entry
from replay.files import SetFiles
from replay.kept import read_results, read_run, read_sample
from replay.records import LabelReply, RunInfo, RunResult
from replay.run import newest_results
from replay.sample import sample_ids


def report(
    files: SetFiles, info: RunInfo, labels: Mapping[str, LabelReply]
) -> Iterator[str]:
    """The report of a run, also of one that is not finished, by the labels there are
    now.

    Raises:
        ReplayError: The ``run.json`` of a run cannot be read.
    """
    lines = read_results(files, info.id)
    yield _header(info)
    if info.check_only:
        yield from _check_only_lines(info, lines, labels)
        return
    results = _results(info, lines, labels)
    yield from _entry_lines(info, lines, len(results))
    yield from _count_lines(results)
    yield from _already_done_lines(info, lines, labels)
    yield from needs_lines(_counted(info, lines), labels)
    if info.check_model is not None:
        yield from held_lines(_counted(info, lines), labels)
        yield from action_lines(_counted(info, lines), labels)
    yield from _cost_lines("judging", lines)
    yield from _look_up_lines(lines)
    yield f"entries that had no label yet: {info.unlabelled}"
    other = _compared_with(files, info)
    before = None
    if other is not None:
        before = _results(other, read_results(files, other.id), labels)
        yield from _comparison_lines(_named(other), compared(results, before))
    elif info.compare is not None:
        yield f"run {info.compare} was deleted, so this one is compared with none"
    sample = read_sample(files)
    if info.sample or sample is None:
        return
    in_sample = sample_ids(sample)
    outside = {key: found for key, found in results.items() if key not in in_sample}
    yield f"the entries that are not in the sample: {len(outside)}"
    yield from _count_lines(outside)
    if other is not None and before is not None:
        yield from _comparison_lines(_named(other), compared(outside, before))


def _header(info: RunInfo) -> str:
    which = "the sample" if info.sample else "every labelled entry"
    models = info.model
    if info.check_only:
        models = f"the check alone, {info.check_model}"
    elif info.check_model is not None:
        models = f"{info.model}, checked by {info.check_model}"
    mark = ", the baseline" if info.baseline else ""
    shown = ", with an invented mandate" if info.mandate else ""
    return f"run {info.id}: {which}, {models}, {info.seconds:g} seconds{shown}{mark}"


def _entry_lines(info: RunInfo, lines: list[RunResult], done: int) -> Iterator[str]:
    yield f"entries: {done}, judged {len(newest_results(lines))} times"
    missing = len(info.entries) - done
    if missing:
        yield f"entries that are not finished or no longer usable: {missing}"


def _check_only_lines(
    info: RunInfo, lines: list[RunResult], labels: Mapping[str, LabelReply]
) -> Iterator[str]:
    runs = _counted(info, lines)
    results = check_results(runs, labels)
    yield from _entry_lines(info, lines, len(results))
    yield from check_result_lines(results)
    yield from action_lines(runs, labels)
    yield from _cost_lines("checking", lines)
    yield f"entries that had no label yet: {info.unlabelled}"


def _counted(info: RunInfo, lines: list[RunResult]) -> list[RunResult]:
    """The newest judgements of each entry whose every judgement is there."""
    newest = newest_results(lines)
    return [
        newest[entry_id, number]
        for entry_id, times in info.entries.items()
        if all((entry_id, number) in newest for number in range(1, times + 1))
        for number in range(1, times + 1)
    ]


def _results(
    info: RunInfo, lines: list[RunResult], labels: Mapping[str, LabelReply]
) -> dict[str, Result]:
    """The result of each entry whose every judgement is there."""
    return results_by_entry(_counted(info, lines), labels)


def _count_lines(results: Mapping[str, Result]) -> Iterator[str]:
    for result, count in counts(results).items():
        yield f"{result}: {count}"


def _already_done_lines(
    info: RunInfo, lines: list[RunResult], labels: Mapping[str, LabelReply]
) -> Iterator[str]:
    """The judgements that say that something is done. They order nothing, so one that
    is wrong would not show among the wrong orders."""
    said = [
        run
        for run in newest_results(lines).values()
        if run.verdict is Verdict.ALREADY_DONE
        and run.held is None
        and run.entry in info.entries
        and run.entry in labels
    ]
    wrong = sorted({run.entry for run in said if run.grade and not run.grade.agrees})
    yield f"judged already done: {len(said)}"
    yield f"already done, and its label does not agree: {', '.join(wrong) or 'none'}"


def needs_lines(
    runs: list[RunResult], labels: Mapping[str, LabelReply]
) -> Iterator[str]:
    """What the questions left to the user need of them, and the entries where the judge
    said "nothing" though the reply settled a question (324, D9)."""
    left = [
        run for run in runs if run.verdict is Verdict.FOR_PM and run.entry in labels
    ]
    said = Counter(run.needs for run in left)
    each = ", ".join(f"{needs} {said[needs]}" for needs in CaseNeeds)
    yield f"left to the user, by what it needs: {each}, not said {said[None]}"
    asked = sorted(
        {
            run.entry
            for run in left
            if run.needs is CaseNeeds.NOTHING and labels[run.entry].reply_settles
        }
    )
    yield (
        "needs nothing, though the reply settled a question: "
        f"{', '.join(asked) or 'none'}"
    )


def _look_up_lines(lines: list[RunResult]) -> Iterator[str]:
    look_ups = [look_up for line in lines for look_up in line.look_ups]
    unknown = sum(not look_up.known for look_up in look_ups)
    yield f"look-ups: {len(look_ups)}, unknown: {unknown}"


def _cost_lines(what: str, lines: list[RunResult]) -> Iterator[str]:
    judging = [line.cost_usd for line in lines if line.cost_usd is not None]
    took = [line.seconds for line in lines if line.seconds is not None]
    grading = sum(line.grade_cost_usd or 0 for line in lines)
    yield (
        f"{what}: ${sum(judging):.2f}, on average ${_average(judging):.3f} "
        f"and {_average(took):.0f} seconds"
    )
    yield (
        f"the dearest judgement: ${max(judging, default=0):.3f}; stopped at the cost "
        f"limit: {sum(line.at_cost_limit for line in lines)}"
    )
    yield f"grading: ${grading:.2f}"


def _average(numbers: list[float]) -> float:
    return sum(numbers) / len(numbers) if numbers else 0


def _compared_with(files: SetFiles, info: RunInfo) -> RunInfo | None:
    """The run that ``info`` names, or the newest other baseline when it names none;
    ``None`` when there is no such run."""
    if info.compare is not None:
        there = info.compare in files.run_ids()
        return read_run(files, info.compare) if there else None
    for other in reversed(files.run_ids()):
        if other != info.id and (found := read_run(files, other)).baseline:
            return found
    return None


def _named(run: RunInfo) -> str:
    return f"the baseline {run.id}" if run.baseline else f"run {run.id}"


def _comparison_lines(other: str, found: Comparison) -> Iterator[str]:
    yield f"compared with {other} on the {found.shared} entries of both:"
    for result in Result:
        yield f"  {result}: {found.now[result]}, was {found.before[result]}"
    yield f"changed: {len(found.changed)}"
    for entry_id, (before, now) in found.changed.items():
        yield f"  {entry_id}: {now}, was {before}"
