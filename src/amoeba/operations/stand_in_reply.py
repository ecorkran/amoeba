"""The judge's reply as Claude Code prints it with ``--output-format json`` (slice 320).
Pure.

Claude Code prints one object: the model's text in ``result``, and what the call cost
and took. The text goes to ``read_verdict``; the cost and the time go on the case.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from pydantic import BaseModel, ConfigDict, Field, ValidationError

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


class _Envelope(BaseModel):
    """The fields read from Claude Code's object (seen on 2.1.357, 2026-12-27)."""

    model_config = ConfigDict(extra="ignore", allow_inf_nan=False)

    result: str
    is_error: bool = False
    total_cost_usd: float | None = Field(default=None, ge=0)
    duration_ms: float | None = Field(default=None, ge=0)


def _envelope(output: str) -> _Envelope | None:
    try:
        return _Envelope.model_validate_json(output.strip())
    except ValidationError:
        return None  # not Claude Code's object: each caller says what that means


def failure_words(stdout: str, stderr: str) -> str:
    """Why a call that failed did: Claude Code says it in the object, or on stderr."""
    envelope = _envelope(stdout)
    words = stderr if envelope is None else envelope.result
    return words.strip()[-_FAILURE_MAX_CHARS:]


class _Cost(BaseModel):
    """The one field a call that was stopped may print without a ``result``."""

    model_config = ConfigDict(extra="ignore", allow_inf_nan=False)

    total_cost_usd: float = Field(ge=0)


def cost_in(output: str) -> float | None:
    """What a call cost, by what it printed, failed or not; ``None`` when it does not
    say."""
    try:
        return _Cost.model_validate_json(output.strip()).total_cost_usd
    except ValidationError:
        return None  # nothing printed, or no cost in it: the caller has a rule for it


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
    if envelope is None:
        raise VerdictError("the model call printed no result object")
    if envelope.is_error:
        raise VerdictError(f"the model call failed: {failure_words(output, '')}")
    milliseconds = envelope.duration_ms
    return CallResult(
        envelope.result,
        envelope.total_cost_usd,
        None if milliseconds is None else milliseconds / _MS_PER_SECOND,
    )


def read_reply(output: str) -> ModelReply:
    """The judgement in what Claude Code printed, with its cost and time.

    Raises:
        VerdictError: The output is no such object, says the call failed, or holds no
            readable verdict.
    """
    result = read_result(output)
    return ModelReply(read_verdict(result.text), result.cost_usd, result.seconds)
