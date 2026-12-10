"""The hub directory's owner check (slice 265, D3).

The container runs as the person who ran ``hub init``, so the directories it writes
must be theirs. Plain ``stat`` against the uid, so it is the same on every platform.
"""

from __future__ import annotations

import shlex
from collections.abc import Sequence
from pathlib import Path


def owner_commands(directories: Sequence[Path], uid: int, gid: int) -> list[str]:
    """The three commands that hand ``directories`` to ``uid``, the hub stopped first:
    changing the owner under a running hub would stop it writing its store."""
    paths = " ".join(shlex.quote(str(directory)) for directory in directories)
    return [
        "docker compose down  (in the hub directory)",
        f"sudo chown -R {uid}:{gid} {paths}",
        "amoeba hub init",
    ]


def owner_problem(directories: Sequence[Path], uid: int, gid: int) -> str | None:
    """What is wrong when a directory that exists belongs to another user, or ``None``.

    Raises:
        OSError: A directory cannot be looked at.
    """
    others: list[tuple[Path, int]] = []
    for directory in directories:
        try:
            owner = directory.stat().st_uid
        except FileNotFoundError:
            # Not made yet: `hub init` makes it, as this user.
            continue
        if owner != uid:
            others.append((directory, owner))
    if not others:
        return None
    named = ", ".join(f"{directory} (uid {owner})" for directory, owner in others)
    commands = "\n".join(
        f"  {command}"
        for command in owner_commands([path for path, _ in others], uid, gid)
    )
    return (
        f"these belong to another user, and you are uid {uid}: {named}. "
        f"Run, in this order:\n{commands}"
    )
