"""The one call to the model that labels and grades (slice 321, D6 and D7)."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, ValidationError

from amoeba.operations.claude_call import call_claude
from amoeba.operations.stand_in import StandInError, VerdictError, reply_object
from amoeba.operations.stand_in_reply import CallResult, cost_in, read_result
from replay.settings import LABEL_MODEL


class CallFailed(Exception):
    """A call that gave nothing to use. Its text holds none of a hand-off's."""

    def __init__(self, why: str, cost_usd: float | None) -> None:
        super().__init__(why)
        #: ``None`` when Claude Code named none.
        self.cost_usd = cost_usd


def ask_strong_model[M: BaseModel](
    prompt: str,
    answer: type[M],
    *,
    cwd: Path,
    tools: str,
    seconds: float,
    max_cost_usd: float,
) -> tuple[M, CallResult]:
    """The model's reply as an ``answer``, with what the call cost and took. It has
    ``tools`` in ``cwd`` alone, and none of the user's settings.

    Raises:
        CallFailed: The call failed, or its reply is no such answer.
    """
    # An entry's text may hold half a character, which cannot be sent.
    sendable = prompt.encode("utf-8", errors="replace").decode("utf-8")
    try:
        output = call_claude(
            sendable,
            LABEL_MODEL,
            seconds,
            cwd=cwd,
            tools=tools,
            max_cost_usd=max_cost_usd,
            isolated=True,
        )
    except StandInError as error:
        raise CallFailed(str(error), error.cost_usd) from error
    try:
        result = read_result(output)
        return answer.model_validate(reply_object(result.text)), result
    except (VerdictError, ValidationError):
        # Their own words hold the reply's, which may hold the entry's.
        raise CallFailed("the reply cannot be read", cost_in(output)) from None
