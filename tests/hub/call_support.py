"""A throwaway hub and request builders for the call tests (slice 260)."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from report_hold import hold_off_reports
from store.decision_support import seed_programs
from user_configs import user_config

from amoeba.config.home import StateLayout, layout_under
from amoeba.config.user_config import UserConfig
from amoeba.hub.adoption import adoption_paths
from amoeba.hub.call_refusals import CallReply
from amoeba.hub.calls import CallRequest, DoorHooks, handle_call
from amoeba.hub.store_open import open_hub_store
from amoeba.store.machine_invites import set_invite, spend_invite
from amoeba.store.machines import (
    ActingMachine,
    hash_token,
    machine_for_token,
)
from amoeba.store.store import Store, Transaction
from amoeba.wire.protocol import (
    DOCUMENT_KEY,
    HEADER_AUTHORIZATION,
    HEADER_CALL_ID,
    HEADER_CLIENT_VERSION,
    HEADER_DOOR_VERSION,
    Reply,
    parse_reply,
)
from amoeba.wire.times import DOOR_VERSION

NOW = datetime(2026, 11, 21, 12, 0, tzinfo=UTC)
CLIENT_VERSION = "0.2.3"
ALPHA_TOKEN = "alpha-token-for-the-call-tests"
BETA_TOKEN = "beta-token-for-the-call-tests"


def machine_with_token(
    transaction: Transaction, name: str, token_hash: str, now: datetime
) -> bool:
    """Seed a machine that holds a token, as the one-step invite did before 270.

    Same arguments and result: whether the machine is new. A throwaway key stands in
    for the code, which `spend_invite` clears at once, so no code waits afterwards.
    """
    is_new = set_invite(transaction, name, b"\x00" * 32, now, now)
    spend_invite(transaction, name, token_hash)
    return is_new


def layout_in(root: Path) -> StateLayout:
    state = root / "state"
    return layout_under(state, root / "config", None)


@dataclass
class HubRig:
    """A hub store with machines ``alpha`` and ``beta``, seeded as ``alpha``."""

    layout: StateLayout
    clock_now: datetime = NOW
    config: Callable[[], UserConfig] = user_config
    #: Another clock to follow in place of ``clock_now``: a client test's own, so the
    #: hub and the client agree on every time (262 D16).
    follows: Callable[[], datetime] | None = None
    #: The door version this hub serves; a test serves one a version up.
    door_version: int = DOOR_VERSION

    def clock(self) -> datetime:
        return self.clock_now if self.follows is None else self.follows()

    def advance(self, **delta: float) -> None:
        self.clock_now += timedelta(**delta)

    def open_store(self) -> Store:
        return open_hub_store(self.layout)

    def call(
        self,
        name: str,
        document: object,
        *,
        token: str | None = ALPHA_TOKEN,
        call_id: str = "call-1",
        body: bytes | None = None,
        headers: dict[str, str] | None = None,
        hooks: DoorHooks = DoorHooks(),  # noqa: B008
        extra: dict[str, object] | None = None,
    ) -> CallReply:
        return handle_call(
            make_request(
                name,
                document,
                token,
                call_id,
                body,
                {HEADER_DOOR_VERSION: str(self.door_version), **(headers or {})},
                extra,
            ),
            open_store=self.open_store,
            clock=self.clock,
            load_config=self.config,
            adoption=adoption_paths(self.layout),
            hooks=hooks,
            door_version=self.door_version,
        )

    def machine(self, token: str) -> ActingMachine | None:
        with self.open_store() as store, store.read() as transaction:
            return machine_for_token(transaction, hash_token(token))

    def rows(self, query: str) -> list[tuple[object, ...]]:
        with self.open_store() as store, store.read() as transaction:
            return [tuple(row) for row in transaction.execute(query)]


def make_request(
    name: str,
    document: object,
    token: str | None,
    call_id: str,
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
    extra: dict[str, object] | None = None,
) -> CallRequest:
    sent = {
        HEADER_DOOR_VERSION: str(DOOR_VERSION),
        HEADER_CLIENT_VERSION: CLIENT_VERSION,
        HEADER_CALL_ID: call_id,
    }
    if token is not None:
        sent[HEADER_AUTHORIZATION] = f"Bearer {token}"
    sent.update(headers or {})
    payload = (
        json.dumps({DOCUMENT_KEY: document, **(extra or {})}).encode("utf-8")
        if body is None
        else body
    )
    return CallRequest(name=name, headers=sent, body=payload, peer="127.0.0.1:50000")


def build_rig(root: Path, *, seeded: bool = True) -> HubRig:
    """A migrated hub store with two invited machines and, unless ``seeded`` is false
    (an empty hub, as an adoption needs), two programs seeded."""
    rig = HubRig(layout_in(root))
    with open_hub_store(rig.layout, create=True) as store:
        with store.write() as transaction:
            machine_with_token(transaction, "alpha", hash_token(ALPHA_TOKEN), NOW)
            machine_with_token(transaction, "beta", hash_token(BETA_TOKEN), NOW)
        with store.read() as transaction:
            alpha = machine_for_token(transaction, hash_token(ALPHA_TOKEN))
        assert alpha is not None
        store.act_as(alpha)
        hold_off_reports(store)
        if seeded:
            seed_programs(store)
    return rig


def result_of(reply: CallReply) -> Reply:
    parsed = parse_reply(reply.body)
    assert parsed is not None, reply.body
    return parsed
