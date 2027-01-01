"""The load: the hub's store replaced whole by the laptop's copy (slice 264, D3)."""

from __future__ import annotations

import sqlite3
import threading
import time
from contextlib import closing
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path

import pytest
from store.case_support import case_row, insert_case_row
from store.mandate_support import insert_row, mandate_row, step_row
from store.seed_all import PROVIDER, seed_every_table
from store.user_message_support import beat, end_message, write_message
from store_open import open_local_store

from amoeba.hub import adoption_load
from amoeba.hub.admin import rm_machine
from amoeba.hub.adoption import AdoptionPaths, adoption_paths
from amoeba.hub.adoption_load import LoadHooks, load
from amoeba.hub.start import prepare_start
from amoeba.hub.store_open import open_hub_store
from amoeba.operations.errors import CallRefused
from amoeba.store.adoption import RECORD_TABLES, non_empty, record_counts
from amoeba.store.case_values import CaseState
from amoeba.store.errors import LocalStoreClosedError
from amoeba.store.machine_invites import (
    MachineInvite,
    count_wrong_try,
    read_invite,
    set_invite,
)
from amoeba.store.machines import write_closed_mark
from amoeba.store.mandate_values import MandateState, StepState
from amoeba.store.relocate import backup_store
from amoeba.store.row_values import encode_timestamp
from amoeba.store.vocabulary import ClosedMarkReason, UserMessageState
from amoeba.wire.protocol import (
    ADOPT_COUNTS_KEY,
    ADOPT_OUTCOME_KEY,
    ADOPT_OUTCOME_LOADED,
    RefusalCode,
    RefusedReply,
)
from hub.call_support import ALPHA_TOKEN, BETA_TOKEN, NOW, HubRig, build_rig, result_of
from hub.start_support import complete_state, hub_home

SHA256 = "b" * 64
OTHER_SHA256 = "c" * 64
MESSAGES_KEPT = (
    "SELECT to_machine, message_id, to_member, to_session, body, question, result, "
    "reason, said_id FROM messages WHERE kind = 'user' ORDER BY said_id"
)
WORDS_KEPT = "SELECT id, source, text, question FROM said_records ORDER BY id"
CASES_KEPT = (
    "SELECT machine, state, case_id, conversation_id, asked, message, judge_by, "
    "closes_at, expires_at, decision, decision_no FROM cases ORDER BY case_id"
)
#: A mandate's machine and state, those of its open case, and its other columns.
MANDATES_KEPT = (
    "SELECT mandates.machine, mandates.state, cases.machine, cases.state, "
    "mandates.mandate_id, mandates.initiative, mandates.conversation_id, "
    "mandates.words, mandates.hold_reason FROM mandates "
    "LEFT JOIN cases USING (mandate_id) ORDER BY mandates.mandate_id"
)
STEPS_KEPT = (
    "SELECT step_id, mandate_id, slice, phase, attempt, run_id, state "
    "FROM mandate_steps ORDER BY step_id"
)


@dataclass
class Copy:
    """The upload a seeded laptop store makes, and what it holds."""

    paths: AdoptionPaths
    counts: dict[str, int]
    owner_id: int


@pytest.fixture
def rig(tmp_path: Path) -> HubRig:
    return build_rig(tmp_path / "hub", seeded=False)


def _upload(laptop: Path, paths: AdoptionPaths) -> None:
    """The laptop's store as the file a hub has received."""
    backup_store(laptop, paths.upload_path)
    # A laptop store has no `adoption` row; the seed wrote one for the other tests.
    with closing(sqlite3.connect(paths.upload_path, isolation_level=None)) as raw:
        raw.execute("DELETE FROM adoption")


@pytest.fixture
def copy(tmp_path: Path, rig: HubRig) -> Copy:
    """A laptop store with a row in every table, as the file a hub has received."""
    paths = adoption_paths(rig.layout)
    laptop = tmp_path / "laptop" / "amoeba.sqlite3"
    with open_local_store(laptop) as store:
        seed_every_table(store)
        with store.read() as transaction:
            counts = record_counts(transaction)
            owner_id = int(
                transaction.execute("SELECT owner_id FROM owners").fetchone()[0]
            )
    _upload(laptop, paths)
    return Copy(paths, counts, owner_id)


def _load(
    rig: HubRig,
    copy: Copy,
    *,
    sha256: str = SHA256,
    counts: dict[str, int] | None = None,
    hooks: LoadHooks = LoadHooks(),  # noqa: B008
) -> dict[str, object]:
    return load(
        copy.paths,
        rig.open_store,
        rig.clock,
        "alpha",
        sha256,
        copy.counts if counts is None else counts,
        hooks,
    )


def _hub_counts(rig: HubRig) -> dict[str, int]:
    with rig.open_store() as store, store.read() as transaction:
        return record_counts(transaction)


def _marks(rig: HubRig) -> list[tuple[object, ...]]:
    return rig.rows("SELECT reason FROM closed_mark")


def test_a_load_replaces_the_hub_store_and_keeps_the_machines(
    rig: HubRig, copy: Copy
) -> None:
    result = _load(rig, copy)

    assert result == {
        ADOPT_OUTCOME_KEY: ADOPT_OUTCOME_LOADED,
        ADOPT_COUNTS_KEY: copy.counts,
    }
    assert _hub_counts(rig) == copy.counts
    assert _marks(rig) == []
    # `local` is now the calling machine, holding the hub's token for it.
    assert rig.rows("SELECT name FROM machines ORDER BY name") == [
        ("alpha",),
        ("beta",),
    ]
    assert rig.machine(ALPHA_TOKEN) is not None
    beta = rig.machine(BETA_TOKEN)
    assert beta is not None
    assert beta.owner_id == copy.owner_id
    # What describes programs on the laptop is gone; the copy's work stays.
    for table in ("sessions", "machine_runs", "machine_rules", "call_results"):
        assert rig.rows(f"SELECT COUNT(*) FROM {table}") == [(0,)], table
    assert rig.rows("SELECT loaded_sha256, loaded_at FROM adoption") == [
        (SHA256, encode_timestamp(rig.clock()))
    ]


def test_a_code_waiting_for_another_machine_survives_the_load(
    rig: HubRig, copy: Copy
) -> None:
    ends = NOW + timedelta(minutes=10)
    with rig.open_store() as store, store.write() as transaction:
        set_invite(transaction, "beta", b"\x07" * 32, ends, NOW)
        count_wrong_try(transaction, "beta")

    _load(rig, copy)

    with rig.open_store() as store, store.read() as transaction:
        invite = read_invite(transaction, "beta")
    assert invite == MachineInvite(b"\x07" * 32, ends, 1)


def test_both_machines_call_the_loaded_hub(rig: HubRig, copy: Copy) -> None:
    _load(rig, copy)

    for token in (ALPHA_TOKEN, BETA_TOKEN):
        result = result_of(rig.call("decisions", {}, token=token, call_id=token[:5]))
        assert not isinstance(result, RefusedReply), result


def test_the_copy_lands_as_one_step_with_its_counters(rig: HubRig, copy: Copy) -> None:
    """A reader inside a transaction keeps its old view; a writer that arrives while
    the copy lands sees all of it or none (D3, tried 20261120)."""
    observed: list[int] = []
    reader = sqlite3.connect(rig.layout.store_path, isolation_level=None)
    views: list[int] = []

    def _watch() -> None:
        deadline = time.monotonic() + 20
        with closing(
            sqlite3.connect(rig.layout.store_path, timeout=30, isolation_level=None)
        ) as writer:
            while time.monotonic() < deadline:
                writer.execute("BEGIN IMMEDIATE")
                count = writer.execute("SELECT COUNT(*) FROM programs").fetchone()[0]
                writer.execute("ROLLBACK")
                observed.append(count)
                if count:
                    return
                time.sleep(0.0005)

    watcher = threading.Thread(target=_watch)

    def _before_copy() -> None:
        reader.execute("BEGIN")
        views.append(reader.execute("SELECT COUNT(*) FROM programs").fetchone()[0])
        watcher.start()

    try:
        _load(rig, copy, hooks=LoadHooks(before_copy=_before_copy))
        watcher.join(timeout=30)
        views.append(reader.execute("SELECT COUNT(*) FROM programs").fetchone()[0])
        reader.execute("COMMIT")
        views.append(reader.execute("SELECT COUNT(*) FROM programs").fetchone()[0])
    finally:
        reader.close()

    programs = copy.counts["programs"]
    assert views == [0, 0, programs]
    assert set(observed) <= {0, programs}
    assert observed[-1] == programs
    with closing(sqlite3.connect(copy.paths.upload_path)) as upload:
        copied = upload.execute("SELECT name, seq FROM sqlite_sequence ORDER BY name")
        with closing(sqlite3.connect(rig.layout.store_path)) as hub:
            landed = hub.execute("SELECT name, seq FROM sqlite_sequence ORDER BY name")
            assert landed.fetchall() == copied.fetchall()


def test_the_same_copy_again_answers_loaded_and_loads_nothing(
    rig: HubRig, copy: Copy
) -> None:
    first = _load(rig, copy)
    loaded_at = rig.rows("SELECT loaded_at FROM adoption")
    rig.advance(minutes=5)

    second = _load(rig, copy)

    assert second == first
    assert rig.rows("SELECT loaded_at FROM adoption") == loaded_at
    assert _marks(rig) == []


def test_another_copy_on_a_hub_that_holds_records_is_refused(
    rig: HubRig, copy: Copy
) -> None:
    _load(rig, copy)

    with pytest.raises(CallRefused) as refused:
        _load(rig, copy, sha256=OTHER_SHA256)

    assert refused.value.code == RefusalCode.HUB_NOT_EMPTY
    assert "programs" in refused.value.message
    assert _marks(rig) == []
    assert _hub_counts(rig) == copy.counts


def test_counts_off_by_one_are_copy_damaged_and_the_hub_is_untouched(
    rig: HubRig, copy: Copy
) -> None:
    wrong = {**copy.counts, "messages": copy.counts["messages"] + 1}
    before = rig.rows("SELECT machine_id, name, token_hash FROM machines")

    with pytest.raises(CallRefused) as refused:
        _load(rig, copy, counts=wrong)

    assert refused.value.code == RefusalCode.COPY_DAMAGED
    assert "messages" in refused.value.message
    assert non_empty(_hub_counts(rig)) == {}
    assert rig.rows("SELECT machine_id, name, token_hash FROM machines") == before
    assert rig.rows("SELECT COUNT(*) FROM adoption") == [(0,)]
    assert _marks(rig) == []


def test_a_file_that_is_not_a_store_is_copy_damaged(rig: HubRig, copy: Copy) -> None:
    copy.paths.upload_path.write_bytes(b"not a database" * 100)

    with pytest.raises(CallRefused) as refused:
        _load(rig, copy)

    assert refused.value.code == RefusalCode.COPY_DAMAGED
    assert _marks(rig) == []
    assert rig.machine(ALPHA_TOKEN) is not None


def test_a_failed_copy_step_clears_the_mark(
    rig: HubRig, copy: Copy, monkeypatch: pytest.MonkeyPatch
) -> None:
    def _fail(_paths: AdoptionPaths) -> None:
        raise CallRefused(RefusalCode.HUB_ERROR, "disk full")

    monkeypatch.setattr(adoption_load, "_copy_into_hub", _fail)

    with pytest.raises(CallRefused):
        _load(rig, copy)

    assert _marks(rig) == []
    assert non_empty(_hub_counts(rig)) == {}


def test_a_lost_reply_leaves_a_loaded_hub_and_a_repeat_answers(
    rig: HubRig, copy: Copy
) -> None:
    def _lose() -> None:
        raise ConnectionError("the reply was lost")

    with pytest.raises(ConnectionError):
        _load(rig, copy, hooks=LoadHooks(before_reply=_lose))

    assert _hub_counts(rig) == copy.counts
    assert _load(rig, copy)[ADOPT_COUNTS_KEY] == copy.counts


def test_during_the_loading_mark_calls_and_admin_writes_are_refused(
    rig: HubRig, copy: Copy
) -> None:
    during: list[str] = []

    def _at_mark() -> None:
        reply = result_of(rig.call("decisions", {}, token=BETA_TOKEN, call_id="c-beta"))
        assert isinstance(reply, RefusedReply), reply
        assert reply.code is RefusalCode.HUB_ERROR
        during.append(reply.message)
        assert rig.rows("SELECT COUNT(*) FROM call_results") == [(0,)]
        with pytest.raises(LocalStoreClosedError) as closed:
            rm_machine(rig.layout, "beta", NOW)
        during.append(str(closed.value))

    _load(rig, copy, hooks=LoadHooks(after_loading_mark=_at_mark))

    assert len(during) == 2
    assert all("adoption is loading" in text for text in during)
    after = result_of(rig.call("decisions", {}, token=BETA_TOKEN, call_id="c-after"))
    assert not isinstance(after, RefusedReply), after
    rm_machine(rig.layout, "beta", NOW + timedelta(minutes=1))
    assert rig.machine(BETA_TOKEN) is None


def test_a_start_clears_a_loading_mark_and_a_left_over_upload(
    tmp_path: Path,
) -> None:
    layout, _backups = hub_home(tmp_path)
    complete_state(layout)
    with open_hub_store(layout) as store, store.write() as transaction:
        write_closed_mark(transaction, "x:1", NOW, ClosedMarkReason.LOADING)
    upload = layout.adoption_upload
    upload.write_bytes(b"half an upload")
    Path(f"{upload}-wal").write_bytes(b"side")

    prepared = prepare_start(layout, now=NOW, start_log=lambda _config: None)
    prepared.listener.close()

    assert not upload.exists()
    assert not Path(f"{upload}-wal").exists()
    with closing(sqlite3.connect(layout.store_path)) as raw:
        assert raw.execute("SELECT COUNT(*) FROM closed_mark").fetchone() == (0,)


def test_the_record_tables_are_what_the_copy_counts(copy: Copy) -> None:
    assert tuple(copy.counts) == RECORD_TABLES
    assert all(count > 0 for count in copy.counts.values())


def test_a_calling_machine_removed_during_the_upload_leaves_no_loading_mark(
    rig: HubRig, copy: Copy
) -> None:
    rm_machine(rig.layout, "alpha", NOW)

    with pytest.raises(CallRefused) as refused:
        _load(rig, copy)

    assert refused.value.code == RefusalCode.HUB_ERROR.value
    assert _marks(rig) == []
    assert _hub_counts(rig) == dict.fromkeys(RECORD_TABLES, 0)
    # Every later write works: nothing is left closed.
    rm_machine(rig.layout, "beta", NOW + timedelta(minutes=1))


def test_a_store_path_with_characters_a_uri_escapes_is_loaded(
    tmp_path: Path,
) -> None:
    odd = build_rig(tmp_path / "hub #1 ?x%20", seeded=False)
    paths = adoption_paths(odd.layout)
    laptop = tmp_path / "laptop" / "amoeba.sqlite3"
    with open_local_store(laptop) as store:
        seed_every_table(store)
        with store.read() as transaction:
            counts = record_counts(transaction)
    _upload(laptop, paths)

    result = load(paths, odd.open_store, odd.clock, "alpha", SHA256, counts)

    assert result[ADOPT_COUNTS_KEY] == counts
    assert _hub_counts(odd) == counts


def test_the_users_messages_and_words_are_kept_under_the_laptops_new_name(
    rig: HubRig, tmp_path: Path
) -> None:
    paths = adoption_paths(rig.layout)
    laptop = tmp_path / "messages" / "amoeba.sqlite3"
    with open_local_store(laptop) as store:
        seed_every_table(store)
        with store.write() as transaction:
            beat(transaction, member_id=PROVIDER)
            for state in UserMessageState:
                message_id = write_message(transaction, state, member_id=PROVIDER)
                if state is not UserMessageState.OPEN:
                    end_message(transaction, message_id, state)
        with store.read() as transaction:
            counts = record_counts(transaction)
            written = transaction.execute(MESSAGES_KEPT).fetchall()
            words = transaction.execute(WORDS_KEPT).fetchall()
    _upload(laptop, paths)

    _load(rig, Copy(paths, counts, 1))

    assert {row[0] for row in written} == {"local"}
    assert rig.rows(MESSAGES_KEPT) == [("alpha", *row[1:]) for row in written]
    # Its session was on the laptop's own store, and is not carried.
    assert rig.rows(
        "SELECT body, state FROM messages WHERE kind = 'user' ORDER BY said_id"
    ) == [
        (state.value, "undelivered" if state is UserMessageState.OPEN else state.value)
        for state in UserMessageState
    ]
    assert rig.rows("SELECT state_changed_at FROM messages WHERE body = 'open'") == [
        (encode_timestamp(rig.clock()),)
    ]
    assert rig.rows(WORDS_KEPT) == words
    assert rig.rows(
        "SELECT DISTINCT source, machine FROM said_records ORDER BY source"
    ) == [("page", None), ("session", "alpha")]


def test_the_laptops_mandates_are_kept_under_its_new_name(
    rig: HubRig, tmp_path: Path
) -> None:
    """A held one, and one that stands with a claimed step."""
    paths = adoption_paths(rig.layout)
    laptop = tmp_path / "mandates" / "amoeba.sqlite3"
    with open_local_store(laptop) as store:
        seed_every_table(store)  # the held one, its step and its case
        with store.write() as transaction:
            row = mandate_row(
                MandateState.STANDING,
                initiative=200,
                conversation_id="conversation-2",
                first_said=2,
            )
            standing = insert_row(transaction, "mandates", row)
            step = step_row(standing, StepState.CLAIMED)
            insert_row(transaction, "mandate_steps", step)
        with store.read() as transaction:
            counts = record_counts(transaction)
            written = transaction.execute(MANDATES_KEPT).fetchall()
            steps = transaction.execute(STEPS_KEPT).fetchall()
    _upload(laptop, paths)

    _load(rig, Copy(paths, counts, 1))

    # Its machine and its state, then the machine and the state of its open case.
    assert [row[:4] for row in written] == [
        ("local", "held", "local", "for_pm"),
        ("local", "standing", None, None),
    ]
    assert rig.rows(MANDATES_KEPT) == [
        ("alpha", *row[1:2], None if row[2] is None else "alpha", *row[3:])
        for row in written
    ]
    assert len(steps) == 2
    assert rig.rows(STEPS_KEPT) == steps


def test_the_laptops_cases_are_kept_under_its_new_name(
    rig: HubRig, tmp_path: Path
) -> None:
    """One still being judged too: it keeps its state, and ends by its own time."""
    paths = adoption_paths(rig.layout)
    laptop = tmp_path / "cases" / "amoeba.sqlite3"
    with open_local_store(laptop) as store:
        with store.write() as transaction:
            for state in CaseState:
                insert_case_row(transaction, case_row(state))
        with store.read() as transaction:
            counts = record_counts(transaction)
            written = transaction.execute(CASES_KEPT).fetchall()
    _upload(laptop, paths)

    _load(rig, Copy(paths, counts, 1))

    assert [row[0] for row in written] == ["local"] * len(CaseState)
    assert [row[1] for row in written] == [state.value for state in CaseState]
    assert rig.rows(CASES_KEPT) == [("alpha", *row[1:]) for row in written]
