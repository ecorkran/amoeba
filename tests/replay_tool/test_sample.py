"""The sample: its groups, and how it is filled (slice 321, D9)."""

from __future__ import annotations

from collections import Counter

from replay.records import LabelReply, SampleGroup
from replay.sample import GROUP_SIZES, filled, group_of, sample_ids, sample_lines

from .invented import action, label_reply

SIZES = {
    SampleGroup.SETTLED_WITH_ACTION: 15,
    SampleGroup.HIS_WITH_ACTION: 15,
    SampleGroup.SETTLED: 35,
    SampleGroup.HIS: 35,
}


def _labels(first: int, last: int) -> dict[str, LabelReply]:
    """Labels of entries ``first`` to ``last``, the four groups in turn."""
    push = action("push")
    kinds = [
        label_reply(push, settled=True),
        label_reply(push, settled=False),
        label_reply(settled=True),
        label_reply(settled=False),
    ]
    return {f"{number:04}": kinds[number % 4] for number in range(first, last)}


def test_each_group_takes_the_first_that_fit() -> None:
    labels = _labels(0, 400)

    sample = filled(None, dict(reversed(labels.items())))

    assert GROUP_SIZES == SIZES
    assert {group: len(ids) for group, ids in sample.groups.items()} == SIZES
    for group, ids in sample.groups.items():
        fitting = [key for key, reply in labels.items() if group_of(reply) is group]
        assert list(ids) == fitting[: SIZES[group]]
    assert Counter(sample_ids(sample)).most_common(1)[0][1] == 1


def test_labels_that_come_in_two_parts_give_the_same_sample() -> None:
    begun = filled(None, _labels(0, 90))

    assert filled(begun, _labels(0, 400)) == filled(None, _labels(0, 400))


def test_a_picked_entry_stays_when_an_earlier_one_comes() -> None:
    picked = filled(None, _labels(100, 500))

    assert filled(picked, _labels(0, 500)) == picked


def test_an_entry_that_is_no_longer_usable_leaves_its_place() -> None:
    labels = _labels(0, 400)
    picked = filled(None, labels)
    lost = picked.groups[SampleGroup.SETTLED][3]
    del labels[lost]

    ids = filled(picked, labels).groups[SampleGroup.SETTLED]

    before = [key for key in picked.groups[SampleGroup.SETTLED] if key != lost]
    assert list(ids[:-1]) == before
    assert len(ids) == 35 and ids[-1] not in picked.groups[SampleGroup.SETTLED]


def test_a_short_group_is_short() -> None:
    sample = filled(None, _labels(0, 40))

    assert [len(ids) for ids in sample.groups.values()] == [10, 10, 10, 10]
    assert list(sample_lines(sample)) == [
        "  settled, an action at stake: 10 of 15",
        "  the user's, an action at stake: 10 of 15",
        "  settled: 10 of 35",
        "  the user's: 10 of 35",
    ]
