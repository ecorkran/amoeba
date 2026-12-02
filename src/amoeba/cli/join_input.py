"""What `join` and `adopt` read from the command line and the terminal (slice 270, D5).

Both take the hub's address, ``--id <machine>`` and a one-time code from ``--code`` or a
prompt. A bad ``--id``, a bad ``--code`` and no ``--code`` with no terminal are usage
errors (exit 2) found before the wiring runs, so nothing is fetched, saved or moved
for them. A code typed at the prompt is checked when the wiring asks for it, after
its local checks, and a bad one is the same usage error.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable

from amoeba.wire.join_code import normalize_code
from amoeba.wire.protocol import is_machine_name

CODE_PROMPT = "code: "
ID_OPTION = "--id"
CODE_OPTION = "--code"


def add_join_arguments(parser: argparse.ArgumentParser) -> None:
    """The ``--id`` and ``--code`` options of `join` and `adopt`."""
    parser.add_argument(
        ID_OPTION,
        metavar="MACHINE",
        help="the machine's name, as given to `amoeba hub invite`",
    )
    parser.add_argument(
        CODE_OPTION,
        metavar="CODE",
        help="the one-time code `amoeba hub invite` printed; asked for when left off",
    )


def machine_id(parser: argparse.ArgumentParser, given: str | None) -> str:
    """The ``--id`` value; a missing or malformed name is a usage error."""
    if given is None:
        parser.error(
            f"an address needs {ID_OPTION} <machine>, the name given to invite"
        )
    if not is_machine_name(given):
        parser.error(
            f"{ID_OPTION}: {given!r} is not a machine name: lower-case letters, "
            "digits, '.', '_' and '-', starting with a letter or digit"
        )
    return given


def _normalized(parser: argparse.ArgumentParser, text: str) -> str:
    try:
        return normalize_code(text)
    except ValueError as error:
        parser.error(f"{CODE_OPTION}: {error}")


def read_code(parser: argparse.ArgumentParser, given: str | None) -> Callable[[], str]:
    """A reader for the code, run once the wiring wants it.

    With ``given`` the code is normalized now, so a bad shape stops before anything
    runs. With none, a terminal is needed: the reader writes the prompt to stderr
    (stdout stays the command's result), reads one echoed line and normalizes it; end
    of input and a bad shape are usage errors naming ``--code``.
    """
    if given is not None:
        code = _normalized(parser, given)
        return lambda: code
    if not sys.stdin.isatty():
        parser.error(f"there is no terminal to ask for the code: pass {CODE_OPTION}")

    def ask() -> str:
        sys.stderr.write(CODE_PROMPT)
        sys.stderr.flush()
        line = sys.stdin.readline()
        if not line:
            parser.error(f"no code was typed: pass {CODE_OPTION} <code>")
        return _normalized(parser, line.strip())

    return ask
