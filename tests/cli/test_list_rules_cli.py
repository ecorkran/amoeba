"""``amoeba list rules`` from a joined machine (slice 385, D1)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime
from typing import Any, cast

import pytest
from hub_fixture import FIRST, SECOND, ClientHome, FixtureHub, two_machine_hub
from operations.rules_rows_support import files_read
from report_hold import store_rules_text
from store.seed import insert_checkout, insert_member, insert_program

from amoeba.cli.exit_codes import EXIT_OK, EXIT_REJECTED, EXIT_USAGE
from amoeba.hub.store_open import open_hub_store_for_reading
from amoeba.operations.list_rules import rules_view
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.rules_document import RulesDocument
from amoeba.operations.served import result_document
from amoeba.store.store import Store

NOW = datetime(2026, 11, 10, 12, 0, tzinfo=UTC)
PROGRAM = "zoo"
MEMBER = "member-ape"


@pytest.fixture(scope="module")
def hub(tmp_path_factory: pytest.TempPathFactory) -> Iterator[FixtureHub]:
    with two_machine_hub(tmp_path_factory.mktemp("list-rules")) as serving:
        serving.stop()
        serving.seed(_register, FIRST)
        serving.seed(_check_out, SECOND)
        serving.start()
        yield serving


@pytest.fixture
def beta(hub: FixtureHub) -> ClientHome:
    return hub.clients[SECOND]


def _register(store: Store) -> None:
    """A member with a checkout on ``alpha``, which has reported it."""
    with store.write() as transaction:
        insert_program(
            transaction,
            program_id=PROGRAM,
            concept_member=None,
            concept_path=None,
            registered_at=NOW,
            updated_at=NOW,
        )
        insert_member(
            transaction,
            project_id=MEMBER,
            program_id=PROGRAM,
            rules_paths=("CLAUDE.md",),
            authorize_allow=(),
            authorize_deny=(),
            registered_at=NOW,
            updated_at=NOW,
            name="ape",
        )
    _check_out(store)
    with store.read() as transaction:
        (checkout_id,) = transaction.execute(
            "SELECT checkout_id FROM checkouts"
        ).fetchone() or (None,)
    assert isinstance(checkout_id, int)
    read = files_read(checkout_id, "CLAUDE.md", "rules/style.md")
    document = RulesDocument(checkouts=(read,)).model_dump_json()
    store_rules_text(store, document, NOW)


def _check_out(store: Store) -> None:
    with store.write() as transaction:
        insert_checkout(
            transaction, member_id=MEMBER, cf_project_id="cf-ape", path="/ape", now=NOW
        )


def _document(client: ClientHome, *words: str) -> dict[str, Any]:
    done = client.run("list", *words, "-j")
    assert done.code == EXIT_OK, done.err
    return cast("dict[str, Any]", done.json)


def test_the_document_from_beta_is_the_one_read_in_process(
    hub: FixtureHub, beta: ClientHome
) -> None:
    listed = _document(beta, "rules")

    with open_hub_store_for_reading(hub.layout) as store:
        assert listed == result_document(rules_view(store, program=None))
    assert [(row["machine"], row["state"]) for row in listed["rules"]] == [
        (FIRST, "listed"),
        (SECOND, "not_reported"),
    ]


def test_the_singular_and_the_program_give_the_same(beta: ClientHome) -> None:
    listed = _document(beta, "rules")

    assert _document(beta, "rule") == listed
    assert _document(beta, "rules", "--program", PROGRAM) == listed


def test_the_text_has_every_file(beta: ClientHome) -> None:
    done = beta.run("list", "rules")

    assert done.code == EXIT_OK, done.err
    assert done.out.startswith("Rules files: every program\n")
    for words in ("CLAUDE.md", "rules/style.md", "not reported yet"):
        assert words in done.out


def test_an_unknown_program_is_rejected(beta: ClientHome) -> None:
    done = beta.run("list", "rules", "--program", "typo", "-j")

    assert done.code == EXIT_REJECTED
    document = cast("dict[str, Any]", done.json)
    assert document["rejection"] == RejectCode.UNKNOWN_PROGRAM


@pytest.mark.parametrize("subject", ["rules", "rule"])
def test_all_is_a_usage_error(beta: ClientHome, subject: str) -> None:
    done = beta.run("list", subject, "--all")

    assert done.code == EXIT_USAGE
    assert "--all does not apply" in done.err
