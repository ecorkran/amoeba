"""A judgement and a check by the starter's models, on an invented session (slices 323,
324 and 325): the check alone on a decision, and the judge with the check on a turn's
end. Either can be of a session that carries a mandate.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from functools import partial
from typing import Final

from operations.check_support import NO_RULES, minute, record, typed

from amoeba.config.starter import starter_values
from amoeba.look_ups.models import LookUpSources
from amoeba.operations.check_input import CheckInput, check_input
from amoeba.operations.check_reply import Checked, read_check
from amoeba.operations.grants import Confirmed, Facts, Missing, confirm
from amoeba.operations.guarded_actions import GuardedAction
from amoeba.operations.judge_input import judge_input
from amoeba.operations.shown_mandate import ShownMandate
from amoeba.operations.stand_in import StandingAnswer
from amoeba.operations.stand_in_check import ask_plain, check_prompt
from amoeba.operations.stand_in_decide import CHECK_SECONDS, Decided, Models, decide
from amoeba.operations.stand_in_judge import ask_model
from amoeba.operations.steps.models_said import PageWordsView
from amoeba.store.vocabulary import SaidSource
from amoeba.upstream.registry_read import NPM_ADDRESS, PYPI_ADDRESS

_STARTER = starter_values()
MODELS: Final = Models(
    judge=_STARTER["judge_model"], check=_STARTER["judge_check_model"]
)
SECONDS: Final[float] = _STARTER["judge_turn_seconds"]
COST_USD: Final[float] = _STARTER["judge_max_cost_usd"]
#: As in a directory of no member: these turn ends name no real work to look at.
NO_REPO: Final = LookUpSources(repos=(), pypi=PYPI_ADDRESS, npm=NPM_ADDRESS)


@dataclass(frozen=True)
class ReadDecision:
    """What the check said, and what became of each order."""

    checked: Checked
    confirmed: tuple[Confirmed, ...]

    @property
    def missing(self) -> dict[GuardedAction, Missing | None]:
        return {each.order.action: each.missing for each in self.confirmed}

    @property
    def is_delivered(self) -> bool:
        return self.checked.clear and not any(self.missing.values())


def read_decision(
    decision: str, words: CheckInput, *standing: StandingAnswer
) -> ReadDecision:
    """The check of ``decision``, then ``confirm``, as on the hub."""
    answers = {answer.number: answer for answer in standing}
    reply = ask_plain(
        check_prompt(words, decision, answers, ()),
        MODELS.check,
        CHECK_SECONDS,
        max_cost_usd=COST_USD,
    )
    checked = read_check(reply.text, words, answers)
    facts = Facts(
        decision=decision,
        standing={number: answer.text for number, answer in answers.items()},
        said={each.id: each.text for each in words.records},
        stopped=checked.stopped,
        words_left_out=words.words_left_out,
        mandate=words.mandate,
    )
    return ReadDecision(checked, confirm(checked.orders, facts))


def page_answer(number: int, at: int, text: str, question: str) -> PageWordsView:
    """The user's answer on Amoeba's page to the ``question`` of a case, ``at`` minutes
    after the session's start."""
    words = record(number, text, question).model_copy(
        update={
            "source": SaidSource.PAGE,
            "session_id": None,
            "entry_uuid": f"key-{number}",
            "written_at": minute(at),
        }
    )
    return PageWordsView(record=words, case=number)


def words_shown(
    *words: str,
    page: Sequence[PageWordsView] = (),
    mandate: ShownMandate | None = None,
) -> CheckInput:
    """What the check is shown of a session with these messages, ``said 1`` on, and
    these answers on the page, newest first, in a repo with no rules."""
    records = [record(number, text) for number, text in enumerate(words, start=1)]
    return check_input(
        typed(*words),
        records,
        rules=NO_RULES,
        root="/repo",
        page_words=page,
        mandate=mandate,
    )


def decided(
    message: str,
    *words: str,
    page: Sequence[PageWordsView] = (),
    mandate: ShownMandate | None = None,
) -> Decided:
    """The judgement on a turn that ends on ``message``, in a session with ``words``
    and the answers on the ``page``."""
    records = [record(number, text) for number, text in enumerate(words, start=1)]
    known = judge_input(
        typed(*words),
        message,
        "/repo",
        standing=(),
        said=records[::-1],
        rules="--- CLAUDE.md ---\nKeep it simple. Write a test for each change.",
        memory="",
        repos=(),
        page_words=page,
        mandate=mandate,
    )
    return decide(
        known,
        words_shown(*words, page=page, mandate=mandate),
        MODELS,
        seconds=SECONDS,
        max_cost_usd=COST_USD,
        ask=partial(ask_model, sources=NO_REPO, max_cost_usd=COST_USD),
        ask_plain=ask_plain,
    )
