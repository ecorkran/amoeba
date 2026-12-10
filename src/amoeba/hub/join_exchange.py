"""The hub's side of the join exchange, ``POST /join`` (slice 270, D1 and D4).

The one call the hub answers without a token. A caller proves it knows the machine's
waiting code: the hub compares the client's proof with an HMAC made from the key
``amoeba hub invite`` stored, and on a match makes the machine's token, stores its
hash, clears the code and answers with the token and its own proof. The hub never
stretches a code (``derive_key`` is the client's and ``invite``'s job), so a caller
without a token can never make it spend more than one HMAC.

``handle_join`` is a plain function the web app runs in a worker thread, like
``handle_call``. A failure is a reply, not a raise. Every refusal of a code is
``join_refused`` with one message, whatever the cause, so the reply does not tell a
caller without the code why it failed or whether the machine exists; the operator
sees the cause in the hub log.
"""

from __future__ import annotations

import logging
import secrets
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Final

from pydantic import ValidationError

from amoeba.hub.call_refusals import CallReply, Refuser
from amoeba.hub.calls import CALL_ORDER, door_version_message, lookup_header
from amoeba.store.machine_invites import (
    MachineInvite,
    clear_invite,
    count_wrong_try,
    read_invite,
    spend_invite,
)
from amoeba.store.machines import hash_token
from amoeba.store.store import Store, Transaction
from amoeba.wire.join_code import (
    INVITE_WRONG_TRIES_MAX,
    KEY_BYTES,
    JoinRequest,
    client_proof,
    hub_proof,
    proofs_match,
)
from amoeba.wire.protocol import (
    DONE_STATUS,
    HEADER_DOOR_VERSION,
    MAX_CALL_BYTES,
    RefusalCode,
    done_reply,
)
from amoeba.wire.times import DOOR_VERSION

LOGGER: Final = logging.getLogger(__name__)

#: How many bytes of randomness a token carries: 256 bits.
TOKEN_BYTES: Final = 32

#: What a refused join with no key to test against is compared with, so the reply
#: takes the same time for a name with no machine as for a machine with no code. A
#: machine with a waiting code takes a write transaction, so its reply is slower: the
#: time can tell that a code waits for a name, the reply cannot.
FIXED_COMPARISON_KEY: Final = b"\x00" * KEY_BYTES

#: The one text every ``join_refused`` carries; ``<machine>`` is the name asked for.
MACHINE_SLOT: Final = "<machine>"
JOIN_REFUSED_MESSAGE: Final = (
    f"the hub did not accept the code for {MACHINE_SLOT}: it was mistyped, has "
    "expired, was already used, or was replaced. Type it again, or run "
    f"`amoeba hub invite {MACHINE_SLOT}` on the hub for a new code."
)

#: The result's keys: the fields of ``JoinResult`` (``wire/join_code.py``), which the
#: client parses the reply into.
RESULT_TOKEN_KEY: Final = "token"
RESULT_HUB_PROOF_KEY: Final = "hub_proof"


class JoinRefusalCause(StrEnum):
    """Why a join was refused: written to the hub log, never to the caller."""

    UNKNOWN_MACHINE = "unknown_machine"
    NO_CODE = "no_code"
    EXPIRED = "expired"
    WRONG_CODE = "wrong_code"
    TRIES_USED_UP = "tries_used_up"


@dataclass(frozen=True)
class JoinPost:
    """One ``POST /join`` as the web app received it."""

    #: Header names as received; looked up case-insensitively.
    headers: Mapping[str, str]
    body: bytes
    #: The caller's address, for the refusal log line.
    peer: str


@dataclass(frozen=True)
class _Verdict:
    """What the write transaction decided: a reply to give, or a cause to refuse."""

    reply: CallReply | None = None
    cause: JoinRefusalCause | None = None


def _refuse_join(refuser: Refuser, machine: str, cause: JoinRefusalCause) -> CallReply:
    return refuser.refuse(
        RefusalCode.JOIN_REFUSED,
        JOIN_REFUSED_MESSAGE.replace(MACHINE_SLOT, machine),
        machine,
        cause.value,
    )


def _is_right(key: bytes, request: JoinRequest) -> bool:
    return proofs_match(
        client_proof(key, bytes.fromhex(request.nonce)),
        bytes.fromhex(request.proof),
    )


def _decide(transaction: Transaction, request: JoinRequest, now: datetime) -> _Verdict:
    """D4 step 4, in the write transaction, from a fresh read of the row."""
    invite = read_invite(transaction, request.machine)
    if invite is None or invite.key is None:
        # Spent or cleared between the plain read and the lock.
        return _Verdict(cause=JoinRefusalCause.NO_CODE)
    if invite.expires_at is not None and now >= invite.expires_at:
        clear_invite(transaction, request.machine)
        return _Verdict(cause=JoinRefusalCause.EXPIRED)
    if not _is_right(invite.key, request):
        return _Verdict(cause=_count_wrong(transaction, request.machine))
    return _Verdict(reply=_spend(transaction, request, invite.key))


def _count_wrong(transaction: Transaction, machine: str) -> JoinRefusalCause:
    if count_wrong_try(transaction, machine) >= INVITE_WRONG_TRIES_MAX:
        clear_invite(transaction, machine)
        return JoinRefusalCause.TRIES_USED_UP
    return JoinRefusalCause.WRONG_CODE


def _spend(transaction: Transaction, request: JoinRequest, key: bytes) -> CallReply:
    """Make the token, store its hash and clear the code; the reply carries both the
    token and the hub's proof. The token exists in clear only in this reply."""
    token = secrets.token_urlsafe(TOKEN_BYTES)
    spend_invite(transaction, request.machine, hash_token(token))
    proof = hub_proof(key, bytes.fromhex(request.nonce)).hex()
    return CallReply(
        DONE_STATUS, done_reply({RESULT_TOKEN_KEY: token, RESULT_HUB_PROOF_KEY: proof})
    )


def _plain_read(store: Store, machine: str) -> MachineInvite | None:
    with store.read() as transaction:
        return read_invite(transaction, machine)


def _parse(post: JoinPost) -> JoinRequest | None:
    if len(post.body) > MAX_CALL_BYTES:
        return None
    try:
        return JoinRequest.model_validate_json(post.body)
    except ValidationError:
        # A body that is not a join request is refused as malformed; the reply
        # carries a fixed message and nothing of what the caller sent.
        return None


def handle_join(
    post: JoinPost,
    *,
    open_store: Callable[[], Store],
    clock: Callable[[], datetime],
    door_version: int = DOOR_VERSION,
) -> CallReply:
    """Serve one join; a failure is a reply. Only a broken invariant raises (a verdict
    that holds neither a reply nor a cause).

    Order (D4): the door version; the body as a ``JoinRequest``; a plain read of the
    machine's row with no lock (no machine or no code is refused after one HMAC
    comparison against a fixed key); then, with a code set, ``CALL_ORDER`` and one
    write transaction that decides from a fresh read. A refusal is returned after
    the transaction committed, so a counted try or a clear is kept. An exception
    rolls the transaction back, so nothing is spent.
    """
    refuser = Refuser(clock, post.peer)
    sent = lookup_header(post.headers, HEADER_DOOR_VERSION)
    if sent != str(door_version):
        return refuser.refuse(
            RefusalCode.DOOR_VERSION, door_version_message(door_version, sent)
        )
    request = _parse(post)
    if request is None:
        return refuser.refuse(
            RefusalCode.MALFORMED_CALL,
            "the body must be a join request: machine, nonce and proof",
        )
    machine = request.machine
    try:
        with open_store() as store:
            invite = _plain_read(store, machine)
            if invite is None or invite.key is None:
                _is_right(FIXED_COMPARISON_KEY, request)
                cause = (
                    JoinRefusalCause.UNKNOWN_MACHINE
                    if invite is None
                    else JoinRefusalCause.NO_CODE
                )
                return _refuse_join(refuser, machine, cause)
            with CALL_ORDER, store.write() as transaction:
                verdict = _decide(transaction, request, clock())
    except Exception as error:  # noqa: BLE001 - the hub's boundary for a join
        return refuser.for_exception(error, machine)
    if verdict.reply is not None:
        # After the commit, so the line means the code is spent and the token holds.
        LOGGER.info("joined %s peer=%s machine=%s", clock(), post.peer, machine)
        return verdict.reply
    if verdict.cause is None:
        raise AssertionError("a join verdict holds neither a reply nor a cause")
    return _refuse_join(refuser, machine, verdict.cause)
