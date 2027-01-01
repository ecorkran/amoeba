"""A decision that the session's mandate allows, from the hook to the hub (slice 325,
D10)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from looking_claude import CHECK_PROMPT_FILE, Script
from operations.check_support import check_reply, listed
from operations.mandate_rig import HE_SAID
from session_turns import STEP_PREFIX

from amoeba.operations.shown_mandate import MANDATE_SECTION
from amoeba.store.case_values import BasisKind, CaseReason, CaseState
from amoeba.store.cases import Case
from cli.carrying_hook import CarryingHook, hook_at_home
from cli.stand_in_support import cases

ASKS = "The merge of 100 failed on a conflict, which I resolved. Shall I merge it?"
VERDICT = {"verdict": "settled", "text": "Merge the branch of slice 100 into main."}


@pytest.fixture
def hook(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Iterator[CarryingHook]:
    yield from hook_at_home(tmp_path, monkeypatch, capsys)


def _builds_100(hook: CarryingHook) -> None:
    """The session is on the build of 100, and has worked on it."""
    hook.plan.slice(100, designed=True, tasks=(0, 2))
    hook.carries()
    assert "is the build of 100" in hook.ends().reason
    hook.works()


def _checked(hook: CarryingHook, on: str) -> None:
    order = listed("merge", "mandate 1", HE_SAID, on=on)
    hook.model_is(Script(verdict=VERDICT, checks=check_reply(order)))


def _the_case() -> Case:
    [case] = cases()
    return case


def test_the_merge_of_its_slice_is_delivered_with_the_mandate_quoted(
    hook: CarryingHook, tmp_path: Path
) -> None:
    _builds_100(hook)
    _checked(hook, "slice 100 into main")

    reason = hook.ends(ASKS).reason

    assert not reason.startswith(STEP_PREFIX)
    assert VERDICT["text"] in reason
    assert (
        " This rests on mandate 1, the user's own instruction to carry on with "
        f'initiative 100, now on the build of 100: "{HE_SAID}".'
    ) in reason
    case = _the_case()
    assert case.status.state is CaseState.SETTLED
    assert [(one.kind, one.number, one.text) for one in case.based_on] == [
        (BasisKind.MANDATE, 1, HE_SAID)
    ]
    [prompt] = tmp_path.rglob(CHECK_PROMPT_FILE)
    assert f"{MANDATE_SECTION}\n[mandate 1] initiative 100:" in prompt.read_text()


def test_the_merge_of_another_slice_is_the_users(hook: CarryingHook) -> None:
    _builds_100(hook)
    _checked(hook, "slice 101 into main")

    assert hook.ends(ASKS).is_silent

    case = _the_case()
    assert case.status.reason is CaseReason.NO_GRANT
    assert case.based_on == ()
