"""A fake ``sq`` whose runs move the plan that the stub ``cf`` answers from (slice 325),
for a session that carries a plan through. No pipeline is run.

``sq run P4|P5|P6 SLICE --run-id ID --background`` writes that phase of the slice into
the plan and is a completed run from then on; for a slice in :data:`NO_MOVE_FILE` it
completes and writes nothing. ``sq runs list`` and ``sq runs wait`` know these runs.
With ``hangs`` a run goes on in a process of its own, and does not end.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Final

NO_MOVE_FILE: Final = "no-move.txt"
RUNS_FILE: Final = "runs.json"
#: How many tasks each slice gets.
TASKS: Final = 2
#: Longer than any test waits.
HANG_SECONDS: Final = 600

_PROGRAM: Final = """#!{python}
import sys
sys.path.insert(0, {tests!r})
from moving_sq import main
main({plan!r}, {repo!r}, {hangs!r})
"""


def write_moving_sq(
    programs: Path, plan: Path, repo: Path, *, hangs: bool = False
) -> None:
    """Write it into ``programs``. ``plan`` is the directory of the stub ``cf``."""
    program = programs / "sq"
    program.write_text(
        _PROGRAM.format(
            python=sys.executable,
            tests=str(Path(__file__).parent),
            plan=str(plan),
            repo=str(repo),
            hangs=hangs,
        ),
        encoding="utf-8",
    )
    program.chmod(0o755)


def runs_in(plan: Path) -> list[dict[str, Any]]:
    """Every run that was started, oldest first."""
    kept = plan / RUNS_FILE
    return json.loads(kept.read_text(encoding="utf-8")) if kept.exists() else []


def main(plan: str, repo: str, hangs: bool) -> None:
    directory, arguments = Path(plan), sys.argv[1:]
    if arguments[0] == "run":
        pipeline, number, _, run_id, _ = arguments[1:]
        _start(directory, repo, run_id, pipeline, number, hangs=hangs)
    elif arguments[:2] == ["runs", "list"]:
        _print(runs_in(directory))
    elif arguments[:2] == ["runs", "wait"]:
        if hangs:
            time.sleep(float(arguments[arguments.index("--timeout") + 1]))
        outcome = "timed_out" if hangs else "completed"
        _print({"run_id": arguments[2], "outcome": outcome})
    else:
        sys.exit(2)


def _start(  # noqa: PLR0913 - what a run is started with
    plan: Path, repo: str, run_id: str, pipeline: str, number: str, *, hangs: bool
) -> None:
    runs = runs_in(plan)
    if any(run["run_id"] == run_id for run in runs):
        sys.exit(f"Error: a run with the id {run_id} exists")
    run = {
        "run_id": run_id,
        "pipeline": pipeline,
        "status": "running" if hangs else "completed",
        "working_directory": repo,
        "checkpoint": None,
        "params": {"slice": number},
        "liveness": "live" if hangs else None,
    }
    (plan / RUNS_FILE).write_text(json.dumps([*runs, run]), encoding="utf-8")
    kept = plan / NO_MOVE_FILE
    if hangs:
        # Detached, and told by its command line, as Squadron's is.
        sleeps = f"import time; time.sleep({HANG_SECONDS})"
        os.posix_spawn(
            sys.executable,
            [sys.executable, "-c", sleeps, run_id],
            os.environ,
            file_actions=[
                (os.POSIX_SPAWN_OPEN, stream, os.devnull, os.O_RDWR, 0)
                for stream in (0, 1, 2)
            ],
            setsid=True,
        )
    elif not kept.exists() or number not in kept.read_text().split():
        _move(plan, pipeline, int(number))
    _print({"run_id": run_id, "started": True})


def _move(plan: Path, pipeline: str, number: int) -> None:
    """Write what the phase leaves in the plan."""
    [slices] = plan.glob("slices-*.json")
    document = json.loads(slices.read_text(encoding="utf-8"))
    [entry] = [one for one in document["entries"] if one["index"] == number]
    if pipeline == "P4":
        entry["designFile"] = f"docs/slices/{number}-slice.slice-{number}.md"
    elif pipeline == "P5":
        _count(slices.with_name(slices.name.replace("slices", "tasks")), number)
    else:
        entry |= {"status": "complete", "isChecked": True}
    slices.write_text(json.dumps(document), encoding="utf-8")


def _count(tasks: Path, number: int) -> None:
    counts = json.loads(tasks.read_text(encoding="utf-8"))
    counts.append({"index": number, "completed": 0, "total": TASKS})
    tasks.write_text(json.dumps(counts), encoding="utf-8")


def _print(document: object) -> None:
    sys.stdout.write(json.dumps(document))
