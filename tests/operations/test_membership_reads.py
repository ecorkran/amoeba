"""Every read follows every membership of a member in several programs (slice 267,
D6): program notes, ``changes``, release notes and standing answers. The answering
run's program passages are in ``test_gather_two_programs.py``."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from store.message_support import NOW, PROGRAM, delivery_rows
from store.release_support import (
    FULL_HASH,
    OTHER_PROVIDER,
    PROVIDER,
    START,
    seed_members,
)
from store.seed import insert_member, insert_membership, insert_pair, insert_program
from store_open import open_local_store
from user_configs import user_config

from amoeba.answering.passages import PassageKind
from amoeba.operations import standing_fit
from amoeba.operations.deps import Deps
from amoeba.operations.here import gather_caller
from amoeba.operations.message_models import SendOutcome
from amoeba.operations.message_results import SendResult
from amoeba.operations.pause_context import PauseContext
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.set_up_models import (
    DependencyState,
    WorkingDirectoryMember,
)
from amoeba.operations.set_up_state import working_directory_of
from amoeba.store.memberships import leave_program
from amoeba.store.programs import upsert_program
from amoeba.store.standing import give_standing
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import ConsumedMode, StandingReach
from operations.gather_rig import gather_rig
from operations.message_placed import send
from operations.message_support import (
    RECIPIENT,
    SENDER,
    THIRD,
    message_deps,
    message_ids,
    open_message_store,
    rejection_rows,
)
from operations.program_rig import PROGRAM_ID as PROGRAM_RIG_ID
from operations.release_placed import changes, report_release
from operations.release_support import (
    OTHER_DIR,
    PROVIDER_DIR,
    SOURCE_CONSUMER,
    SOURCE_CONSUMER_DIR,
    SettableClock,
    notified,
    release_deps,
    seed_checkout,
)
from operations.set_up_support import DIRECTORY

CONFIG = user_config()
#: A second program. The sender and the recipient are in it too; the third is not.
SECOND = "second"
#: A third program, which only the third member is in.
AWAY = "away"


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    for opened in open_message_store(tmp_path):
        with opened.write() as transaction:
            for program in (SECOND, AWAY):
                insert_program(
                    transaction,
                    program_id=program,
                    concept_member=None,
                    concept_path=None,
                    registered_at=NOW,
                    updated_at=NOW,
                )
            for member_id, program in (
                (SENDER, SECOND),
                (RECIPIENT, SECOND),
                (THIRD, AWAY),
            ):
                insert_membership(
                    transaction, member_id=member_id, program_id=program, added_at=NOW
                )
        yield opened


@pytest.fixture
def deps(tmp_path: Path) -> Deps:
    return message_deps(tmp_path, SettableClock())


def _note(store: Store, deps: Deps, note_id: str, to_program: str) -> SendResult:
    document: dict[str, Any] = {
        "kind": "note",
        "id": note_id,
        "to_program": to_program,
        "subject": "news",
        "body": "news",
    }
    return send(store, CONFIG, document, directory=DIRECTORY, deps=deps)


def _delivered(store: Store) -> list[tuple[str, str]]:
    """``(message, member)`` of every delivery, sorted."""
    with store.read() as transaction:
        return sorted((row[2], row[1]) for row in delivery_rows(transaction))


def test_a_note_to_a_program_the_sender_is_not_in_is_refused_and_recorded(
    store: Store, deps: Deps
) -> None:
    result = _note(store, deps, "news-1", AWAY)
    assert result.outcome is SendOutcome.REJECTED
    assert result.rejection is RejectCode.SENDER_NOT_IN_PROGRAM
    assert result.problems[0].endswith(f"it is in: {PROGRAM}, {SECOND}")
    assert message_ids(store) == []
    assert [(row[0], row[-1]) for row in rejection_rows(store)] == [
        (SENDER, RejectCode.SENDER_NOT_IN_PROGRAM.value)
    ]


def test_a_member_of_two_programs_sends_to_each_and_each_note_arrives_once(
    store: Store, deps: Deps
) -> None:
    assert _note(store, deps, "news-1", PROGRAM).outcome is SendOutcome.SENT
    assert _note(store, deps, "news-2", SECOND).outcome is SendOutcome.SENT
    assert _delivered(store) == [
        ("news-1", RECIPIENT),
        ("news-1", THIRD),
        ("news-2", RECIPIENT),
    ]


def test_a_note_to_an_unknown_program_is_still_unknown_recipient(
    store: Store, deps: Deps
) -> None:
    result = _note(store, deps, "news-1", "no-such-program")
    assert result.rejection is RejectCode.UNKNOWN_RECIPIENT


def test_a_retry_of_a_sent_note_is_unchanged_after_its_sender_left(
    store: Store, deps: Deps
) -> None:
    assert _note(store, deps, "news-1", SECOND).outcome is SendOutcome.SENT
    with store.write() as transaction:
        leave_program(transaction, SENDER, SECOND)
    assert _note(store, deps, "news-1", SECOND).outcome is SendOutcome.UNCHANGED


# --- changes and release notes ----------------------------------------------


@pytest.fixture
def released(tmp_path: Path) -> Iterator[Store]:
    """Two providers and ``SOURCE_CONSUMER``. The consumer and ``PROVIDER`` are in
    both programs and have their pair in each, ``from_release`` in the first and
    ``from_source`` in the second. ``OTHER_PROVIDER`` provides in the second only."""
    with open_local_store(tmp_path / "releases.sqlite3") as opened:
        seed_members(opened)
        with opened.write() as transaction:
            _seed_shared_consumer(transaction)
        yield opened


def _seed_shared_consumer(transaction: Transaction) -> None:
    insert_program(
        transaction,
        program_id=SECOND,
        concept_member=None,
        concept_path=None,
        registered_at=START,
        updated_at=START,
    )
    insert_member(
        transaction,
        project_id=SOURCE_CONSUMER,
        program_id=PROGRAM,
        rules_paths=(),
        authorize_allow=(),
        authorize_deny=(),
        registered_at=START,
        updated_at=START,
    )
    seed_checkout(transaction, SOURCE_CONSUMER)
    for member_id in (SOURCE_CONSUMER, PROVIDER, OTHER_PROVIDER):
        insert_membership(
            transaction, member_id=member_id, program_id=SECOND, added_at=START
        )
    for program, provider, consumed in (
        (PROGRAM, PROVIDER, ConsumedMode.FROM_RELEASE),
        (SECOND, PROVIDER, ConsumedMode.FROM_SOURCE),
        (SECOND, OTHER_PROVIDER, ConsumedMode.FROM_SOURCE),
    ):
        insert_pair(
            transaction,
            program_id=program,
            provider_id=provider,
            consumer_id=SOURCE_CONSUMER,
            consumed=consumed,
            registered_at=START,
            updated_at=START,
        )


@pytest.fixture
def released_deps(tmp_path: Path) -> Deps:
    return release_deps(tmp_path, SettableClock())


def _report(store: Store, deps: Deps, directory: Path = PROVIDER_DIR) -> None:
    """The provider at ``directory`` reports a merge with no version."""
    document = {
        "mode": "report",
        "commit": FULL_HASH,
        "changed": "what changed",
        "touched": ["cli"],
    }
    report_release(store, document, directory=directory, deps=deps)


def test_changes_lists_each_provider_once_with_every_program_of_the_pair(
    released: Store, released_deps: Deps
) -> None:
    _report(released, released_deps)
    _report(released, released_deps, OTHER_DIR)
    result = changes(
        released,
        {"since": "2026-11-01T00:00:00+00:00"},
        directory=SOURCE_CONSUMER_DIR,
        deps=released_deps,
    )
    assert [
        (pair.provider.id, pair.consumed, pair.programs, len(pair.releases))
        for pair in result.pairs
    ] == [
        (OTHER_PROVIDER, ConsumedMode.FROM_SOURCE, (SECOND,), 1),
        (PROVIDER, ConsumedMode.FROM_SOURCE, (PROGRAM, SECOND), 1),
    ]


def test_a_pair_in_two_programs_writes_one_release_note(
    released: Store, released_deps: Deps
) -> None:
    _report(released, released_deps)
    assert notified(released) == [SOURCE_CONSUMER]


def test_the_working_directory_depends_on_each_provider_once(
    released: Store, released_deps: Deps
) -> None:
    here = gather_caller(SOURCE_CONSUMER_DIR, released_deps.cf_run)
    with released.read() as transaction:
        found = working_directory_of(transaction, here)
    assert isinstance(found, WorkingDirectoryMember)
    assert found.programs == (PROGRAM, SECOND)
    assert found.member.depends_on == (
        DependencyState(
            provider=OTHER_PROVIDER,
            consumed=ConsumedMode.FROM_SOURCE,
            programs=(SECOND,),
        ),
        DependencyState(
            provider=PROVIDER,
            consumed=ConsumedMode.FROM_SOURCE,
            programs=(PROGRAM, SECOND),
        ),
    )


# --- standing answers -------------------------------------------------------


def test_a_standing_answer_for_either_program_reaches_the_run(tmp_path: Path) -> None:
    with gather_rig(tmp_path) as rig:
        rig.join(SECOND)
        with rig.store.write() as transaction:
            upsert_program(
                transaction,
                program_id=AWAY,
                concept_member=None,
                concept_path=None,
                now=NOW,
            )
        with rig.store.write() as transaction:
            given = [
                give_standing(
                    transaction,
                    f"ruling for {program}",
                    StandingReach.PROGRAM,
                    program,
                    None,
                    NOW,
                )[0]
                for program in (PROGRAM_RIG_ID, SECOND, AWAY)
            ]
        context = rig.gather({})

    assert isinstance(context, PauseContext)
    reached = [
        passage.source
        for passage in context.passages.passages
        if passage.kind is PassageKind.STANDING_ANSWER
    ]
    assert reached == [f"standing:{given[0]}", f"standing:{given[1]}"]


def test_the_size_check_of_reach_all_measures_a_shared_member_once(
    store: Store, monkeypatch: pytest.MonkeyPatch
) -> None:
    measured: list[str] = []
    real = standing_fit.standing_reaching

    def recording(transaction: Transaction, member_id: str) -> Any:
        measured.append(member_id)
        return real(transaction, member_id)

    monkeypatch.setattr(standing_fit, "standing_reaching", recording)
    with store.write() as transaction:
        standing_fit.overflow(transaction, StandingReach.ALL, None, None, 1_000)

    assert sorted(measured) == sorted((SENDER, RECIPIENT, THIRD))
