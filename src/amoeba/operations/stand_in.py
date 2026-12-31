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
not name.

This module holds the pure parts: spotting a hand-off, reading the model's verdict and
what an agent is told. ``stand_in_prompt`` builds the prompt, and the process boundary
is ``cli.stand_in_command``.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from enum import StrEnum
from typing import Final, cast

from amoeba.look_ups.models import LookUp
from amoeba.operations.already_done import Done, read_done
from amoeba.operations.shown_commands import case_command
from amoeba.store.case_values import CaseNeeds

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

#: The longest closing message put in the prompt; ``stand_in_prompt`` has the others.
MESSAGE_MAX_CHARS: Final = 12_000
#: The bound on each one of the user's messages, so a long one never cuts the last.
REQUEST_MAX_CHARS: Final = 4_000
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


@dataclass(frozen=True)
class StandingAnswer:
    """One of the user's active standing answers, as the stand-in is shown it."""

    number: int
    reach: str
    given: str
    text: str


class Verdict(StrEnum):
    SETTLED = "settled"
    #: What the message asks about is done, and a look-up shows it.
    ALREADY_DONE = "already_done"
    FOR_PM = "for_pm"

    @property
    def sends_back(self) -> bool:
        """Whether the agent goes on instead of its turn ending."""
        return self is not Verdict.FOR_PM


@dataclass(frozen=True)
class Judgement:
    verdict: Verdict
    #: For ``settled``: what the agent is told to do. For ``already_done``: what is
    #: done, and where that shows. For ``for_pm``: why it is the user's.
    text: str
    #: The number of the standing answer the decision rests on, when one does.
    standing: int | None = None
    #: The number of the record of the user's words it rests on, when one does.
    said: int | None = None
    #: The numbers of the look-ups it rests on.
    look_ups: tuple[int, ...] = ()
    #: The path of the rules file it rests on, when one does.
    rule: str | None = None
    #: What the code adds after ``text``: each thing the decision rests on, with what is
    #: needed to check it. Kept apart, so a session's report never holds them.
    quotes: str = ""
    #: For ``already_done``: what is done, when the reply named something of the list.
    done: Done | None = None
    #: For ``for_pm``, and null for the others: what the question needs of the user,
    #: the question in one sentence, and what Amoeba would do (324, D3).
    needs: CaseNeeds | None = None
    question: str | None = None
    recommendation: str | None = None

    @property
    def decision(self) -> str:
        """What the agent is told: the text and the quotes it rests on."""
        return self.text + self.quotes


class VerdictError(ValueError):
    """The model's reply held no verdict this module can read."""


class StandInError(Exception):
    """The judgement could not be made; the turn ends as it would have."""

    def __init__(
        self,
        why: str,
        cost_usd: float | None = None,
        look_ups: tuple[LookUp, ...] = (),
    ) -> None:
        super().__init__(why)
        #: What the failed call cost, when Claude Code named it.
        self.cost_usd = cost_usd
        #: What the judge had looked up until then.
        self.look_ups = look_ups


class CostLimitReached(StandInError):
    """The model call was stopped because it had cost as much as it may."""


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


_JSON_OBJECT: Final = re.compile(r"\{.*\}", re.DOTALL)
_WORDS: Final = re.compile(r"[a-z]+")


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


def _named_numbers(value: object) -> tuple[int, ...]:
    """The numbers in a list, or the one that stands alone, each read as
    ``_named_number`` does."""
    values = cast("list[object]", value) if isinstance(value, list) else [value]
    numbers = [_named_number(each) for each in values]
    return tuple(dict.fromkeys(number for number in numbers if number is not None))


def _named_path(value: object) -> str | None:
    """A path without the marks a model may leave around it. Anything but a text is no
    path, as a slip in ``_named_number`` is no number."""
    return (
        value.strip().strip("`\"'").strip() or None if isinstance(value, str) else None
    )


def _named_needs(value: object) -> CaseNeeds:
    """What a question needs of the user. Anything but one of the four is a decision, so
    a slip shows a question and never hides one."""
    if not isinstance(value, str):
        return CaseNeeds.DECISION
    try:
        return CaseNeeds("_".join(_WORDS.findall(value.lower())))
    except ValueError:
        return CaseNeeds.DECISION


def _named_text(value: object) -> str | None:
    return value.strip() or None if isinstance(value, str) else None


def reply_object(reply: str) -> dict[str, object]:
    """The JSON object in a model's reply.

    Lenient about what surrounds the object (a code fence, a sentence before it), and
    strict about the object itself.

    Raises:
        VerdictError: There is none. It says what is wrong and holds nothing of the
            reply, since what the model wrote may quote the user.
    """
    found = _JSON_OBJECT.search(reply)
    if found is None:
        raise VerdictError("no JSON object in the reply")
    try:
        document = json.loads(found.group(0))
    except json.JSONDecodeError as error:
        # The decoder's own error holds the whole reply, so it is no cause of this one.
        at = f"line {error.lineno}, column {error.colno}"
        raise VerdictError(f"the reply's object is not JSON: at its {at}") from None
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
    except ValueError:
        # That error names the verdict, which is the model's own text.
        raise VerdictError("the reply's verdict is none of those asked for") from None
    if not isinstance(text, str) or not text.strip():
        raise VerdictError("the verdict has no text")
    left = verdict is Verdict.FOR_PM
    return Judgement(
        verdict=verdict,
        text=text.strip(),
        standing=_named_number(fields.get("standing")),
        said=_named_number(fields.get("said")),
        look_ups=_named_numbers(fields.get("look_ups")),
        rule=_named_path(fields.get("rule")),
        done=read_done(fields.get("done")) if verdict is Verdict.ALREADY_DONE else None,
        needs=_named_needs(fields.get("needs")) if left else None,
        question=_named_text(fields.get("question")) if left else None,
        recommendation=_named_text(fields.get("recommendation")) if left else None,
    )
