"""The reads one record of the activity list is built from (slice 384, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.activity import record_place
from amoeba.store.activity_lines import RecordPlace
from amoeba.store.activity_position import record_from_text, record_text
from amoeba.store.decisions import answers_since, decision_of
from amoeba.store.releases import release_by_seq, release_for_commit
from amoeba.store.session_reports import get_report, newest_reports
from amoeba.store.sql_activity_sources import SOURCES
from amoeba.store.standing import get_standing, list_standing, withdraw_standing
from amoeba.store.store import Store
from amoeba.store.vocabulary import KIND_OF_EVENT, ActivityKind
from store.activity_rows import commit_of
from store.activity_support import read_page, seed_every_event
from store.activity_world import GONE, ONE, at

NEVER_GIVEN = 999


@pytest.fixture
def seeded(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        seed_every_event(opened)
        yield opened


def test_a_release_is_read_by_its_number(seeded: Store) -> None:
    with seeded.read() as transaction:
        of_gone = release_for_commit(transaction, GONE, commit_of(1))
        of_one = release_for_commit(transaction, ONE, commit_of(2))
        assert of_gone is not None and of_one is not None
        assert release_by_seq(transaction, of_gone.seq) == of_gone
        assert release_by_seq(transaction, of_one.seq) == of_one
        assert release_by_seq(transaction, NEVER_GIVEN) is None


def test_a_standing_answer_is_read_by_its_id_when_withdrawn_too(seeded: Store) -> None:
    with seeded.write() as transaction:
        withdraw_standing(transaction, 2, "No longer", at(30))
        rows = list_standing(transaction, include_withdrawn=True)
        assert len(rows) == 3
        assert [get_standing(transaction, row.standing_id) for row in rows] == [*rows]
        assert get_standing(transaction, NEVER_GIVEN) is None


def test_a_report_is_read_by_its_id(seeded: Store) -> None:
    with seeded.read() as transaction:
        report = newest_reports(transaction, ["s-1"])["s-1"]
        assert get_report(transaction, report.report_id) == report
        assert get_report(transaction, NEVER_GIVEN) is None


def test_a_decision_is_read_by_its_number(seeded: Store) -> None:
    with seeded.read() as transaction:
        rows = answers_since(transaction, after_seq=0)
        assert len(rows) == 2
        assert [decision_of(transaction, row.answer.seq) for row in rows] == [*rows]
        assert decision_of(transaction, NEVER_GIVEN) is None


def test_every_record_has_its_lines_place(seeded: Store) -> None:
    lines = read_page(seeded).lines
    assert {line.kind for line in lines} == set(ActivityKind)
    with seeded.read() as transaction:
        for line in lines:
            assert record_place(transaction, line.kind, line.position.key) == (
                RecordPlace(line.member_id, line.machine, line.session_id)
            )


def test_a_place_is_the_same_by_each_source_of_a_kind() -> None:
    """So ``record_place`` may read the first."""
    of_kind = {
        kind: {
            source.columns.split(", ")[0]
            for source in SOURCES
            if KIND_OF_EVENT[source.event] is kind
        }
        for kind in ActivityKind
    }
    assert all(len(members) == 1 for members in of_kind.values())


def test_a_key_nothing_has_gives_no_place(seeded: Store) -> None:
    with seeded.read() as transaction:
        for name in ("request:none", "question:run-1@never", "said:999"):
            assert record_place(transaction, *record_from_text(name)) is None


@pytest.mark.parametrize(
    ("text", "kind", "key"),
    [
        ("request:ask-1", ActivityKind.REQUEST, "ask-1"),
        ("note:release:4f0c", ActivityKind.NOTE, "release:4f0c"),
        ("message:user:412", ActivityKind.MESSAGE, "user:412"),
        ("pm_answer:7", ActivityKind.PM_ANSWER, 7),
        (
            "question:run@1@2026-12-20T10:00:00+00:00",
            ActivityKind.QUESTION,
            ("run@1", "2026-12-20T10:00:00+00:00"),
        ),
    ],
)
def test_a_records_name_ends_its_kind_at_the_first_colon(
    text: str, kind: ActivityKind, key: str | int | tuple[str, str]
) -> None:
    assert record_from_text(text) == (kind, key)
    assert record_text(kind, key) == text


@pytest.mark.parametrize(
    "text",
    ["", "ask-1", "mail:ask-1", "request:", "said:one", "said:0", "question:run-1"],
)
def test_what_names_no_record_is_refused(text: str) -> None:
    with pytest.raises(ValueError, match="not a|the id of"):
        record_from_text(text)
