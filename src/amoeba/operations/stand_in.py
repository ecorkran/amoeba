"""The stand-in at the end of an agent's turn: settle what it hands the user.

A Claude Code ``Stop`` hook gives this the agent's closing message. When the message
hands something to the user (a question, a choice, a "want me to"), the stand-in asks a
model, with the user's own last requests, their rules, the session's memory and their
standing answers in front of it, whether those settle it. If they do, the hook sends
the agent back to work with the decision instead of letting the turn end. If they do
not, the turn ends and the user sees the question as before.

The stand-in settles what stands between the agent and work the user asked for. The
unit is what they named, finished: a named piece of work with its review, fixes and
commit, or a pipeline they started through to its end. It never starts work they did
not name. The wording the model is given is ``stand_in_instructions.md``, shipped
beside this module: a document, kept out of the code.

This module holds the pure parts: spotting a hand-off, building the prompt and
reading the model's verdict. The process boundary is ``cli.stand_in_command``.
"""

from __future__ import annotations

import json
import re
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Final, cast

from amoeba.operations.shown_commands import case_command

#: Set in the environment of the model call, so the child session's own Stop hook
#: does nothing instead of judging the judge.
CHILD_ENV_VAR: Final = "AMOEBA_STAND_IN_CHILD"

#: Phrases that hand something to the user. Matched without case; a closing message
#: with none of them, and no question mark, ends the turn with no model call.
HANDOFF_PATTERN: Final = re.compile(
    r"\?|\byour call\b|\bwant me to\b|\bshould i\b|\bshall i\b|\blet me know\b"
    r"|\bsay the word\b|\bif you want\b|\bwould you like\b|\bdo you want\b"
    r"|\bpm decision\b|\byour decision\b|\bdecide\b|\bconfirm\b|\bapprove\b"
    r"|\bwhich (?:one|option|way)\b|\boption [a-c1-3]\b|\bopen (?:item|question)s?\b"
    r"|\bawaiting\b|\bwaiting (?:on|for) you\b|\bbefore i (?:proceed|continue)\b"
    r"|\bi need\b|\bneed (?:you|your)\b|\bup to you\b|\byes or no\b|\bgo ahead\b"
    # "Needs you: nothing" and "Nothing needs you" hand nothing over.
    r"|(?<!nothing )\bneeds you\b(?!\W*(?:nothing|none|no)\b)"
    # A step left undone and stated as fact, such as a paused run not resumed.
    r"|\bi (?:have not|haven['\u2019]t|did not|didn['\u2019]t) (?:re-?)?"
    r"(?:run|ran|resumed?|start(?:ed)?|commit(?:ted)?)\b",
    re.IGNORECASE,
)

#: The model's instructions, a file shipped beside this module.
INSTRUCTIONS_FILE_NAME: Final = "stand_in_instructions.md"

#: The longest closing message, rules text and memory text put in the prompt.
MESSAGE_MAX_CHARS: Final = 12_000
RULES_MAX_CHARS: Final = 40_000
MEMORY_MAX_CHARS: Final = 30_000
STANDING_MAX_CHARS: Final = 20_000
#: The bound on each one of the user's messages, so a long one never cuts the last.
REQUEST_MAX_CHARS: Final = 4_000
#: The bound on what the agent said before the user's last message. Its end is kept:
#: the question they answered closes that message.
ANSWERED_MAX_CHARS: Final = 8_000
#: How many of the user's latest messages and slash commands the model is shown.
PM_REQUESTS_SHOWN: Final = 3

#: What opens and closes every reason the hook gives the agent. The stand-in speaks
#: as itself (concept, "The room"): its text is a judgement from the user's record,
#: never their word, and the agent, which saw the whole conversation, is the check.
REASON_PREFIX: Final = (
    "Amoeba's stand-in (its own judgement, not a message from the user): "
)
REASON_SUFFIX: Final = (
    " If any of this is work the user did not ask you for, leave that part undone "
    "and say so when you end your turn. In your report, name the pipeline or command "
    "that produced the work, and its run id if it has one."
)
#: Opens the sentence after ``REASON_SUFFIX`` that names the decision's case. The next
#: end of the turn reads the number back from it (320, D10).
_CASE_OPENING: Final = "This is case"
_CASE_NUMBER: Final = re.compile(rf"\s*{_CASE_OPENING}\s+(\d+)\b")


#: The command an agent runs to read the standing answers itself.
STANDING_CHECK_COMMAND: Final = "amoeba list standing"


@dataclass(frozen=True)
class StandingAnswer:
    """One of the user's active standing answers, as the stand-in is shown it."""

    number: int
    reach: str
    given: str
    text: str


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


def standing_quote(answer: StandingAnswer) -> str:
    """The sentences that let an agent check a standing answer the decision rests on.

    An agent is told to doubt a hook's claim that the user approved something, so the
    answer is quoted word for word with where to read it, never just referred to.
    """
    return (
        f" This rests on the user's standing answer #{answer.number}, given "
        f'{answer.given}, quoted in full: "{answer.text}" It is their recorded '
        f"ruling; check it with `{STANDING_CHECK_COMMAND}`."
    )


class Verdict(StrEnum):
    SETTLED = "settled"
    FOR_PM = "for_pm"


@dataclass(frozen=True)
class Judgement:
    verdict: Verdict
    #: For ``settled``: what the agent is told to do. For ``for_pm``: why it is the
    #: user's.
    text: str
    #: The number of the standing answer the decision rests on, when one does.
    standing: int | None = None
    #: The number of the record of the user's words it rests on, when one does.
    said: int | None = None
    #: What the code adds after ``text``: the user's words the decision rests on, each
    #: quoted with where to read it. Kept apart, so a session's report never holds them.
    quotes: str = ""

    @property
    def decision(self) -> str:
        """What the agent is told: the text and the quotes it rests on."""
        return self.text + self.quotes


class VerdictError(ValueError):
    """The model's reply held no verdict this module can read."""


class StandInError(Exception):
    """The judgement could not be made; the turn ends as it would have."""

    def __init__(self, why: str, cost_usd: float | None = None) -> None:
        super().__init__(why)
        #: What the failed call cost, when Claude Code named it.
        self.cost_usd = cost_usd


def reason_for(text: str, case_id: int) -> str:
    """The reason the hook gives the agent for a settled hand-off, which is recorded
    as the case ``case_id``."""
    return (
        f"{REASON_PREFIX}{text}{REASON_SUFFIX} "
        f"{_CASE_OPENING} {case_id}; `{case_command(case_id)}` shows it."
    )


def case_named(after_suffix: str) -> int | None:
    """The case number in what follows ``REASON_SUFFIX`` in a reason; ``None`` for one
    that an older release gave."""
    found = _CASE_NUMBER.match(after_suffix)
    return None if found is None else int(found.group(1))


def hands_off(message: str) -> bool:
    """Whether a closing message hands anything to the user."""
    return HANDOFF_PATTERN.search(message) is not None


def handoff_line(message: str) -> str | None:
    """The last line of a closing message that hands something to the user, or ``None``
    when none does. The whole message is matched, as ``hands_off`` does: what a phrase
    means can depend on the line after it."""
    matches = list(HANDOFF_PATTERN.finditer(message))
    if not matches:
        return None
    start = message.rfind("\n", 0, matches[-1].start()) + 1
    return message[start:].partition("\n")[0].strip()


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


def instructions() -> str:
    """The stand-in's instructions, as shipped beside this module."""
    return Path(__file__).with_name(INSTRUCTIONS_FILE_NAME).read_text(encoding="utf-8")


def build_prompt(
    *,
    requests: list[str],
    answered: str | None,
    message: str,
    rules: str,
    memory: str,
    standing: str,
    cwd: str,
    said_numbers: Sequence[int | None],
    dialogs: str,
    decided: Sequence[str],
) -> str:
    """The one prompt the model is given; each part cut to its bound.

    ``requests`` are the user's last messages and slash commands, oldest first.
    ``answered`` is what the agent said just before the last of them, or ``None``.
    ``said_numbers`` has, for each of ``requests``, its record's number or ``None``;
    ``dialogs`` is the list of the session's dialog answers, already bounded.
    ``decided`` are the stand-in's own earlier decisions in this turn, oldest first.
    """
    requests_text = "\n\n".join(
        f"[{number} of {len(requests)}]{_said_mark(record)}\n"
        f"{_cut(request, REQUEST_MAX_CHARS)}"
        for number, (request, record) in enumerate(
            zip(requests, said_numbers, strict=True), start=1
        )
    )
    rules_text = _cut(rules, RULES_MAX_CHARS) or "(none found)"
    memory_text = _cut(memory, MEMORY_MAX_CHARS) or "(none found)"
    standing_text = _cut(standing, STANDING_MAX_CHARS) or "(none)"
    message_text = _cut(message, MESSAGE_MAX_CHARS)
    answered_text = (
        _cut_start(answered, ANSWERED_MAX_CHARS)
        if answered
        else "(nothing: it was the first thing the user said to this session)"
    )
    decided_text = "\n".join(f"- {decision}" for decision in decided) or "(none)"
    return (
        f"{instructions()}\n"
        f"=== The user's last messages, oldest first ===\n"
        f"{requests_text}\n\n"
        f"=== What the agent said just before their last message ===\n"
        f"{answered_text}\n\n"
        f"=== The user's rules (CLAUDE.md files) ===\n{rules_text}\n\n"
        f"=== The session's memory ===\n{memory_text}\n\n"
        f"=== The user's standing answers ===\n{standing_text}\n\n"
        f"=== The user's dialog answers in this session, newest first ===\n"
        f"{dialogs or '(none)'}\n\n"
        f"=== Your earlier decisions in this turn, oldest first ===\n"
        f"{decided_text}\n\n"
        f"=== The working directory ===\n{cwd}\n\n"
        f"=== The agent's closing message ===\n{message_text}\n"
    )


_JSON_OBJECT: Final = re.compile(r"\{.*\}", re.DOTALL)


def _named_number(value: object) -> int | None:
    """A standing answer's or a record's number, written as ``1``, ``"1"`` or
    ``"#1"``.

    Anything else is no number: a slip in this optional field loses the quote, never
    the verdict.
    """
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and (digits := value.strip().lstrip("#")).isdecimal():
        return int(digits)
    return None


def reply_object(reply: str) -> dict[str, object]:
    """The JSON object in a model's reply.

    Lenient about what surrounds the object (a code fence, a sentence before it), and
    strict about the object itself.

    Raises:
        VerdictError: There is none.
    """
    found = _JSON_OBJECT.search(reply)
    if found is None:
        raise VerdictError(f"no JSON object in the reply: {reply[:200]!r}")
    try:
        document = json.loads(found.group(0))
    except json.JSONDecodeError as error:
        raise VerdictError(f"the reply's object is not JSON: {error}") from error
    if not isinstance(document, dict):
        raise VerdictError("the reply's JSON is not an object")
    return cast("dict[str, object]", document)


def read_verdict(reply: str) -> Judgement:
    """The verdict in the model's reply.

    Raises:
        VerdictError: No object, an unknown verdict, or no text.
    """
    fields = reply_object(reply)
    verdict_text = fields.get("verdict")
    text = fields.get("text")
    try:
        verdict = Verdict(verdict_text)
    except ValueError as error:
        raise VerdictError(f"unknown verdict {verdict_text!r}") from error
    if not isinstance(text, str) or not text.strip():
        raise VerdictError("the verdict has no text")
    return Judgement(
        verdict=verdict,
        text=text.strip(),
        standing=_named_number(fields.get("standing")),
        said=_named_number(fields.get("said")),
    )
