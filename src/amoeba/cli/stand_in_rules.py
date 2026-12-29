"""The rules files and session memory the ``stand-in`` hook puts in its prompts: for the
judge as they are on the disk, and for the check as committed on the main branch."""

from __future__ import annotations

import subprocess
import time
from pathlib import Path, PurePosixPath
from typing import Final

from pydantic import ValidationError

from amoeba.committed_files.rule_dedup import RuleDeduper
from amoeba.committed_files.source_files import (
    SourceFile,
    SourcesProblem,
    SourcesProblemKind,
    file_pieces,
)
from amoeba.committed_files.source_reads import read_committed_sources
from amoeba.config.setting_types import RulesChoice
from amoeba.look_ups.models import NotKnown
from amoeba.look_ups.refs import read_refs
from amoeba.operations.check_input import MAIN_RULES_MAX_CHARS, MainRules, RuleFile
from amoeba.operations.here import git_root
from amoeba.operations.rules_gather import LimitedRun
from amoeba.operations.stand_in import StandInError
from amoeba.operations.stand_in_files import RULE_FILE_NAMES, memory_text, rules_text
from amoeba.upstream.context_forge.cli_call import CfRun

#: What all the git calls for the main branch's rules may take together.
MAIN_RULES_SECONDS: Final = 8.0

_NOT_READ: Final = "they could not be read"
#: Why there are no rules, without what git or a file said.
_WHY_NONE: Final = {
    SourcesProblemKind.MISSING: "the main branch has no rules file",
    SourcesProblemKind.TOO_LARGE: (
        f"they are longer than {MAIN_RULES_MAX_CHARS:,} characters"
    ),
    SourcesProblemKind.UNREADABLE: _NOT_READ,
}


def _on_disk(path: Path) -> str | None:
    if not path.is_file():
        return None
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        # Judging without it could miss a rule that forbids the decision.
        raise StandInError(f"{path} is not UTF-8 text") from error


def gather_rules(cwd: Path) -> str:
    """The global CLAUDE.md, then every rules file from ``cwd`` up to the home.

    Raises:
        StandInError: One of them is not UTF-8 text.
    """
    return rules_text(cwd, _on_disk)


def gather_memory(cwd: Path) -> str:
    """The session's auto-memory files for this working directory.

    Raises:
        StandInError: One of them is not UTF-8 text.
    """
    return memory_text(cwd, _on_disk)


def gather_main_rules(cwd: Path) -> MainRules:
    """The rules files of ``cwd`` and each directory above it, as committed on its
    repo's main branch, with what they import (D5). What cannot be read grants nothing,
    so a failure is no error: there is no file then."""
    root = git_root(cwd)
    if root is None:
        return MainRules.none("this session is in no git repo")
    limited = LimitedRun(
        subprocess.run,
        time.monotonic,
        MAIN_RULES_SECONDS,
        f"the {MAIN_RULES_SECONDS:g} seconds for the main branch's rules ran out",
    )
    try:
        main = read_refs(root, limited).main
    except NotKnown:
        return MainRules.none(_NOT_READ)  # as the docstring says
    if main is None:
        return MainRules.none("this repo has no main branch")
    directory = PurePosixPath(cwd.resolve().relative_to(root).as_posix())
    return rules_at(root, main.full, directory, limited, branch=main.name)


def rules_at(
    repo: Path, target: str, directory: PurePosixPath, run: CfRun, *, branch: str
) -> MainRules:
    """The rules files of ``directory``, a place from the root of ``repo``, and of each
    one above it, as they are at ``target``, a commit or a ref of ``branch``. ``repo``
    may be a checkout or a git directory."""
    entries = [
        (above / name).as_posix()
        for above in (directory, *directory.parents)
        for name in RULE_FILE_NAMES
    ]
    try:
        choice = RulesChoice(entries=tuple(entries), optional=True)
    except ValidationError:
        return MainRules.none(_NOT_READ)  # a directory's name is no valid entry
    if list(choice.entries) != entries:
        return MainRules.none(_NOT_READ)  # a name that an entry cannot hold as it is
    read = read_committed_sources(
        repo, target, None, choice, MAIN_RULES_MAX_CHARS, run, MAIN_RULES_SECONDS
    )
    if isinstance(read, SourcesProblem):
        return MainRules.none(_WHY_NONE[read.kind])
    if not read.files:
        return MainRules.none(_WHY_NONE[SourcesProblemKind.MISSING])
    deduper = RuleDeduper()
    files = tuple(_rule_file(deduper, source) for source in read.files)
    return MainRules(files, branch, read.commit)


def _rule_file(deduper: RuleDeduper, source: SourceFile) -> RuleFile:
    return RuleFile(source.path, source.text, "".join(file_pieces(deduper, source)))
