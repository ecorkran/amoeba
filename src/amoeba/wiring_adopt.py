"""The steps of ``amoeba adopt`` (slice 264, Data Flow), inside ``client.join.join``.

``adopt`` looks at the laptop, reads the local ``config.yaml``, then lets ``join`` fetch
and check the hub's certificate and call ``hello``. Its ``between`` step, which runs
after ``hello`` and before the client file is written, calls ``adopt_begin`` and then
hands the store over (``operations.adopt_local.hand_over``). A failure there leaves no
client file and ``join`` removes the saved certificate, so the laptop is as it was.
It imports nothing from ``wiring``, as ``wiring_door`` does not.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import partial
from pathlib import Path

from amoeba.client import adopt as client_adopt
from amoeba.client import join as client_join
from amoeba.client.call import call
from amoeba.client.client_file import ClientFile
from amoeba.client.errors import HubRefusedError
from amoeba.config.home import config_path, state_layout
from amoeba.config.user_config import read_config_text, user_config_from_text
from amoeba.operations.adopt_local import (
    AdoptHooks,
    AdoptRejectCode,
    AdoptRejected,
    HandOver,
    check_laptop,
    hand_over,
)
from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION
from amoeba.wire.protocol import (
    ADOPT_BEGIN_CALL,
    ADOPT_CONFIG_KEY,
    AdoptBeginDocument,
    AdoptConfig,
    RefusalCode,
)
from amoeba.wire.times import DoorTimes, UploadTimes

#: The refusals of the hub that are a rejection (exit 1); every other error propagates.
_REJECTED_BY_THE_HUB = {
    RefusalCode.HUB_NOT_EMPTY: AdoptRejectCode.HUB_NOT_EMPTY,
    RefusalCode.SCHEMA_DIFFERS: AdoptRejectCode.SCHEMA_DIFFERS,
}


@dataclass(frozen=True)
class AdoptReport:
    """What `adopt` did."""

    hub: str
    machine: str
    counts: dict[str, int]
    config: AdoptConfig
    #: The handed-over store, which stays at the store path with the closed mark.
    store: Path


def _config_outcome(begun: dict[str, object]) -> AdoptConfig:
    value = begun.get(ADOPT_CONFIG_KEY)
    try:
        return AdoptConfig(value)
    except ValueError as error:
        raise HubRefusedError(
            f"the hub's adopt_begin reply gave no usable config outcome: {value!r}",
            RefusalCode.HUB_FAULT,
        ) from error


def adopt(  # noqa: PLR0913 - the hub, the machine, the code, the hooks and the times
    hub_text: str,
    machine: str,
    read_code: Callable[[], str],
    *,
    hooks: AdoptHooks = AdoptHooks(),  # noqa: B008  frozen, no state to share
    door_times: DoorTimes = DoorTimes(),  # noqa: B008
    upload_times: UploadTimes = UploadTimes(),  # noqa: B008
) -> AdoptReport | AdoptRejected:
    """`amoeba adopt <address> --id <machine>`: D1's checks, then the Data Flow's
    steps in order. ``read_code`` gives the normalized code, after the checks that
    need no hub.

    Returns a rejection when the laptop or the hub says it cannot be adopted; a
    rejection by the hub ends with the code-was-used sentence (270 D6).

    Raises:
        HubHomeError: The home is a hub's.
        JoinError: The address is not one, or the hub does not know the code.
        ConfigError: The local ``config.yaml`` is missing or does not load; the hub
            was never called.
        AdoptStoreError: The store holds other machines, or its copy failed.
        HubUnreachableError, HubCertificateError, HubRefusedError: From the network
            steps, apart from the two refusals that are rejections.
    """
    layout = state_layout()
    rejected = check_laptop(layout)
    if rejected is not None:
        return rejected
    address = client_join.hub_address(hub_text)
    path = config_path()
    config_text = read_config_text(path)
    user_config_from_text(path, config_text)  # a file that does not load stops here
    done: list[tuple[HandOver, AdoptConfig]] = []

    def between(probe: ClientFile) -> None:
        document = AdoptBeginDocument(
            schema_version=EXPECTED_SCHEMA_VERSION, config=config_text
        )
        begun = call(
            probe,
            layout.pinned_cert,
            ADOPT_BEGIN_CALL,
            document.model_dump(),
            door_times,
        )
        config = _config_outcome(begun)
        upload = partial(
            client_adopt.upload,
            probe,
            layout.pinned_cert,
            door_times=door_times,
            upload_times=upload_times,
        )
        handed = hand_over(layout, address, upload, datetime.now(UTC), hooks)
        done.append((handed, config))

    try:
        name = client_join.join(
            address,
            machine,
            read_code(),
            client_path=layout.client_file,
            cert_path=layout.pinned_cert,
            between=between,
            times=door_times,
        )
    except HubRefusedError as error:
        code = _REJECTED_BY_THE_HUB.get(error.code)
        if code is None:
            raise
        return AdoptRejected(code, f"{error} {client_join.code_used_sentence(machine)}")
    handed, config = done[0]
    return AdoptReport(
        hub=address,
        machine=name,
        counts=handed.counts,
        config=config,
        store=layout.store_path,
    )
