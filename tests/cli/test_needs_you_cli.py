"""``amoeba needs-you`` (slice 383, D1): the same document from every machine, its text
and its exit codes."""

from __future__ import annotations

import json
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, cast

import pytest
from hub_fixture import FIRST, SECOND, two_machine_hub
from operations.needs_you_rig import (
    CONVERSATION,
    DIRECTORY,
    REFUSED_DETAIL,
    answer_it,
    asks,
    has_checkout,
    paused_run,
    reports,
    reports_text,
    result_in,
    session_says,
    wait_on_pm,
)
from operations.work_support import CONFIG, Rig, key_n, open_rig
from store.question_support import MEMBER_ID, seed_members
from store.user_message_support import write_message

from amoeba.cli.exit_codes import EXIT_OK, EXIT_REJECTED
from amoeba.cli.main import main
from amoeba.cli.render.needs_you import (
    CUT_NOTE,
    NO_STOP_REASON,
    NOTHING_NEEDS_YOU,
    render_needs_you,
)
from amoeba.config.home import state_layout
from amoeba.operations.local_store import open_state_store
from amoeba.operations.needs_you import needs_you
from amoeba.operations.needs_you_models import (
    NeedsYouKind,
    NeedsYouOutcome,
    NeedsYouResult,
)
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.runs_document import (
    LeftOut,
    LookupKind,
    RunLookup,
    RunsDocument,
)
from amoeba.operations.shown_commands import (
    answer_command,
    dismiss_command,
    handle_pause_command,
    prune_run_command,
    resume_run_command,
)
from amoeba.store.case_measure import PERIOD
from amoeba.store.case_values import CaseState
from amoeba.store.machine_runs import record_report_problem
from amoeba.store.machines import ActingMachine, machine_id_by_name, the_owner
from amoeba.store.row_values import encode_timestamp
from amoeba.store.store import Store
from amoeba.store.vocabulary import ResumeOutcome, SessionState
from amoeba.upstream.squadron.checkpoint_kind import CheckpointKind
from amoeba.wire.times import DOOR_VERSION
from amoeba.wiring import is_rejected
from amoeba.wiring_results import result_document
from cli.cli_support import write_config

MARKUP = "<script>alert(1)</script> **bold**"
SESSION = "a" * 32
NO_CASES = (
    "last 24 hours: 0 reached you, 0 answered as recommended, 0 settled without you"
)


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store:
        has_checkout(opened, opened.beta)
        yield opened


def _text(rig: Rig) -> str:
    return render_needs_you(result_in(rig), now=rig.now)


def _lines(rig: Rig) -> list[str]:
    return _text(rig).splitlines()


# --- one document, from every machine -----------------------------------------------


def _machine(store: Store, name: str) -> ActingMachine:
    with store.read() as transaction:
        machine_id = machine_id_by_name(transaction, name)
        assert machine_id is not None
        return ActingMachine(machine_id, the_owner(transaction))


def _seed_every_kind(rig: Rig) -> None:
    has_checkout(rig, rig.beta)
    asks(rig, question="Merge it?", recommendation="Merge it.", needs="decision")
    wait_on_pm(rig, key_n(1), at=rig.now)
    session_says(rig, SESSION, SessionState.WAITING, "Merge now?")
    with rig.store.write() as transaction:
        # To a session with no row, so it reads as undelivered.
        write_message(transaction, member_id=MEMBER_ID, now=rig.now)
    wait_on_pm(rig, key_n(2), at=rig.now)
    answer_it(rig, key_n(2), ResumeOutcome.REFUSED)
    reports(rig, rig.beta, paused_run("run-9"))


def _without_calls(document: object) -> dict[str, Any]:
    """The document less when each machine last called, which every call moves, and
    the periods of the measure, which end when it is asked for."""
    shown = cast("dict[str, Any]", json.loads(json.dumps(document)))
    for machine in shown["machines"]:
        del machine["last_called_at"]
    for period in shown["measure"]:
        del period["since"], period["until"]
    return shown


def test_every_machine_gets_the_document_the_operation_gives(tmp_path: Path) -> None:
    now = datetime.now(UTC)
    with two_machine_hub(tmp_path) as hub:
        hub.stop()
        with hub.seeded_store(FIRST) as store:
            seed_members(store)
            first, second = _machine(store, FIRST), _machine(store, SECOND)
            _seed_every_kind(Rig(store, now, first, second))
            in_process = result_document(
                needs_you(store, {}, CONFIG, lambda: now, DOOR_VERSION)
            )
        hub.start()

        other = hub.clients[SECOND].run("needs-you", "-j")
        text = hub.clients[FIRST].run("needs-you")

    assert (other.code, text.code) == (EXIT_OK, EXIT_OK), (other.err, text.err)
    shown = _without_calls(other.json)
    kinds = [entry["kind"] for entry in shown["entries"]]
    assert sorted(kinds) == sorted(NeedsYouKind)
    # By part and stall (324, D1): each other is in ``test_needs_you_order``.
    assert kinds[-1] == NeedsYouKind.PAUSED_RUN
    assert shown == _without_calls(in_process)
    assert text.out.startswith(QUOTED_DATA_NOTICE)


# --- the text of each kind ----------------------------------------------------------


def test_a_question_says_why_it_waits_and_both_commands(rig: Rig) -> None:
    wait_on_pm(rig, key_n(1), machine=rig.beta)
    rig.advance(timedelta(hours=3, minutes=5))

    assert _lines(rig) == [
        QUOTED_DATA_NOTICE,
        "",
        "Needs you: every program",
        "You decide",
        "  question · member-a · on beta · 3h 5m · run-1",
        "    What is the file length limit?",
        "    reason: answer_limit_reached: limit 3",
        "    run on any machine:",
        f"      {answer_command(key_n(1))}",
        f"      {dismiss_command(key_n(1))}",
        "",
        "beta has never reported its runs.",
        "local has never reported its runs.",
        "",
        NO_CASES,
    ]


def test_a_session_names_the_window_to_answer_in(rig: Rig) -> None:
    session_says(rig, SESSION, SessionState.WAITING, "Merge now?", machine=rig.beta)

    lines = _lines(rig)

    assert "  session waiting · member-a · on beta · <1m" in lines
    assert "    Merge now?" in lines
    answer = f"    answer it in that session: claude-code on beta, {DIRECTORY}"
    assert answer in lines
    assert not [line for line in lines if "run on" in line]


def test_a_refused_resume_shows_the_answer_and_why_it_was_refused(rig: Rig) -> None:
    wait_on_pm(rig, key_n(1), machine=rig.beta)
    answer_it(rig, key_n(1), ResumeOutcome.REFUSED, "teal")

    lines = _lines(rig)

    assert "  answer refused · member-a · on beta · <1m · run-1" in lines
    assert "    your answer: teal" in lines
    assert f"    refused: {REFUSED_DETAIL}" in lines
    assert "    run on beta:" in lines
    assert f"      {handle_pause_command('run-1', Path('/work/a'))}" in lines


def test_a_blocked_run_shows_its_text_and_resume(rig: Rig) -> None:
    kind = CheckpointKind.AWAITS_HUMAN
    stopped = paused_run(kind=kind, question=None, stopped_because="A key is missing")
    reports(rig, rig.beta, stopped)

    lines = _lines(rig)

    at = lines.index("  paused run · member-a · on beta · 3h 0m · run-1")
    assert lines[at + 1 : at + 7] == [
        "    A key is missing",
        "    stopped at: awaits_human",
        "    pipeline: slice",
        "    run on beta:",
        f"      {resume_run_command(Path(DIRECTORY), 'run-1')}",
        f"      {prune_run_command('run-1')}",
    ]


def test_a_run_with_no_reason_says_so_unless_a_problem_does(rig: Rig) -> None:
    kind = CheckpointKind.AWAITS_HUMAN
    silent = paused_run("silent", kind=kind, question=None)
    unread = paused_run("unread", kind=kind, question=None, run_file_problem="is gone")
    reports(rig, rig.beta, silent, unread)

    lines = _lines(rig)

    assert lines.count(f"    {NO_STOP_REASON}") == 1
    at = next(i for i, line in enumerate(lines) if line.endswith("· unread"))
    assert "    problem: is gone" in lines[at:]
    assert f"    {NO_STOP_REASON}" not in lines[at:]


def test_a_run_with_no_member_and_no_time_says_both(rig: Rig) -> None:
    gone = RunLookup(kind=LookupKind.DIRECTORY_MISSING)
    reports(rig, rig.beta, paused_run(lookup=gone, paused_at=None))

    heading = "  paused run · no member · on beta · time not recorded · run-1"
    assert heading in _lines(rig)


def test_work_that_waits_for_a_machine_names_it_and_the_way_out(rig: Rig) -> None:
    wait_on_pm(rig, key_n(1), machine=rig.beta)
    answer_it(rig, key_n(1))

    lines = _lines(rig)

    assert lines[0] == NOTHING_NEEDS_YOU
    at = next(i for i, line in enumerate(lines) if "waits for beta" in line)
    assert lines[at].endswith("your answer is not handed back yet · member-a · run-1")
    assert lines[at + 1] == f"    {dismiss_command(key_n(1))}"


def test_markup_is_printed_as_text(rig: Rig) -> None:
    session_says(rig, SESSION, SessionState.WAITING, MARKUP)
    blocked = paused_run(
        "blocked",
        kind=CheckpointKind.AWAITS_HUMAN,
        question=None,
        stopped_because=MARKUP,
    )
    reports(rig, rig.beta, blocked, paused_run("asks", question=MARKUP))

    assert _lines(rig).count(f"    {MARKUP}") == 3


def test_a_long_text_is_cut_and_says_where_it_is_whole(rig: Rig) -> None:
    reports(rig, rig.beta, paused_run(question="long " * 40))

    lines = _lines(rig)

    assert f"  {CUT_NOTE}" in lines
    assert any(line.endswith("…") for line in lines)


def test_a_directory_with_a_space_is_quoted_in_the_command(rig: Rig) -> None:
    reports(rig, rig.beta, paused_run(directory="/work/it's here"))

    (command,) = [line for line in _lines(rig) if "handle-pause" in line]
    assert command.strip() == handle_pause_command("run-1", Path("/work/it's here"))
    assert "'\"'\"'" in command


# --- nothing, and the machines whose runs may be missing ----------------------------


def test_nothing_needs_you_names_each_machine_whose_runs_are_not_known(
    rig: Rig,
) -> None:
    reports(rig, rig.beta)
    with rig.store.write() as transaction:
        problem = "sq is not installed"
        record_report_problem(transaction, rig.beta.machine_id, problem)

    assert _lines(rig) == [
        NOTHING_NEEDS_YOU,
        "",
        "beta: runs may be missing: sq is not installed",
        "local has never reported its runs.",
        "",
        NO_CASES,
    ]


def test_a_machine_whose_report_was_cut_says_so_under_its_listed_runs(
    rig: Rig,
) -> None:
    document = RunsDocument(open_runs=(paused_run(),), left_out=LeftOut(paused=2))
    reports_text(rig, rig.beta, document.model_dump_json())

    lines = _lines(rig)

    assert any("run-1" in line for line in lines)
    (cut,) = [line for line in lines if line.startswith("beta: ")]
    assert cut.startswith("beta: runs may be missing: the runs document was cut at ")
    assert cut.endswith(": 2 paused runs are not shown")


def test_nothing_needs_you_alone_when_every_report_is_read(rig: Rig) -> None:
    reports(rig, rig.beta)
    reports(rig, rig.local)

    assert _text(rig) == f"{NOTHING_NEEDS_YOU}\n\n{NO_CASES}\n"


def test_the_last_line_says_what_became_of_the_last_days_questions(rig: Rig) -> None:
    before = encode_timestamp(rig.now - PERIOD)
    asks(rig)
    asks(rig)
    asks(rig, opened_at=before)
    asks(rig, CONVERSATION, CaseState.SETTLED)
    taken: dict[str, Any] = {
        "closed_reason": "answered",
        "closed_via": "page",
        "closed_said": 1,
        "closed_words": "Merge it.",
        "took_recommendation": 1,
    }
    asks(rig, CONVERSATION, CaseState.CLOSED, **taken)

    assert _lines(rig)[-2:] == [
        "",
        "last 24 hours: 3 reached you, 1 answered as recommended, "
        "1 settled without you",
    ]


# --- the command --------------------------------------------------------------------


def test_the_command_with_no_hub_prints_its_document_and_exits_zero(
    capsys: pytest.CaptureFixture[str],
) -> None:
    write_config()
    with open_state_store(state_layout()):
        pass

    code = main(["needs-you", "-j"])

    document = json.loads(capsys.readouterr().out)
    assert code == EXIT_OK
    assert (document["outcome"], document["entries"]) == ("listed", [])
    assert [machine["name"] for machine in document["machines"]] == ["local"]


def test_a_refused_request_prints_its_code_and_is_exit_one() -> None:
    refused = NeedsYouResult(
        outcome=NeedsYouOutcome.REJECTED,
        rejection=RejectCode.MALFORMED,
        problems=("more: extra",),
    )

    text = render_needs_you(refused, now=datetime.now(UTC))

    assert text == "rejected: malformed: more: extra\n"
    assert is_rejected(refused)
    assert EXIT_REJECTED == 1
