"""The prompt the stand-in's judge is given for one hand-off. Pure.

The wording is ``stand_in_instructions.md``, shipped beside this module: a document,
kept out of the code. What the judge is shown follows it, each part cut to its bound.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from amoeba.operations.guarded_actions import DESCRIPTIONS
from amoeba.operations.shown_mandate import Reader, ShownMandate, mandate_part
from amoeba.operations.stand_in import (
    MESSAGE_MAX_CHARS,
    REQUEST_MAX_CHARS,
    StandingAnswer,
)

#: The model's instructions, a file shipped beside this module.
INSTRUCTIONS_FILE_NAME: Final = "stand_in_instructions.md"
#: What counts as work the user asked for, which more than one model is told.
ASKED_FOR_WORK_FILE_NAME: Final = "asked_for_work.md"
#: Where a file of instructions has that text, and the guarded actions.
_ASKED_FOR_WORK_MARK: Final = "{{ASKED_FOR_WORK}}"
_ACTIONS_MARK: Final = "{{ACTIONS}}"

#: The longest rules text, memory text and list of standing answers.
RULES_MAX_CHARS: Final = 40_000
MEMORY_MAX_CHARS: Final = 30_000
STANDING_MAX_CHARS: Final = 20_000
#: The bound on what the agent said before the user's last message. Its end is kept:
#: the question they answered closes that message.
ANSWERED_MAX_CHARS: Final = 8_000


@dataclass(frozen=True)
class ShownRepo:
    """A repo the judge may look at, as it is told of it."""

    name: str
    #: Null for one with no checkout on this machine.
    path: str | None


def _standing_line(answer: StandingAnswer) -> str:
    return f"- #{answer.number} [{answer.reach}] given {answer.given}: {answer.text}"


def standing_lines(answers: tuple[StandingAnswer, ...]) -> str:
    """The standing answers as the prompt lists them, each with its number."""
    return "\n".join(map(_standing_line, answers))


def standing_shown(
    answers: tuple[StandingAnswer, ...],
) -> dict[int, StandingAnswer]:
    """The answers, by number, that begin within the prompt's bound on their list."""
    shown: dict[int, StandingAnswer] = {}
    start = 0
    for answer in answers:
        if start >= STANDING_MAX_CHARS:
            break
        shown[answer.number] = answer
        start += len(_standing_line(answer)) + 1
    return shown


def standing_left_out(
    answers: tuple[StandingAnswer, ...],
) -> tuple[StandingAnswer, ...]:
    """The answers that are not whole within the prompt's bound on their list."""
    left: list[StandingAnswer] = []
    end = -1
    for answer in answers:
        end += len(_standing_line(answer)) + 1
        if end > STANDING_MAX_CHARS:
            left.append(answer)
    return tuple(left)


def _left_out_text(count: int) -> str:
    if not count:
        return ""
    return (
        f"\n({count} of them are not above, or are cut there. The look-up "
        "`amoeba_record` with `what` as `standing` lists those, and with a `number` "
        "too it gives that one in full.)"
    )


def _repo_line(repo: ShownRepo) -> str:
    return f"- {repo.name}: {repo.path or 'no checkout on this machine'}"


def _cut(text: str, bound: int) -> str:
    if len(text) <= bound:
        return text
    return text[:bound] + "\n[... cut for length ...]"


def _cut_start(text: str, bound: int) -> str:
    if len(text) <= bound:
        return text
    return "[... start cut for length ...]\n" + text[-bound:]


def _said_mark(record: int | None) -> str:
    return "" if record is None else f" (said {record})"


def requests_text(requests: Sequence[str], said_numbers: Sequence[int | None]) -> str:
    """The user's last messages, oldest first, each cut to its bound and with its
    record's number."""
    return "\n\n".join(
        f"[{number} of {len(requests)}]{_said_mark(record)}\n"
        f"{_cut(request, REQUEST_MAX_CHARS)}"
        for number, (request, record) in enumerate(
            zip(requests, said_numbers, strict=True), start=1
        )
    )


def message_text(message: str) -> str:
    """The agent's closing message, cut to its bound."""
    return _cut(message, MESSAGE_MAX_CHARS)


def filled_instructions(path: Path) -> str:
    """The instructions in the file at ``path``, with the guarded actions and what
    counts as asked-for work filled in where it has their marks."""
    asked_for = Path(__file__).with_name(ASKED_FOR_WORK_FILE_NAME)
    actions = "\n".join(
        f'- "{action}": {what}' for action, what in DESCRIPTIONS.items()
    )
    return (
        path.read_text(encoding="utf-8")
        .replace(_ASKED_FOR_WORK_MARK, asked_for.read_text(encoding="utf-8").strip())
        .replace(_ACTIONS_MARK, actions)
    )


def instructions() -> str:
    """The stand-in's instructions, as shipped beside this module."""
    return filled_instructions(Path(__file__).with_name(INSTRUCTIONS_FILE_NAME))


def build_prompt(
    *,
    requests: list[str],
    answered: str | None,
    message: str,
    rules: str,
    memory: str,
    standing: str,
    standing_left_out: int,
    cwd: str,
    said_numbers: Sequence[int | None],
    dialogs: str,
    decided: Sequence[str],
    repos: Sequence[ShownRepo],
    mandate: ShownMandate | None = None,
) -> str:
    """The one prompt the model is given; each part cut to its bound.

    ``requests`` are the user's last messages and slash commands, oldest first.
    ``answered`` is what the agent said just before the last of them, or ``None``.
    ``said_numbers`` has, for each of ``requests``, its record's number or ``None``;
    ``dialogs`` is the list of the session's dialog answers, already bounded.
    ``decided`` are the stand-in's own earlier decisions in this turn, oldest first.
    ``standing_left_out`` is how many answers of ``standing`` are cut or missing in it,
    and ``repos`` are those it may look at, the session's own first. ``mandate`` is what
    the session carries on with, or ``None``.
    """
    rules_text = _cut(rules, RULES_MAX_CHARS) or "(none found)"
    memory_text = _cut(memory, MEMORY_MAX_CHARS) or "(none found)"
    standing_text = _cut(standing, STANDING_MAX_CHARS) or "(none)"
    answered_text = (
        _cut_start(answered, ANSWERED_MAX_CHARS)
        if answered
        else "(nothing: it was the first thing the user said to this session)"
    )
    decided_text = "\n".join(f"- {decision}" for decision in decided) or "(none)"
    repos_text = "\n".join(map(_repo_line, repos)) or "(none)"
    return (
        f"{instructions()}\n"
        f"{mandate_part(mandate, Reader.JUDGE)}"
        f"=== The user's last messages, oldest first ===\n"
        f"{requests_text(requests, said_numbers)}\n\n"
        f"=== What the agent said just before their last message ===\n"
        f"{answered_text}\n\n"
        f"=== The user's rules (CLAUDE.md files) ===\n{rules_text}\n\n"
        f"=== The session's memory ===\n{memory_text}\n\n"
        f"=== The user's standing answers ===\n{standing_text}"
        f"{_left_out_text(standing_left_out)}\n\n"
        f"=== The user's dialog answers in this session, newest first ===\n"
        f"{dialogs or '(none)'}\n\n"
        f"=== Your earlier decisions in this turn, oldest first ===\n"
        f"{decided_text}\n\n"
        f"=== The working directory ===\n{cwd}\n\n"
        f"=== The repos you can look at, this session's own first ===\n"
        f"{repos_text}\n\n"
        f"=== The agent's closing message ===\n{message_text(message)}\n"
    )
