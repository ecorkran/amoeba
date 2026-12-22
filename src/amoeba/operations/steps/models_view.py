"""The two steps behind ``amoeba view`` (slice 380, D2, D8).

Neither request holds a field: the hub stamps the time with its own clock and the
code's owner is the caller's machine's. Neither keeps a result for a repeated call,
since a kept result of ``view_code`` would put the code itself in ``call_results``.
"""

from __future__ import annotations

from datetime import datetime
from typing import Final

from amoeba.operations.steps.model_base import Step, StepModel


class ViewCodeRequest(StepModel):
    """No fields."""


class ViewCodeReply(StepModel):
    """The code the person holds, and when it ends."""

    code: str
    expires_at: datetime


class ViewSignOutAllRequest(StepModel):
    """No fields."""


class ViewSignOutAllReply(StepModel):
    #: How many sign-ins had not expired.
    signed_out: int


#: Needs the config so that, when it cannot load, ``amoeba view`` fails in the
#: terminal and prints no link (D2).
VIEW_CODE: Final = Step(
    "view_code",
    ViewCodeRequest,
    ViewCodeReply,
    writes=True,
    keeps_result=False,
    needs_config=True,
)
VIEW_SIGN_OUT_ALL: Final = Step(
    "view_sign_out_all",
    ViewSignOutAllRequest,
    ViewSignOutAllReply,
    writes=True,
    keeps_result=False,
    needs_config=False,
)
