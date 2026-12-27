"""What the page reads of how Amoeba is set up, beside the CLI (slice 385)."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from hub_fixture import FIRST, SECOND, FixtureHub, two_machine_hub
from operations.rules_rows_support import files_read
from report_hold import store_rules_text
from store.question_support import NOW
from store.seed import insert_checkout, insert_member, insert_program

from amoeba.operations.rules_document import RulesDocument
from amoeba.store.store import Store
from hub.view_joined_support import cli_document, page_read, sign_in_with

MEMBER = "member-ape"
WAKE_COMMANDS = ("alpha-wake", "beta-wake")
RULES = {"subject": "rules"}
STANDING = {"subject": "standing"}


@pytest.fixture(scope="module")
def hub(tmp_path_factory: pytest.TempPathFactory) -> Iterator[FixtureHub]:
    with two_machine_hub(tmp_path_factory.mktemp("view-known")) as serving:
        serving.stop()
        serving.seed(_register, FIRST)
        serving.seed(_check_out_on_beta, SECOND)
        serving.start()
        yield serving


@pytest.fixture(scope="module")
def signed_in(hub: FixtureHub) -> tuple[str, str]:
    """The hub's address and the cookie's value."""
    return sign_in_with(hub, hub.clients[FIRST].run("view", "--no-open").out)


def _register(store: Store) -> None:
    """A program with a member, one with none, and what ``alpha`` read for it."""
    with store.write() as transaction:
        for program in ("empty", "zoo"):
            insert_program(
                transaction,
                program_id=program,
                concept_member=None,
                concept_path=None,
                registered_at=NOW,
                updated_at=NOW,
            )
        insert_member(
            transaction,
            project_id=MEMBER,
            program_id="zoo",
            rules_paths=("CLAUDE.md",),
            authorize_allow=(),
            authorize_deny=(),
            registered_at=NOW,
            updated_at=NOW,
            name="ape",
        )
    checkout_id = _check_out(store, WAKE_COMMANDS[0])
    read = files_read(checkout_id, "CLAUDE.md", "rules/style.md")
    store_rules_text(store, RulesDocument(checkouts=(read,)).model_dump_json(), NOW)


def _check_out_on_beta(store: Store) -> None:
    _check_out(store, WAKE_COMMANDS[1])


def _check_out(store: Store, wake_command: str) -> int:
    with store.write() as transaction:
        insert_checkout(
            transaction,
            member_id=MEMBER,
            cf_project_id="cf-ape",
            path="/ape",
            wake_command=wake_command,
            now=NOW,
        )
        (checkout_id,) = transaction.execute(
            "SELECT max(checkout_id) FROM checkouts"
        ).fetchone()
    assert isinstance(checkout_id, int)
    return checkout_id


def test_the_page_reads_the_document_of_list_rules(
    hub: FixtureHub, signed_in: tuple[str, str]
) -> None:
    listed = cli_document(hub.clients[FIRST], "list", "rules")

    assert page_read(hub, *signed_in, RULES) == listed
    assert [row["state"] for row in listed["rules"]] == ["listed", "not_reported"]


def test_all_adds_the_program_with_no_members(
    hub: FixtureHub, signed_in: tuple[str, str]
) -> None:
    alpha = hub.clients[FIRST]
    every = page_read(hub, *signed_in, {"subject": "programs", "all": True})
    filled = page_read(hub, *signed_in, {"subject": "programs"})

    assert every == cli_document(alpha, "list", "programs", "--all")
    assert [row["program"] for row in every["programs"]] == ["empty", "zoo"]
    assert [row["program"] for row in filled["programs"]] == ["zoo"]


def test_the_page_lists_the_members_without_their_wake_commands(
    hub: FixtureHub, signed_in: tuple[str, str]
) -> None:
    listed = page_read(hub, *signed_in, {"subject": "members"})
    of_alpha = cli_document(hub.clients[FIRST], "list", "members")

    (member,) = listed["members"]
    assert [checkout["machine"] for checkout in member["checkouts"]] == [FIRST, SECOND]
    for command in WAKE_COMMANDS:
        assert command in str(of_alpha)
        assert command not in str(listed)


def test_a_standing_answer_is_in_the_next_read_and_out_of_it_once_withdrawn(
    hub: FixtureHub, signed_in: tuple[str, str]
) -> None:
    alpha = hub.clients[FIRST]
    assert page_read(hub, *signed_in, STANDING) == {"standing": []}

    words = "Prefer the smaller change"
    cli_document(alpha, "standing", "--text", words, "--member", "ape")
    given = page_read(hub, *signed_in, STANDING)["standing"]
    number = str(given[0]["standing_id"])
    cli_document(alpha, "withdraw", number, "--reason", "test")

    assert [(row["text"], row["member_name"]) for row in given] == [(words, "ape")]
    assert page_read(hub, *signed_in, STANDING) == {"standing": []}
