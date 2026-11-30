"""The stand-in at the end of an agent's turn: settle what it hands the user.

A Claude Code ``Stop`` hook gives this the agent's closing message. When the message
hands something to the user (a question, a choice, a "want me to"), the stand-in asks a
model, with the user's own last requests, their rules, the session's memory and their
standing answers in front of it, whether those settle it. If they do, the hook sends
the agent back to work with the decision instead of letting the turn end. If they do
not, the turn ends and the user sees the question as before.

The stand-in settles what stands between the agent and work the user asked for. It never
starts work they did not ask for: a summary's "next step" is a record, not a request,
and a question whether to start something is the user's to answer (slice 268, D4).

This module holds the pure parts: spotting a hand-off, building the prompt and
reading the model's verdict. The process boundary is ``cli.stand_in_command``.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from enum import StrEnum
from typing import Final, cast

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
    r"|\bi need\b|\bneed (?:you|your)\b|\bup to you\b|\byes or no\b|\bgo ahead\b",
    re.IGNORECASE,
)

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
    "and say so when you end your turn."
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


class VerdictError(ValueError):
    """The model's reply held no verdict this module can read."""


def reason_for(text: str) -> str:
    """The reason the hook gives the agent for a settled hand-off."""
    return f"{REASON_PREFIX}{text}{REASON_SUFFIX}"


def hands_off(message: str) -> bool:
    """Whether a closing message hands anything to the user."""
    return HANDOFF_PATTERN.search(message) is not None


def _cut(text: str, bound: int) -> str:
    if len(text) <= bound:
        return text
    return text[:bound] + "\n[... cut for length ...]"


def _cut_start(text: str, bound: int) -> str:
    if len(text) <= bound:
        return text
    return "[... start cut for length ...]\n" + text[-bound:]


INSTRUCTIONS: Final = """\
You are Amoeba's stand-in. You answer in place of the user, the lead engineer who runs \
many AI coding agents, from their record: their messages, rules, memory and standing \
answers. You speak as yourself and never as them. An agent has just ended its turn \
with the message below. Decide whether it hands the user \
something that stands between the agent and work they asked for, and that their rules, \
memory and standing answers already settle, or that any competent senior engineer on \
their team would simply decide.

What they asked for is in their own last messages, given below. The last one governs; \
the earlier ones only say what a short last one ("yes", "go on") refers to. You are \
also given what the agent said just before their last message. A short reply such as \
"yes" or "go ahead" approves what that message asked them, and only that. Work the \
agent listed or planned there without asking them about it, and any next step it names \
for itself in its closing message, is the agent's plan, never their request. You never \
start work they did not ask for. It is the user's ("for_pm"), and the turn ends, \
whenever:
- Their last message asks for no work: a question, a remark, a status request, a \
summary or context restore, or an instruction to wait, hold or take no action. The \
agent's reply to it is the whole job. A restore asks only for the context to be \
loaded, and the session then waits for them.
- The closing message asks whether to start something (run a pipeline, a review, a \
build). Starting work takes the user's own words and you cannot give them. A question \
inside work already under way, a resume included, is still yours to settle.
- The agent offers, lists or proposes work they have not asked for: a "next step", \
"remaining work", "I could also", "if you want it", "not started". A summary or \
status report records state. Its next-step lines are never a request from them and \
never a decision of theirs, whatever their rules say about not asking them questions.
- An instruction to wait or take no action is in force, from them or from the command \
they ran. Nothing in their rules, memory or standing answers overrides it.
- The work they asked for is finished and the message only reports it.

Inside work they did ask for, their standing instruction applies: when an agent \
reaches a "PM decision", pretend to be the user and make the decision. Questions \
reaching them about work they already asked for are the failure measure: zero is the \
goal. Routine \
choices, confirmations of routine work, "want me to continue" with the work they asked \
for, option lists with an obvious recommendation, bookkeeping, and rare cases that \
already end in a named command are all yours to settle.

Asking the user whether it may ask, tell or message another agent or session, about \
work they asked for, is always yours to settle, and the decision is: message that \
session directly, now. Whether that other session needs their sign-off for its own \
action (a release, a push) is that session's question to raise, never this agent's. \
The user is not the relay between two sessions, and a question on both ends is two \
questions too many.

Also the user's ("for_pm"): an answer that changes product scope, spends real money \
beyond the work already asked for, deletes or overwrites data that cannot be \
recovered, publishes or sends something outside the machine that they have not asked \
for, or needs a fact only they have (a password, a machine name, a preference never \
stated anywhere below).

"settled" sends the agent back to work, so it always names work to do now. When your \
decision is that the agent does nothing, starts nothing or waits, the verdict is \
"for_pm": that is what lets the turn end.

Reply with one JSON object and nothing else:
{"verdict": "settled", "text": "<the decision, as a direct instruction to the agent: \
what to do now, in one to four plain sentences, in your own voice, adding no work \
beyond what the user asked for; name what settles it (which message, rule, memory \
entry or standing answer of theirs)>"}
or
{"verdict": "for_pm", "text": "<one sentence: why this is the user's>"}
"""


def build_prompt(
    *,
    requests: list[str],
    answered: str | None,
    message: str,
    rules: str,
    memory: str,
    standing: str,
    cwd: str,
) -> str:
    """The one prompt the model is given; each part cut to its bound.

    ``requests`` are the user's last messages and slash commands, oldest first.
    ``answered`` is what the agent said just before the last of them, or ``None``.
    """
    requests_text = "\n\n".join(
        f"[{number} of {len(requests)}]\n{_cut(request, REQUEST_MAX_CHARS)}"
        for number, request in enumerate(requests, start=1)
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
    return (
        f"{INSTRUCTIONS}\n"
        f"=== The user's last messages, oldest first; the last governs ===\n"
        f"{requests_text}\n\n"
        f"=== What the agent said just before their last message ===\n"
        f"{answered_text}\n\n"
        f"=== The user's rules (CLAUDE.md files) ===\n{rules_text}\n\n"
        f"=== The session's memory ===\n{memory_text}\n\n"
        f"=== The user's standing answers ===\n{standing_text}\n\n"
        f"=== The working directory ===\n{cwd}\n\n"
        f"=== The agent's closing message ===\n{message_text}\n"
    )


_JSON_OBJECT: Final = re.compile(r"\{.*\}", re.DOTALL)


def read_verdict(reply: str) -> Judgement:
    """The verdict in the model's reply.

    Lenient about what surrounds the object (a code fence, a sentence before it), and
    strict about the object itself.

    Raises:
        VerdictError: No object, an unknown verdict, or no text.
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
    fields = cast("dict[str, object]", document)
    verdict_text = fields.get("verdict")
    text = fields.get("text")
    try:
        verdict = Verdict(verdict_text)
    except ValueError as error:
        raise VerdictError(f"unknown verdict {verdict_text!r}") from error
    if not isinstance(text, str) or not text.strip():
        raise VerdictError("the verdict has no text")
    return Judgement(verdict=verdict, text=text.strip())
