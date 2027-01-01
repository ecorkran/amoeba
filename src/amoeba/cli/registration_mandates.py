"""The arguments of ``carry-on`` and ``carry-stop`` and the requests they build (slice
325). The limits are the operation's, so both doors refuse alike."""

from __future__ import annotations

import argparse
from typing import Any, Final

from amoeba.cli.help_format import add_command
from amoeba.operations.names import OperationName
from amoeba.store.mandate_values import StepPhase, WorkOrder

#: Between the slice of a stop and its phase.
_PHASE_SEPARATOR: Final = ":"
_PHASES: Final = tuple(phase.value for phase in StepPhase)


def stop_argument(text: str) -> dict[str, object]:
    """``SLICE`` or ``SLICE:PHASE``."""
    number, separator, phase = text.partition(_PHASE_SEPARATOR)
    phase = phase.strip()
    if not number.strip().isdecimal() or (separator and phase not in _PHASES):
        raise argparse.ArgumentTypeError(
            f"--stop takes SLICE or SLICE:PHASE, PHASE one of {', '.join(_PHASES)}; "
            f"got {text!r}"
        )
    stop: dict[str, object] = {"slice": int(number)}
    return {**stop, "phase": phase} if separator else stop


def register_mandates(commands: Any, json_parent: argparse.ArgumentParser) -> None:
    _register_carry_on(commands, json_parent)
    _register_carry_stop(commands, json_parent)


def _register_carry_on(commands: Any, json_parent: argparse.ArgumentParser) -> None:
    name = OperationName.CARRY_ON
    parser = add_command(
        commands,
        name.cli_name,
        "record that the user told a session to carry on with an initiative",
        parents=[json_parent],
    )
    parser.set_defaults(operation=name)
    parser.add_argument("initiative", type=int, help="the initiative's number")
    parser.add_argument(
        "--said",
        type=int,
        action="append",
        required=True,
        metavar="NUMBER",
        help="the number of the user's message that says so, from `amoeba said` "
        "(repeatable); its session does the work",
    )
    parser.add_argument(
        "--order",
        choices=[order.value for order in WorkOrder],
        metavar="ORDER",
        help="slices: each slice end to end; phases: every design, then every task "
        "breakdown, then every build (leave it out when the user named none)",
    )
    parser.add_argument(
        "--stop",
        type=stop_argument,
        action="append",
        metavar="SLICE[:PHASE]",
        help=f"stop before this slice, or before its PHASE: {', '.join(_PHASES)} "
        "(repeatable)",
    )
    parser.add_argument(
        "--through",
        choices=_PHASES,
        metavar="PHASE",
        help=f"how far each slice goes: {', '.join(_PHASES)} (default: build, which "
        "includes the merge)",
    )
    parser.add_argument(
        "--last", type=int, metavar="SLICE", help="the last slice (default: every one)"
    )
    parser.add_argument(
        "--condition",
        action="append",
        metavar="TEXT",
        help="anything else to stop at, in the user's own words (repeatable)",
    )


def _register_carry_stop(commands: Any, json_parent: argparse.ArgumentParser) -> None:
    name = OperationName.CARRY_STOP
    parser = add_command(
        commands,
        name.cli_name,
        "stop carrying on with an initiative; the run under way goes on",
        parents=[json_parent],
    )
    parser.set_defaults(operation=name)
    parser.add_argument(
        "mandate", type=int, help="its number, from `amoeba list mandates`"
    )


def carry_on_document(arguments: argparse.Namespace) -> dict[str, object]:
    """The ``carry_on`` request: the arguments given."""
    given = {
        "initiative": arguments.initiative,
        "said": arguments.said,
        "order": arguments.order,
        "stops": arguments.stop,
        "through": arguments.through,
        "last_slice": arguments.last,
        "conditions": arguments.condition,
    }
    return {name: value for name, value in given.items() if value is not None}


def carry_stop_document(arguments: argparse.Namespace) -> dict[str, object]:
    return {"mandate": arguments.mandate}
