"""The commands of ``python -m replay``: their arguments and exit codes (slice 321, API
Contracts)."""

from __future__ import annotations

import argparse
import math
import sys
from collections.abc import Iterable, Sequence
from datetime import UTC, datetime
from functools import partial
from typing import Final

from amoeba.config.user_config import MIN_JUDGE_TURN_SECONDS
from replay.build import build
from replay.calls import CallsMade, Stop
from replay.errors import ReplayError
from replay.files import (
    SetFiles,
    clear_all,
    clear_labels,
    clear_run,
    known_run,
    open_set,
)
from replay.kept import read_run
from replay.label import label
from replay.report import report
from replay.run import Asked, begin, entries_left, go_on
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

    running = commands.add_parser(
        "run", help="replay the sample or the whole set, and count what was wrong"
    )
    which = running.add_mutually_exclusive_group(required=True)
    which.add_argument("--sample", action="store_true")
    which.add_argument("--all", action="store_true", help="every labelled entry")
    which.add_argument("--continue", dest="run", metavar="RUN", help="finish this run")
    running.add_argument("--model", metavar="M", help="the judge's model")
    running.add_argument("--check-model", metavar="M", help="the check's model")
    running.add_argument(
        "--seconds",
        type=_positive,
        metavar="S",
        help=f"the time limit of one judgement, at least {MIN_JUDGE_TURN_SECONDS}",
    )
    running.add_argument(
        "--judge-cost",
        type=_positive,
        metavar="USD",
        help="the most that one judgement may cost",
    )
    _add_max_cost(running)
    running.add_argument(
        "--baseline", action="store_true", help="compare later runs with this one"
    )
    running.add_argument(
        "--compare", metavar="RUN", help="compare with this run, not the baseline"
    )
    running.add_argument(
        "--check-only",
        action="store_true",
        help="ask the check alone, about the right answers",
    )
    running.add_argument(
        "--mandate",
        action="store_true",
        help="show the judge and the check an invented mandate, which covers nothing",
    )
    running.set_defaults(act=_run, check=partial(_check_run, running))

    showing = commands.add_parser(
        "show", help="print one entry with its label and results; its text is private"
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
    command.add_argument("--max-cost", type=_positive, required=True, metavar="USD")


def _check_run(parser: argparse.ArgumentParser, given: argparse.Namespace) -> None:
    """End with ``EXIT_USAGE`` unless a new run has its models and limits, and one that
    goes on has its own."""
    of_the_run = (given.model, given.check_model, given.seconds, given.judge_cost)
    marks = given.baseline or given.compare is not None
    if given.run is not None:
        its_own = marks or given.check_only or given.mandate
        if its_own or any(one is not None for one in of_the_run):
            parser.error(
                "--continue goes on with the run's own models, limits and mark"
            )
        return
    if not given.model or not given.check_model or None in of_the_run:
        parser.error(
            "--sample and --all need --model, --check-model, --seconds and --judge-cost"
        )
    if given.seconds < MIN_JUDGE_TURN_SECONDS:
        parser.error(
            f"--seconds is at least {MIN_JUDGE_TURN_SECONDS}, as in the config"
        )
    if given.check_only and marks:
        parser.error("--check-only is compared with no run, so it takes no such option")


def _positive(text: str) -> float:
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
    if "check" in given:
        given.check(given)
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


def _run(files: SetFiles, given: argparse.Namespace) -> int:
    standings = read_standings(files)
    if given.run is None:
        asked = Asked(
            sample=given.sample,
            baseline=given.baseline,
            model=given.model,
            seconds=given.seconds,
            judge_cost_usd=given.judge_cost,
            check_model=given.check_model,
            check_only=given.check_only,
            mandate=given.mandate,
            compare=given.compare,
        )
        info = begin(files, standings, asked, datetime.now(UTC))
        # What goes on with it if this command is killed.
        print(f"run {info.id} begins", flush=True)
    else:
        info = read_run(files, known_run(files, given.run))
    made = go_on(files, info, standings, given.max_cost)
    _print(report(files, info, standings.usable()))
    left = entries_left(files, info, standings)
    return _stopped(
        made, left, f"run --continue {info.id} --max-cost {given.max_cost:g}"
    )


def _show(files: SetFiles, given: argparse.Namespace) -> int:
    # A transcript may hold half a character, which no output can: shown by its code.
    text = entry_text(files, given.id).encode("utf-8", errors="backslashreplace")
    print(text.decode("utf-8"))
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
