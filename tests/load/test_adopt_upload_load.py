"""The adoption upload under load (slice 264, D2, 3.9).

While a raw upload trickles its body slowly into a real hub process, a session ticks
every ``TICK_PERIOD_SECONDS``. The route reads the body, hashes and writes it in worker
threads, so the event loop is never held: every tick is answered within
``MAX_TICK_SECONDS``, as in the door's own load case.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from pathlib import Path

from hub.upload_support import RawUpload, sha256_of, upload_headers
from hub_fixture import FIRST, two_machine_hub
from hub_mcp import set_hub_timings
from store.decision_support import seed_programs

from amoeba.store.adoption import RECORD_TABLES
from amoeba.store.store import Store
from load.door_load_support import (
    LOAD_TIMINGS,
    MAX_TICK_SECONDS,
    TICK_PERIOD_SECONDS,
    SessionRun,
    client_of,
    seed_session_members,
    session_body,
    worker,
)

#: How long the upload trickles, in pieces of ``PIECE_BYTES`` ``PAUSE_SECONDS`` apart.
TRICKLE_SECONDS = 8.0
PIECE_BYTES = 1024
PAUSE_SECONDS = 0.05
#: Enough pieces to keep the trickle going for ``TRICKLE_SECONDS``.
BODY_BYTES = PIECE_BYTES * int(TRICKLE_SECONDS / PAUSE_SECONDS)


def test_every_tick_is_answered_while_an_upload_trickles(tmp_path: Path) -> None:
    with two_machine_hub(tmp_path) as hub:
        hub.stop()

        def seed(store: Store) -> None:
            seed_programs(store)
            seed_session_members(store)

        hub.seed(seed)
        hub.start()
        set_hub_timings(hub, **LOAD_TIMINGS)
        client, cert = client_of(hub, FIRST)
        body = bytes(range(256)) * (BODY_BYTES // 256)
        headers = upload_headers(body, client.token, dict.fromkeys(RECORD_TABLES, 0))
        replies: list[object] = []
        errors: list[BaseException] = []

        def trickle() -> None:
            with RawUpload(client.address, cert, headers) as sender:
                sender.open()
                sender.send_chunks(body, PIECE_BYTES, PAUSE_SECONDS)
                replies.append(sender.reply())

        run = SessionRun()
        stop_at = time.monotonic() + TRICKLE_SECONDS
        threads = [
            threading.Thread(
                target=worker, args=(session_body(hub, 0, run, stop_at), [], errors)
            ),
            threading.Thread(target=_guarded, args=(trickle, errors)),
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(120)

        assert not errors, errors
        assert all(not thread.is_alive() for thread in threads)
        slowest = max(run.took)
        print(
            f"LOAD: {len(run.took)} ticks every {TICK_PERIOD_SECONDS}s beside a "
            f"{len(body)}-byte upload trickling for {TRICKLE_SECONDS}s, slowest tick "
            f"{slowest:.3f}s (hash {sha256_of(body)[:8]})"
        )
        assert len(run.took) >= int(TRICKLE_SECONDS / TICK_PERIOD_SECONDS) - 2
        assert slowest < MAX_TICK_SECONDS
        # The hub answered the upload too: a refusal, as this hub holds records.
        assert len(replies) == 1


def _guarded(body: Callable[[], None], errors: list[BaseException]) -> None:
    try:
        body()
    except BaseException as error:  # noqa: BLE001 - handed to the test thread
        errors.append(error)
