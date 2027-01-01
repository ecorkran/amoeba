"""How ``stand_in_turn.py`` and ``browser/session_client.py`` are told to end a turn:
the options, and the fixture ``claude`` they describe (slices 320 and 323 to 325). The
docstring of ``stand_in_turn.py`` says what each does."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Final

from looking_claude import Script
from operations.check_support import check_reply, listed

from amoeba.operations.already_done import Done
from amoeba.operations.guarded_actions import GuardedAction
from amoeba.operations.mandate_outcomes import WordsSay
from amoeba.operations.stand_in import Verdict
from amoeba.store.case_values import CaseNeeds
from amoeba.store.mandate_values import StepPhase, WorkOrder

#: A look-up's name and arguments.
type Ask = tuple[str, dict[str, Any]]


class Reply(StrEnum):
    """What the fixture ``claude`` does."""

    SETTLED = "settled"
    ALREADY_DONE = "already_done"
    FOR_PM = "for_pm"
    FAIL = "fail"
    HANG = "hang"


_VERDICTS: Final = {
    Reply.SETTLED: (Verdict.SETTLED, "Run the review."),
    Reply.ALREADY_DONE: (Verdict.ALREADY_DONE, "That version is released."),
    Reply.FOR_PM: (Verdict.FOR_PM, "Nothing of his settles this choice."),
}


class Check(StrEnum):
    """What the fixture ``claude`` does as the check, but list the orders."""

    UNCLEAR = "unclear"
    FAIL = "fail"
    HANG = "hang"


class Reads(StrEnum):
    """What the fixture ``claude`` reads the user's new words as (slice 325, D8)."""

    GO_ON = WordsSay.GO_ON
    HOLD = WordsSay.HOLD
    NEITHER = WordsSay.NEITHER
    FAIL = "fail"
    HANG = "hang"


@dataclass(frozen=True)
class TurnEnd:
    """How a turn ends: what the options of ``add_end_options`` say."""

    script: Script
    worked: bool
    kill_after: float | None

    @classmethod
    def of(cls, given: argparse.Namespace) -> TurnEnd:
        return cls(_script(given), given.worked, given.kill_after)


def _script(given: argparse.Namespace) -> Script:
    """What the fixture ``claude`` does."""
    reply: Reply = given.reply
    reads = _reads(given.reads)
    reads_hangs = given.reads is Reads.HANG
    if reply not in _VERDICTS:
        hangs = reply is Reply.HANG
        return Script(given.ask, hangs=hangs, reads=reads, reads_hangs=reads_hangs)
    verdict, usual = _VERDICTS[reply]
    text = given.text or usual
    said = {"verdict": verdict, "text": text, "standing": given.standing, "said": None}
    if reply is Reply.ALREADY_DONE:
        said["done"] = Done.RELEASE
    if reply is Reply.FOR_PM:
        said["needs"] = given.needs
        said["question"] = given.question
        said["recommendation"] = given.recommend
    unclear = given.check is Check.UNCLEAR
    checks = check_reply(
        *given.order,
        clear=not unclear,
        why="it does not say which one it means" if unclear else None,
        stopped_by=given.stopped,
    )
    return Script(
        given.ask,
        said,
        checks=None if given.check is Check.FAIL else checks,
        check_hangs=given.check is Check.HANG,
        rewrites=text,
        reads=reads,
        reads_hangs=reads_hangs,
    )


def _reads(says: Reads | None) -> dict[str, Any] | None:
    """What it reads the user's new words as, or null when it fails."""
    if says in (None, Reads.FAIL, Reads.HANG):
        return None
    return {"says": says, "words": None}


def carry_script(given: argparse.Namespace) -> Script:
    """The fixture ``claude`` that reads the user's order as ``add_carry_options``
    says."""
    extent = {
        "through": given.reads_through,
        "first_slice": None,
        "last_slice": given.reads_last,
        "words": None,
    }
    has_extent = given.reads_through is not None or given.reads_last is not None
    order = {"is": given.reads_order, "words": None}
    return Script(
        orders={
            "orders_it": not given.reads_nothing,
            "order": None if given.reads_order is None else order,
            "extent": extent if has_extent else None,
            "stops": given.reads_stop,
        }
    )


def _stop(given: str) -> dict[str, Any]:
    """``WORDS``, ``WORDS:SLICE`` or ``WORDS:SLICE:PHASE`` as the reading lists it."""
    words, number, phase = (*given.split(":", 2), None, None)[:3]
    return {
        "words": words,
        "slice": None if number is None else int(number),
        "phase": None if phase is None else StepPhase(phase),
    }


def add_carry_options(carrying: argparse.ArgumentParser) -> None:
    """The options of ``carry``, which ``carry_script`` reads."""
    carrying.add_argument("--reads-order", type=WorkOrder, choices=list(WorkOrder))
    carrying.add_argument("--reads-through", type=StepPhase, choices=list(StepPhase))
    carrying.add_argument("--reads-last", type=int)
    carrying.add_argument("--reads-stop", type=_stop, action="append", default=[])
    carrying.add_argument("--reads-nothing", action="store_true")


def _order(given: str) -> dict[str, Any]:
    """``ACTION``, ``ACTION:SOURCE`` or ``ACTION:SOURCE:WORDS`` as the check lists
    it."""
    action, source, words = (*given.split(":", 2), None, None)[:3]
    return listed(GuardedAction(action), source, words)


def _ask(given: str) -> Ask:
    """``NAME`` or ``NAME:JSON`` as a look-up and its arguments."""
    name, _, arguments = given.partition(":")
    return name, json.loads(arguments or "{}")


def add_end_options(ending: argparse.ArgumentParser) -> None:
    """The options of ``end``, which ``TurnEnd.of`` reads."""
    # A turn that should not be judged needs no reply: one that is anyway fails.
    ending.add_argument("--reply", type=Reply, choices=list(Reply), default=Reply.FAIL)
    ending.add_argument("--ask", type=_ask, action="append", default=[])
    ending.add_argument("--text")
    ending.add_argument("--needs", type=CaseNeeds, choices=list(CaseNeeds))
    ending.add_argument("--question")
    ending.add_argument("--recommend")
    ending.add_argument("--standing", type=int)
    ending.add_argument("--order", type=_order, action="append", default=[])
    ending.add_argument("--stopped")
    ending.add_argument("--check", type=Check, choices=list(Check))
    ending.add_argument("--reads", type=Reads, choices=list(Reads))
    ending.add_argument("--worked", action="store_true")
    ending.add_argument("--kill-after", type=float)
