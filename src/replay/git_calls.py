"""Running ``git`` for the replay: bounded, and with none of the user's settings, hooks
or prompts (slice 321, D4)."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Final

from replay.settings import GIT_SECONDS

_REASON_CHARS: Final = 300
#: No configuration but the repository's own, no lock taken for a read, no question
#: asked, and nothing fetched for an object that is missing.
_SETTINGS: Final = {
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_TERMINAL_PROMPT": "0",
    "GIT_OPTIONAL_LOCKS": "0",
    "GIT_NO_LAZY_FETCH": "1",
    "LC_ALL": "C",
}
_NO_HOOKS: Final = ("-c", f"core.hooksPath={os.devnull}")


class GitFailed(Exception):
    """A git call that failed or took too long. It says nothing of the past, so what
    asked for it is tried again later."""


def git(directory: Path, *arguments: str, given: str = "") -> str:
    """What git printed. Text that is no UTF-8 has its bad bytes replaced.

    Raises:
        GitFailed: It exited non-zero, took more than ``GIT_SECONDS`` or did not start.
    """
    environment = {"PATH": os.environ["PATH"], "HOME": str(Path.home()), **_SETTINGS}
    named = f"git {arguments[0]}"
    try:
        done = subprocess.run(
            ["git", *_NO_HOOKS, *arguments],
            cwd=directory,
            input=given.encode(),
            capture_output=True,
            timeout=GIT_SECONDS,
            check=False,
            env=environment,
            # A Ctrl-C at the terminal is for the replay, which ends what it started.
            start_new_session=True,
        )
    except subprocess.TimeoutExpired as error:
        raise GitFailed(f"{named} took more than {GIT_SECONDS} seconds") from error
    except OSError as error:
        raise GitFailed(f"{named} did not start: {type(error).__name__}") from error
    if done.returncode != 0:
        said = " ".join(done.stderr.decode(errors="replace").split())
        raise GitFailed(f"{named} exited {done.returncode}: {said[:_REASON_CHARS]}")
    return done.stdout.decode(errors="replace")
