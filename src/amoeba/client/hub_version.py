"""What version the hub runs, as a value (slice 265, D4).

One ``hello`` with one attempt. ``amoeba --version`` prints the outcome and the live
update reads it, so both take the paths of the home they mean.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Final

from amoeba.client.call import call
from amoeba.client.client_file import load_client_file
from amoeba.client.errors import (
    ClientFileError,
    HubCertificateError,
    HubRefusedError,
    HubUnreachableError,
)
from amoeba.wire.protocol import HELLO_CALL, HELLO_VERSION_KEY, RefusalCode
from amoeba.wire.times import TICK_TIMES, DoorTimes

#: Said of a hub that answers with no version: it predates this release.
UNKNOWN_VERSION: Final = "version unknown (older than {this_version})"


@dataclass(frozen=True)
class HubAtVersion:
    address: str
    version: str


@dataclass(frozen=True)
class HubWithoutVersion:
    """The hub answered ``hello`` and named no version."""

    address: str


@dataclass(frozen=True)
class HubVersionFailed:
    """No version could be had: ``message`` is the error's own."""

    message: str
    code: RefusalCode | None = None


@dataclass(frozen=True)
class NotJoined:
    """There is no client file."""


HubVersionOutcome = HubAtVersion | HubWithoutVersion | HubVersionFailed | NotJoined


def hub_version(
    client_path: Path,
    cert_path: Path,
    times: DoorTimes = TICK_TIMES,
) -> HubVersionOutcome:
    """Ask the hub of the client file at ``client_path`` which version it runs."""
    if not client_path.exists():
        return NotJoined()
    try:
        client_file = load_client_file(client_path, cert_path)
        result = call(client_file, cert_path, HELLO_CALL, {}, times)
    except HubRefusedError as error:
        # Reported by the outcome, with the code the live update reads.
        return HubVersionFailed(str(error), error.code)
    except (ClientFileError, HubUnreachableError, HubCertificateError) as error:
        # Reported by the outcome: asking for a version never fails its caller.
        return HubVersionFailed(str(error))
    version = result.get(HELLO_VERSION_KEY)
    if isinstance(version, str):
        return HubAtVersion(client_file.address, version)
    return HubWithoutVersion(client_file.address)


def hub_version_line(outcome: HubVersionOutcome, this_version: str) -> str | None:
    """The line to print under this build's version, or ``None`` when not joined."""
    match outcome:
        case HubAtVersion(address, version):
            return f"hub {address}: {version}"
        case HubWithoutVersion(address):
            return f"hub {address}: {UNKNOWN_VERSION.format(this_version=this_version)}"
        case HubVersionFailed(message):
            return f"hub: {message}"
        case NotJoined():
            return None
