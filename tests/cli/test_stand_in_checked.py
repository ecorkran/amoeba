"""``amoeba stand-in`` gives no order that the user did not (slice 323, D1 to D7): a
decision is checked, and the hub confirms what allows each guarded action in it."""

from __future__ import annotations

import os
import subprocess
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from git_repo import commit_file, git, make_repo
from looking_claude import Script, write_looking_claude
from operations.case_steps_support import CaseRig, settle_document
from operations.check_support import check_reply, listed
from transcript_entries import TEXT, pm_prompt

from amoeba.cli import stand_in_command, stand_in_shown
from amoeba.client.errors import HubUnreachableError
from amoeba.config.home import state_layout
from amoeba.operations import stand_in_decide
from amoeba.operations.check_input import WORDS_MAX_CHARS, MainRules
from amoeba.operations.guarded_actions import AUTHORIZED_BY, GuardedAction
from amoeba.operations.local_store import open_state_store
from amoeba.operations.said_models import SAID_TEXT_MAX_CHARS
from amoeba.operations.stand_in import Judgement, Verdict
from amoeba.operations.stand_in_decide import CHECK_SECONDS
from amoeba.operations.stand_in_quotes import CONDITIONS, OWN_JUDGMENT_QUOTE
from amoeba.operations.steps.dispatch import StepDocumentError
from amoeba.operations.steps.models_cases import CASE_SETTLE
from amoeba.operations.store_steps import LocalSteps
from amoeba.store.case_orders import orders_of
from amoeba.store.case_values import BasisKind, CaseReason, CaseState
from amoeba.store.cases import Case
from cli.stand_in_support import (
    HANDOFF,
    NO_PROJECT,
    SESSION,
    SETTLES,
    FakeCheck,
    Stop,
    asked,
    basis_kinds,
    cases,
    configure,
    give_standing_answer,
    own_reason,
    reason_in,
    session_input,
    stub_check,
    stub_model,
)

RULE = "Push main after each merge."
NOTHING_GIVEN = (0, "", "")
#: Unclear at first, and what the rewrite then gives.
UNCLEAR = check_reply(clear=False, why="it does not say which one")
REWRITTEN = '{"text": "Take the plain list."}'


def _decides(
    monkeypatch: pytest.MonkeyPatch,
    text: str,
    *checks: str | Exception,
    **cited: Any,
) -> FakeCheck:
    """A judge that settles the question with ``text``, and what the check says."""
    stub_model(monkeypatch, Judgement(Verdict.SETTLED, text, **cited))
    return stub_check(monkeypatch, *checks)


def _written(number: int) -> datetime:
    """When the message ``p<number>`` was: before the case, and within the last
    hour."""
    return datetime.now(UTC) - timedelta(minutes=50 - number)


def _recorded(*texts: str) -> list[int]:
    """The records of the messages ``p1`` on of the session."""
    with open_state_store(state_layout()) as store:
        rig = CaseRig(store)
        rig.now = _written(0)
        return [
            rig.say(f"p{number}", text, conversation=SESSION)
            for number, text in enumerate(texts, start=1)
        ]


def _session(tmp_path: Path, *texts: str) -> dict[str, Any]:
    """A session with these messages of the user's, ``p1`` on."""
    messages = [
        pm_prompt(text, f"p{number}", _written(number))
        for number, text in enumerate(texts, start=1)
    ]
    return session_input(tmp_path, *messages, TEXT)


def _only_case() -> Case:
    [case] = cases()
    return case


def _withheld(ended: tuple[int, str, str], text: str) -> str:
    """That nothing was given and the case is the user's, with what is recommended;
    why."""
    assert ended == NOTHING_GIVEN
    case = _only_case()
    assert (case.status.state, case.status.reason) == (
        CaseState.FOR_PM,
        CaseReason.NO_GRANT,
    )
    assert case.decision == text
    assert case.detail is not None
    return case.detail


# --- each guarded action --------------------------------------------------------------


def _order(action: GuardedAction, source: str | None, words: str | None) -> Any:
    amounts = {"amount_usd": 4, "limit_usd": 5} if action is GuardedAction.SPEND else {}
    return listed(action, source, words, **amounts)


@pytest.mark.parametrize("action", [each for each in GuardedAction])
@pytest.mark.parametrize("allowed", [True, False])
def test_a_guarded_action_is_given_only_with_the_users_words(
    stop: Stop,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    action: GuardedAction,
    allowed: bool,
) -> None:
    text, words = "Do it, for $4.", "Yes, do it, for $5 at most."
    session = _session(tmp_path, words)
    [number] = _recorded(words)
    source = (f"said {number}", "do it, for $5") if allowed else (None, None)
    _decides(monkeypatch, text, check_reply(_order(action, *source)))

    ended = stop(session)

    if not allowed or not AUTHORIZED_BY[action]:  # nothing beforehand allows the last
        _withheld(ended, text)
        return
    reason = reason_in(ended[1])
    assert f'"{words}"' in reason
    assert CONDITIONS in reason
    assert OWN_JUDGMENT_QUOTE not in reason
    assert _only_case().status.state is CaseState.SETTLED
    assert basis_kinds() == [BasisKind.SAID]


def test_a_push_of_another_branch_for_which_nothing_speaks_is_withheld(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    words = "Push the branch docs."
    session = _session(tmp_path, words)
    _recorded(words)
    order = listed("push", None, None, on="the branch main")
    check = _decides(monkeypatch, "Push main.", check_reply(order))

    why = _withheld(stop(session), "Push main.")

    assert "the branch main" in why
    assert words in check.prompts[0]


def test_an_order_with_no_record_yet_goes_to_the_user(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    order = listed("push", "message 1", "push it")
    check = _decides(monkeypatch, "Push main.", check_reply(order))

    _withheld(stop(_session(tmp_path, "Then push it.")), "Push main.")

    assert "[message 1]" in check.prompts[0]


# --- a stop, and words that do not fit ------------------------------------------------


def test_a_stop_with_25_later_messages_withholds_a_push(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    session = _session(tmp_path, "Wait for me.", *(f"Note {n}." for n in range(25)))
    number = give_standing_answer(RULE)
    order = listed("push", f"standing {number}", RULE)
    check = _decides(
        monkeypatch, "Push main.", check_reply(order, stopped_by="message 1")
    )

    why = _withheld(stop(session), "Push main.")

    assert "to stop or to wait" in why
    assert "Wait for me." in check.prompts[0]


def _over_the_bound() -> list[str]:
    count = WORDS_MAX_CHARS // SAID_TEXT_MAX_CHARS + 1
    return ["x" * SAID_TEXT_MAX_CHARS] * count


def test_with_words_over_the_bound_no_guarded_action_is_given(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    session = _session(tmp_path, *_over_the_bound())
    number = give_standing_answer(RULE)
    order = listed("push", f"standing {number}", RULE)
    _decides(monkeypatch, "Push main.", check_reply(order))

    assert "it may hold a stop" in _withheld(stop(session), "Push main.")


def test_with_words_over_the_bound_any_other_decision_is_given(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _decides(monkeypatch, "Use A.")

    _, out, _ = stop(_session(tmp_path, *_over_the_bound()))

    assert reason_in(out) == own_reason("Use A.", 1)
    assert basis_kinds() == [BasisKind.JUDGMENT]


# --- the rules on the main branch -----------------------------------------------------


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return make_repo(tmp_path / "repo").resolve()


def _in(directory: Path, session: dict[str, Any]) -> dict[str, Any]:
    return {**session, "cwd": str(directory)}


PUSH_BY_RULE = check_reply(listed("push", "rule CLAUDE.md", RULE))


def test_the_roots_rule_allows_a_push_in_a_subdirectory(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, repo: Path
) -> None:
    commit_file(repo, "CLAUDE.md", f"{RULE}\n", "Add the rule")
    (repo / "app").mkdir()
    named = str(repo / "CLAUDE.md")
    _decides(monkeypatch, "Push main.", PUSH_BY_RULE, rule=named)

    _, out, _ = stop(_in(repo / "app", _session(tmp_path, "Finish slice 9.")))

    # Once, though the judge named the file too.
    assert reason_in(out).count("This rests on") == 1
    assert f'the rule in `CLAUDE.md`, as committed on `main`: "{RULE}"' in reason_in(
        out
    )
    [basis] = _only_case().based_on
    assert (basis.kind, basis.path, basis.text) == (BasisKind.RULE, "CLAUDE.md", RULE)


def test_a_rule_that_is_only_in_the_checkout_allows_nothing(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, repo: Path
) -> None:
    commit_file(repo, "a.txt", "a\n", "Begin")
    (repo / "CLAUDE.md").write_text(f"{RULE}\n")
    check = _decides(monkeypatch, "Push main.", PUSH_BY_RULE)

    why = _withheld(
        stop(_in(repo, _session(tmp_path, "Finish slice 9."))), "Push main."
    )

    assert "nothing that was shown says so" in why

    assert "the main branch has no rules file" in check.prompts[0]


@pytest.mark.parametrize("orders_a_push", [True, False])
def test_in_a_repo_with_no_main_branch_only_what_is_not_guarded_is_given(
    stop: Stop,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    repo: Path,
    orders_a_push: bool,
) -> None:
    commit_file(repo, "CLAUDE.md", f"{RULE}\n", "Add the rule")
    git(repo, "branch", "-m", "work")
    reply = PUSH_BY_RULE if orders_a_push else check_reply()
    check = _decides(monkeypatch, "Go on.", reply)

    ended = stop(_in(repo, _session(tmp_path, "Finish slice 9.")))

    assert "this repo has no main branch" in check.prompts[0]
    if orders_a_push:
        _withheld(ended, "Go on.")
    else:
        assert reason_in(ended[1]) == own_reason("Go on.", 1)


# --- a check that does not get through ------------------------------------------------


def test_a_check_that_cannot_be_read_gives_nothing_and_quotes_nothing(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _decides(monkeypatch, "Use A.", '{"clear": "marked", "orders": "marked"}')

    code, out, err = stop(asked(tmp_path))

    assert (code, out) == (1, "")
    assert err.startswith("amoeba stand-in: the check failed: ")
    assert len(err.splitlines()) == 1
    case = _only_case()
    assert (case.status.reason, case.decision) == (CaseReason.CHECK_FAILED, "Use A.")
    assert case.detail is not None and case.detail in err
    assert "marked" not in err + repr(case)


def test_an_unclear_decision_is_the_users_with_its_newest_text(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    check = _decides(monkeypatch, "The first one.", UNCLEAR, REWRITTEN, UNCLEAR)

    assert stop(asked(tmp_path)) == NOTHING_GIVEN

    case = _only_case()
    assert (case.status.reason, case.decision, case.detail) == (
        CaseReason.UNCLEAR,
        "Take the plain list.",
        "it does not say which one",
    )
    assert len(check.prompts) == 3


def test_a_check_that_hangs_ends_and_leaves_no_process(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(stand_in_decide, "CHECK_SECONDS", 1)
    script = Script((), {"verdict": "settled", "text": "Use A."}, check_hangs=True)
    programs = write_looking_claude(tmp_path / "claude", tmp_path / "asked", script)
    monkeypatch.setenv("PATH", f"{programs}{os.pathsep}{os.environ['PATH']}")

    code, out, err = stop(asked(tmp_path))

    assert (code, out) == (1, "")
    assert "the check failed: the model call gave no reply in 1 seconds" in err
    assert _only_case().status.reason is CaseReason.CHECK_FAILED
    running = subprocess.run(
        ["ps", "-axo", "command"], capture_output=True, text=True, check=True
    )
    # The program is run by its path, which is below this test's directory.
    assert str(programs) not in running.stdout


# --- what was used, and what is on record ---------------------------------------------


def test_words_that_a_lost_decision_used_allow_nothing_again(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The hub stored it as settled, and the hook ended before it was given."""
    words = "Then release it."
    session = _session(tmp_path, words)
    [number] = _recorded(words)
    order = listed("release", f"said {number}", "release it")
    _decides(monkeypatch, "Release 0.9.0.", check_reply(order))
    run = LocalSteps.run

    def loses_the_settling(self: LocalSteps, step: Any, request: Any) -> Any:
        reply = run(self, step, request)
        if step is CASE_SETTLE:
            raise HubUnreachableError("no reply")
        return reply

    with monkeypatch.context() as patched:
        patched.setattr(LocalSteps, "run", loses_the_settling)
        assert stop(session)[:2] == (1, "")

    assert stop(session) == NOTHING_GIVEN

    first, second = cases()
    assert first.status.state is CaseState.SETTLED
    assert second.status.reason is CaseReason.NO_GRANT
    assert second.detail is not None and "in case 1" in second.detail
    with open_state_store(state_layout()) as store, store.read() as transaction:
        [used] = orders_of(transaction, 1)
    assert (used.action, used.missing) == ("release", None)


def test_a_decision_with_no_check_is_refused_and_ends_as_no_reply(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def unchecked(self: LocalSteps, step: Any, request: Any) -> Any:
        if step is not CASE_SETTLE:
            return run(self, step, request)
        document = settle_document(request.case, conversation=SESSION, check=None)
        with open_state_store(state_layout()) as store:
            with pytest.raises(StepDocumentError):
                CaseRig(store).run("case_settle", document)
        raise HubUnreachableError("refused")

    run = LocalSteps.run
    stub_model(monkeypatch, SETTLES)
    monkeypatch.setattr(LocalSteps, "run", unchecked)

    assert stop(asked(tmp_path))[:2] == (1, "")

    case = _only_case()
    assert case.status.state is CaseState.JUDGING
    assert case.judge_by is not None
    with open_state_store(state_layout()) as store:
        rig = CaseRig(store)
        rig.now = case.judge_by
        assert rig.case(case.case_id).status.reason is CaseReason.NO_REPLY


# --- the time -------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("cf_seconds", "rules_seconds", "expected"),
    [
        # Out of the judgement's 90 seconds, less the check's 20.
        pytest.param(1, 8, 62, id="a slow git"),
        # What is left of the hook's 120, less a call to the hub and its spare time.
        pytest.param(30, 8, 47, id="a slow start too"),
    ],
)
def test_what_the_reading_takes_is_not_the_judges(
    stop: Stop,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    cf_seconds: int,
    rules_seconds: int,
    expected: float,
) -> None:
    configure(judge_turn_seconds=90)
    model = stub_model(monkeypatch, SETTLES)
    passed = [0]
    clock = SimpleNamespace(monotonic_ns=lambda: passed[0])
    monkeypatch.setattr(stand_in_command, "time", clock)

    def takes[**Given, Result](
        seconds: int, call: Callable[Given, Result]
    ) -> Callable[Given, Result]:
        def slow(*given: Given.args, **named: Given.kwargs) -> Result:
            passed[0] += seconds * 10**9
            return call(*given, **named)

        return slow

    def no_rules(_cwd: Path) -> MainRules:
        return MainRules.none("this session is in no git repo")

    monkeypatch.setattr(
        stand_in_shown, "gather_main_rules", takes(rules_seconds, no_rules)
    )

    stop(asked(tmp_path), HANDOFF, cf_run=takes(cf_seconds, NO_PROJECT))

    assert model.limits == [expected]
    assert expected + CHECK_SECONDS <= 90
