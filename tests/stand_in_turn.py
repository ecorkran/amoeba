"""Stands in for a Claude Code session at the end of its turns (slice 320, the
Verification Walkthrough). Run as a script, with ``AMOEBA_HOME`` set to a throwaway
home; no model is called.

``stand_in_turn.py say SESSION TEXT`` adds a message of the user's to the session's
transcript and runs the child of ``amoeba record-said`` for it to its end, about ten
seconds.

``stand_in_turn.py end SESSION MESSAGE
[--reply settled|already_done|for_pm|fail|hang] [--text TEXT] [--ask NAME[:JSON]]...
[--needs decision|release|by_hand|nothing] [--question TEXT] [--recommend TEXT]
[--standing N] [--order ACTION[:SOURCE[:WORDS]]]... [--stopped SOURCE]
[--check unclear|fail|hang] [--reads go_on|hold|neither|fail|hang] [--worked]
[--kill-after SECONDS]`` ends the agent's turn on
MESSAGE and runs ``amoeba stand-in`` as Claude Code does, with a ``claude`` on ``PATH``
that starts the look-ups' server it is given, makes the look-up of each ``--ask`` with
the arguments in JSON, and gives that reply, which cites them all, with TEXT as its
decision. With ``for_pm``, ``--needs``, ``--question`` and ``--recommend`` say what it
needs of the user, the question and what Amoeba recommends. ``already_done`` always says
that a release is done. With ``hang`` it makes the look-ups and never replies. As the
check it lists each ``--order``, with the words that allow it as copied from SOURCE,
such as ``said 1`` or ``rule CLAUDE.md``, and names the one of ``--stopped`` as a stop;
with ``--check`` it cannot tell what is ordered, fails or never replies. ``--reads`` is
what it reads the user's new words as in a session that carries on. When the hook
sends the turn back, its feedback is added to the transcript.

``stand_in_turn.py carry SESSION ARGUMENT... [--reads-order slices|phases]
[--reads-through design|tasks|build] [--reads-last N]
[--reads-stop WORDS[:SLICE[:PHASE]]]... [--reads-nothing]`` runs ``amoeba carry-on``
with every ARGUMENT, as the session's agent does, with a ``claude`` that reads the
user's order so; with ``--reads-nothing`` it finds none. SESSION only says where the
``claude`` is kept: the records say whose words they are.

All print what the command printed and its exit code, and ``end`` and ``carry`` also how
many times the model was asked. Everything kept is in ``.stand-in-turn/`` of the working
directory.

``browser/session_client.py`` ends a turn of its session with the same options.
"""

from __future__ import annotations

import argparse
import threading

from looking_claude import Script
from session_turns import Ran, Session, end_turn, run_amoeba, say_in
from turn_end_options import (
    TurnEnd,
    add_carry_options,
    add_end_options,
    carry_script,
)

from amoeba.operations.names import OperationName


def _print(ran: Ran, *, asked: bool) -> None:
    for name, text in (("stdout", ran.out), ("stderr", ran.err)):
        if text:
            print(f"{name}: {text.rstrip()}")  # noqa: T201 - this script's output
    print(f"exit {ran.code}")  # noqa: T201
    if asked:
        print(f"model asked: {ran.asked}")  # noqa: T201


def say(session: Session, text: str, stopped: threading.Event | None = None) -> None:
    _print(say_in(session, text, stopped), asked=False)


def end(
    session: Session,
    message: str,
    how: TurnEnd,
    stopped: threading.Event | None = None,
) -> None:
    _print(end_turn(session, message, how, stopped)[0], asked=True)


def carry(session: Session, arguments: list[str], script: Script) -> None:
    command = [OperationName.CARRY_ON.cli_name, *arguments]
    _print(run_amoeba(session, command, script=script), asked=True)


def _arguments() -> tuple[argparse.Namespace, list[str]]:
    """The options of this script, and for ``carry`` the arguments that are not."""
    parser = argparse.ArgumentParser(description=__doc__)
    forms = parser.add_subparsers(dest="form", required=True)
    saying = forms.add_parser(say.__name__)
    saying.add_argument("session")
    saying.add_argument("text")
    ending = forms.add_parser(end.__name__)
    ending.add_argument("session")
    ending.add_argument("message")
    add_end_options(ending)
    carrying = forms.add_parser(carry.__name__)
    carrying.add_argument("session")
    add_carry_options(carrying)
    given, others = parser.parse_known_args()
    if others and given.form != carry.__name__:
        parser.error(f"unrecognized arguments: {' '.join(others)}")
    return given, others


def main() -> None:
    given, others = _arguments()
    session = Session.here(given.session)
    if given.form == say.__name__:
        say(session, given.text)
        return
    if given.form == carry.__name__:
        carry(session, others, carry_script(given))
        return
    end(session, given.message, TurnEnd.of(given))


if __name__ == "__main__":
    main()
