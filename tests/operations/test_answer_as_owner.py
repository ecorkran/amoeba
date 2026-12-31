"""The owner answers with no machine, through the page's door (slice 383, D5)."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest
from hub.call_support import ALPHA_TOKEN, NOW, build_rig, machine_with_token, result_of
from store_open import open_local_store

from amoeba.operations.answer import (
    MACHINE_REMOVED_DETAIL,
    AnswerOutcome,
    AnswerRecorded,
    WaitingOnMachine,
    record_answer,
)
from amoeba.operations.decisions import decisions
from amoeba.store.answers import add_pm_answer, answers_of
from amoeba.store.errors import NoActingMachineError
from amoeba.store.machines import LOCAL_MACHINE_NAME, the_owner
from amoeba.store.row_values import encode_timestamp
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import Door, ResumeOutcome
from amoeba.wire.protocol import RefusedReply
from amoeba.wire.times import DOOR_VERSION
from operations.handle_rig import KEY, RUN, World, world
from operations.test_answer import waiting_row

TEXT = "PM says: 250 lines."


def _as_owner(store: Store) -> int:
    with store.read() as transaction:
        owner_id = the_owner(transaction)
    store.act_as_owner(owner_id)
    return owner_id


def _record(w: World) -> AnswerRecorded:
    return record_answer(
        w.store,
        w.config,
        {"run_id": RUN, "text": TEXT},
        now=NOW,
        via=Door.PAGE,
        door_version=DOOR_VERSION,
    )


def _move_to(w: World, change: Callable[[Transaction], int | None]) -> None:
    with w.store.write() as transaction:
        machine_id = change(transaction)
        transaction.execute("UPDATE questions SET machine_id = ?", (machine_id,))


def test_owner_for_gives_the_owner_of_a_machine_and_of_the_owner(
    tmp_path: Path,
) -> None:
    with open_local_store(tmp_path / "amoeba.sqlite3") as store:
        with store.read() as transaction:
            of_the_machine = transaction.owner_for("answers")
        owner_id = _as_owner(store)
        with store.read() as transaction:
            assert transaction.owner_for("answers") == owner_id == of_the_machine


def test_owner_for_with_no_caller_names_the_table(tmp_path: Path) -> None:
    rig = build_rig(tmp_path)
    with rig.open_store() as store, store.read() as transaction:
        with pytest.raises(NoActingMachineError, match="answers"):
            transaction.owner_for("answers")


def test_a_pm_answer_added_as_the_owner_holds_the_owner_and_the_page(
    tmp_path: Path,
) -> None:
    with world(tmp_path) as w:
        waiting_row(w)
        owner_id = _as_owner(w.store)
        with w.store.write() as transaction:
            seq = add_pm_answer(transaction, KEY, TEXT, now=NOW, via=Door.PAGE)
            stored = transaction.execute(
                "SELECT owner_id, via FROM answers WHERE seq = ?", (seq,)
            ).fetchone()

        assert tuple(stored) == (owner_id, "page")


def test_an_answer_waits_for_the_runs_machine_and_claims_nothing(
    tmp_path: Path,
) -> None:
    """The run is on this very store's machine, and still nothing is claimed."""

    def called_just_now(transaction: Transaction) -> int | None:
        machine_id = transaction.acting("questions").machine_id
        transaction.execute(
            "UPDATE machines SET last_called_at = ?", (encode_timestamp(NOW),)
        )
        return machine_id

    with world(tmp_path) as w:
        waiting_row(w)
        _move_to(w, called_just_now)
        _as_owner(w.store)

        recorded = _record(w)

        assert recorded.claim is None
        assert recorded.result.outcome is AnswerOutcome.RECORDED
        assert recorded.result.waiting_on_machine == WaitingOnMachine(
            LOCAL_MACHINE_NAME, encode_timestamp(NOW)
        )
        with w.store.read() as transaction:
            (row,) = answers_of(transaction, KEY)
        assert (row.resume_claim_id, row.resume_outcome) == (None, None)
        assert w.spawned.argvs == []
        (record,) = decisions(w.store, {}, now=NOW).records
        assert record.via is Door.PAGE


def test_an_answer_for_a_machine_that_never_called_says_so(tmp_path: Path) -> None:
    def on_beta(transaction: Transaction) -> int | None:
        machine_with_token(transaction, "beta", "d" * 64, NOW)
        row = transaction.execute(
            "SELECT machine_id FROM machines WHERE name = 'beta'"
        ).fetchone()
        return int(row[0])

    with world(tmp_path) as w:
        waiting_row(w)
        _move_to(w, on_beta)
        _as_owner(w.store)

        recorded = _record(w)

        assert recorded.result.waiting_on_machine == WaitingOnMachine("beta", None)


def test_an_answer_for_a_removed_machine_is_not_delivered(tmp_path: Path) -> None:
    with world(tmp_path) as w:
        waiting_row(w)
        _move_to(w, lambda _transaction: None)
        _as_owner(w.store)

        recorded = _record(w)

        assert recorded.claim is None
        assert recorded.result.resume is not None
        assert recorded.result.resume.outcome is ResumeOutcome.NOT_DELIVERED
        assert recorded.result.resume.detail == MACHINE_REMOVED_DETAIL


def test_a_machine_that_says_page_is_refused_and_nothing_is_recorded(
    tmp_path: Path,
) -> None:
    rig = build_rig(tmp_path)

    reply = rig.call(
        "answer",
        {"run_id": RUN, "text": TEXT},
        token=ALPHA_TOKEN,
        extra={"via": Door.PAGE.value},
    )

    refused = result_of(reply)
    assert isinstance(refused, RefusedReply)
    assert refused.code == "malformed_call"
    assert rig.rows("SELECT COUNT(*) FROM answers") == [(0,)]
