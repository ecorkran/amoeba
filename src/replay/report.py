"""What ``run`` prints (slice 321, D8): counts, costs, times and ids, and no text of a
hand-off."""

from __future__ import annotations

from collections.abc import Iterator, Mapping

from replay.count import Comparison, Result, compared, counts, results_by_entry
from replay.files import SetFiles
from replay.kept import read_results, read_run
from replay.records import LabelReply, RunInfo, RunResult
from replay.run import newest_results


def report(
    files: SetFiles, info: RunInfo, labels: Mapping[str, LabelReply]
) -> Iterator[str]:
    """The report of a run, also of one that is not finished, by the labels there are
    now.

    Raises:
        ReplayError: The ``run.json`` of a run cannot be read.
    """
    lines = read_results(files, info.id)
    results = _results(info, lines, labels)
    yield (
        f"run {info.id}: {'the sample' if info.sample else 'every labelled entry'}, "
        f"{info.model}, {info.seconds:g} seconds"
        f"{', the baseline' if info.baseline else ''}"
    )
    yield f"entries: {len(results)}, judged {len(newest_results(lines))} times"
    missing = len(info.entries) - len(results)
    if missing:
        yield f"entries that are not finished or no longer usable: {missing}"
    for result, count in counts(results).items():
        yield f"{result}: {count}"
    yield from _cost_lines(lines)
    yield f"entries that had no label yet: {info.unlabelled}"
    baseline = _newest_other_baseline(files, info.id)
    if baseline is not None:
        before = _results(baseline, read_results(files, baseline.id), labels)
        yield from _comparison_lines(baseline.id, compared(results, before))


def _results(
    info: RunInfo, lines: list[RunResult], labels: Mapping[str, LabelReply]
) -> dict[str, Result]:
    """The result of each entry whose every judgement is there."""
    newest = newest_results(lines)
    runs = [
        newest[entry_id, number]
        for entry_id, times in info.entries.items()
        if all((entry_id, number) in newest for number in range(1, times + 1))
        for number in range(1, times + 1)
    ]
    return results_by_entry(runs, labels)


def _cost_lines(lines: list[RunResult]) -> Iterator[str]:
    judging = [line.cost_usd for line in lines if line.cost_usd is not None]
    took = [line.seconds for line in lines if line.seconds is not None]
    grading = sum(line.grade_cost_usd or 0 for line in lines)
    yield (
        f"judging: ${sum(judging):.2f}, on average ${_average(judging):.3f} "
        f"and {_average(took):.0f} seconds"
    )
    yield f"grading: ${grading:.2f}"


def _average(numbers: list[float]) -> float:
    return sum(numbers) / len(numbers) if numbers else 0


def _newest_other_baseline(files: SetFiles, run_id: str) -> RunInfo | None:
    for other in reversed(files.run_ids()):
        if other != run_id and (info := read_run(files, other)).baseline:
            return info
    return None


def _comparison_lines(run_id: str, found: Comparison) -> Iterator[str]:
    yield f"compared with the baseline {run_id} on the {found.shared} entries of both:"
    for result in Result:
        yield f"  {result}: {found.now[result]}, was {found.before[result]}"
    yield f"changed: {len(found.changed)}"
    for entry_id, (before, now) in found.changed.items():
        yield f"  {entry_id}: {now}, was {before}"
