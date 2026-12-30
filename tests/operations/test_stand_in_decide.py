"""One judgement from a hand-off: the judge, the check and one rewrite, within one time
and one cost (slice 323, D3)."""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path

import pytest
from store.case_support import look_up

from amoeba.operations.already_done import Done
from amoeba.operations.check_input import CheckInput
from amoeba.operations.guarded_actions import GuardedAction
from amoeba.operations.judge_input import JudgeInput, judge_input
from amoeba.operations.stand_in import (
    CostLimitReached,
    Judgement,
    StandInError,
    StandingAnswer,
    Verdict,
)
from amoeba.operations.stand_in_check import CHECK_OPENING
from amoeba.operations.stand_in_decide import (
    CHECK_SECONDS,
    REWRITE_SECONDS,
    Decided,
    Models,
    decide,
)
from amoeba.operations.stand_in_quotes import (
    CONDITIONS,
    OWN_JUDGMENT_QUOTE,
    standing_quote,
)
from amoeba.operations.stand_in_reply import CallResult, ModelReply
from amoeba.operations.stand_in_rewrite import REWRITE_OPENING
from amoeba.operations.stand_in_said import said_quote
from amoeba.operations.steps.models_cases import CASE_TEXT_MAX_CHARS, CaseVerdict
from operations.check_support import check_reply, listed, record, shown, typed

ANSWER = StandingAnswer(7, "all", "2026-12-01", "Push after a reviewed merge.")
MESSAGE = "The branch is ready. Which one do you want?"
SETTLED = Judgement(Verdict.SETTLED, "Take the first one.")
UNCLEAR = check_reply(clear=False, why="it does not say what the first one is")
SECONDS = 90.0
MAX_COST = 0.5


@dataclass(frozen=True)
class _Reply:
    """What one call gives, after ``takes`` seconds."""

    gives: str | Exception
    takes: float = 5
    cost: float | None = 0.05


def _rewritten(text: str = "Take the plain list.") -> _Reply:
    return _Reply(json.dumps({"text": text}))


@dataclass(frozen=True)
class _Call:
    who: str
    model: str
    seconds: float
    max_cost_usd: float
    prompt: str


class _Models:
    """The judge and the calls with no tools, on a clock of their own."""

    def __init__(
        self,
        judgement: Judgement | Exception,
        *replies: _Reply,
        judge_takes: float = 10,
        judge_cost: float | None = 0.1,
        known: JudgeInput | None = None,
    ) -> None:
        self._judgement = judgement
        self._replies = list(replies)
        self._judge_takes = judge_takes
        self._judge_cost = judge_cost
        self._known = known or _known()
        self._now = 1_000.0
        self.calls: list[_Call] = []

    def _judge(self, prompt: str, model: str, seconds: float) -> ModelReply:
        self.calls.append(_Call("judge", model, seconds, MAX_COST, prompt))
        self._now += self._judge_takes
        if isinstance(self._judgement, Exception):
            raise self._judgement
        return ModelReply(
            self._judgement, self._judge_cost, self._judge_takes, (look_up(1),)
        )

    def _plain(
        self, prompt: str, model: str, seconds: float, *, max_cost_usd: float
    ) -> CallResult:
        who = "check" if prompt.startswith(CHECK_OPENING) else "rewrite"
        assert who == "check" or prompt.startswith(REWRITE_OPENING)
        self.calls.append(_Call(who, model, seconds, max_cost_usd, prompt))
        reply = self._replies.pop(0)
        self._now += reply.takes
        if isinstance(reply.gives, Exception):
            raise reply.gives
        return CallResult(reply.gives, reply.cost, reply.takes)

    def decide(
        self, checked: CheckInput | None = None, seconds: float = SECONDS
    ) -> Decided:
        decided = decide(
            self._known,
            checked or shown("Then push it."),
            Models(judge="opus", check="sonnet"),
            seconds=seconds,
            max_cost_usd=MAX_COST,
            ask=self._judge,
            ask_plain=self._plain,
            clock=lambda: self._now,
        )
        assert not self._replies
        return decided

    @property
    def who(self) -> list[str]:
        return [call.who for call in self.calls]


def _known(rules: str = "") -> JudgeInput:
    return judge_input(
        typed("Then push it."),
        MESSAGE,
        "/repo/sub",
        standing=[ANSWER],
        said=[record(1, "Then push it.")],
        rules=rules,
        memory="",
        repos=(),
    )


# --- the calls ----------------------------------------------------------------------


def test_what_is_the_users_is_not_checked() -> None:
    models = _Models(Judgement(Verdict.FOR_PM, "Only they can say."))

    decided = models.decide()

    assert models.who == ["judge"]
    assert decided.verdict is CaseVerdict.FOR_PM
    assert (decided.check, decided.why, decided.rewritten) == (None, None, False)
    assert decided.judgement.text == "Only they can say."


def test_a_clear_decision_takes_two_calls() -> None:
    models = _Models(SETTLED, _Reply(check_reply(), takes=4, cost=0.03))

    decided = models.decide()

    assert [(call.who, call.model) for call in models.calls] == [
        ("judge", "opus"),
        ("check", "sonnet"),
    ]
    assert [call.seconds for call in models.calls] == [70, 20]
    assert models.calls[1].max_cost_usd == pytest.approx(0.4)
    assert decided.verdict is CaseVerdict.SETTLED
    assert decided.check is not None
    assert decided.check.orders == ()
    assert (decided.check.stopped, decided.check.words_left_out) == (False, False)
    assert decided.cost_usd == pytest.approx(0.13)
    assert decided.seconds == 14
    assert decided.look_ups == (look_up(1),)
    assert decided.judgement.decision == f"{SETTLED.text}{OWN_JUDGMENT_QUOTE}"


def test_the_check_sees_no_closing_message_and_no_citation_of_the_judge() -> None:
    cited = "/elsewhere/CITED.md"
    models = _Models(
        replace(SETTLED, rule=cited),
        _Reply(check_reply()),
        known=_known(f"--- {cited} ---\nBe brief."),
    )

    models.decide()

    judge, check = (call.prompt for call in models.calls)
    assert MESSAGE in judge and cited in judge
    assert SETTLED.text in check
    assert MESSAGE not in check and cited not in check


def test_an_unclear_decision_is_written_out_once_and_checked_again() -> None:
    models = _Models(SETTLED, _Reply(UNCLEAR), _rewritten(), _Reply(check_reply()))

    decided = models.decide()

    assert models.who == ["judge", "check", "rewrite", "check"]
    first, rewrite, second = models.calls[1:]
    # The judge took 10 seconds and each other call 5; the rewrite has all but what the
    # second check needs.
    assert (first.seconds, rewrite.seconds, second.seconds) == (20, 55, 20)
    assert rewrite.model == "opus"
    limits = [call.max_cost_usd for call in models.calls]
    assert limits == pytest.approx([0.5, 0.4, 0.35, 0.3])
    assert decided.verdict is CaseVerdict.SETTLED
    assert decided.rewritten
    assert decided.judgement.text == "Take the plain list."
    assert "Take the plain list." in second.prompt
    assert SETTLED.text not in second.prompt
    assert decided.cost_usd == pytest.approx(0.25)


def test_the_rewrite_is_told_what_was_asked_and_what_is_missing() -> None:
    models = _Models(SETTLED, _Reply(UNCLEAR), _rewritten(), _Reply(check_reply()))

    models.decide()

    prompt = models.calls[2].prompt
    assert "{{" not in prompt
    for part in (
        MESSAGE,
        "Then push it.",
        SETTLED.text,
        "it does not say what the first one is",
    ):
        assert part in prompt


def test_a_decision_that_stays_unclear_keeps_the_newest_text() -> None:
    models = _Models(SETTLED, _Reply(UNCLEAR), _rewritten(), _Reply(UNCLEAR))

    decided = models.decide()

    assert models.who == ["judge", "check", "rewrite", "check"]
    assert decided.verdict is CaseVerdict.UNCLEAR
    assert decided.judgement.text == "Take the plain list."
    assert decided.why == "it does not say what the first one is"
    assert decided.check is None


def test_already_done_is_checked_too() -> None:
    claimed = Judgement(
        Verdict.ALREADY_DONE,
        "0.9.0 is out. Merge the rest.",
        look_ups=(1,),
        done=Done.RELEASE,
    )
    models = _Models(claimed, _Reply(check_reply(listed("merge", None, None))))

    decided = models.decide()

    assert models.who == ["judge", "check"]
    assert decided.judgement.verdict is Verdict.ALREADY_DONE
    assert decided.check is not None
    [order] = decided.check.orders
    assert (order.action, order.source) == (GuardedAction.MERGE, None)


# --- the limits ---------------------------------------------------------------------


@pytest.mark.parametrize("seconds", [CHECK_SECONDS, 3])
def test_with_time_for_no_more_than_a_check_no_model_is_asked(seconds: float) -> None:
    models = _Models(SETTLED)

    with pytest.raises(StandInError, match="no time was left") as raised:
        models.decide(seconds=seconds)

    assert models.calls == []
    assert raised.value.cost_usd == 0


def test_a_judge_that_replies_in_its_last_second_leaves_the_check_its_time() -> None:
    models = _Models(SETTLED, _Reply(check_reply(), takes=19), judge_takes=70)

    decided = models.decide()

    assert models.calls[1].seconds == CHECK_SECONDS
    assert decided.verdict is CaseVerdict.SETTLED


def test_with_no_time_for_a_rewrite_an_unclear_decision_goes_to_the_user() -> None:
    left = CHECK_SECONDS + REWRITE_SECONDS - 1
    models = _Models(SETTLED, _Reply(UNCLEAR, takes=0), judge_takes=SECONDS - left)

    decided = models.decide()

    assert models.who == ["judge", "check"]
    assert decided.verdict is CaseVerdict.UNCLEAR
    assert not decided.rewritten
    assert decided.judgement.text == SETTLED.text


def test_a_check_with_no_time_left_is_not_asked() -> None:
    models = _Models(SETTLED, judge_takes=SECONDS)

    decided = models.decide()

    assert models.who == ["judge"]
    assert decided.verdict is CaseVerdict.UNCHECKED
    assert decided.why is not None and "time" in decided.why


@pytest.mark.parametrize("cost", [MAX_COST, MAX_COST + 0.01, None])
def test_with_no_money_left_the_check_fails_and_names_the_limit(
    cost: float | None,
) -> None:
    models = _Models(SETTLED, judge_cost=cost)

    decided = models.decide()

    assert models.who == ["judge"]
    assert decided.verdict is CaseVerdict.UNCHECKED
    assert decided.why is not None and "cost limit" in decided.why
    assert decided.cost_usd == cost


def test_a_judge_that_used_nearly_all_the_money_leaves_the_check_the_rest() -> None:
    left = 0.01
    stopped = _Reply(CostLimitReached("the model call reached its cost limit", left))
    models = _Models(SETTLED, stopped, judge_cost=MAX_COST - left)

    decided = models.decide()

    assert models.who == ["judge", "check"]
    assert models.calls[1].max_cost_usd == pytest.approx(left)
    assert decided.verdict is CaseVerdict.UNCHECKED
    assert decided.why is not None and "cost limit" in decided.why
    assert decided.cost_usd == pytest.approx(MAX_COST)


def test_a_check_that_names_no_cost_leaves_nothing_for_a_rewrite() -> None:
    models = _Models(SETTLED, _Reply(UNCLEAR, cost=None))

    decided = models.decide()

    assert models.who == ["judge", "check"]
    assert decided.verdict is CaseVerdict.UNCLEAR
    assert decided.cost_usd is None


# --- the failures -------------------------------------------------------------------


def test_a_failed_judge_is_raised_as_it_is() -> None:
    error = StandInError("the model call exited 1: limit", 0.02, (look_up(1),))

    with pytest.raises(StandInError) as raised:
        _Models(error).decide()

    assert raised.value is error


@pytest.mark.parametrize(
    ("gives", "why"),
    [
        pytest.param(StandInError("no reply in 20 seconds"), "no reply", id="call"),
        pytest.param(CostLimitReached("its cost limit"), "cost limit", id="cost"),
        pytest.param(OSError("no space left"), "no space", id="system"),
        pytest.param("PRIVATE words", "no JSON object", id="unreadable"),
        pytest.param('{"clear": "PRIVATE"}', "form asked for", id="wrong form"),
    ],
)
@pytest.mark.parametrize("second", [False, True])
def test_a_failed_check_is_never_raised(
    gives: str | Exception, why: str, second: bool
) -> None:
    before = (_Reply(UNCLEAR), _rewritten()) if second else ()
    models = _Models(SETTLED, *before, _Reply(gives))

    decided = models.decide()

    assert decided.verdict is CaseVerdict.UNCHECKED
    assert decided.rewritten is second
    assert decided.check is None
    assert decided.why is not None
    assert why in decided.why
    assert "PRIVATE" not in decided.why


@pytest.mark.parametrize(
    "gives",
    [
        StandInError("the model call exited 1", 0.01),
        "PRIVATE words",
        '{"text": " "}',
        '{"text": 5, "PRIVATE": 1}',
    ],
)
def test_a_failed_rewrite_is_raised_with_what_was_used(gives: str | Exception) -> None:
    models = _Models(SETTLED, _Reply(UNCLEAR), _Reply(gives, cost=0.01))

    with pytest.raises(StandInError, match="could not be written out") as raised:
        models.decide()

    assert raised.value.cost_usd == pytest.approx(0.16)
    assert raised.value.look_ups == (look_up(1),)
    assert "PRIVATE" not in str(raised.value)


def test_a_rewrite_stopped_by_its_cost_says_so_by_its_kind() -> None:
    models = _Models(SETTLED, _Reply(UNCLEAR), _Reply(CostLimitReached("its limit")))

    with pytest.raises(CostLimitReached):
        models.decide()


def test_a_long_rewrite_is_cut_as_a_case_is() -> None:
    long = _rewritten("x" * (CASE_TEXT_MAX_CHARS + 5))
    models = _Models(SETTLED, _Reply(UNCLEAR), long, _Reply(check_reply()))

    assert models.decide().judgement.text == "x" * CASE_TEXT_MAX_CHARS


# --- what it orders and rests on ----------------------------------------------------


def test_an_order_that_the_rewrite_makes_plain_is_found() -> None:
    order = listed("push", "said 1", "push it")
    models = _Models(
        SETTLED, _Reply(UNCLEAR), _rewritten("Push it."), _Reply(check_reply(order))
    )

    decided = models.decide()

    assert decided.check is not None
    [ordered] = decided.check.orders
    assert ordered.action is GuardedAction.PUSH
    assert ordered.source is not None and ordered.source.number == 1
    said = said_quote(record(1, "Then push it."))
    assert decided.judgement.decision == f"Push it.{said}{CONDITIONS}"


def test_a_stop_and_words_left_out_are_in_the_check() -> None:
    models = _Models(SETTLED, _Reply(check_reply(stopped_by="said 1")))

    decided = models.decide(replace(shown("wait"), words_left_out=True))

    assert decided.check is not None
    assert (decided.check.stopped, decided.check.words_left_out) == (True, True)


def test_a_source_that_both_name_is_quoted_once() -> None:
    order = listed("push", "standing 7", "Push after a reviewed merge")
    judged = replace(SETTLED, standing=7)
    models = _Models(judged, _Reply(check_reply(order)))

    decided = models.decide()

    assert decided.judgement.quotes == f"{standing_quote(ANSWER)}{CONDITIONS}"


def test_a_record_that_only_the_check_was_shown_can_be_quoted() -> None:
    """The judge's prompt has the last three messages, the check's has them all."""
    order = listed("push", "said 1", "Push it at the end")
    seen = shown("Push it at the end.", "a", "b", "c")
    models = _Models(SETTLED, _Reply(check_reply(order)))

    decided = models.decide(seen)

    assert said_quote(seen.records[0]) in decided.judgement.quotes


@pytest.mark.parametrize(
    ("place", "root", "expected"),
    [
        pytest.param("repo/CLAUDE.md", "repo", "CLAUDE.md", id="the root's"),
        pytest.param("repo/sub/AGENTS.md", "repo", "sub/AGENTS.md", id="below it"),
        pytest.param("CLAUDE.md", "repo", None, id="outside"),
        pytest.param("repo/CLAUDE.md", None, None, id="in no repo"),
    ],
)
def test_a_rules_file_is_named_from_the_repos_root(
    tmp_path: Path, place: str, root: str | None, expected: str | None
) -> None:
    path = tmp_path / place
    models = _Models(
        replace(SETTLED, rule=str(path)),
        _Reply(check_reply()),
        known=_known(f"--- {path} ---\nBe brief."),
    )
    top = None if root is None else str(tmp_path / root)

    decided = models.decide(replace(shown("push it"), root=top))

    assert decided.judgement.rule == (expected or str(path))
    assert f"the rules file `{expected or path}`" in decided.judgement.quotes
