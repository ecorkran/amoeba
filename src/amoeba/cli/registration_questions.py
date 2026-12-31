"""The arguments of ``answer`` and ``dismiss`` and the requests they build. Both take a
run, or a case as ``case:<number>`` (slice 324, D4)."""

from __future__ import annotations

import argparse
from typing import Any, Final

from amoeba.cli.help_format import add_command
from amoeba.operations.names import OperationName
from amoeba.operations.shown_commands import RECOMMENDED_FLAG
from amoeba.store.activity_position import record_from_text, record_text
from amoeba.store.vocabulary import ActivityKind

PAUSED_AT_FLAG: Final = "--paused-at"
TEXT_FLAG: Final = "--text"
REASON_FLAG: Final = "--reason"
#: How a case is told from a run's id, which holds no colon.
_CASE_START: Final = record_text(ActivityKind.CASE, 1).removesuffix("1")
_QUESTION_HELP: Final = (
    f"the run the question was asked in, or {_CASE_START}<number> for a question an "
    "agent left at the end of its turn"
)
#: The parser of the command, so that a refusal here prints its usage as argparse does.
_PARSER: Final = "question_parser"


def register_answer(commands: Any, json_parent: argparse.ArgumentParser) -> None:
    parser = _register(
        commands,
        json_parent,
        OperationName.ANSWER,
        "record the PM's answer to a question, then resume its run or tell its session",
    )
    parser.add_argument(TEXT_FLAG, help="the answer")
    parser.add_argument(
        RECOMMENDED_FLAG,
        action="store_true",
        help="for a case, in place of --text: do what Amoeba recommends",
    )


def register_dismiss(commands: Any, json_parent: argparse.ArgumentParser) -> None:
    parser = _register(
        commands,
        json_parent,
        OperationName.DISMISS,
        "close a question that has no answer to deliver; a run stays paused",
    )
    parser.add_argument(REASON_FLAG, help="why it is closed (a case needs none)")


def _register(
    commands: Any, json_parent: argparse.ArgumentParser, name: OperationName, help: str
) -> argparse.ArgumentParser:
    parser = add_command(commands, name.cli_name, help, parents=[json_parent])
    parser.set_defaults(operation=name, **{_PARSER: parser})
    parser.add_argument("run_id", help=_QUESTION_HELP)
    parser.add_argument(
        PAUSED_AT_FLAG,
        metavar="TIMESTAMP",
        help="the pause, as `sq runs wait --json` prints it (default: the latest)",
    )
    return parser


def check_question_usage(arguments: argparse.Namespace) -> None:
    """The combinations of ``answer`` and ``dismiss`` that argparse cannot refuse by
    itself; exits 2 as it does."""
    parser: argparse.ArgumentParser = getattr(arguments, _PARSER)
    try:
        case = _case_number(arguments.run_id)
    except ValueError as error:
        parser.error(str(error))
    if case is not None and arguments.paused_at is not None:
        parser.error(f"{PAUSED_AT_FLAG} goes with a run, not with a case")
    if arguments.operation is OperationName.DISMISS:
        if case is None and arguments.reason is None:
            _require(parser, REASON_FLAG)
        return
    if case is None:
        if arguments.recommended:
            parser.error(f"{RECOMMENDED_FLAG} goes with a case, not with a run")
        if arguments.text is None:
            _require(parser, TEXT_FLAG)
    elif arguments.recommended == (arguments.text is not None):
        parser.error(f"give {TEXT_FLAG} or {RECOMMENDED_FLAG}: exactly one")


def _require(parser: argparse.ArgumentParser, flag: str) -> None:
    """What argparse says of an argument that it requires itself."""
    parser.error(f"the following arguments are required: {flag}")


def answer_document(arguments: argparse.Namespace) -> dict[str, object]:
    """The ``answer`` request."""
    given = _question(arguments) | {
        "text": arguments.text,
        "recommended": True if arguments.recommended else None,
    }
    return {name: value for name, value in given.items() if value is not None}


def dismiss_document(arguments: argparse.Namespace) -> dict[str, object]:
    """The ``dismiss`` request."""
    given = _question(arguments) | {"reason": arguments.reason}
    return {name: value for name, value in given.items() if value is not None}


def _question(arguments: argparse.Namespace) -> dict[str, object]:
    case = _case_number(arguments.run_id)
    if case is not None:
        return {"case": case}
    return {"run_id": arguments.run_id, "paused_at": arguments.paused_at}


def _case_number(text: str) -> int | None:
    """The number of ``case:<number>``; ``None`` for a run's id.

    Raises:
        ValueError: It names a case by no number.
    """
    if not text.startswith(_CASE_START):
        return None
    _, key = record_from_text(text)
    if not isinstance(key, int):
        raise AssertionError("a case's key is its number")
    return key
