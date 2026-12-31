"""The tool rows of ``carry_on`` and ``carry_stop`` (slice 325). Appended to ``TOOLS``.

``carry_on`` records what the user said and is checked against their own words, so its
description asks for exactly those and names what a refusal is answered with.
"""

from __future__ import annotations

from typing import Final

from amoeba.mcp.tool_spec import RunMode, ToolSpec
from amoeba.operations.mandate_models import CarryOnRequest, CarryStopRequest
from amoeba.operations.names import OperationName

#: What an agent does when either timed out: both are safe to make again.
AGAIN_ADVICE: Final = (
    "it may still complete; make the same call again, which answers `unchanged` when "
    "the first one did"
)

MANDATE_TOOLS: Final = (
    ToolSpec(
        name=OperationName.CARRY_ON,
        request_model=CarryOnRequest,
        takes_directory=True,
        mode=RunMode.IN_PROCESS,
        description=(
            "Record that the user told a session to carry on with an initiative of the "
            "repo at `directory`, slice after slice. `said` is the number of their "
            "message (from `said`); the session it was typed in does the work. Give "
            "exactly what they said and nothing they did not: `order` `slices` (each "
            "slice end to end) or `phases` (every design, then every task breakdown, "
            "then every build), left out when they named none; every place to stop in "
            "`stops`, each a `slice` and the `phase` to stop before; how far to go in "
            "`through` and `last_slice`; and in `conditions`, in their own words, "
            "anything else to stop at. A model that does not see this call reads their "
            "words too. `not_what_was_said` quotes what differs: mend the call, or ask "
            "them. `order_missing` gives the question to ask them; name their answer's "
            "number beside the first one. To change it later, call again with their "
            "newer words named too. When it is `given`, end your turn: start no step "
            "yourself. Same request and result as `amoeba carry-on`."
        ),
        timeout_advice=AGAIN_ADVICE,
    ),
    ToolSpec(
        name=OperationName.CARRY_STOP,
        request_model=CarryStopRequest,
        takes_directory=False,
        mode=RunMode.IN_PROCESS,
        description=(
            "Stop carrying on, when the user says so: end the `mandate` with this "
            "number (from `list` with `subject` `mandates`). No further step is given. "
            "The run under way goes on by itself, and the result names it as `run`. "
            "Same request and result as `amoeba carry-stop`."
        ),
        timeout_advice=AGAIN_ADVICE,
    ),
)
