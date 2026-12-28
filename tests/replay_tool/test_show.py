"""``show``: one entry with its label (slice 321)."""

from __future__ import annotations

import pytest

from replay.commands import EXIT_DONE, EXIT_STOPPED, main
from replay.files import open_set
from replay.kept import write_entry, write_label
from replay.records import Entry, EntryState, LeftOut

from .invented import entry, judge_input, label

pytestmark = pytest.mark.usefixtures("bare_home")

type Printed = pytest.CaptureFixture[str]
type Bytes = pytest.CaptureFixture[bytes]


def _add(*entries: Entry) -> None:
    with open_set() as files:
        for each in entries:
            write_entry(files, each)


def test_show_prints_an_entry_and_its_label(capsys: Printed) -> None:
    other = entry("e2", known=judge_input(message="Message 2. Shall I push?"))
    _add(entry("e1"), other)
    with open_set() as files:
        write_label(files, "e1", label())

    assert main(["show", "e1"]) == EXIT_DONE

    out = capsys.readouterr().out
    assert out.startswith("entry e1: usable\n")
    for text in (
        "The review passed. Shall I push?",
        "Yes, push it.",
        "The judge had said so.",
        '"decision": "Push it."',
    ):
        assert text in out
    assert "Message 2" not in out


def test_show_prints_an_entry_that_is_left_out(capsys: Printed) -> None:
    _add(
        entry(
            "e1",
            state=EntryState.LEFT_OUT,
            left_out=LeftOut.NO_TRANSCRIPT,
            known=None,
            said=None,
            replies=None,
        )
    )

    assert main(["show", "e1"]) == EXIT_DONE

    out = capsys.readouterr().out
    assert out.startswith("entry e1: left out, no_transcript\n")
    assert "The review passed. Shall I push?" in out


def test_show_prints_half_a_character_by_its_code(capfdbinary: Bytes) -> None:
    _add(entry("e1", known=judge_input(message="Shall I push? \ud83d")))

    assert main(["show", "e1"]) == EXIT_DONE

    assert rb"Shall I push? \ud83d" in capfdbinary.readouterr().out


def test_show_of_an_unknown_id_fails(capsys: Printed) -> None:
    assert main(["show", "e9"]) == EXIT_STOPPED
    assert "there is no entry 'e9'" in capsys.readouterr().err
