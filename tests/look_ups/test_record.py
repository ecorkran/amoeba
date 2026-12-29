"""``amoeba_record``: the sessions, the user's words and the releases of a repo, and the
standing answers the prompt left out (slice 322, D2)."""

from __future__ import annotations

import sqlite3
import time
from collections.abc import Iterator
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from cli.stand_in_support import configure
from hub.in_process_hub import InProcessHub
from hub.join_support import code_reader
from store.activity_rows import commit_of, report_release, report_session, say
from store.activity_world import DESKTOP, NAMES, ONE, TWO, build_world, write_on
from store.message_support import send_request
from store.question_support import insert_held_row
from store.table_dump import dump_tables

from amoeba import wiring
from amoeba.config.home import state_layout
from amoeba.look_ups.models import (
    LookUpRepo,
    LookUpSources,
    NotKnown,
    NotValid,
    StandingText,
)
from amoeba.look_ups.record import RecordPart, amoeba_record
from amoeba.store.models import QuestionKey, Session
from amoeba.store.releases import add_version
from amoeba.store.sessions import upsert_session
from amoeba.store.store import Store
from amoeba.wire.times import DOOR_VERSION, TICK_BOUND_SECONDS
from amoeba.wiring_door import join
from look_ups.support import repo_at, sources_of, why_unknown

ASKED = [RecordPart.SESSIONS, RecordPart.SAID, RecordPart.RELEASES]
#: What a look-up takes of its own beside the one call, on a busy test machine.
OWN_SECONDS = 5.0


def member(name: str) -> LookUpRepo:
    """A member with no checkout on this machine: its record is there all the same."""
    return repo_at(None, NAMES[name])


@pytest.fixture
def store() -> Iterator[Store]:
    configure()
    with wiring.open_store(state_layout()) as opened:
        build_world(opened)
        yield opened


def recorded(name: str, what: RecordPart) -> object:
    return amoeba_record(sources_of(member(name)), member(name), what=what)


# --- found, and found nothing -----------------------------------------------------


def test_the_live_sessions_of_the_repo_with_their_last_report(store: Store) -> None:
    now = datetime.now(UTC)
    for number, of in (("1", ONE), ("2", TWO), ("3", ONE)):
        with store.write() as transaction:
            report_session(transaction, number * 32, of, now)
            upsert_session(
                transaction,
                Session(
                    session_id=number * 32,
                    member_id=of,
                    client="claude-code",
                    directory="/work/somewhere",
                    started_at=now,
                    heartbeat_at=now,
                    push_confirmed_at=None,
                    client_version="9.9.9",
                    door_version=DOOR_VERSION,
                ),
            )

    found = amoeba_record(
        sources_of(member(ONE)), member(ONE), what=RecordPart.SESSIONS
    )

    assert "11111111 on local, since " in found.text
    assert f"line of {'1' * 32}" in found.text
    assert "22222222" not in found.text
    assert found.fact == "2 sessions running there"
    # An agent wrote that, and a directory is a path.
    assert "line of" not in found.fact
    assert "/work" not in found.text


def test_the_newest_words_of_the_repo_and_that_there_may_be_older_ones(
    store: Store,
) -> None:
    now = datetime.now(UTC)
    later = now + timedelta(days=30)
    with store.write() as transaction:
        for minute in range(21):
            at = now - timedelta(minutes=60 - minute)
            words = f"Do number {minute}"
            say(transaction, f"e-{minute}", at, words=words, expires_at=later)
    with write_on(store, DESKTOP) as transaction:
        say(transaction, "elsewhere", now, words="Of another repo", expires_at=later)

    of = member(ONE)
    found = amoeba_record(sources_of(of), of, what=RecordPart.SAID)

    lines = found.text.splitlines()
    assert lines[0].endswith(": Do number 20")
    assert lines[19].endswith(": Do number 1")
    assert lines[20:] == ["There may be older ones, which are not listed."]
    assert "Of another repo" not in found.text
    assert found.fact.startswith("the user last wrote there on ")
    assert not found.cut


def test_words_that_the_record_shortens_are_cut(store: Store) -> None:
    now = datetime.now(UTC)
    with store.write() as transaction:
        say(transaction, "long", now, words="a" * 500, expires_at=now + timedelta(1))

    of = member(ONE)
    found = amoeba_record(sources_of(of), of, what=RecordPart.SAID)

    assert found.cut


def test_the_releases_each_once_also_when_the_version_came_later(store: Store) -> None:
    now = datetime.now(UTC)
    with store.write() as transaction:
        report_release(transaction, ONE, 1, now - timedelta(hours=3), version="v1.0")
        report_release(transaction, ONE, 2, now - timedelta(hours=2))
        add_version(
            transaction, ONE, commit_of(2), "v1.1", "change 2", ("cli",),
            now - timedelta(hours=1),
        )  # fmt: skip
        report_release(transaction, TWO, 3, now, version="v9")

    of = member(ONE)
    found = amoeba_record(sources_of(of), of, what=RecordPart.RELEASES)

    versions = [line.split(",")[0] for line in found.text.splitlines()]
    assert versions == ["v1.1", "v1.0"]
    assert found.fact.startswith("the newest reported is v1.1, ")


@pytest.mark.parametrize("what", ASKED)
def test_a_repo_of_which_nothing_is_kept_is_an_answer(
    store: Store, what: RecordPart
) -> None:
    of = member(ONE)
    found = amoeba_record(sources_of(of), of, what=what)

    assert found.known
    assert found.fact in ("no session is running there", "its record has none")


# --- unknown ----------------------------------------------------------------------


@pytest.mark.parametrize("what", ASKED)
def test_with_no_config_or_store_it_is_unknown_and_names_no_path(
    what: RecordPart, amoeba_home: Path
) -> None:
    if what is not RecordPart.SESSIONS:
        configure()
        layout = state_layout()
        layout.store_path.parent.mkdir(parents=True, exist_ok=True)
        layout.store_path.write_text("no database")

    with pytest.raises(NotKnown) as caught:
        recorded(ONE, what)

    assert why_unknown(caught) == "Amoeba's record could not be read"
    assert str(amoeba_home) not in str(caught.value)


def test_a_name_that_is_no_member_is_unknown(store: Store) -> None:
    of = repo_at(None, "nobody")

    with pytest.raises(NotKnown) as caught:
        amoeba_record(sources_of(of), of, what=RecordPart.RELEASES)

    assert why_unknown(caught) == "Amoeba has no such member"


@pytest.mark.parametrize("what", ASKED)
def test_with_the_hub_away_it_is_unknown_within_its_bound(
    tmp_path: Path, what: RecordPart
) -> None:
    configure()
    with InProcessHub(tmp_path / "hub") as hub:
        join(hub.address, "alpha", code_reader(hub, "alpha"), set_aside_local=False)
        address = hub.address
    started = time.monotonic()

    with pytest.raises(NotKnown) as caught:
        recorded(ONE, what)

    assert time.monotonic() - started < TICK_BOUND_SECONDS + OWN_SECONDS
    assert why_unknown(caught) == "the hub did not answer"
    assert address not in str(caught.value)


@pytest.mark.parametrize("what", ASKED)
def test_no_repo_and_a_past_one_are_unknown(what: RecordPart) -> None:
    of = member(ONE)
    for sources, repo in [(sources_of(of), None), (sources_of(of, live=False), of)]:
        with pytest.raises(NotKnown):
            amoeba_record(sources, repo, what=what)


# --- it changes nothing -----------------------------------------------------------


def _tables() -> dict[str, list[dict[str, object]]]:
    with closing(sqlite3.connect(state_layout().store_path)) as connection:
        return dump_tables(connection)


@pytest.mark.parametrize("what", ASKED)
def test_work_that_waits_for_this_machine_is_not_claimed(
    store: Store, monkeypatch: pytest.MonkeyPatch, what: RecordPart
) -> None:
    with store.write() as transaction:
        send_request(transaction, "waits", from_member=ONE, to_member=TWO)
        key = QuestionKey("held-run", "2026-11-10T11:00:00+00:00")
        insert_held_row(transaction, key, request_id="waits", member_id=ONE)
    after: list[object] = []

    def note_it(*given: object) -> None:
        after.append(given)

    monkeypatch.setattr(wiring, "after_operation", note_it)
    before = _tables()

    recorded(ONE, what)

    assert after == []
    assert _tables() == before


# --- standing answers -------------------------------------------------------------

LEFT_OUT = (
    StandingText(number=4, text="\nRelease after merge.\nOnly when CI is green."),
    StandingText(number=9, text="Never push on a Friday."),
)


@pytest.fixture(params=[True, False], ids=["live", "past"])
def with_standing(request: pytest.FixtureRequest) -> LookUpSources:
    """Sources of a session in no repo, with nobody to ask."""
    return sources_of(live=request.param).model_copy(update={"standing": LEFT_OUT})


def test_the_standing_answers_left_out_are_listed_by_their_first_lines(
    with_standing: LookUpSources,
) -> None:
    found = amoeba_record(with_standing, None, what=RecordPart.STANDING)

    assert found.text == "#4: Release after merge.\n#9: Never push on a Friday."
    assert found.fact == "2 standing answers left out of the prompt"


def test_one_is_given_in_full(with_standing: LookUpSources) -> None:
    found = amoeba_record(with_standing, None, what=RecordPart.STANDING, number=4)

    assert found.text == LEFT_OUT[0].text
    assert found.fact == "standing answer #4, in full"


def test_one_that_was_shortened_is_not_said_to_be_whole() -> None:
    short = StandingText(number=4, text="Release after", cut=True)
    sources = sources_of().model_copy(update={"standing": (short,)})

    found = amoeba_record(sources, None, what=RecordPart.STANDING, number=4)

    assert found.cut
    assert found.text == "Release after\n(The rest of it is not given.)"
    assert found.fact == "the beginning of standing answer #4"


def test_one_that_was_not_left_out_and_none_left_out_are_answers(
    with_standing: LookUpSources,
) -> None:
    other = amoeba_record(with_standing, None, what=RecordPart.STANDING, number=5)
    none = amoeba_record(sources_of(), None, what=RecordPart.STANDING)

    assert other.text == "No standing answer #5 was left out of the prompt."
    assert none.text == "Every standing answer that applies is in the prompt."


def test_a_number_with_anything_else_is_refused() -> None:
    with pytest.raises(NotValid):
        amoeba_record(sources_of(), member(ONE), what=RecordPart.SAID, number=4)
