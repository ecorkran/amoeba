"""The ways asking a hub for its version can fail (slice 265, D4), over real TLS.

``client.hub_version`` and ``amoeba --version`` are tested against the same list. The
machine is joined from the test's own ``AMOEBA_HOME``.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Final

import pytest
from hub.call_support import NOW
from hub.in_process_hub import InProcessHub
from hub.join_support import client_layout, code_reader

from amoeba.hub import admin, calls
from amoeba.hub.certificate import make_certificate
from amoeba.wire.protocol import HELLO_VERSION_KEY, RefusalCode, done_reply
from amoeba.wire.times import DOOR_VERSION
from amoeba.wiring_door import join

MACHINE: Final = "alpha"


def join_this_home(hub: InProcessHub) -> None:
    join(hub.address, MACHINE, code_reader(hub, MACHINE), set_aside_local=False)


def answer_without_a_version(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make the hub answer ``hello`` as one older than this release does."""

    def without(result: dict[str, object]) -> bytes:
        return done_reply(
            {key: value for key, value in result.items() if key != HELLO_VERSION_KEY}
        )

    monkeypatch.setattr(calls, "done_reply", without)


def _another_door_version(hub: InProcessHub) -> None:
    hub.stop()
    hub.door_version = DOOR_VERSION + 1
    hub.start()


def _removed_machine(hub: InProcessHub) -> None:
    admin.rm_machine(hub.rig.layout, MACHINE, NOW)


def _hub_down(hub: InProcessHub) -> None:
    hub.stop()


def _another_certificate(hub: InProcessHub) -> None:
    pinned = client_layout().pinned_cert
    key = pinned.with_name("other-key.pem")
    pinned.unlink()
    make_certificate(pinned, key)


def _no_saved_certificate(_hub: InProcessHub) -> None:
    client_layout().pinned_cert.unlink()


def _unreadable_client_file(_hub: InProcessHub) -> None:
    client_layout().client_file.write_text("address: [", encoding="utf-8")


#: Each failure: how to cause it after the join, words its message holds, and the
#: refusal code it carries.
FAILURES: Final[
    dict[str, tuple[Callable[[InProcessHub], None], str, RefusalCode | None]]
] = {
    "door_version": (
        _another_door_version,
        "speaks door version",
        RefusalCode.DOOR_VERSION,
    ),
    "removed_machine": (_removed_machine, "bad_token", RefusalCode.BAD_TOKEN),
    "hub_down": (_hub_down, "no reply from the hub", None),
    "another_certificate": (
        _another_certificate,
        "did not present the saved certificate",
        None,
    ),
    "no_saved_certificate": (
        _no_saved_certificate,
        "the saved hub certificate",
        None,
    ),
    "unreadable_client_file": (_unreadable_client_file, "not YAML", None),
}
