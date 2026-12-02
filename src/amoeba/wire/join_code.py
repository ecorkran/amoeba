"""The one-time join code and the proofs made from it (slice 270, D1 and D2).

The hub and the client share this module, like ``wire/times.py``: the two sides must
agree on every constant here, so a change to any of them is a door version change.

A code is eight characters of Crockford's base-32 alphabet. Both sides stretch it with
scrypt into a key, salted with the machine's name and the certificate's fingerprint,
and prove they know that key with HMACs over a nonce the client makes. The code itself
never leaves the client.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
from typing import Annotated, Final

from pydantic import BaseModel, ConfigDict, StringConstraints, field_validator

from amoeba.wire.fingerprint import fingerprint
from amoeba.wire.protocol import is_machine_name

#: Crockford's base-32: no I, L, O or U, so a typed code has few look-alikes.
CODE_ALPHABET: Final = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
CODE_LENGTH: Final = 8
#: A code is shown in groups of this many characters, joined by a hyphen.
CODE_GROUP: Final = 4

SCRYPT_N: Final = 2**17
SCRYPT_R: Final = 8
SCRYPT_P: Final = 1
#: OpenSSL's default memory cap (32 MiB) is below what N=2**17, r=8 needs (128 MiB).
SCRYPT_MAXMEM: Final = 256 * 1024 * 1024
KEY_BYTES: Final = 32
NONCE_BYTES: Final = 32
#: Wrong proofs after which the hub clears a waiting code.
INVITE_WRONG_TRIES_MAX: Final = 5

SALT_PREFIX: Final = b"amoeba-join-1"
#: The two labels differ so one proof can never be sent back as the other.
CLIENT_LABEL: Final = b"client"
HUB_LABEL: Final = b"hub"

#: A nonce or a proof on the wire: the 32 bytes as lower-case hex.
HEX_LENGTH: Final = NONCE_BYTES * 2
#: Anchored: pydantic's ``pattern`` searches, so without ``^`` and ``$`` any text
#: that merely contains 64 hex characters would pass.
_HEX_PATTERN: Final = rf"^[0-9a-f]{{{HEX_LENGTH}}}$"
HexText = Annotated[str, StringConstraints(pattern=_HEX_PATTERN)]


def new_code() -> str:
    """A new code: eight characters drawn with ``secrets``."""
    return "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))


def format_code(code: str) -> str:
    """The code in groups, as shown to a person (``K7QM-3XRT``)."""
    return "-".join(
        code[start : start + CODE_GROUP] for start in range(0, len(code), CODE_GROUP)
    )


#: What a person typed that is read as a look-alike character.
_LOOK_ALIKES: Final = str.maketrans({"O": "0", "I": "1", "L": "1"})


def normalize_code(text: str) -> str:
    """A typed code as its eight characters.

    Upper-cases, drops hyphens and spaces, and reads ``O`` as ``0`` and ``I`` and
    ``L`` as ``1``.

    Raises:
        ValueError: What is left is not eight characters of the alphabet.
    """
    code = text.upper().replace("-", "").replace(" ", "").translate(_LOOK_ALIKES)
    if len(code) != CODE_LENGTH or any(c not in CODE_ALPHABET for c in code):
        raise ValueError(
            f"a join code is {CODE_LENGTH} letters and digits, "
            f"like {format_code('0' * CODE_LENGTH)}"
        )
    return code


def derive_key(code: str, machine: str, certificate_pem: str) -> bytes:
    """The key both sides stretch from ``code``, for this machine and certificate."""
    salt = (
        SALT_PREFIX
        + machine.encode("utf-8")
        + b"\x00"
        + bytes.fromhex(fingerprint(certificate_pem))
    )
    return hashlib.scrypt(
        code.encode("ascii"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        maxmem=SCRYPT_MAXMEM,
        dklen=KEY_BYTES,
    )


def _proof(label: bytes, key: bytes, nonce: bytes) -> bytes:
    return hmac.new(key, label + nonce, hashlib.sha256).digest()


def client_proof(key: bytes, nonce: bytes) -> bytes:
    """The client's proof that it knows ``key``, for this nonce (raw bytes)."""
    return _proof(CLIENT_LABEL, key, nonce)


def hub_proof(key: bytes, nonce: bytes) -> bytes:
    """The hub's proof that it knows ``key``, for this nonce (raw bytes)."""
    return _proof(HUB_LABEL, key, nonce)


def proofs_match(first: bytes, second: bytes) -> bool:
    """Whether two proofs are equal, in constant time."""
    return hmac.compare_digest(first, second)


class JoinRequest(BaseModel):
    """The body of ``POST /join``: who joins, and the client's proof."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    machine: str
    nonce: HexText
    proof: HexText

    @field_validator("machine")
    @classmethod
    def _machine_is_a_name(cls, value: str) -> str:
        if not is_machine_name(value):
            raise ValueError("not a machine name")
        return value


class JoinResult(BaseModel):
    """The result of a join that passed: the token and the hub's own proof."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    token: str
    hub_proof: HexText
