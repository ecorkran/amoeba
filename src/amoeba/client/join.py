"""The network and file steps of `join` and `leave` (slice 260, D4).

``join`` fetches the hub's certificate, runs the code exchange over a connection pinned
to it (270), saves it, makes one ``hello`` call with the token over the pinned
connection, and writes the client file. ``wiring_door`` runs these steps in order,
around the local store's set-aside.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path

from amoeba.client.call import MACHINE_PLACEHOLDER, call
from amoeba.client.client_file import ClientFile, load_client_file, write_client_file
from amoeba.client.errors import HubRefusedError, JoinError
from amoeba.client.exchange import exchange
from amoeba.client.trust import fetch_certificate
from amoeba.wire.address import split_address, with_default_port
from amoeba.wire.atomic_file import PUBLIC_FILE_MODE, write_through_rename
from amoeba.wire.protocol import HELLO_CALL, HELLO_MACHINE_KEY, RefusalCode
from amoeba.wire.times import DoorTimes


def _machine_name(result: dict[str, object]) -> str:
    machine = result.get(HELLO_MACHINE_KEY)
    if not isinstance(machine, str) or not machine:
        raise HubRefusedError(
            "the hub's hello reply named no machine", RefusalCode.HUB_FAULT
        )
    return machine


def _restore_certificate(cert_path: Path, previous: bytes | None) -> None:
    if previous is None:
        cert_path.unlink(missing_ok=True)
    else:
        write_through_rename(cert_path, previous, PUBLIC_FILE_MODE)


def hub_address(text: str) -> str:
    """The hub's ``host:port`` for what a person typed: the default port is added to a
    host alone, and the result must be an address.

    Raises:
        JoinError: The text is not an address.
    """
    try:
        address = with_default_port(text)
        split_address(address)
    except ValueError as error:
        raise JoinError(str(error)) from error
    return address


def code_used_sentence(machine: str) -> str:
    """What an error says once the exchange passed: the code is spent (270 D6)."""
    return (
        "The code was used. Run "
        f"`amoeba hub invite {machine}` on the hub for a new one before trying again."
    )


def join(  # noqa: PLR0913 - the hub, the machine, the code, two files, a step, times
    address: str,
    machine: str,
    code: str,
    *,
    client_path: Path,
    cert_path: Path,
    between: Callable[[ClientFile], None],
    times: DoorTimes = DoorTimes(),  # noqa: B008  frozen, no state to share
) -> str:
    """Join the hub at ``address`` as ``machine`` with its normalized ``code``;
    returns this machine's name as the hub knows it.

    The certificate is fetched and held in memory, and the exchange runs over a
    connection pinned to it; nothing is saved before the exchange passes. Then the
    certificate is saved and ``hello`` runs with the token over the pinned
    connection. ``between`` gets the probe client file and runs after ``hello``
    succeeded and before the client file is written (the set-aside of the local
    store). A failure after the exchange removes the saved certificate, or puts the
    previous one back, and re-raises with the code-was-used sentence as a note;
    nothing is retried here apart from the retries inside the exchange and ``hello``.

    Raises:
        HubUnreachableError: Nothing at the address speaks TLS, or it has no reply.
        HubCertificateError, HubRefusedError, JoinError: The exchange's own errors,
            and the ``hello`` call's.
    """
    pem = fetch_certificate(address, times.connect_seconds)
    token = exchange(address, machine, code, pem, times)
    previous = cert_path.read_bytes() if cert_path.exists() else None
    joined = False
    try:
        write_through_rename(cert_path, pem.encode("utf-8"), PUBLIC_FILE_MODE)
        probe = ClientFile(address=address, machine=MACHINE_PLACEHOLDER, token=token)
        name = _machine_name(call(probe, cert_path, HELLO_CALL, {}, times))
        between(probe)
        write_client_file(
            client_path, ClientFile(address=address, machine=name, token=token)
        )
        joined = True
    finally:
        if not joined:
            # The exchange passed, so the code is spent whatever failed after it.
            # ``sys.exception()`` is the failure now propagating (nothing else
            # leaves the block unjoined); it is not caught, so it needs no log here.
            failure = sys.exception()
            if failure is not None:
                failure.add_note(code_used_sentence(machine))
            # The saved certificate goes back to what it was.
            _restore_certificate(cert_path, previous)
    return name


def change_address(client_path: Path, cert_path: Path, address: str) -> ClientFile:
    """Change only the address in the client file; makes no hub call.

    Raises:
        JoinError: There is no client file: the machine is not joined.
        ClientFileError: The file or the saved certificate cannot be used.
    """
    if not client_path.exists():
        raise JoinError(
            f"this machine is not joined (no {client_path}); run "
            "`amoeba join <address> --id <machine>` with a code from "
            "`amoeba hub invite <machine>`"
        )
    try:
        split_address(address)
    except ValueError as error:
        raise JoinError(str(error)) from error
    current = load_client_file(client_path, cert_path)
    changed = ClientFile(address=address, machine=current.machine, token=current.token)
    write_client_file(client_path, changed)
    return changed


def remove_client_files(client_path: Path, cert_path: Path) -> list[Path]:
    """Delete the client file, then the saved certificate; each is skipped when there
    is nothing there. Returns what was deleted. Makes no hub call."""
    removed: list[Path] = []
    for path in (client_path, cert_path):
        if path.exists():
            path.unlink()
            removed.append(path)
    return removed
