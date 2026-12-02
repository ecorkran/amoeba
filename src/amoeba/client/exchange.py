"""The client's side of the join exchange, ``POST /join`` (slice 270, D1 and D7).

The client stretches the code into a key (the hub never does), proves it knows the key
over a fresh nonce, and checks the hub's own proof in the reply: a hub that does not
know the code (or a relay in the middle) cannot make it. The request goes over a
connection pinned to the certificate fetched a moment before, held in memory; nothing is
saved until this passes. It sends no token and no call id: a repeat of a lost reply is
refused as a used code, and the person runs ``invite`` again.
"""

from __future__ import annotations

import secrets
import ssl

from pydantic import ValidationError

from amoeba.client.call import (
    JSON_TYPE,
    NoReplyError,
    client_version,
    result_of_reply,
    send,
)
from amoeba.client.errors import HubCertificateError, HubUnreachableError, JoinError
from amoeba.client.trust import pinned_context
from amoeba.wire.join_code import (
    NONCE_BYTES,
    JoinRequest,
    JoinResult,
    client_proof,
    derive_key,
    hub_proof,
    proofs_match,
)
from amoeba.wire.protocol import (
    HEADER_CLIENT_VERSION,
    HEADER_DOOR_VERSION,
    JOIN_PATH,
)
from amoeba.wire.times import DOOR_VERSION, DoorTimes


def _unreachable(address: str, tried_seconds: float) -> HubUnreachableError:
    return HubUnreachableError(
        f"no reply from the hub at {address} after {tried_seconds:.0f} s. Check the "
        "address; a hub older than this release does not serve join by code and must "
        "be upgraded first"
    )


def _certificate_changed(address: str) -> HubCertificateError:
    return HubCertificateError(
        f"the hub at {address} presented another certificate for the exchange than "
        "the one it presented a moment before, so nothing was sent. Check the "
        "address and the path to the hub"
    )


def _result_of(address: str, machine: str, document: dict[str, object]) -> JoinResult:
    try:
        return JoinResult.model_validate(document)
    except ValidationError as error:
        raise JoinError(
            f"the hub at {address} did not answer the exchange for {machine} in the "
            "form of a join result"
        ) from error


def exchange(  # noqa: PLR0913 - the hub, the machine, the code, the certificate, the times
    address: str, machine: str, code: str, pem: str, times: DoorTimes
) -> str:
    """Run the exchange for ``machine`` with the normalized ``code``; returns the token.

    ``pem`` is the certificate fetched from ``address``; the key is salted with its
    fingerprint, and the connection trusts only it.

    Raises:
        HubUnreachableError: No reply within the retry time (a hub older than this
            release has no ``/join``).
        HubCertificateError: The hub presented another certificate than ``pem``; never
            retried.
        HubRefusedError: The hub refused (``join_refused``), or speaks another door
            version.
        JoinError: The hub answered ``done`` but with no valid hub proof: it does not
            know the code.
    """
    key = derive_key(code, machine, pem)
    nonce = secrets.token_bytes(NONCE_BYTES)
    body = (
        JoinRequest(
            machine=machine, nonce=nonce.hex(), proof=client_proof(key, nonce).hex()
        )
        .model_dump_json()
        .encode("utf-8")
    )
    headers = {
        HEADER_DOOR_VERSION: str(DOOR_VERSION),
        HEADER_CLIENT_VERSION: client_version(),
        "Content-Type": JSON_TYPE,
    }
    try:
        reply, version_header = send(
            address, pinned_context(pem=pem), JOIN_PATH, body, headers, times
        )
    except ssl.SSLCertVerificationError as error:
        raise _certificate_changed(address) from error
    except NoReplyError as error:
        raise _unreachable(address, error.elapsed_seconds) from error
    result = _result_of(
        address, machine, result_of_reply(address, machine, reply, version_header)
    )
    if not proofs_match(hub_proof(key, nonce), bytes.fromhex(result.hub_proof)):
        raise JoinError(f"the hub at {address} does not know the code for {machine}")
    return result.token
