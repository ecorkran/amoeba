"""Run one group of the test suite, or every group at once.

    uv run python scripts/run_tests.py all       # what a bare `uv run pytest` runs
    uv run python scripts/run_tests.py hub-s     # one group, as a CI machine does

A bare ``uv run pytest`` takes over 20 minutes in one process, most of it waiting on
real hubs and commands. CI runs each group on a machine of its own; ``all`` runs them
side by side here, then ``load`` alone, because it measures time. Every test file is in
exactly one group: the first pattern that matches it, else ``rest``. So a new file or
folder is always run.
"""

from __future__ import annotations

import subprocess
import sys
import time
import tomllib
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Final

ROOT: Final = Path(__file__).resolve().parents[1]
#: pytest's exit code when its options (``-k``) selected none of the files' tests.
NO_TESTS_SELECTED: Final = 5
ALL: Final = "all"
LOAD: Final = "load"
REST: Final = "rest"
#: Split so that each takes about as long, two to five minutes.
PATTERNS: Final[dict[str, str]] = {
    "hub-a-h": "tests/hub/test_[a-h]*.py",
    "hub-s": "tests/hub/test_s*.py",
    "hub-rest": "tests/hub/*.py",
    "cli-r": "tests/cli/test_r*.py",
    "cli-rest": "tests/cli/*.py",
    LOAD: "tests/load/*.py",
}
GROUPS: Final = (*PATTERNS, REST)


def suite() -> list[Path]:
    """The files a bare ``pytest`` collects, from the root: ``addopts`` ignores some."""
    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    options: list[str] = config["tool"]["pytest"]["ini_options"]["addopts"]
    ignored = [
        Path(option.removeprefix("--ignore="))
        for option in options
        if option.startswith("--ignore=")
    ]
    files = [path.relative_to(ROOT) for path in ROOT.glob("tests/**/test_*.py")]
    return sorted(
        path for path in files if not any(path.is_relative_to(i) for i in ignored)
    )


def group_of(path: Path) -> str:
    """The one group ``path`` is in."""
    for group, pattern in PATTERNS.items():
        if path.match(pattern):
            return group
    return REST


def files_of(group: str) -> list[str]:
    return [str(path) for path in suite() if group_of(path) == group]


def command_of(group: str, extra: Sequence[str]) -> list[str]:
    files = files_of(group)
    if not files:
        # With no path pytest would run everything.
        raise RuntimeError(f"group {group!r} has no test files; fix PATTERNS")
    return [sys.executable, "-m", "pytest", *extra, *files]


def _run_quietly(group: str, extra: Sequence[str]) -> int:
    """Run ``group``; print its last line, and all of its output if it failed. 1 when
    it failed."""
    began = time.monotonic()
    done = subprocess.run(  # noqa: S603 - our own argv
        command_of(group, ["-q", *extra]),
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    lines = done.stdout.strip().splitlines() or ["(no output)"]
    failed = done.returncode != 0 and not (
        extra and done.returncode == NO_TESTS_SELECTED
    )
    if failed:
        print(done.stdout)
    outcome = f"FAILED ({done.returncode})" if failed else "ok"
    took = time.monotonic() - began
    print(f"{group}: {outcome} in {took:.0f}s: {lines[-1]}", flush=True)
    return int(failed)


def run_all(extra: Sequence[str]) -> int:
    """Every group, ``load`` last and alone; 1 when any failed."""
    beside = [group for group in GROUPS if group != LOAD]
    with ThreadPoolExecutor(len(beside)) as pool:
        running = [pool.submit(_run_quietly, group, extra) for group in beside]
        codes = [run.result() for run in running]
    codes.append(_run_quietly(LOAD, extra))
    return int(any(codes))


def main(arguments: Sequence[str]) -> int:
    if not arguments or arguments[0] not in (ALL, *GROUPS):
        print(f"usage: run_tests.py {{{','.join((ALL, *GROUPS))}}} [pytest options]")
        return 2
    group, extra = arguments[0], arguments[1:]
    if group == ALL:
        return run_all(extra)
    return subprocess.run(  # noqa: S603 - our own argv
        command_of(group, extra), cwd=ROOT, check=False
    ).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
