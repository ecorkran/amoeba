"""The commands of ``python -m replay``: their arguments and exit codes (slice 321, API
Contracts)."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Final

from replay.build import build
from replay.errors import ReplayError
from replay.files import SetFiles, clear_all, clear_labels, clear_run, open_set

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
    for line in build(files, datetime.now(UTC)).lines():
        print(line)
    return EXIT_DONE


def _clear(files: SetFiles, given: argparse.Namespace) -> int:
    if given.run is not None:
        clear_run(files, given.run)
    elif given.labels:
        clear_labels(files)
    else:
        clear_all(files)
    return EXIT_DONE
