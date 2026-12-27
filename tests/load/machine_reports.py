"""A machine that reports its runs under load (slice 383, 17.2).

The real interval is longer than the whole load, so before each report the machine's
last runs, rules and claim are moved back by the interval in the hub's store file. Then
the machine does what its after-step and ``amoeba report-machine`` do: it claims its
work, which holds the report, and sends a runs document at its size limit under that
claim.
"""

from __future__ import annotations

import sqlite3
import time
from collections.abc import Callable
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from typing import Any, Final, cast

from hub_fixture import FixtureHub

from amoeba.client.call import call
from amoeba.config.user_config import load_user_config
from amoeba.operations.runs_document import runs_to_document
from amoeba.store.row_values import decode_timestamp, encode_timestamp
from amoeba.wire.times import DoorTimes
from load.door_load_support import (
    REPORT_PERIOD_SECONDS,
    client_of,
    full_runs_document,
)

LOGS: Final = "/machine/logs"
#: Longer than any one write holds the store's lock.
LOCK_WAIT_SECONDS: Final = 10
_CLAIMED_AT: Final = "SELECT report_claimed_at FROM machines WHERE name = ?"
_MOVE_CLAIM: Final = "UPDATE machines SET report_claimed_at = ? WHERE name = ?"
_OF_MACHINE: Final = (
    "machine_id = (SELECT machine_id FROM machines WHERE machines.name = ?)"
)
_RUNS_AT: Final = f"SELECT reported_at FROM machine_runs WHERE {_OF_MACHINE}"
_MOVE_RUNS: Final = f"UPDATE machine_runs SET reported_at = ? WHERE {_OF_MACHINE}"
_RULES_AT: Final = f"SELECT reported_at FROM machine_rules WHERE {_OF_MACHINE}"
_MOVE_RULES: Final = f"UPDATE machine_rules SET reported_at = ? WHERE {_OF_MACHINE}"


def move_back(path: Path, machine: str, interval: timedelta) -> None:
    """``machine``'s last claim, runs and rules were ``interval`` earlier."""
    with (
        closing(sqlite3.connect(path, timeout=LOCK_WAIT_SECONDS)) as connection,
        connection,
    ):
        connection.execute("BEGIN IMMEDIATE")
        for select, update in (
            (_CLAIMED_AT, _MOVE_CLAIM),
            (_RUNS_AT, _MOVE_RUNS),
            (_RULES_AT, _MOVE_RULES),
        ):
            row = connection.execute(select, (machine,)).fetchone()
            if row is None or row[0] is None:
                continue
            earlier = decode_timestamp(row[0], "the last report") - interval
            connection.execute(update, (encode_timestamp(earlier), machine))


def machine_report_body(
    hub: FixtureHub, machine: str, stop_at: float
) -> Callable[[], list[float]]:
    """``machine``'s reports, one every ``REPORT_PERIOD_SECONDS`` until ``stop_at``.
    The body returns the seconds each one took the hub; each was ``stored``."""
    config = load_user_config(hub.home / "config.yaml")
    interval = timedelta(seconds=config.machine_report_seconds)

    def reporting() -> list[float]:
        client, cert = client_of(hub, machine)
        runs = runs_to_document(full_runs_document([f"{machine}-run"]))
        times: list[float] = []
        due = time.monotonic()
        while time.monotonic() < stop_at:
            move_back(hub.layout.store_path, machine, interval)
            claimed = call(client, cert, "claim_work", {"logs_dir": LOGS}, DoorTimes())
            items = cast("list[dict[str, Any]]", claimed["items"])
            assert any(i["kind"] == "report_machine" for i in items), (machine, items)
            (claim,) = [item for item in items if item["kind"] == "report_machine"]
            document = {"claim_id": claim["claim_id"], "runs": runs}
            began = time.monotonic()
            reply = call(client, cert, "machine_report", document, DoorTimes())
            times.append(time.monotonic() - began)
            assert reply["outcome"] == "stored", reply
            due += REPORT_PERIOD_SECONDS
            time.sleep(max(0.0, due - time.monotonic()))
        return times

    return reporting
