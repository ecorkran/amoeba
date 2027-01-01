"""What a mandate is, and how its row is read (slice 325, D1).

No error here holds the user's words.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime

from amoeba.store.errors import StoreRowError
from amoeba.store.mandate_values import (
    HoldReason,
    MandateEnd,
    MandateState,
    StepPhase,
    WorkOrder,
)
from amoeba.store.row_values import (
    decode_integer_list,
    decode_mapping_list,
    decode_string_list,
    decode_timestamp,
    encode_timestamp,
    integer,
    optional_integer,
    optional_text,
    optional_timestamp,
    optional_vocabulary,
    text,
    vocabulary,
)
from amoeba.store.vocabulary import Door


@dataclass(frozen=True)
class MandateStop:
    """A place to stop before: a phase of a slice, and any later one of it."""

    slice: int
    phase: StepPhase
    #: When the user lifted the hold there; ``None`` until then.
    passed_at: datetime | None = None


@dataclass(frozen=True)
class MandateTerms:
    """What the user said, and which session carries it."""

    member_id: str
    initiative: int
    #: The member's checkout on ``machine``.
    directory: str
    #: The machine's name; not a reference.
    machine: str
    conversation_id: str
    order: WorkOrder
    through: StepPhase
    last_slice: int | None
    stops: tuple[MandateStop, ...]
    conditions: tuple[str, ...]
    #: The records it was given with, at least one.
    said_ids: tuple[int, ...]
    #: Their text, copied in.
    words: str
    given_via: Door


@dataclass(frozen=True)
class WordsRead:
    """The last of the user's words in the session that was read."""

    #: The transcript's entry.
    entry: str | None
    #: Every record of theirs from the page up to this number.
    page_said: int | None


@dataclass(frozen=True)
class Mandate:
    """A stored mandate: every column but the owner."""

    mandate_id: int
    terms: MandateTerms
    given_at: datetime
    state: MandateState
    #: Set exactly while it is held.
    hold_reason: HoldReason | None
    #: What the hold is about; for a ``stop``, the step it is before, as
    #: ``step_name`` writes it.
    hold_detail: str | None
    #: The run the last hold was about. It outlasts the hold.
    hold_run: str | None
    #: The other runs that the user was asked about. Each outlasts the hold, and
    #: ``hold_run``, until it was seen in another state itself.
    hold_also: tuple[str, ...]
    #: Set exactly when it has ended.
    end_reason: MandateEnd | None
    ended_via: Door | None
    state_changed_at: datetime
    closes_at: datetime
    read: WordsRead
    #: Since when nothing was seen of the session that carries it.
    lost_at: datetime | None
    #: As of the last look; ``None`` before the first one of a mandate from the page.
    steps_left: int | None


def step_name(slice_number: int, phase: StepPhase) -> str:
    """A step as a stop is written on the command line: ``324:build``."""
    return f"{slice_number}:{phase.value}"


def mandate_from_row(row: Sequence[object]) -> Mandate:
    """The mandate of a row selected as ``sql_mandates.MANDATE_COLUMNS``."""
    return Mandate(
        mandate_id=integer(row[0], "mandates.mandate_id"),
        terms=_terms(row),
        given_at=decode_timestamp(row[14], "mandates.given_at"),
        state=vocabulary(row[15], MandateState, "mandates.state"),
        hold_reason=optional_vocabulary(row[16], HoldReason, "mandates.hold_reason"),
        hold_detail=optional_text(row[17], "mandates.hold_detail"),
        hold_run=optional_text(row[18], "mandates.hold_run"),
        end_reason=optional_vocabulary(row[19], MandateEnd, "mandates.end_reason"),
        ended_via=optional_vocabulary(row[20], Door, "mandates.ended_via"),
        state_changed_at=decode_timestamp(row[21], "mandates.state_changed_at"),
        closes_at=decode_timestamp(row[22], "mandates.closes_at"),
        read=WordsRead(
            entry=optional_text(row[23], "mandates.last_entry"),
            page_said=optional_integer(row[24], "mandates.last_page_said"),
        ),
        lost_at=optional_timestamp(row[25], "mandates.lost_at"),
        steps_left=optional_integer(row[26], "mandates.steps_left"),
        hold_also=decode_string_list(row[27], "mandates.hold_also"),
    )


def _terms(row: Sequence[object]) -> MandateTerms:
    return MandateTerms(
        member_id=text(row[1], "mandates.member_id"),
        initiative=integer(row[2], "mandates.initiative"),
        directory=text(row[3], "mandates.directory"),
        machine=text(row[4], "mandates.machine"),
        conversation_id=text(row[5], "mandates.conversation_id"),
        order=vocabulary(row[6], WorkOrder, "mandates.work_order"),
        through=vocabulary(row[7], StepPhase, "mandates.through_phase"),
        last_slice=optional_integer(row[8], "mandates.last_slice"),
        stops=_decode_stops(row[9]),
        conditions=_decode_conditions(row[10]),
        said_ids=decode_integer_list(row[11], "mandates.said_ids"),
        words=text(row[12], "mandates.words"),
        given_via=vocabulary(row[13], Door, "mandates.given_via"),
    )


def encode_stops(stops: tuple[MandateStop, ...]) -> str:
    """The JSON text stored for ``stops``."""
    return json.dumps(
        [
            {
                "slice": stop.slice,
                "phase": stop.phase.value,
                "passed_at": (
                    None if stop.passed_at is None else encode_timestamp(stop.passed_at)
                ),
            }
            for stop in stops
        ]
    )


def _decode_stops(value: object) -> tuple[MandateStop, ...]:
    column = "mandates.stops"
    items = decode_mapping_list(value, column)
    return tuple(
        MandateStop(
            slice=integer(item.get("slice"), column),
            phase=vocabulary(item.get("phase"), StepPhase, column),
            passed_at=optional_timestamp(item.get("passed_at"), column),
        )
        for item in items
    )


def _decode_conditions(value: object) -> tuple[str, ...]:
    column = "mandates.conditions"
    try:
        return decode_string_list(value, column)
    except StoreRowError:
        # The shared reader quotes the value, which here is what the user said.
        raise StoreRowError(f"{column} is not a JSON list of strings") from None
