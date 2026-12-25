"""Why an ``awaits_human`` pause stopped, read from its run file (slice 383, D2)."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest
from fake_sq import BLOCKED_RUN_FILE, RUN_FILE, SQUADRON_FIXTURES

from amoeba.upstream.squadron.launch import STDERR_TAIL_LIMIT_BYTES
from amoeba.upstream.squadron.run_file import RunFacts, read_run_facts

RUN_ID = "blocked-run"

type RunFile = dict[str, object]


def _recorded(name: str = BLOCKED_RUN_FILE) -> RunFile:
    document: RunFile = json.loads(
        (SQUADRON_FIXTURES / name).read_text(encoding="utf-8")
    )
    return document


def _hand_off_actions(document: RunFile) -> list[RunFile]:
    """The actions of the step the recorded pause is in."""
    steps = cast("list[RunFile]", document["completed_steps"])
    return cast("list[RunFile]", steps[-1]["action_results"])


def _handed_off(document: RunFile) -> RunFile:
    """The action the recorded pause waits on."""
    (action,) = [
        action for action in _hand_off_actions(document) if action["awaits_human"]
    ]
    return action


def _read(tmp_path: Path, document: RunFile) -> RunFacts:
    (tmp_path / f"{RUN_ID}.json").write_text(json.dumps(document), encoding="utf-8")
    facts = read_run_facts(tmp_path, RUN_ID)
    assert isinstance(facts, RunFacts), facts
    return facts


def test_the_captured_file_gives_the_actions_error(tmp_path: Path) -> None:
    document = _recorded()

    facts = _read(tmp_path, document)

    assert facts.stopped_because == _handed_off(document)["error"]
    assert facts.stopped_because is not None
    assert "The note service API key is missing" in facts.stopped_because


def _without_error(document: RunFile) -> None:
    del _handed_off(document)["error"]


def _without_checkpoint(document: RunFile) -> None:
    del document["checkpoint"]


def _without_steps(document: RunFile) -> None:
    del document["completed_steps"]


def _another_step(document: RunFile) -> None:
    document["checkpoint"] = {"step": "no-such-step"}


def _nothing_handed_off(document: RunFile) -> None:
    _handed_off(document)["awaits_human"] = False


def _steps_of_another_shape(document: RunFile) -> None:
    document["completed_steps"] = {"implement-1": ["later layout"]}


@pytest.mark.parametrize(
    "change",
    [
        _without_error,
        _without_checkpoint,
        _without_steps,
        _another_step,
        _nothing_handed_off,
        _steps_of_another_shape,
    ],
)
def test_a_missing_part_gives_no_reason_and_keeps_the_other_facts(
    tmp_path: Path, change: Callable[[RunFile], None]
) -> None:
    document = _recorded()
    change(document)

    facts = _read(tmp_path, document)

    assert facts.stopped_because is None
    assert facts.params["slice"] == "101"
    assert facts.working_directory == Path("/home/user/needs-fixture/member")


def test_the_newest_hand_off_of_the_step_is_the_reason(tmp_path: Path) -> None:
    document = _recorded()
    actions = _hand_off_actions(document)
    actions.append({"awaits_human": True, "error": "a later blocker"})
    actions.append({"awaits_human": False, "error": "not a hand-off"})

    assert _read(tmp_path, document).stopped_because == "a later blocker"


def test_a_long_reason_is_cut_to_the_bound(tmp_path: Path) -> None:
    document = _recorded()
    _handed_off(document)["error"] = "é" * STDERR_TAIL_LIMIT_BYTES

    reason = _read(tmp_path, document).stopped_because

    assert reason is not None
    assert len(reason.encode("utf-8")) <= STDERR_TAIL_LIMIT_BYTES


def test_a_pause_on_a_question_has_no_hand_off(tmp_path: Path) -> None:
    assert _read(tmp_path, _recorded(RUN_FILE)).stopped_because is None
