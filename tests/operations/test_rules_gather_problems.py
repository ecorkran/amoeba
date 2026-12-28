"""Why a checkout's rules files could not be listed (slice 385, D2)."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

import pytest
from committed_files.rules_reads_support import DEFAULT_ENTRIES, build_repo
from git_repo import git

from amoeba.operations.rules_document import CheckoutRules, RulesCheckout
from amoeba.operations.rules_gather import RULES_READ_SECONDS, gather_rules
from operations.rules_gather_support import (
    MAX_CHARS,
    MachineRun,
    asked,
    gathered,
    gathered_one,
    paths,
)

RAN_OUT = "the 60 seconds for all checkouts ran out"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return build_repo(tmp_path / "repo", {"CLAUDE.md": "# Rules\n"})


def _reason(checkout: CheckoutRules) -> str:
    assert checkout.problem is not None
    assert (checkout.commit, checkout.files) == (None, ())
    return checkout.problem


def test_a_missing_import_is_named_with_the_file_it_is_in(tmp_path: Path) -> None:
    repo = build_repo(tmp_path / "repo", {"RULES.md": "# Rules\n\n@style.md\n"})

    found = gathered_one(asked(repo, "RULES.md"))

    assert _reason(found) == "import @style.md in RULES.md matches no file"
    assert found.target == "main"


def test_rules_over_the_hubs_limit_give_an_answering_runs_reason(
    tmp_path: Path,
) -> None:
    repo = build_repo(tmp_path / "repo", {"CLAUDE.md": "# Rules\n" + "x" * 50})

    reason = _reason(gathered_one(asked(repo, "CLAUDE.md"), max_chars=20))

    assert reason == ("rules and plan text is at least 58 characters; the limit is 20")


def test_no_default_file_names_the_entries_tried(tmp_path: Path) -> None:
    repo = build_repo(tmp_path / "repo", {"README.md": "read me\n"})

    found = gathered_one(asked(repo, *DEFAULT_ENTRIES, optional=True))

    assert _reason(found) == "no rules file found; tried: CLAUDE.md, AGENTS.md"


def test_a_directory_that_is_gone_leaves_the_other_checkouts(
    tmp_path: Path, repo: Path
) -> None:
    def run(argv: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        if argv[0] == "cf" and not Path(options["cwd"]).is_dir():
            raise FileNotFoundError(2, "No such file or directory", options["cwd"])
        return MachineRun()(argv, **options)

    gone, here = gathered(
        asked(tmp_path / "gone", "CLAUDE.md"),
        asked(repo, "CLAUDE.md", checkout_id=2),
        run=run,
    ).checkouts

    assert str(tmp_path / "gone") in _reason(gone)
    assert paths(here) == ["CLAUDE.md"]


def test_a_repo_with_no_commit_and_one_without_its_target_say_so(
    tmp_path: Path, repo: Path
) -> None:
    empty = tmp_path / "empty"
    empty.mkdir()
    git(empty, "init", "-q", "-b", "main")

    assert "main" in _reason(gathered_one(asked(empty, "CLAUDE.md")))
    missing = gathered_one(asked(repo, "CLAUDE.md"), MachineRun("dev/none"))
    assert "dev/none" in _reason(missing)


def test_a_name_that_is_not_utf_8_and_a_bad_branch_leave_the_other_checkouts(
    tmp_path: Path, repo: Path
) -> None:
    latin = build_repo(tmp_path / "latin", {"CLAUDE.md": "# Rules\n"})
    blob = git(latin, "rev-parse", "HEAD:CLAUDE.md").stdout.strip()
    # Only in the index: a macOS disk refuses the name, a repo from Linux can hold it.
    git(latin, "update-index", "--add", "--cacheinfo", f"100644,{blob},caf\udce9.md")
    git(latin, "commit", "-q", "-m", "add a Latin-1 name")
    optioned = build_repo(tmp_path / "optioned", {"CLAUDE.md": "# Rules\n"})

    def run(argv: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        branch = "--all" if options["cwd"] == optioned else ""
        return MachineRun(branch)(argv, **options)

    undecodable, bad_branch, here = gathered(
        asked(latin, "CLAUDE.md"),
        asked(optioned, "CLAUDE.md", checkout_id=2),
        asked(repo, "CLAUDE.md", checkout_id=3),
        run=run,
    ).checkouts

    assert "`git show " in _reason(undecodable)
    assert "not UTF-8" in _reason(undecodable)
    assert "'--all'" in _reason(bad_branch)
    assert paths(here) == ["CLAUDE.md"]


@pytest.mark.parametrize(
    ("text", "branch", "named"),
    [
        ("# Rules\n\n@d\0x/style.md\n", "", "import @d\0x/style.md in CLAUDE.md"),
        ("# Rules\n", "a\0b", r"'a\x00b'"),
        ("# Rules\n", "\ud800", r"'\ud800'"),
    ],
    ids=["import with a NUL", "branch with a NUL", "branch with a lone surrogate"],
)
def test_a_value_no_command_can_take_leaves_the_other_checkouts(
    text: str, branch: str, named: str, tmp_path: Path, repo: Path
) -> None:
    bad = build_repo(tmp_path / "bad", {"CLAUDE.md": text})

    def run(argv: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        return MachineRun(branch if options["cwd"] == bad else "")(argv, **options)

    refused, here = gathered(
        asked(bad, "CLAUDE.md"), asked(repo, "CLAUDE.md", checkout_id=2), run=run
    ).checkouts

    assert named in _reason(refused)
    assert paths(here) == ["CLAUDE.md"]


class _Hanging:
    """A machine where one command hangs until its timeout, on a fake clock."""

    def __init__(self, command: str) -> None:
        self.command = command
        self.now = 1000.0
        self.started_at: list[float] = []
        self._run = MachineRun()

    def monotonic(self) -> float:
        return self.now

    def __call__(
        self, argv: list[str], *, timeout: float, **options: Any
    ) -> subprocess.CompletedProcess[str]:
        self.started_at.append(self.now)
        if argv[0] == self.command:
            self.now += timeout
            raise subprocess.TimeoutExpired(argv, timeout)
        return self._run(argv, timeout=timeout, **options)


@pytest.mark.parametrize("command", ["cf", "git"])
def test_a_hang_ends_the_reading_at_the_limit(command: str, repo: Path) -> None:
    hanging = _Hanging(command)
    checkouts: list[RulesCheckout] = [
        asked(repo, "CLAUDE.md", checkout_id=number) for number in range(1, 6)
    ]
    began = hanging.now

    def slow_first(argv: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        if not hanging.started_at:
            hanging.now += 10.0  # So the second checkout has 20 seconds, not 30.
        return hanging(argv, **options)

    found = gather_rules(checkouts, MAX_CHARS, slow_first, hanging.monotonic).checkouts

    one, two, *rest = (_reason(checkout) for checkout in found)
    assert one.startswith(f"`{command} ") and "timed out" in one
    assert two.startswith(f"{RAN_OUT}: `{command} ") and "timed out" in two
    assert rest == [f"not read: {RAN_OUT}"] * 3
    assert hanging.now - began == RULES_READ_SECONDS
    assert max(hanging.started_at) < began + RULES_READ_SECONDS


def test_the_time_ending_between_two_calls_is_a_reason_too(repo: Path) -> None:
    now = [0.0]
    machine = MachineRun()

    def run(argv: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        now[0] += RULES_READ_SECONDS
        return machine(argv, **options)

    first, second = gather_rules(
        [asked(repo, "CLAUDE.md"), asked(repo, "CLAUDE.md", checkout_id=2)],
        MAX_CHARS,
        run,
        lambda: now[0],
    ).checkouts

    assert _reason(first).startswith(f"{RAN_OUT}: `git log ")
    assert _reason(second) == f"not read: {RAN_OUT}"
    assert [call[0] for call in machine.calls] == ["cf"]


def test_a_long_reason_is_cut(repo: Path) -> None:
    def run(argv: list[str], **_options: Any) -> subprocess.CompletedProcess[str]:
        raise OSError("x" * 100_000)

    assert len(_reason(gathered_one(asked(repo, "CLAUDE.md"), run))) < 10_000
