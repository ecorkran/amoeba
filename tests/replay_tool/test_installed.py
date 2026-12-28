"""What ``build`` asks the installed amoeba (slice 321, D2 and D3)."""

from __future__ import annotations

from pathlib import Path

import pytest
from installed_stub import (
    LIST_CASES,
    LIST_MEMBERS,
    LIST_STANDING,
    AmoebaStub,
    Answer,
    case_answers,
    case_view,
    install_amoeba,
    member_list,
    member_row,
    show_case,
    standing_list,
    standing_row,
)

from amoeba.config.home import CLIENT_FILE_NAME, installed_config_home
from amoeba.store.case_values import CaseReason
from replay import installed
from replay.errors import ReplayError
from replay.installed import read_installed
from replay.records import Source


@pytest.fixture
def amoeba(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> AmoebaStub:
    monkeypatch.setenv("UV_TOOL_BIN_DIR", str(tmp_path / "bin"))
    return install_amoeba(tmp_path / "bin")


def _answer(amoeba: AmoebaStub, answers: dict[str, Answer]) -> None:
    install_amoeba(amoeba.bin, answers)


def test_a_release_before_cases_has_none_and_says_so(amoeba: AmoebaStub) -> None:
    found = read_installed(())

    assert found.cases is None
    assert (found.machine, found.standing, found.members) == ("local", (), ())


def test_standing_answers_and_members_are_read(
    amoeba: AmoebaStub, tmp_path: Path
) -> None:
    withdrawn = {"withdrawn_at": "2026-12-09T08:00:00Z", "withdraw_reason": "by_pm"}
    _answer(
        amoeba,
        {
            LIST_STANDING: standing_list(
                standing_row(1, "Commit freely."), standing_row(2, "Old.", **withdrawn)
            ),
            LIST_MEMBERS: member_list(
                member_row("m1", ("anemone", tmp_path), programs=["reef"])
            ),
        },
    )

    found = read_installed(())

    assert [row.standing_id for row in found.standing] == [1, 2]
    assert [row.withdrawn_at is None for row in found.standing] == [True, False]
    [member] = found.members
    assert (member.programs, member.checkouts[0].path) == (("reef",), str(tmp_path))


def test_every_page_of_cases_is_read(amoeba: AmoebaStub) -> None:
    _answer(amoeba, case_answers(*map(case_view, range(120, 0, -1))))

    found = read_installed({7})

    assert found.cases is not None
    numbers = [record.fields["case"] for record in found.cases]
    assert numbers == [number for number in range(120, 0, -1) if number != 7]
    assert show_case(7) not in amoeba.calls


def test_a_case_with_two_lines_is_one_hand_off(amoeba: AmoebaStub) -> None:
    view = case_view(4)
    _answer(amoeba, case_answers(view, view))

    assert len(read_installed(()).cases or ()) == 1


def test_a_cut_case_is_used_and_kept_whole(amoeba: AmoebaStub) -> None:
    view = case_view(4, message_cut=True)
    _answer(amoeba, case_answers(view))

    [record] = list(read_installed(()).cases or ())

    assert record.source is Source.CASE
    assert (record.session, record.at, record.cwd, record.message) == (
        view.conversation,
        view.opened_at,
        view.directory,
        view.message,
    )
    assert record.fields == view.model_dump(mode="json")


def test_cases_the_judge_never_saw_here_are_not_used(amoeba: AmoebaStub) -> None:
    other_door = case_view(4)
    answers = case_answers(
        case_view(1, machine="manta9000"),
        case_view(2, reason=CaseReason.TURN_LIMIT, model=None),
        case_view(3, reason=CaseReason.OTHER_HOOK, model=None),
        other_door,
        case_view(5, reason=CaseReason.MODEL_FAILED),
        case_view(6, reason=CaseReason.MEMBER_UNKNOWN, model=None),
        case_view(7, reason=CaseReason.DECISIONS_STOPPED, model=None),
        # Stopped only after the model had been asked.
        case_view(8, reason=CaseReason.DECISIONS_STOPPED),
    )
    shown = answers[show_case(4)].output.replace('"turn_end"', '"a_later_door"')
    answers[show_case(4)] = Answer(shown)
    _answer(amoeba, answers)

    found = read_installed(()).cases or ()

    assert [record.fields["case"] for record in found] == [5, 8]


@pytest.mark.parametrize(
    ("asked", "answer", "words"),
    [
        (LIST_STANDING, Answer("no JSON"), "no document that can be read"),
        (LIST_STANDING, Answer('{"standing": [{}]}'), "no document that can be read"),
        (LIST_MEMBERS, Answer(exit_code=1, stderr="no hub\n"), "exited 1: no hub"),
        (LIST_CASES, Answer(exit_code=1, stderr="no hub\n"), "exited 1: no hub"),
        (
            LIST_CASES,
            Answer('{"outcome": "rejected", "rejection": "unknown_member"}', 1),
            "exited 1",
        ),
        (LIST_MEMBERS, Answer(sleep=60), "took more than"),
    ],
    ids=["no_json", "other_shape", "fails", "cases_fail", "other_refusal", "hangs"],
)
def test_a_call_that_fails_stops_the_command(
    amoeba: AmoebaStub,
    monkeypatch: pytest.MonkeyPatch,
    asked: str,
    answer: Answer,
    words: str,
) -> None:
    if answer.sleep:
        monkeypatch.setattr(installed, "INSTALLED_SECONDS", 1)
    _answer(amoeba, {asked: answer})

    with pytest.raises(ReplayError) as raised:
        read_installed(())

    assert words in str(raised.value)
    assert asked in str(raised.value)


def test_no_installed_amoeba(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("UV_TOOL_BIN_DIR", str(tmp_path / "empty"))

    with pytest.raises(ReplayError, match="is not there"):
        read_installed(())


def test_a_client_file_that_does_not_load_stops_the_command(
    amoeba: AmoebaStub,
) -> None:
    client_file = installed_config_home() / CLIENT_FILE_NAME
    client_file.parent.mkdir(parents=True, exist_ok=True)
    client_file.write_text("address: nowhere\n")
    client_file.chmod(0o600)

    with pytest.raises(ReplayError, match=CLIENT_FILE_NAME):
        read_installed(())

    assert amoeba.calls == []
