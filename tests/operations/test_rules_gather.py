"""Which rules files a machine reports: those an answering run reads (slice 385, D2)."""

from __future__ import annotations

from pathlib import Path

from committed_files.rules_reads_support import build_repo
from committed_files.sources_repo import build_sources_repo
from git_repo import commit_file, head_of, make_branch, switch

from amoeba.committed_files.source_reads import (
    CommittedSources,
    SliceRef,
    read_committed_sources,
)
from amoeba.config.setting_types import RulesChoice
from amoeba.operations.pause_context import READ_TIMEOUT_SECONDS
from amoeba.store.answer_values import PassageKind
from operations.rules_gather_support import (
    MAX_CHARS,
    MachineRun,
    asked,
    gathered_one,
    paths,
)

#: The slice of the fixture repo's plan files.
SLICE = SliceRef(slice_index=132, initiative_index=120)


def test_the_files_are_those_an_answering_run_reads(tmp_path: Path) -> None:
    repo = build_sources_repo(tmp_path / "repo").path
    commit_file(repo, "RULES.md", "# Rules\n\n@docs/style.md\n", "rules")
    commit_file(repo, "docs/style.md", "# Style\n\n@names.md\n", "style")
    commit_file(repo, "docs/names.md", "# Names\n", "names")
    entries = (
        "RULES.md",
        "CLAUDE.md",
        "project-documents/ai-project-guide/project-guides/rules/*.md",
    )
    run = MachineRun()

    answering = read_committed_sources(
        repo,
        "main",
        SLICE,
        RulesChoice(entries=entries, optional=False),
        MAX_CHARS,
        run,
        READ_TIMEOUT_SECONDS,
    )
    reported = gathered_one(asked(repo, *entries), run)

    assert isinstance(answering, CommittedSources), answering
    kinds = {file.kind for file in answering.files}
    assert kinds == {PassageKind.RULE, PassageKind.PLAN}
    rules = [file for file in answering.files if file.kind is PassageKind.RULE]
    assert len(rules) == 6
    assert [(f.path, f.chars, f.changed_at) for f in reported.files] == [
        (file.path, len(file.text), file.date.isoformat()) for file in rules
    ]
    assert (reported.target, reported.commit) == ("main", answering.commit)


def test_imports_are_listed_in_the_order_they_are_read(tmp_path: Path) -> None:
    repo = build_repo(
        tmp_path / "repo",
        {
            "CLAUDE.md": "# One\n\n@rules/two.md\n",
            "rules/two.md": "# Two\n\n@three.md\n",
            "rules/three.md": "# Three\n",
        },
    )

    found = gathered_one(asked(repo, "CLAUDE.md"))

    assert paths(found) == ["CLAUDE.md", "rules/two.md", "rules/three.md"]


def test_a_file_an_entry_names_and_another_imports_is_listed_once(
    tmp_path: Path,
) -> None:
    repo = build_repo(
        tmp_path / "repo",
        {"CLAUDE.md": "# One\n\n@style.md\n", "style.md": "# Style\n"},
    )

    found = gathered_one(asked(repo, "CLAUDE.md", "style.md"))

    assert paths(found) == ["CLAUDE.md", "style.md"]


def test_a_wildcard_lists_each_file_it_matches(tmp_path: Path) -> None:
    repo = build_repo(
        tmp_path / "repo",
        {"rules/a.md": "# A\n", "rules/b.md": "# B\n", "rules/c.txt": "c\n"},
    )

    assert paths(gathered_one(asked(repo, "rules/*.md"))) == [
        "rules/a.md",
        "rules/b.md",
    ]


def test_a_repeated_text_is_listed_twice_each_with_its_whole_size(
    tmp_path: Path,
) -> None:
    text = "# Rules\n\nThe same in both.\n"
    repo = build_repo(tmp_path / "repo", {"CLAUDE.md": text, "AGENTS.md": text})

    found = gathered_one(asked(repo, "CLAUDE.md", "AGENTS.md", optional=True))

    assert [(file.path, file.chars) for file in found.files] == [
        ("CLAUDE.md", len(text)),
        ("AGENTS.md", len(text)),
    ]


def test_an_edit_that_is_not_on_the_target_changes_nothing(tmp_path: Path) -> None:
    repo = build_repo(tmp_path / "repo", {"CLAUDE.md": "# Rules\n"})
    before = gathered_one(asked(repo, "CLAUDE.md"))

    (repo / "CLAUDE.md").write_text("# Rules\n\nNot committed.\n")
    assert gathered_one(asked(repo, "CLAUDE.md")) == before

    make_branch(repo, "work")
    commit_file(repo, "CLAUDE.md", "# Rules\n\nOn a branch.\n", "edit")
    assert gathered_one(asked(repo, "CLAUDE.md")) == before
    assert before.files[0].changed_at == "2026-02-01T10:00:00+00:00"


def test_an_integration_branch_is_what_is_read_and_named(tmp_path: Path) -> None:
    repo = build_repo(tmp_path / "repo", {"CLAUDE.md": "# Rules\n"})
    make_branch(repo, "dev/erik")
    text = "# Rules\n\nOn the integration branch.\n"
    head = commit_file(repo, "CLAUDE.md", text, "edit")
    switch(repo, "main")
    assert head_of(repo) != head

    found = gathered_one(asked(repo, "CLAUDE.md"), MachineRun("dev/erik"))

    assert (found.target, found.commit) == ("dev/erik", head)
    assert [file.chars for file in found.files] == [len(text)]


def test_a_member_that_reads_no_rules_has_neither_files_nor_a_reason(
    tmp_path: Path,
) -> None:
    repo = build_repo(tmp_path / "repo", {"CLAUDE.md": "# Rules\n"})

    found = gathered_one(asked(repo))

    assert (found.files, found.problem) == ((), None)
