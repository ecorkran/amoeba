"""What Claude Code printed for a call (slice 320; slice 322, D1). Pure.

The line of type ``result`` is one object: the model's text in ``result``, and what the
call cost and took. The text goes to ``read_verdict``; the cost and the time go on the
case. With ``--output-format json`` that is all. With ``stream-json`` the lines before
it hold the tools the model was given, each of its look-ups and each answer, and a line
on the session's state can follow it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Literal

from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError

from amoeba.look_ups.models import (
    KEPT_ANSWER_MAX_CHARS,
    LOOK_UPS_MAX,
    NO_MORE,
    LookUp,
    LookUpHeader,
    LookUpName,
    tool_name,
)
from amoeba.operations.stand_in import Judgement, VerdictError, read_verdict

_MS_PER_SECOND: Final = 1000
#: The most of a failed call's own words that an error repeats.
_FAILURE_MAX_CHARS: Final = 500


@dataclass(frozen=True)
class ModelReply:
    """One judgement, with what the call that made it cost and took. ``None`` is a
    number Claude Code did not give."""

    judgement: Judgement
    cost_usd: float | None
    seconds: float | None
    #: Everything the judge looked up for it, whether or not it rests on it.
    look_ups: tuple[LookUp, ...] = ()


class _Envelope(BaseModel):
    """The fields read from Claude Code's object (seen on 2.1.357, 2026-12-28). A call
    that was stopped has ``errors`` and no ``result``."""

    model_config = ConfigDict(extra="ignore", allow_inf_nan=False)

    type: Literal["result"]
    result: str | None = None
    errors: list[str] = []
    subtype: str | None = None
    is_error: bool = False
    total_cost_usd: float | None = Field(default=None, ge=0)
    duration_ms: float | None = Field(default=None, ge=0)


#: What ``subtype`` says of a call that reached its cost limit.
_COST_LIMIT_SUBTYPE: Final = "error_max_budget_usd"


def _envelope(output: str) -> _Envelope | None:
    """The last line that is the object of a call's result; ``None`` when there is none,
    and each caller says what that means."""
    for line in reversed(output.split("\n")):
        try:
            return _Envelope.model_validate_json(line)
        except ValidationError:
            continue  # another kind of line, or half of one
    return None


def failure_words(stdout: str, stderr: str) -> str:
    """Why a call that failed did: Claude Code says it in the object, or on stderr."""
    envelope = _envelope(stdout)
    words = envelope and (envelope.result or "; ".join(envelope.errors))
    return (words or stderr).strip()[-_FAILURE_MAX_CHARS:]


def cost_in(output: str) -> float | None:
    """What a call cost, by what it printed, failed or not; ``None`` when it does not
    say."""
    envelope = _envelope(output)
    return envelope and envelope.total_cost_usd


def at_cost_limit(output: str) -> bool:
    """Whether the call was stopped because it had cost as much as it may."""
    envelope = _envelope(output)
    return envelope is not None and envelope.subtype == _COST_LIMIT_SUBTYPE


@dataclass(frozen=True)
class CallResult:
    """What a call that succeeded gave. ``None`` is a number Claude Code did not
    give."""

    text: str
    cost_usd: float | None
    seconds: float | None


def read_result(output: str) -> CallResult:
    """The model's text in what Claude Code printed, with the call's cost and time.

    Raises:
        VerdictError: The output is no such object, or says the call failed.
    """
    envelope = _envelope(output)
    if envelope is not None and envelope.is_error:
        raise VerdictError(f"the model call failed: {failure_words(output, '')}")
    if envelope is None or envelope.result is None:
        raise VerdictError("the model call printed no result object")
    milliseconds = envelope.duration_ms
    return CallResult(
        envelope.result,
        envelope.total_cost_usd,
        None if milliseconds is None else milliseconds / _MS_PER_SECOND,
    )


def read_reply(output: str) -> ModelReply:
    """The judgement in what Claude Code printed, with its cost, its time and what was
    looked up for it.

    Raises:
        VerdictError: The output is no such object, says the call failed, or holds no
            readable verdict.
    """
    result = read_result(output)
    return ModelReply(
        read_verdict(result.text),
        result.cost_usd,
        result.seconds,
        look_ups_in(output),
    )


# --- the look-ups ------------------------------------------------------------------

#: The most of an argument's name or value that is kept, and how many arguments. The
#: tools have fewer and shorter ones, so what is cut could not be looked up either.
_ARGUMENT_MAX_CHARS: Final = 1_000
_ARGUMENTS_MAX: Final = 10


class _Part(BaseModel):
    model_config = ConfigDict(extra="ignore")


class _Asked(_Part):
    """A tool call of the model's."""

    type: Literal["tool_use"]
    id: str
    name: str
    input: dict[str, JsonValue]


class _Text(_Part):
    text: str = ""


class _Answered(_Part):
    """The result of one."""

    type: Literal["tool_result"]
    tool_use_id: str
    content: str | list[_Text] = ""

    @property
    def text(self) -> str:
        if isinstance(self.content, str):
            return self.content
        return "".join(part.text for part in self.content)


class _Message(_Part):
    #: A list of parts of several types; what is no part of ours is passed over.
    content: str | list[_Asked | _Answered | dict[str, JsonValue]] = ""


class _Line(_Part):
    message: _Message | None = None
    #: The names of the model's tools, on the first line.
    tools: list[str] | None = None


def _lines(output: str) -> list[_Line]:
    """The lines that can be read. One that cannot is passed over: a call that was
    killed may leave half a line."""
    lines: list[_Line] = []
    for line in output.split("\n"):
        try:
            lines.append(_Line.model_validate_json(line))
        except ValidationError:
            continue  # as the docstring says
    return lines


def tools_in(output: str) -> frozenset[str] | None:
    """The tools the model was given; ``None`` when the output does not say."""
    return next(
        (frozenset(line.tools) for line in _lines(output) if line.tools is not None),
        None,
    )


def look_ups_in(output: str) -> tuple[LookUp, ...]:
    """The look-ups the model made, by their numbers. One with no answer is unknown and
    has the first number that no other has; one that was refused is none."""
    asked: list[_Asked] = []
    answers: dict[str, str] = {}
    for line in _lines(output):
        if line.message is None or isinstance(line.message.content, str):
            continue
        for part in line.message.content:
            if isinstance(part, _Asked):
                asked.append(part)
            elif isinstance(part, _Answered):
                answers[part.tool_use_id] = part.text
    names = {tool_name(name): name for name in LookUpName}
    finished: dict[int, LookUp] = {}
    others: list[tuple[LookUpName, _Asked]] = []
    for call in asked:
        name, answer = names.get(call.name), answers.get(call.id)
        if name is None or answer == NO_MORE:
            continue
        header, text = _split(answer or "")
        if header is None or header.look_up in finished:
            others.append((name, call))
        else:
            finished[header.look_up] = _finished(name, call, header, text)
    free = [n for n in range(1, LOOK_UPS_MAX + 1) if n not in finished]
    unfinished = {
        number: _unfinished(number, name, call, answers.get(call.id, ""))
        for number, (name, call) in zip(free, others, strict=False)
    }
    return tuple(look_up for _, look_up in sorted((finished | unfinished).items()))


def _split(answer: str) -> tuple[LookUpHeader | None, str]:
    first, _, text = answer.partition("\n")
    try:
        return LookUpHeader.model_validate_json(first), text
    except ValidationError:
        return None, answer  # Claude Code's own words, not an answer of the server's


def _finished(
    name: LookUpName, call: _Asked, header: LookUpHeader, text: str
) -> LookUp:
    return LookUp(
        number=header.look_up,
        name=name,
        arguments=_kept_arguments(call.input),
        known=header.known,
        fact=header.fact,
        answer=text[:KEPT_ANSWER_MAX_CHARS],
        cut=header.cut or len(text) > KEPT_ANSWER_MAX_CHARS,
        seconds=header.seconds,
    )


def _unfinished(number: int, name: LookUpName, call: _Asked, words: str) -> LookUp:
    return LookUp(
        number=number,
        name=name,
        arguments=_kept_arguments(call.input),
        known=False,
        fact="",
        answer=words[:KEPT_ANSWER_MAX_CHARS],
        cut=len(words) > KEPT_ANSWER_MAX_CHARS,
        seconds=None,
    )


def _kept_arguments(given: dict[str, JsonValue]) -> dict[str, JsonValue]:
    """The arguments, bounded, so that no length of them can refuse the case's
    settling. A value that is a list or an object fits no tool and is not kept."""
    kept: dict[str, JsonValue] = {}
    for name, value in list(given.items())[:_ARGUMENTS_MAX]:
        if isinstance(value, str):
            value = value[:_ARGUMENT_MAX_CHARS]
        elif isinstance(value, dict | list):
            value = "…"
        kept[name[:_ARGUMENT_MAX_CHARS]] = value
    return kept
