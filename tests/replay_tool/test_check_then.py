"""What the check is shown of a past hand-off (slice 323, D9)."""

from __future__ import annotations

from pathlib import Path

import pytest
from git_repo import commit_file, git, make_repo

from amoeba.operations.said_models import SAID_LIST_LIMIT
from replay.check_then import check_then
from replay.records import Entry, HandOffRecord

from .invented import entry, repo_then, said

RULE = "Push main after a reviewed merge.\n"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = make_repo(tmp_path.resolve() / "parser")
    (root / "src").mkdir()
    commit_file(root, "CLAUDE.md", RULE, "Add the rule")
    return root


def _commit(repo: Path) -> str:
    return git(repo, "rev-parse", "main").stdout.strip()


def _of(repo: Path, commit: str, directory: str = "") -> Entry:
    record: HandOffRecord = entry().record
    place = record.model_copy(update={"cwd": str(repo / directory)})
    return entry(record=place, repo=repo_then(repo, commit))


def test_the_newest_records_have_numbers_and_the_older_ones_none() -> None:
    records = tuple(
        said(number, f"Words {number}.", "What next?")
        for number in range(1, SAID_LIST_LIMIT + 3)
    )

    shown = check_then(entry(said=records))

    assert [words.number for words in shown.words] == [
        None,
        None,
        *range(3, SAID_LIST_LIMIT + 3),
    ]
    assert [words.text for words in shown.words] == [each.text for each in records]
    # Only a record holds what its words answered.
    assert [words.question for words in shown.words[:3]] == [None, None, "What next?"]
    assert shown.records == records[2:]
    assert not shown.words_left_out


@pytest.mark.parametrize("number", [1, SAID_LIST_LIMIT + 1])
def test_a_message_that_was_cut_counts_as_words_left_out(number: int) -> None:
    records = [said(each, "Words.") for each in range(1, SAID_LIST_LIMIT + 2)]
    records[number - 1] = records[number - 1].model_copy(update={"text_cut": True})

    assert check_then(entry(said=tuple(records))).words_left_out


def test_what_the_user_said_afterwards_is_not_shown() -> None:
    shown = check_then(entry())
    assert [words.text for words in shown.words] == ["Build the parser."]


@pytest.mark.parametrize("directory", ["", "src"])
def test_the_rules_are_those_of_main_then(repo: Path, directory: str) -> None:
    then = _commit(repo)
    commit_file(repo, "CLAUDE.md", "Release as you like.\n", "Change the rule")

    shown = check_then(_of(repo, then, directory))

    [rule] = shown.rules.files
    assert (rule.path, rule.text) == ("CLAUDE.md", RULE)
    assert (shown.rules.branch, shown.rules.commit) == ("main", then)
    assert shown.root == str(repo)


def test_no_rule_grants_when_it_cannot_be_read(repo: Path, tmp_path: Path) -> None:
    then = _commit(repo)
    no_main = repo_then(repo, then, main_ref=None)
    elsewhere = _of(repo, then).model_copy(
        update={"record": entry().record.model_copy(update={"cwd": str(tmp_path)})}
    )

    for given in (
        entry(),
        _of(repo, "f" * 40),
        _of(repo, then).model_copy(update={"repo": no_main}),
        elsewhere,
    ):
        rules = check_then(given).rules
        assert rules.files == ()
        assert rules.why_none
