"""The commands of ``python -m replay``: their arguments and exit codes (slice 321, API
Contracts)."""

from __future__ import annotations

import argparse
import math
import sys
from collections.abc import Iterable, Sequence
from datetime import UTC, datetime
from typing import Final

from replay.build import build
from replay.calls import CallsMade, Stop
from replay.errors import ReplayError
from replay.files import SetFiles, clear_all, clear_labels, clear_run, open_set
from replay.label import label
from replay.settings import FAILURES_IN_A_ROW
from replay.show import entry_text
from replay.standings import read_standings

EXIT_DONE: Final = 0
EXIT_STOPPED: Final = 1
#: ``argparse`` exits with it itself, for a command line that is wrong.
EXIT_USAGE: Final = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m replay",
        description="Replay past hand-offs through the stand-in's judge.",
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    building = commands.add_parser(
        "build", help="add new hand-offs, and look again at those with no reply"
    )
    building.set_defaults(act=_build)

    labelling = commands.add_parser(
        "label", help="build, label every entry that waits for one, fill the sample"
    )
    _add_max_cost(labelling)
    labelling.set_defaults(act=_label)

    showing = commands.add_parser(
        "show", help="print one entry with its label; its text is private"
    )
    showing.add_argument("id", metavar="ID")
    showing.set_defaults(act=_show)

    clear = commands.add_parser(
        "clear", help="delete the set, or only its labels, or one run"
    )
    what = clear.add_mutually_exclusive_group()
    what.add_argument(
        "--labels", action="store_true", help="only the labels, the sample and the runs"
    )
    what.add_argument("--run", metavar="RUN", help="only this run")
    clear.add_argument("--yes", action="store_true", required=True)
    clear.set_defaults(act=_clear)
    return parser


def _add_max_cost(command: argparse.ArgumentParser) -> None:
    command.add_argument("--max-cost", type=_dollars, required=True, metavar="USD")


def _dollars(text: str) -> float:
    amount = float(text)
    if not 0 < amount < math.inf:
        raise ValueError(text)
    return amount


def main(arguments: Sequence[str]) -> int:
    """Run one command; its exit code.

    Raises:
        SystemExit: The command line is wrong (``EXIT_USAGE``), or asked for help.
    """
    given = build_parser().parse_args(arguments)
    try:
        with open_set() as files:
            return given.act(files, given)
    except (ReplayError, OSError) as error:
        # An OSError's text is the reason and a path, never what a file holds.
        sys.stderr.write(f"replay: {error}\n")
    except KeyboardInterrupt:
        sys.stderr.write("replay: interrupted\n")
    return EXIT_STOPPED


def _build(files: SetFiles, _given: argparse.Namespace) -> int:
    _print(build(files, datetime.now(UTC)).lines())
    _print(read_standings(files).lines())
    return EXIT_DONE


def _label(files: SetFiles, given: argparse.Namespace) -> int:
    _print(build(files, datetime.now(UTC)).lines())
    before = read_standings(files)
    _print(before.unreadable_lines())
    done = label(files, before, given.max_cost)
    _print(done.lines())
    return _stopped(done.made, done.left, f"label --max-cost {given.max_cost:g}")


def _show(files: SetFiles, given: argparse.Namespace) -> int:
    print(entry_text(files, given.id))
    return EXIT_DONE


def _print(lines: Iterable[str]) -> None:
    for line in lines:
        print(line)


def _stopped(made: CallsMade, left: int, go_on: str) -> int:
    """The exit code of a command that made ``made``. When it stopped, stderr says
    why, how many entries are left and what goes on with them."""
    if made.stop is None:
        return EXIT_DONE
    why = {
        Stop.COST: "at its cost limit",
        Stop.FAILURES: f"after {FAILURES_IN_A_ROW} failed calls in a row "
        f"({made.last_failure})",
        Stop.INTERRUPT: "when it was interrupted",
    }[made.stop]
    sys.stderr.write(
        f"replay: stopped {why}; entries left: {left}. To go on: "
        f"uv run python -m replay {go_on}\n"
    )
    return EXIT_STOPPED


def _clear(files: SetFiles, given: argparse.Namespace) -> int:
    if given.run is not None:
        clear_run(files, given.run)
    elif given.labels:
        clear_labels(files)
    else:
        clear_all(files)
    return EXIT_DONE
