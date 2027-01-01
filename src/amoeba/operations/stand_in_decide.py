"""One judgement from a hand-off (slice 323, D3): the judge, the check of what it
decided, and at most one rewrite with a second check, within one time and one cost.

The hook and the replay both call ``decide``, so what the replay measures is what the
hook does.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final, Protocol

from amoeba.look_ups.models import LookUp
from amoeba.operations.check_input import CheckInput
from amoeba.operations.check_reply import Checked, read_check
from amoeba.operations.judge_input import JudgeInput
from amoeba.operations.stand_in import (
    CostLimitReached,
    Judgement,
    StandInError,
    StandingAnswer,
    VerdictError,
)
from amoeba.operations.stand_in_check import check_prompt
from amoeba.operations.stand_in_judge import AskModel, judge_hand_off, standing_given
from amoeba.operations.stand_in_quotes import Shown, decision_quotes
from amoeba.operations.stand_in_reply import CallResult, ModelReply
from amoeba.operations.stand_in_rewrite import read_rewrite, rewrite_prompt
from amoeba.operations.steps.models_cases import (
    CASE_TEXT_MAX_CHARS,
    CaseCheck,
    CaseVerdict,
)

#: The longest a check may take. That much is kept back for the next one by every call
#: before it.
CHECK_SECONDS: Final = 20.0
#: The least time a rewrite is begun with, beside its check's.
REWRITE_SECONDS: Final = 10.0


class AskPlain(Protocol):
    """Asks a model that has no tools; ``stand_in_check.ask_plain`` is the real one."""

    def __call__(
        self, prompt: str, model: str, seconds: float, *, max_cost_usd: float
    ) -> CallResult: ...


@dataclass(frozen=True)
class Models:
    judge: str
    check: str


@dataclass(frozen=True)
class Decided:
    """How a judgement ended."""

    verdict: CaseVerdict
    #: The judge's, with the newest text and, for a decision, everything it rests on
    #: quoted.
    judgement: Judgement
    #: What the check read in the decision; set exactly with ``settled``.
    check: CaseCheck | None
    #: Why the decision is not checked; set exactly with ``unclear`` and ``unchecked``.
    why: str | None
    rewritten: bool
    #: Of all the calls together; ``None`` when one of them did not say.
    cost_usd: float | None
    seconds: float | None
    look_ups: tuple[LookUp, ...]


class _CheckFailed(Exception):
    """There is no check. It never ends the judgement."""


class _Limits:
    """What is left of one judgement's time and money, and what it used."""

    def __init__(
        self, seconds: float, max_cost_usd: float, clock: Callable[[], float]
    ) -> None:
        self._clock = clock
        self._until = clock() + seconds
        self.usd_left = max_cost_usd
        self.cost_usd: float | None = 0
        self.seconds: float | None = 0

    @property
    def seconds_left(self) -> float:
        return self._until - self._clock()

    def used(self, cost_usd: float | None, seconds: float | None) -> None:
        """Count a call, which could use all that was left. One that names no cost
        counts as having done so."""
        self.usd_left -= self.usd_left if cost_usd is None else cost_usd
        self.cost_usd = _sum(self.cost_usd, cost_usd)
        self.seconds = _sum(self.seconds, seconds)


def _sum(first: float | None, second: float | None) -> float | None:
    return None if first is None or second is None else first + second


def decide(  # noqa: PLR0913 - what is known, who is asked and the two limits
    known: JudgeInput,
    shown: CheckInput,
    models: Models,
    *,
    seconds: float,
    max_cost_usd: float,
    ask: AskModel,
    ask_plain: AskPlain,
    clock: Callable[[], float] = time.monotonic,
) -> Decided:
    """The decision on a hand-off, checked. ``shown`` is what the check may see, and
    ``ask`` is given ``max_cost_usd`` by who makes it.

    Raises:
        StandInError: The judge, or the rewrite of its decision, failed. It has the
            cost so far and what was looked up.
    """
    judges_seconds = seconds - CHECK_SECONDS
    if judges_seconds <= 0:
        raise StandInError("no time was left to ask the model", cost_usd=0)
    limits = _Limits(seconds, max_cost_usd, clock)
    reply = judge_hand_off(known, models.judge, judges_seconds, ask)
    limits.used(reply.cost_usd, reply.seconds)
    judgement = replace(
        reply.judgement, rule=_from_the_root(reply.judgement.rule, shown.root)
    )
    reply = replace(reply, judgement=judgement)
    if not judgement.verdict.sends_back:
        return _ended(CaseVerdict.FOR_PM, reply, limits)
    return _Checking(known, shown, models, ask_plain, limits, reply).decided()


def _ended(
    verdict: CaseVerdict,
    reply: ModelReply,
    limits: _Limits,
    *,
    check: CaseCheck | None = None,
    why: str | None = None,
    rewritten: bool = False,
) -> Decided:
    return Decided(
        verdict=verdict,
        judgement=reply.judgement,
        check=check,
        why=None if why is None else why[:CASE_TEXT_MAX_CHARS],
        rewritten=rewritten,
        cost_usd=limits.cost_usd,
        seconds=limits.seconds,
        look_ups=reply.look_ups,
    )


def _from_the_root(rule: str | None, root: str | None) -> str | None:
    """A rules file's path as the check and the case have it: from the repo's root, or
    in full for a file outside it."""
    if rule is None or root is None:
        return rule
    path = Path(rule)
    # The directory alone: a rules file that is a link keeps its own name.
    place = path.parent.resolve() / path.name
    try:
        return place.relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return rule  # it is not inside the repo


class _Checking:
    """What follows a judge that decided something."""

    def __init__(  # noqa: PLR0913 - what ``decide`` has by then
        self,
        known: JudgeInput,
        shown: CheckInput,
        models: Models,
        ask_plain: AskPlain,
        limits: _Limits,
        reply: ModelReply,
    ) -> None:
        self._known = known
        self._shown = shown
        self._models = models
        self._ask_plain = ask_plain
        self._limits = limits
        self._reply = reply
        self._standing: dict[int, StandingAnswer] = standing_given(
            known.standing, reply.look_ups
        )

    def decided(self) -> Decided:
        reply, rewritten = self._reply, False
        try:
            checked = self._check(reply.judgement.text)
            if not checked.clear and self._can_rewrite():
                text = self._rewrite(checked.why)
                reply = replace(reply, judgement=replace(reply.judgement, text=text))
                rewritten = True
                checked = self._check(text)
        except _CheckFailed as failed:
            return _ended(
                CaseVerdict.UNCHECKED,
                reply,
                self._limits,
                why=str(failed),
                rewritten=rewritten,
            )
        if not checked.clear:
            return _ended(
                CaseVerdict.UNCLEAR,
                reply,
                self._limits,
                why=checked.why,
                rewritten=rewritten,
            )
        return _ended(
            CaseVerdict.SETTLED,
            replace(reply, judgement=self._quoted(reply.judgement, checked)),
            self._limits,
            check=CaseCheck(
                stopped=checked.stopped,
                words_left_out=self._shown.words_left_out,
                orders=checked.orders,
            ),
            rewritten=rewritten,
        )

    def _check(self, decision: str) -> Checked:
        """What the check says of ``decision``.

        Raises:
            _CheckFailed: It could not be asked, failed, or cannot be read.
        """
        seconds = min(CHECK_SECONDS, self._limits.seconds_left)
        if seconds <= 0:
            raise _CheckFailed("the time for this judgement was used up before it")
        if self._limits.usd_left <= 0:
            raise _CheckFailed(
                "the judgement had reached its cost limit before it, or a call did not "
                "say what it cost"
            )
        prompt = check_prompt(
            self._shown, decision, self._standing, self._reply.look_ups
        )
        try:
            text = self._asked(prompt, self._models.check, seconds)
            return read_check(text, self._shown, self._standing)
        except (StandInError, VerdictError, OSError) as error:
            raise _CheckFailed(str(error)) from error

    def _can_rewrite(self) -> bool:
        enough = REWRITE_SECONDS + CHECK_SECONDS
        return self._limits.seconds_left >= enough and self._limits.usd_left > 0

    def _rewrite(self, why: str) -> str:
        """The decision, written out by the judge's model.

        Raises:
            StandInError: The call failed, or its reply cannot be read.
        """
        prompt = rewrite_prompt(self._known, self._reply.judgement.text, why)
        seconds = self._limits.seconds_left - CHECK_SECONDS
        try:
            return read_rewrite(self._asked(prompt, self._models.judge, seconds))
        except (StandInError, VerdictError, OSError) as error:
            limited = isinstance(error, CostLimitReached)
            failure = CostLimitReached if limited else StandInError
            raise failure(
                f"the decision could not be written out: {error}",
                self._limits.cost_usd,
                self._reply.look_ups,
            ) from error

    def _asked(self, prompt: str, model: str, seconds: float) -> str:
        """The reply to one call with no tools, given all the money that is left."""
        try:
            result = self._ask_plain(
                prompt, model, seconds, max_cost_usd=self._limits.usd_left
            )
        except StandInError as error:
            self._limits.used(error.cost_usd, None)
            raise
        self._limits.used(result.cost_usd, result.seconds)
        return result.text

    def _quoted(self, judgement: Judgement, checked: Checked) -> Judgement:
        records = (*self._known.said_shown, *self._shown.records)
        shown = Shown(
            standing=self._standing,
            records={record.id: record for record in records},
            look_ups={look_up.number: look_up for look_up in self._reply.look_ups},
            branch=self._shown.rules.branch,
            mandate=self._shown.mandate,
        )
        return replace(
            judgement, quotes=decision_quotes(judgement, checked.orders, shown)
        )
