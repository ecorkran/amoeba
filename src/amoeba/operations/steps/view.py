"""``view_code`` and ``view_sign_out_all``: the hub side of ``amoeba view`` (380, D2).

Only the SHA-256 hash of a code is stored; the code itself is in the reply and
nowhere else.
"""

from __future__ import annotations

from amoeba.operations.steps.context import StepContext
from amoeba.operations.steps.models_view import (
    ViewCodeReply,
    ViewCodeRequest,
    ViewSignOutAllReply,
    ViewSignOutAllRequest,
)
from amoeba.store.machines import hash_token
from amoeba.store.view_sign_ins import (
    delete_expired_view,
    insert_code,
    new_secret,
    sign_out_all,
)


def view_code(context: StepContext, request: ViewCodeRequest) -> ViewCodeReply:
    """Sweep what has expired (a local home has no call scope to do it), then make a
    code for the acting machine's owner and keep its hash."""
    del request
    transaction, now = context.transaction, context.now
    delete_expired_view(transaction, now)
    code = new_secret()
    expires_at = insert_code(transaction, hash_token(code), now)
    return ViewCodeReply(code=code, expires_at=expires_at)


def view_sign_out_all(
    context: StepContext, request: ViewSignOutAllRequest
) -> ViewSignOutAllReply:
    """End every code and sign-in; say how many sign-ins were still live."""
    del request
    return ViewSignOutAllReply(
        signed_out=sign_out_all(context.transaction, context.now)
    )
