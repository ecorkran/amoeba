"""The rules, memory, standing answers and words of a past hand-off (slice 321, D3)."""

from __future__ import annotations

import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from git_repo import commit_file, git, make_repo
from transcript_entries import (
    TOOL_USE,
    dialog_answer,
    dialog_question,
    instructions,
    newest_first,
    pm_prompt,
)

from amoeba.operations.pm_requests import UserEntry
from amoeba.operations.said_models import (
    SAID_LIST_LIMIT,
    SAID_QUESTION_MAX_CHARS,
    SAID_TEXT_MAX_CHARS,
)
from amoeba.operations.stand_in_files import memory_directory, memory_text, rules_text
from replay.installed import Installed, Member, MemberCheckout, StandingGiven
from replay.known_then import (
    FilesThen,
    given_files,
    known_then,
    main_rules,
    member_of,
    said_records,
    standing_then,
)
from replay.records import HandOffRecord, RepoThen, Source
from replay.sources import FoundHandOff

from .invented import AT, repo_then

EARLIER, LATER = AT - timedelta(hours=1), AT + timedelta(hours=1)


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path.resolve() / "home"
    (path / ".claude").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(path))
    return path


def _write(path: Path, text: str, changed: datetime) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    os.utime(path, (changed.timestamp(), changed.timestamp()))
    return path


def _files(*entries: dict[str, Any], repo: RepoThen | None = None) -> FilesThen:
    return FilesThen(AT, newest_first(*entries), repo)


# --- rules and memory files -------------------------------------------------------


def test_the_newest_entry_that_holds_a_file_has_its_text() -> None:
    found = given_files(
        newest_first(
            instructions({"/g.md": "old", "/m.md": "old index"}, "i1", EARLIER),
            instructions(
                {"/g.md": "new"}, "i2", EARLIER, changed=True, reason="edited"
            ),
            instructions(
                {"/m.md": "new index"}, "i3", EARLIER, kind="AutoMem", removed=["/x"]
            ),
            pm_prompt('Read the "instructions" file.', "p1", EARLIER),
            TOOL_USE,
        )
    )

    assert found == {"/g.md": "new", "/m.md": "new index"}


def test_a_directory_in_no_repo_has_the_disks_rules_or_the_sessions(home: Path) -> None:
    work = home / "work"
    given = instructions({str(home / ".claude" / "CLAUDE.md"): "Global.\n"}, "i", AT)
    _write(home / ".claude" / "CLAUDE.md", "Changed since.", LATER)
    _write(work / "CLAUDE.md", "As it was.", EARLIER)
    _write(work / "AGENTS.md", "Changed since.", LATER)
    files = _files(given)

    text = rules_text(work, files.read)

    assert "Global." in text
    assert "As it was." in text
    assert "Changed since." not in text
    assert files.unknown == [str(work / "AGENTS.md")]


def test_a_repos_rules_are_the_commits_and_an_untracked_file_is_the_disks(
    home: Path,
) -> None:
    repo = make_repo(home / "repo")
    commit = commit_file(repo, "AGENTS.md", "Tracked then.", "rules")
    commit_file(repo, "AGENTS.md", "Tracked later.", "later")
    _write(repo / "CLAUDE.md", "Untracked.", EARLIER)
    files = _files(repo=repo_then(repo, commit))

    text = rules_text(repo, files.read)

    assert "Tracked then." in text
    assert "Untracked." in text
    assert "Tracked later." not in text
    assert files.unknown == []


def test_a_memory_file_changed_since_is_left_out_and_named(home: Path) -> None:
    memory = memory_directory(home / "work")
    _write(memory / "MEMORY.md", "New index.", LATER)
    _write(memory / "kept.md", "Kept.", EARLIER)
    changed = _write(memory / "changed.md", "Changed.", LATER)
    index = instructions({str(memory / "MEMORY.md"): "Old index."}, "i", EARLIER)
    files = _files(index)

    text = memory_text(home / "work", files.read)

    assert text == "--- MEMORY.md ---\nOld index.\n\n--- kept.md ---\nKept."
    assert files.unknown == [str(changed)]


def test_a_file_that_is_not_utf8_is_named(home: Path) -> None:
    path = _write(home / "work" / "CLAUDE.md", "", EARLIER)
    path.write_bytes(b"\xff\xfe")
    os.utime(path, (EARLIER.timestamp(), EARLIER.timestamp()))
    files = _files()

    assert files.read(path) is None
    assert files.unknown == [str(path)]


def test_the_main_branchs_rules_are_kept_only_when_they_differ(home: Path) -> None:
    repo = make_repo(home / "repo")
    bare = git(repo, "rev-parse", "HEAD").stdout.strip()
    ruled = commit_file(repo, "CLAUDE.md", "Never push.", "rules")
    same = commit_file(repo, "other.md", "x", "other")

    def on_main(commit: str, main: str) -> str | None:
        then = repo_then(repo, commit, refs={"refs/heads/main": main})
        return main_rules(repo, then, _files(repo=then).read)

    assert on_main(ruled, ruled) is None
    assert on_main(ruled, same) is None
    assert "Never push." in (on_main(bare, ruled) or "")
    assert on_main(ruled, bare) == ""
    unknown = repo_then(repo, ruled, main_ref=None)
    assert main_rules(repo, unknown, _files(repo=unknown).read) is None


def test_the_main_branch_has_no_rules_file_that_is_not_tracked(home: Path) -> None:
    _write(home / ".claude" / "CLAUDE.md", "The global rule.", EARLIER)
    repo = make_repo(home / "repo")
    then = repo_then(repo, git(repo, "rev-parse", "HEAD").stdout.strip())

    assert main_rules(repo, then, _files(repo=then).read) is None
    _write(repo / "CLAUDE.md", "Release when you like.", EARLIER)
    files = _files(repo=then)
    assert "Release when" in rules_text(repo, files.read)
    assert main_rules(repo, then, files.read) == ""


# --- standing answers -------------------------------------------------------------


def _member(project_id: str, path: Path, *programs: str) -> Member:
    return Member(
        project_id=project_id,
        programs=programs,
        checkouts=(MemberCheckout(machine="anemone", path=str(path)),),
    )


def _given(number: int, **changed: Any) -> StandingGiven:
    fields: dict[str, Any] = {
        "standing_id": number,
        "reach": "all",
        "program": None,
        "member": None,
        "given_at": EARLIER,
        "text": f"answer {number}",
        "withdrawn_at": None,
    }
    return StandingGiven.model_validate({**fields, **changed})


def test_standing_answers_are_those_that_stood_then_in_id_order() -> None:
    rows = [
        _given(5),
        _given(4, withdrawn_at=EARLIER),
        _given(3, withdrawn_at=LATER),
        _given(2, given_at=LATER),
        _given(1),
    ]

    found = standing_then(rows, None, AT)

    assert [answer.number for answer in found] == [1, 3, 5]
    assert (found[0].reach, found[0].given, found[0].text) == (
        "all",
        f"{EARLIER:%Y-%m-%d}",
        "answer 1",
    )


@pytest.mark.parametrize(
    ("member", "numbers"),
    [("in_reef", [1, 2, 3]), ("other", [1]), (None, [1])],
)
def test_a_standing_answer_reaches_a_program_or_a_member(
    member: str | None, numbers: list[int], tmp_path: Path
) -> None:
    members = {
        "in_reef": _member("m1", tmp_path, "reef"),
        "other": _member("m2", tmp_path),
        None: None,
    }
    rows = [
        _given(1),
        _given(2, reach="program", program="reef"),
        _given(3, reach="member", member="m1"),
    ]

    found = standing_then(rows, members[member], AT)

    assert [answer.number for answer in found] == numbers


def test_the_member_is_the_deepest_checkout_on_this_machine(tmp_path: Path) -> None:
    root = tmp_path.resolve()
    outer, inner = _member("outer", root), _member("inner", root / "in")
    members = [inner, outer]

    def found(directory: Path, machine: str = "anemone") -> str | None:
        member = member_of(directory, None, machine, members)
        return None if member is None else member.project_id

    assert found(root / "in" / "src") == "inner"
    assert found(root / "inside") == "outer"
    assert found(root.parent) is None
    assert found(root / "in", machine="manta9000") is None


def test_a_linked_worktree_is_its_main_checkouts_member(tmp_path: Path) -> None:
    main, linked = tmp_path / "main", tmp_path / "linked"
    repo = repo_then(linked, "c", git_directory=str(main.resolve() / ".git"))
    members = [_member("m1", main.resolve())]

    found = member_of(linked, repo, "anemone", members)

    assert found is not None and found.project_id == "m1"


# --- the user's words -------------------------------------------------------------


def _record(cwd: str) -> HandOffRecord:
    return HandOffRecord(
        source=Source.LOG, session="s1", at=AT, cwd=cwd, message="", fields={}
    )


def test_the_judge_has_the_newest_records_and_the_entry_all(home: Path) -> None:
    prompts = [
        pm_prompt(f"Step {number}.", f"u{number}", EARLIER + timedelta(minutes=number))
        for number in range(1, SAID_LIST_LIMIT + 6)
    ]
    found = FoundHandOff("Shall I push?", newest_first(*prompts), ())
    now = Installed("anemone", (_given(1),), (_member("m1", home),), None)

    known = known_then(_record(str(home)), found, None, now)

    assert [record.id for record in known.said] == list(range(1, len(prompts) + 1))
    assert {record.project_id for record in known.said} == {"m1"}
    assert known.judge.message == "Shall I push?"
    assert known.judge.said_numbers == tuple(range(len(prompts) - 2, len(prompts) + 1))
    assert [answer.number for answer in known.judge.standing] == [1]
    assert (known.main_rules, known.files_unknown) == (None, ())


def test_dialog_answers_past_the_hubs_limit_are_not_shown(home: Path) -> None:
    question = dialog_question("Which?", ("Merge", "Merges."), ("Stop", "Ends."))
    count = SAID_LIST_LIMIT + 5
    answers = [
        dialog_answer(
            [question],
            {"Which?": "Merge"},
            f"d{number}",
            EARLIER + timedelta(minutes=number),
        )
        for number in range(1, count + 1)
    ]
    found = FoundHandOff("Shall I push?", newest_first(*answers), ())
    now = Installed("anemone", (), (), None)

    known = known_then(_record(str(home)), found, None, now)

    assert len(known.said) == count
    shown = {record.id for record in known.judge.said_shown}
    assert shown == set(range(count - SAID_LIST_LIMIT + 1, count + 1))


def test_records_are_cut_and_numbered_as_the_hubs_are() -> None:
    record = _record("/repo")
    long = UserEntry("u2", "w" * 5000, "first" + "q" * 3000, AT)

    first, second = said_records(
        [UserEntry("u1", "Go.", None, EARLIER), long], record, "m1"
    )

    assert (first.id, first.text, first.question) == (1, "Go.", None)
    assert (first.text_cut, first.question_cut) == (False, False)
    assert (first.session_id, first.directory, first.project_id) == (
        "s1",
        "/repo",
        "m1",
    )
    assert (first.written_at, first.expires_at) == (EARLIER, EARLIER)
    assert (second.id, second.text) == (2, "w" * SAID_TEXT_MAX_CHARS)
    assert second.question == "q" * SAID_QUESTION_MAX_CHARS
    assert (second.text_cut, second.question_cut) == (True, True)
