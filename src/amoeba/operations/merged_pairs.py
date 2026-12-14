"""One dependency per provider and consumer, however many programs hold the pair
(slice 267, D2, D6).

Two members that are both in two programs can have their pair in each. ``changes``,
release notes and a member's ``depends_on`` read those pairs as one dependency.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from amoeba.store.models import DependencyPair
from amoeba.store.vocabulary import ConsumedMode


@dataclass(frozen=True)
class MergedPair:
    """``consumer_id``'s dependency on ``provider_id``, over every program given."""

    provider_id: str
    consumer_id: str
    #: ``from_source`` when any of the pairs is: it sees all a release one sees.
    consumed: ConsumedMode
    #: Sorted.
    programs: tuple[str, ...]


def merged_pairs(pairs: Iterable[DependencyPair]) -> tuple[MergedPair, ...]:
    """``pairs`` merged by their two ends, in the order each first appears: by
    provider for one consumer's pairs, by consumer for one provider's."""
    grouped: dict[tuple[str, str], list[DependencyPair]] = {}
    for pair in pairs:
        grouped.setdefault((pair.provider_id, pair.consumer_id), []).append(pair)
    return tuple(
        MergedPair(
            provider_id=provider_id,
            consumer_id=consumer_id,
            consumed=_merged_mode(group),
            programs=tuple(sorted(pair.program_id for pair in group)),
        )
        for (provider_id, consumer_id), group in grouped.items()
    )


def _merged_mode(pairs: list[DependencyPair]) -> ConsumedMode:
    if any(pair.consumed is ConsumedMode.FROM_SOURCE for pair in pairs):
        return ConsumedMode.FROM_SOURCE
    return ConsumedMode.FROM_RELEASE
