"""A ``cf`` that knows several projects: ``cf get --json`` routes by working directory
or ``-p`` reference, and ``cf list projects --json`` lists them (slice 240).

The recorded ``cf`` in ``cf_fixtures`` answers every lookup with one project. The
three-repo scenario needs a directory in each repo to be a different member, so this
script keeps a table of projects and answers from it. An unknown directory or reference
replays the recorded ``PROJECT_NOT_FOUND`` document, as the real ``cf`` prints it.

Each ``get`` records its working directory (:func:`routed_get_calls`), and may be made
to take a set time (slice 269).
"""

from __future__ import annotations

import json
import stat
import sys
import textwrap
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from cf_fixtures import OUTSIDE_ANY_PROJECT, fixture_document, fixture_text

from amoeba.upstream.context_forge.target_read import CF_PROJECT_FLAG

#: One line per ``cf get``: the directory it was run in.
GET_RECORD_FILE: Final = "cf_get_directories.txt"

_SCRIPT = textwrap.dedent(
    """\
    #!{python}
    import json
    import os
    import sys
    import time

    table = json.loads({table!r})
    base = json.loads({base!r})
    not_found = {not_found!r}
    arguments = sys.argv[1:]

    if arguments[:1] == ["list"]:
        print(json.dumps([
            {{"id": p["id"], "name": p["name"], "projectPath": p["path"],
              "isActive": False}}
            for p in table
        ]))
        sys.exit(0)
    if arguments[:1] != ["get"]:
        print("routing cf: unexpected arguments", arguments, file=sys.stderr)
        sys.exit(2)
    with open({get_record!r}, "a", encoding="utf-8") as handle:
        handle.write(os.getcwd() + "\\n")
    time.sleep({delay!r})
    if {project_flag!r} in arguments:
        reference = arguments[arguments.index({project_flag!r}) + 1]
        found = next((p for p in table if reference in (p["id"], p["name"])), None)
    else:
        here = os.getcwd()
        found = next(
            (p for p in table
             if here == p["path"] or here.startswith(p["path"] + os.sep)),
            None,
        )
    if found is None:
        sys.stderr.write(not_found)
        sys.exit(1)
    print(json.dumps({{**base, "id": found["id"], "name": found["name"],
                      "projectPath": found["path"]}}))
    """
)


@dataclass(frozen=True)
class RoutedProject:
    """A project the routing ``cf`` knows."""

    id: str
    name: str
    path: Path


def routed_get_calls(bin_dir: Path) -> list[str]:
    """The directory of each ``cf get`` the script in ``bin_dir`` answered."""
    record = bin_dir / GET_RECORD_FILE
    return record.read_text(encoding="utf-8").splitlines() if record.exists() else []


def write_routing_cf(
    bin_dir: Path, projects: Sequence[RoutedProject], *, delay_seconds: float = 0.0
) -> Path:
    """Write an executable ``cf`` into ``bin_dir`` that answers for ``projects``, each
    ``get`` after ``delay_seconds``."""
    bin_dir.mkdir(parents=True, exist_ok=True)
    table = [
        {"id": p.id, "name": p.name, "path": str(p.path.resolve())} for p in projects
    ]
    base = {
        key: value
        for key, value in fixture_document("default_worktree").items()
        if key in ("template", "customData")
    }
    script = bin_dir / "cf"
    script.write_text(
        _SCRIPT.format(
            python=sys.executable,
            table=json.dumps(table),
            base=json.dumps(base),
            not_found=fixture_text(OUTSIDE_ANY_PROJECT),
            project_flag=CF_PROJECT_FLAG,
            get_record=str(bin_dir.resolve() / GET_RECORD_FILE),
            delay=delay_seconds,
        ),
        encoding="utf-8",
    )
    script.chmod(script.stat().st_mode | stat.S_IXUSR)
    return script
