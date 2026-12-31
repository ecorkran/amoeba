"""``amoeba carry-on``, ``carry-stop`` and ``list mandates``: the flags, the text, the
JSON and the exit codes (slice 325). In process, with the stubs of ``cf`` and
``claude``."""

from __future__ import annotations

import argparse
import json
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from operations.carry_rig import CarryRig, rig_at_home, stop_read
from operations.message_support import RECIPIENT_NAME

from amoeba.cli.main import EXIT_OK, EXIT_REJECTED, EXIT_USAGE, main
from amoeba.cli.parser import build_parser
from amoeba.cli.registration_mandates import carry_on_document
from amoeba.cli.render.mandates import DECISIONS_OFF, NOT_RUNNING, NOTHING_CARRIED
from amoeba.config.home import config_path
from amoeba.operations.mandate_models import END_YOUR_TURN, CarryOnRequest
from amoeba.operations.mandate_texts import ORDER_QUESTION
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.store.mandate_values import MandateState

HE_SAID = "Carry on with 100, each slice end to end."
ORDERED = ("--order", "slices")


@pytest.fixture
def rig(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[CarryRig]:
    yield from rig_at_home(tmp_path, monkeypatch)


def _run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str]:
    code = main(list(argv))
    return code, capsys.readouterr().out


def _carry(
    capsys: pytest.CaptureFixture[str], rig: CarryRig, *flags: str
) -> tuple[int, str]:
    number = rig.say("entry-1", HE_SAID)
    return _run(capsys, "carry-on", "100", "--said", str(number), *ORDERED, *flags)


def _parsed(*argv: str) -> argparse.Namespace:
    return build_parser().parse_args(["carry-on", *argv])


# --- the flags ---------------------------------------------------------------------


def test_every_flag_is_its_field_of_the_request() -> None:
    document = carry_on_document(
        _parsed(
            *("320", "--said", "12", "--said", "14", "--order", "phases"),
            *("--stop", "324", "--stop", "326:build"),
            *("--through", "tasks", "--last", "327"),
            *("--condition", "not over 600 lines", "--condition", "ask first"),
        )
    )

    assert document == {
        "initiative": 320,
        "said": [12, 14],
        "order": "phases",
        "stops": [{"slice": 324}, {"slice": 326, "phase": "build"}],
        "through": "tasks",
        "last_slice": 327,
        "conditions": ["not over 600 lines", "ask first"],
    }
    CarryOnRequest.model_validate(document)


def test_a_flag_that_is_not_given_is_left_out() -> None:
    document = carry_on_document(_parsed("320", "--said", "12"))

    assert document == {"initiative": 320, "said": [12]}


@pytest.mark.parametrize(
    "argv",
    [
        ("carry-on", "320"),
        ("carry-on", "--said", "1"),
        ("carry-on", "320", "--said", "1", "--order", "sideways"),
        ("carry-on", "320", "--said", "1", "--stop", "324:merge"),
        ("carry-on", "320", "--said", "1", "--stop", "324:"),
        ("carry-on", "320", "--said", "1", "--stop", "the tests"),
        ("carry-stop",),
        ("carry-stop", "three"),
    ],
)
def test_a_call_that_is_no_request_is_a_usage_error(argv: tuple[str, ...]) -> None:
    with pytest.raises(SystemExit) as ended:
        main(list(argv))

    assert ended.value.code == EXIT_USAGE


# --- carry-on ----------------------------------------------------------------------


def test_what_is_given_is_shown_and_the_agent_told_to_end_its_turn(
    capsys: pytest.CaptureFixture[str], rig: CarryRig
) -> None:
    code, out = _carry(capsys, rig, "--stop", "102", "--condition", "ask me first")

    assert (code, out.splitlines()) == (
        EXIT_OK,
        [
            f"given: 100 · {RECIPIENT_NAME} · on local · mandate 1",
            "  each slice end to end, to the last merge · stops before 102",
            "  they also said: ask me first",
            f"  said 1, recorded from a terminal: {HE_SAID}",
            END_YOUR_TURN,
        ],
    )


def test_the_same_call_again_is_unchanged(
    capsys: pytest.CaptureFixture[str], rig: CarryRig
) -> None:
    _carry(capsys, rig)

    code, out = _run(capsys, "carry-on", "100", "--said", "1", *ORDERED)

    assert code == EXIT_OK
    assert out.startswith("unchanged: 100")
    assert END_YOUR_TURN not in out


def test_json_is_the_whole_result(
    capsys: pytest.CaptureFixture[str], rig: CarryRig
) -> None:
    code, out = _carry(capsys, rig, "-j")

    document: dict[str, Any] = json.loads(out)
    assert (code, document["outcome"]) == (EXIT_OK, "given")
    assert document["mandate"]["words"] == HE_SAID


def test_a_rejection_exits_one_and_gives_the_question_whole(
    capsys: pytest.CaptureFixture[str], rig: CarryRig
) -> None:
    number = rig.say("entry-1", "carry on with 100")

    code, out = _run(capsys, "carry-on", "100", "--said", str(number))

    assert code == EXIT_REJECTED
    assert out.startswith("rejected: order_missing\n")
    assert ORDER_QUESTION in " ".join(out.split())


def test_his_words_in_a_rejection_move_no_cursor(
    capsys: pytest.CaptureFixture[str], rig: CarryRig
) -> None:
    said = "stop before \x1b[2J102 <b>now</b>"
    rig.reads(stop_read(said, 102))
    number = rig.say("entry-1", said)

    code, out = _run(capsys, "carry-on", "100", "--said", str(number), *ORDERED)

    assert code == EXIT_REJECTED
    assert out.startswith("rejected: not_what_was_said\n")
    assert "\x1b" not in out
    assert "\\x1b[2J102 <b>now</b>" in out


# --- carry-stop --------------------------------------------------------------------


def test_a_stop_names_the_run_that_goes_on(
    capsys: pytest.CaptureFixture[str], rig: CarryRig
) -> None:
    _carry(capsys, rig)
    run_id = rig.step().run_id

    code, out = _run(capsys, "carry-stop", "1")

    assert (code, out) == (
        EXIT_OK,
        f"stopped: 100 · {RECIPIENT_NAME} · on local · mandate 1\n"
        f"  its run goes on by itself: {run_id}\n",
    )
    assert _run(capsys, "carry-stop", "1")[1].startswith("unchanged: 100")


def test_no_such_mandate_exits_one(
    capsys: pytest.CaptureFixture[str], rig: CarryRig
) -> None:
    code, out = _run(capsys, "carry-stop", "9")

    assert code == EXIT_REJECTED
    assert out.startswith("rejected: no_such_mandate\n  there is no mandate 9")


# --- list mandates -----------------------------------------------------------------


def test_nothing_carried_is_one_line(
    capsys: pytest.CaptureFixture[str], rig: CarryRig
) -> None:
    assert _run(capsys, "list", "mandates") == (EXIT_OK, NOTHING_CARRIED + "\n")


def test_a_mandate_is_shown_with_its_step_and_how_to_stop_it(
    capsys: pytest.CaptureFixture[str], rig: CarryRig
) -> None:
    _carry(capsys, rig)
    assert "no step yet · 9 steps left" in _run(capsys, "list", "mandates")[1]
    step = rig.step()

    code, out = _run(capsys, "list", "mandates")

    assert (code, re.sub(r"\d+ steps left", "N steps left", out).splitlines()) == (
        EXIT_OK,
        [
            "Carrying on",
            f"  100 · {RECIPIENT_NAME} · on local · mandate 1",
            f"    design of 100 given <1m ago, run {step.run_id} · N steps left",
            "    each slice end to end, to the last merge",
            f"    said 1, recorded from a terminal: {HE_SAID}",
            "    amoeba carry-stop 1",
        ],
    )


def test_a_held_one_shows_its_question_and_an_ended_one_how_it_ended(
    capsys: pytest.CaptureFixture[str], rig: CarryRig
) -> None:
    _carry(capsys, rig, "--stop", "100")
    rig.next()
    assert rig.mandate().state is MandateState.HELD

    held = _run(capsys, "list", "mandates")[1]

    assert held.startswith(QUOTED_DATA_NOTICE)
    assert "    held <1m ago · no step yet" in held
    assert "    case 1: Stopped before 100, as you asked." in held
    _run(capsys, "carry-stop", "1")
    assert _run(capsys, "list", "mandates")[1] == NOTHING_CARRIED + "\n"
    ended = _run(capsys, "list", "mandates", "--all")[1]
    assert "    ended <1m ago: stopped from a terminal" in ended
    assert "carry-stop" not in ended


def test_a_session_that_is_gone_and_decisions_that_are_off_are_said(
    capsys: pytest.CaptureFixture[str], rig: CarryRig
) -> None:
    _carry(capsys, rig)
    with rig.store.write() as transaction:
        transaction.execute(
            "UPDATE sessions SET heartbeat_at = '2026-01-01T00:00:00.000000+00:00'"
        )
    path = config_path()
    text = path.read_text(encoding="utf-8")
    path.write_text(
        text.replace("stand_in_decides: true", "stand_in_decides: false"),
        encoding="utf-8",
    )

    out = _run(capsys, "list", "mandates")[1]

    assert DECISIONS_OFF in out
    assert NOT_RUNNING in out


def test_control_characters_in_his_words_are_written_out(
    capsys: pytest.CaptureFixture[str], rig: CarryRig
) -> None:
    number = rig.say("entry-1", "carry on\x1b[2J with <script>100</script>")
    _run(capsys, "carry-on", "100", "--said", str(number), *ORDERED)

    out = _run(capsys, "list", "mandates")[1]

    assert "\x1b" not in out
    assert "carry on\\x1b[2J with <script>100</script>" in out
