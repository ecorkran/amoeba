"""How a look-up starts a program (slice 322, D3): bounded, asking nobody, and with a
failure that says which program failed and never what it printed."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Final

from amoeba.look_ups.models import LookUpRepo, NotKnown
from amoeba.operations.here import git_root
from amoeba.upstream.git_read import GitReadFailure, GitReadResult, git_read

#: The longest that one program may run.
PROGRAM_SECONDS: Final = 10.0

#: Git writes nothing, starts no program that the repo names, and asks no password.
#: A ``-c`` option would be taken for the subcommand, so the setting is given here.
_GIT_ENVIRONMENT: Final = {
    "GIT_OPTIONAL_LOCKS": "0",
    "GIT_NO_LAZY_FETCH": "1",
    "GIT_CONFIG_COUNT": "1",
    "GIT_CONFIG_KEY_0": "core.fsmonitor",
    "GIT_CONFIG_VALUE_0": "false",
    "GIT_ASKPASS": "",
    "SSH_ASKPASS": "false",
    "SSH_ASKPASS_REQUIRE": "force",
}


def checkout(repo: LookUpRepo | None) -> Path:
    """The root of the repo's checkout, with its links followed.

    Raises:
        NotKnown: There is no such checkout on this machine.
    """
    if repo is None:
        raise NotKnown("this session is in no repo that Amoeba knows")
    if repo.place is None:
        raise NotKnown(f"there is no checkout of {repo.name} on this machine")
    place = Path(repo.place)
    if not place.is_dir():
        raise NotKnown(f"the checkout of {repo.name} on this machine is gone")
    root = git_root(place)
    if root is None:
        raise NotKnown(f"the checkout of {repo.name} is no git repo")
    return root


def git_result(root: Path, args: tuple[str, ...]) -> GitReadResult:
    """What ``git`` answered, whatever its exit code.

    Raises:
        NotKnown: It took too long, is not there, or printed no text.
    """
    answer = git_read(args, root, subprocess.run, PROGRAM_SECONDS, _GIT_ENVIRONMENT)
    if isinstance(answer, GitReadFailure):
        raise NotKnown("git gave no answer that can be read")
    return answer


def git_text(root: Path, args: tuple[str, ...]) -> str:
    """What ``git`` printed.

    Raises:
        NotKnown: It failed in any way.
    """
    answer = git_result(root, args)
    if answer.exit_code != 0:
        raise NotKnown("git could not read the repo")
    return answer.stdout
