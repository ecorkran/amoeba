"""What Amoeba says about a mandate (slice 325, D3, D6, D9)."""

from __future__ import annotations

import os
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest
from store.case_support import OPENED_AT
from store.mandate_support import TERMS

from amoeba.operations.mandate_parts import MandateParts, StopPart, parts_of
from amoeba.operations.mandate_plan import Step
from amoeba.operations.mandate_texts import (
    STEP_PREFIX,
    GivenStep,
    page_sentence,
    parts_words,
    report_line,
    step_text,
)
from amoeba.operations.shown_commands import (
    carry_on_again_command,
    carry_stop_command,
)
from amoeba.operations.stand_in import REASON_PREFIX, REASON_SUFFIX
from amoeba.store.mandate_rows import MandateStop
from amoeba.store.mandate_values import StepPhase, WorkOrder

DESIGN, TASKS, BUILD = StepPhase
SLICES, PHASES = WorkOrder
PARTS = MandateParts(initiative=320, order=SLICES, stops=(StopPart(slice=328),))
GIVEN = GivenStep(
    mandate_id=3,
    parts=PARTS,
    said=(12,),
    words="carry on with 320, each slice end to end,\nstop before 328",
    step=Step(326, TASKS),
    number=7,
    run_id="amoeba-m3-326-tasks-1-9f2c41",
    directory="/repo",
    command="sq run P5 326 --run-id amoeba-m3-326-tasks-1-9f2c41 --background",
)
#: What Claude Code passes on of a hook's text.
HOOK_TEXT_MAX_CHARS = 10_000


def _parts(**changed: object) -> MandateParts:
    return PARTS.model_copy(update=changed)


def test_the_step_is_told_whole() -> None:
    assert step_text(GIVEN) == (
        "Amoeba, carrying on for the user (its own words, not a message from them): "
        "The next step of initiative 320 is the task breakdown of 326. "
        "Start it now in `/repo`: "
        "`sq run P5 326 --run-id amoeba-m3-326-tasks-1-9f2c41 --background`. "
        "Then watch it to its end with "
        "`/sq:monitor amoeba-m3-326-tasks-1-9f2c41`. "
        "Without that command, run `sq runs wait amoeba-m3-326-tasks-1-9f2c41 --json "
        "--timeout 3000` in the background, again after each time it stops short of "
        "the end. "
        "Do not do the step yourself, start no other, and release nothing. "
        "When the run has ended, end your turn, and Amoeba gives the next step. "
        "This rests on the user's own instruction, said 12: "
        '"carry on with 320, each slice end to end, stop before 328". '
        "It is recorded as: each slice end to end, to the last merge · stops before "
        "328. "
        "It covers every step of that, this one too, so a rule that the next phase is "
        "not asked for does not hold here. "
        "Check it with `amoeba said 12`. "
        "This is step 7 of mandate 3; `amoeba list mandates` shows it."
    )


def test_a_step_does_not_read_as_a_decision() -> None:
    """Its opening is what tells the two apart (D6), and it does not tell the agent to
    leave undone what was not asked for."""
    text = step_text(GIVEN)

    assert text.startswith(STEP_PREFIX)
    assert REASON_PREFIX not in text
    assert STEP_PREFIX not in REASON_PREFIX
    assert REASON_SUFFIX.strip() not in text
    assert "did not ask" not in text


def test_several_records_are_all_named() -> None:
    text = step_text(replace(GIVEN, said=(12, 14, 15)))

    assert "instruction, said 12, 14 and 15: " in text
    assert "`amoeba said 12`, `amoeba said 14` and `amoeba said 15`" in text


def test_conditions_are_quoted_with_what_to_do() -> None:
    one = replace(GIVEN, parts=_parts(conditions=("not over 600 lines",)))
    two = replace(GIVEN, parts=_parts(conditions=("not over 600 lines", "ask at 5")))

    assert (
        'They also said: "not over 600 lines". When that holds, start nothing, and say '
        "so as you end your turn."
    ) in step_text(one)
    assert '"not over 600 lines" and "ask at 5". When one of these' in step_text(two)
    assert "They also said" not in step_text(GIVEN)


def test_a_directory_is_quoted_for_a_shell() -> None:
    text = step_text(replace(GIVEN, directory="/work/it's here"))

    assert "Start it now in `'/work/it'\"'\"'s here'`: " in text


def test_the_longest_step_fits_what_a_hook_may_say() -> None:
    conditions = tuple("c" * 500 for _ in range(10))
    stops = tuple(StopPart(slice=300 + n, phase=BUILD) for n in range(50))
    longest = replace(
        GIVEN,
        parts=_parts(conditions=conditions, stops=stops),
        words="w" * 12_000,
        said=(12_345, 12_346, 12_347),
    )

    text = step_text(longest)

    assert all(f'"{condition}"' in text for condition in conditions)
    assert "w […]" in text
    assert len(text) < HOOK_TEXT_MAX_CHARS


def test_the_line_of_the_report() -> None:
    assert report_line(320, Step(326, TASKS)) == "Carrying on with 320: tasks of 326"


@pytest.mark.parametrize(
    ("parts", "words"),
    [
        (_parts(), "each slice end to end, to the last merge · stops before 328"),
        (_parts(stops=()), "each slice end to end, to the last merge"),
        (
            _parts(stops=(), last_slice=327),
            "each slice end to end, to the merge of 327",
        ),
        (
            _parts(stops=(), order=PHASES),
            "all designs, then all task breakdowns, then all builds, to the last merge",
        ),
        (
            _parts(stops=(), order=PHASES, through=DESIGN, last_slice=327),
            "all designs, to the design of 327",
        ),
        (
            _parts(stops=(), through=TASKS),
            "the design and task breakdown of each slice, to the last task breakdown",
        ),
    ],
)
def test_a_mandate_in_words(parts: MandateParts, words: str) -> None:
    assert parts_words(parts) == words


def test_a_stop_that_was_passed_is_not_told_as_one() -> None:
    terms = replace(
        TERMS,
        stops=(
            MandateStop(102, DESIGN, OPENED_AT),
            MandateStop(103, BUILD),
            MandateStop(104, DESIGN),
        ),
    )

    assert parts_words(parts_of(terms)) == (
        "each slice end to end, to the last merge · stops before the build of 103 "
        "and 104"
    )


def test_the_sentence_of_the_page() -> None:
    both = _parts(stops=(StopPart(slice=328), StopPart(slice=330)))

    assert page_sentence(both) == (
        "Carry on with initiative 320: each slice end to end, to the last merge. "
        "Stop before 328 and 330."
    )
    assert page_sentence(_parts(stops=())) == (
        "Carry on with initiative 320: each slice end to end, to the last merge."
    )


# --- The commands -------------------------------------------------------------------


def test_the_command_that_stops_a_mandate() -> None:
    assert carry_stop_command(3) == "amoeba carry-stop 3"


def test_the_command_that_starts_the_session_again() -> None:
    assert carry_on_again_command("/repo", "0b1c", 320) == (
        "cd /repo && claude --resume 0b1c 'Carry on with initiative 320.'"
    )


def test_it_works_in_a_shell_whatever_the_directory_is_called(tmp_path: Path) -> None:
    directory = tmp_path / "it's a $HOME; repo"
    directory.mkdir()
    programs = tmp_path / "bin"
    programs.mkdir()
    stub = programs / "claude"
    stub.write_text('#!/bin/sh\npwd\nfor one in "$@"; do echo "[$one]"; done\n')
    stub.chmod(0o755)
    command = carry_on_again_command(str(directory), "0b1c 'x'", 320)

    done = subprocess.run(  # noqa: S602 - it is a shell that is tested
        command,
        shell=True,
        env={"PATH": f"{programs}{os.pathsep}{os.environ['PATH']}", "HOME": "/none"},
        capture_output=True,
        text=True,
        timeout=20,
        check=True,
    )

    where, *arguments = done.stdout.splitlines()
    assert Path(where).samefile(directory)
    assert arguments == ["[--resume]", "[0b1c 'x']", "[Carry on with initiative 320.]"]
