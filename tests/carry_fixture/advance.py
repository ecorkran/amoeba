"""The one command of ``P4``, ``P5`` and ``P6`` in the repo that ``make.sh`` makes
(slice 325): it writes what the phase would have written, with a review that passes, and
commits it. No model is asked.

Which pipeline runs, and for which slice, is what ``sq runs list`` says of this
checkout. For a slice whose number is in ``.no-move`` nothing is written, and the run
completes all the same. It is copied into the repo, and needs nothing but Python,
``git`` and ``sq``.

Squadron does not run the commands again while the record of the last time still proves
the code, and it says that documents are no code. So each time this is run it names
itself with another number in Squadron's settings, and no record is of those commands.
The settings are a document, which ``.squadron.toml`` links to: commands that change a
code file fail the checks, and settings that git ignores are refused.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import Final

SET_UP: Final = "--set-up"
NO_MOVE: Final = Path(".no-move")
TARGET: Final = "main"
DOCUMENTS: Final = Path("project-documents/user")
SETTINGS: Final = DOCUMENTS / "checks.toml"
SLICE_PLAN: Final = DOCUMENTS / "architecture" / "100-slices.counter.md"
IDENTITY: Final = ("user.name=Carry Fixture", "user.email=carry@example.invalid")
#: An entry of the slice plan that is not checked off: its number and its name.
ENTRY: Final = re.compile(r"\[ \] \*\*\((\d+)\) (.+?)\*\*")


def set_up(number: int) -> None:
    """Have the next run start this script as its ``number``-th. The key is in quotes:
    Squadron reads no table of that name."""
    command = f"python3 {Path(__file__).name} {number}"
    SETTINGS.write_text(f'"checks.commands" = ["{command}"]\n', encoding="utf-8")


def git(*arguments: str) -> None:
    settings = [word for one in IDENTITY for word in ("-c", one)]
    subprocess.run(["git", *settings, *arguments], check=True)


def commit(message: str) -> None:
    git("add", "-A")
    git("commit", "-q", "-m", message)


def running() -> tuple[str, int]:
    """The pipeline that runs in this checkout, and the slice it is for."""
    listing = ["sq", "runs", "list", "--json", "--project", "."]
    printed = subprocess.run(listing, check=True, stdout=subprocess.PIPE, text=True)
    found = [
        (run["pipeline"], int(run["params"]["slice"]))
        for run in json.loads(printed.stdout)
        if run["status"] == "running"
    ]
    if len(found) != 1:
        sys.exit(f"one run should be going on here, and there are {len(found)}")
    return found[0]


def document(kind: str, number: int, name: str, **fields: str) -> Path:
    """Write the slice's file of this kind (``slices``, ``tasks`` or ``reviews``)."""
    about = fields.pop("about", "")
    body = fields.pop("body")
    stem = name.casefold().replace(" ", "-")
    word = {"slices": "slice", "tasks": "tasks", "reviews": f"review.{about}"}[kind]
    path = DOCUMENTS / kind / f"{number}-{word}.{stem}.md"
    today = date.today().strftime("%Y%m%d")
    front = {
        "layer": "project",
        "slice": stem,
        **fields,
        "dateCreated": today,
        "dateUpdated": today,
    }
    lines = "".join(f"{key}: {value}\n" for key, value in front.items())
    path.write_text(f"---\n{lines}---\n\n{body}", encoding="utf-8")
    return path


def review(about: str, number: int, name: str, reviewed: Path) -> None:
    document(
        "reviews",
        number,
        name,
        about=about,
        docType="review",
        reviewType=about,
        verdict="PASS",
        sourceDocument=str(reviewed),
        status="complete",
        body=f"# Review: {about} — slice {number}\n\n**Verdict:** PASS\n",
    )


def design(number: int, name: str, status: str = "not_started") -> Path:
    return document(
        "slices",
        number,
        name,
        docType="slice-design",
        parent="user/architecture/100-slices.counter.md",
        status=status,
        body=f"# Slice Design: {name}\n\n## Overview\n\n{name}, as the plan says.\n",
    )


def tasks(number: int, name: str, status: str = "not_started", box: str = " ") -> Path:
    listed = f"- [{box}] **1. Write it**\n- [{box}] **2. Test it**\n"
    return document(
        "tasks",
        number,
        name,
        docType="tasks",
        status=status,
        body=f"# Tasks: {name}\n\n{listed}",
    )


def write_design(number: int, name: str) -> None:
    review("slice", number, name, design(number, name))
    commit(f"docs: design slice {number}")


def write_tasks(number: int, name: str) -> None:
    review("tasks", number, name, tasks(number, name))
    commit(f"docs: break slice {number} down")


def build(number: int, name: str) -> None:
    """On a branch of its own, merged at the end as ``P6`` does."""
    branch = f"{number}-slice.{name.casefold().replace(' ', '-')}"
    git("checkout", "-q", "-b", branch)
    design(number, name, "complete")
    tasks(number, name, "complete", "x")
    planned = SLICE_PLAN.read_text(encoding="utf-8")
    checked = planned.replace(f"[ ] **({number})", f"[x] **({number})")
    SLICE_PLAN.write_text(checked, encoding="utf-8")
    commit(f"feat: {name.casefold()}")
    git("checkout", "-q", TARGET)
    git("merge", "-q", "--no-ff", "-m", f"merge: slice {number}", branch)


#: By the pipeline's name as Squadron records it, which is in small letters.
PHASES: Final[dict[str, Callable[[int, str], None]]] = {
    "p4": write_design,
    "p5": write_tasks,
    "p6": build,
}


def main() -> None:
    [given] = sys.argv[1:]
    if given == SET_UP:
        set_up(1)
        return
    set_up(int(given) + 1)
    pipeline, number = running()
    if NO_MOVE.exists() and str(number) in NO_MOVE.read_text("utf-8").split():
        return
    planned = SLICE_PLAN.read_text(encoding="utf-8")
    names = {int(one): name for one, name in ENTRY.findall(planned)}
    PHASES[pipeline.casefold()](number, names[number])


if __name__ == "__main__":
    main()
