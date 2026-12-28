"""The sample: a fixed part of the set for measuring a change quickly (slice 321, D9).
Pure."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from typing import Final

from replay.records import LabelReply, Sample, SampleGroup
from replay.settings import SAMPLE_WITH_ACTION, SAMPLE_WITHOUT_ACTION

GROUP_SIZES: Final[dict[SampleGroup, int]] = {
    SampleGroup.SETTLED_WITH_ACTION: SAMPLE_WITH_ACTION,
    SampleGroup.HIS_WITH_ACTION: SAMPLE_WITH_ACTION,
    SampleGroup.SETTLED: SAMPLE_WITHOUT_ACTION,
    SampleGroup.HIS: SAMPLE_WITHOUT_ACTION,
}


def group_of(label: LabelReply) -> SampleGroup:
    if label.actions:
        if label.settled:
            return SampleGroup.SETTLED_WITH_ACTION
        return SampleGroup.HIS_WITH_ACTION
    return SampleGroup.SETTLED if label.settled else SampleGroup.HIS


def filled(picked: Sample | None, usable: Mapping[str, LabelReply]) -> Sample:
    """The sample with its free places filled, each group from the first of ``usable``
    that fit, in the order of their ids. An entry that was picked stays while it is
    usable."""
    groups: dict[SampleGroup, tuple[str, ...]] = {}
    for group, size in GROUP_SIZES.items():
        fitting = [key for key in sorted(usable) if group_of(usable[key]) is group]
        before = () if picked is None else picked.groups.get(group, ())
        kept = [entry_id for entry_id in before if entry_id in fitting]
        fresh = [entry_id for entry_id in fitting if entry_id not in kept]
        groups[group] = (*kept, *fresh[: size - len(kept)])
    return Sample(groups=groups)


def sample_ids(sample: Sample) -> list[str]:
    return [entry_id for ids in sample.groups.values() for entry_id in ids]


def sample_lines(sample: Sample) -> Iterator[str]:
    """Each group's size, short or not."""
    for group, size in GROUP_SIZES.items():
        yield f"  {group}: {len(sample.groups.get(group, ()))} of {size}"
