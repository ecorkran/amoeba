"""How a look-up starts a program (slice 322, D3): bounded, asking nobody, and with a
failure that says which program failed and never what it printed."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Final

from amoeba.look_ups.models import LookUpRepo, LookUpSources, NotKnown
from amoeba.operations.here import git_root
from amoeba.upstream.context_forge.cli_call import CfRun
from amoeba.upstream.git_read import (
    GitReadFailure,
    GitReadResult,
    git_read,
    remote_origin_args,
)

#: The longest that one program or one request may take. Less than a look-up may, so
#: that the look-up can still say which of them it was.
PROGRAM_SECONDS: Final = 8.0

#: Git writes no index, fetches nothing by itself, starts no file monitor that the repo
#: names, and asks no password.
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


def require_live(sources: LookUpSources) -> None:
    """Raise :class:`NotKnown` when the sources are of the past, of which only files and
    git can be asked."""
    if not sources.live:
        raise NotKnown("this cannot be looked up as it stood then")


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


def git_result(
    root: Path, args: tuple[str, ...], run: CfRun | None = None
) -> GitReadResult:
    """What ``git`` answered, whatever its exit code. ``run`` starts it, when given, in
    the place of ``subprocess.run``.

    Raises:
        NotKnown: It took too long, is not there, or printed no text.
    """
    answer = git_read(
        args, root, run or subprocess.run, PROGRAM_SECONDS, _GIT_ENVIRONMENT
    )
    if isinstance(answer, GitReadFailure):
        raise NotKnown("git gave no answer that can be read")
    return answer


def git_text(root: Path, args: tuple[str, ...], run: CfRun | None = None) -> str:
    """What ``git``, started by ``run`` as in ``git_result``, printed.

    Raises:
        NotKnown: It failed in any way.
    """
    answer = git_result(root, args, run)
    if answer.exit_code != 0:
        raise NotKnown("git could not read the repo")
    return answer.stdout


def origin_address(root: Path) -> str:
    """The address of ``origin`` as git has it. It can hold a password, so it goes into
    no answer and no error.

    Raises:
        NotKnown: The repo has no ``origin``.
    """
    answer = git_result(root, remote_origin_args())
    if answer.exit_code != 0:
        raise NotKnown("the repo has no `origin`")
    return answer.stdout
