"""The failures an operation may raise that a door reports instead of crashing on
(slice 260, D8).

``wiring.OPERATIONAL_ERRORS`` is these five plus the errors of the door's own steps
(join, the client file, the call). The hub may not import ``wiring``, so the five
live here, defined once, and the hub refuses a call as ``hub_error`` when its
operation raises one of them.
"""

from __future__ import annotations

from typing import Final

from amoeba.config.home import AmoebaHomeError
from amoeba.config.user_config import ConfigError
from amoeba.store.errors import StoreError
from amoeba.upstream.squadron.errors import SquadronError


class ContextForgeError(Exception):
    """``cf`` is not working: not a member, and not a non-member either."""


class DeadlineError(Exception):
    """The config lets an ``answer`` run past the MCP call deadline."""


#: The refusals a hub part makes itself (slice 261, D12). Plain strings, so
#: ``operations`` imports nothing from ``wire``; a test pins each to a
#: ``RefusalCode`` value.
MALFORMED_CALL: Final = "malformed_call"
NOT_SERVED: Final = "not_served"
#: A page write for a question that does not wait on the PM (383 D4).
NOT_WAITING: Final = "not_waiting"


class CallRefused(Exception):  # noqa: N818 - named for the refusal, as designed
    """A hub part refuses the call: a missing or bad gathered value, or an
    operation the door does not serve yet.

    Not in ``OPERATION_ERRORS``: only the hub's handlers catch it, and with no client
    file it is a bug that nothing catches (D12).
    """

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def stderr_text(error: Exception) -> str:
    """What a door prints after ``error: `` on stderr. A missing config reads as an
    instruction, with no exception name; every other failure is named by its type."""
    if isinstance(error, ConfigError) and error.missing_file:
        return str(error)
    return f"{type(error).__name__}: {error}"


#: Config, home, Context Forge, Squadron and store failures.
OPERATION_ERRORS: Final = (
    AmoebaHomeError,
    ConfigError,
    ContextForgeError,
    DeadlineError,
    SquadronError,
    StoreError,
)
