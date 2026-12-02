"""`amoeba adopt` cut off or slow (slice 264, D2, D3, D8).

The CLI cannot take hooks, so a test that cuts the adoption calls
``wiring_adopt.adopt`` with them. The cuts are an exception from a hook, which stands
for the process dying at that step; the rows and files are what a dead process leaves.
"""

from __future__ import annotations

import json
import re
import threading
import time
from collections.abc import Iterator
from pathlib import Path

import pytest
from laptop_home import LaptopHome, make_laptop_home
from store_open import open_local_store

from amoeba.cli.main import EXIT_OK
from amoeba.client.errors import HubUnreachableError
from amoeba.hub import admin
from amoeba.hub.adoption_load import LoadHooks
from amoeba.hub.upload import UploadHooks
from amoeba.operations.adopt_local import AdoptHooks
from amoeba.store.errors import LocalStoreClosedError
from amoeba.store.notes import NewNote, insert_note
from amoeba.store.set_aside import closed_mark_address
from amoeba.wire.times import DoorTimes, UploadTimes
from amoeba.wiring_adopt import AdoptReport, adopt
from hub.adopt_support import adopt_json, hub_counts, run_cli
from hub.call_support import NOW
from hub.in_process_hub import InProcessHub
from hub.join_support import code_reader, join_words
from hub.start_support import write_hub_yaml
from hub.upload_support import LoseFirstReply

#: How long the waiting writer is given to be blocked on the lock before the mark.
BLOCKED_SECONDS = 0.3
LONG_WAIT_SECONDS = 30.0
#: The slow hub: a short allowance for the client and a pause on each chunk of the hub.
TOO_SLOW_SECONDS = 1.0
SLOW_CHUNK_BYTES = 4096
#: No retry: the first attempt that is too slow is the answer.
ONE_ATTEMPT = DoorTimes(retry_seconds=0.0)
SLOW_CHUNK_PAUSE_SECONDS = 1.5


class CutOff(Exception):  # noqa: N818 - a test's own stop, not an error
    """Raised from a hook: the process dying at that step."""


def _cut() -> None:
    raise CutOff


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> LaptopHome:
    return make_laptop_home(tmp_path, monkeypatch)


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with InProcessHub(tmp_path / "hub", seeded=False) as running:
        yield running


def _local_write_works(home: LaptopHome) -> None:
    with open_local_store(home.store_path) as store, store.write() as transaction:
        transaction.execute("UPDATE programs SET updated_at = updated_at")


def _insert_note(home: LaptopHome, message_id: str) -> None:
    with open_local_store(home.store_path) as store, store.write() as transaction:
        insert_note(
            transaction,
            NewNote(
                message_id=message_id,
                from_member="provider",
                to_member="provider",
                to_program=None,
                subject="Written after a cut",
                body="One more row.",
            ),
            ["provider"],
            NOW,
        )


class WaitingWriter:
    """A command that arrives while the adoption holds the lock, and waits on it."""

    def __init__(self, home: LaptopHome) -> None:
        self._home = home
        self.error: LocalStoreClosedError | None = None
        self.was_waiting = False
        self._thread = threading.Thread(target=self._write)

    def _write(self) -> None:
        store = open_local_store(
            self._home.store_path, busy_timeout_seconds=LONG_WAIT_SECONDS
        )
        try:
            with store.write():
                pass
        except LocalStoreClosedError as error:
            self.error = error
        finally:
            store.close()

    def start_and_wait_for_it_to_block(self) -> None:
        self._thread.start()
        time.sleep(BLOCKED_SECONDS)
        self.was_waiting = self._thread.is_alive()

    def finish(self) -> None:
        self._thread.join(LONG_WAIT_SECONDS)


def _adopted(report: AdoptReport | object) -> AdoptReport:
    assert isinstance(report, AdoptReport), report
    return report


# --- a command waiting on the lock ----------------------------------------------


def test_a_command_waiting_on_the_lock_fails_naming_the_hub_after_the_mark(
    home: LaptopHome, hub: InProcessHub
) -> None:
    before = home.counts()
    waiting = WaitingWriter(home)

    report = _adopted(
        adopt(
            hub.address,
            "alpha",
            code_reader(hub, "alpha"),
            hooks=AdoptHooks(after_upload_reply=waiting.start_and_wait_for_it_to_block),
        )
    )
    waiting.finish()

    assert waiting.was_waiting, "the writer did not wait on the adoption's lock"
    assert isinstance(waiting.error, LocalStoreClosedError)
    assert report.hub in str(waiting.error)
    assert home.counts() == before


# --- a lost reply ---------------------------------------------------------------


def test_a_lost_reply_is_retried_and_the_hub_loaded_once(
    home: LaptopHome, hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    lost = LoseFirstReply()
    hub.stop()
    hub.load_hooks = LoadHooks(before_reply=lost)
    hub.start()
    laptop = home.counts()

    code, document, _err = adopt_json(capsys, hub)

    assert code == EXIT_OK, document
    assert document["outcome"] == "adopted"
    assert lost.calls >= 1
    assert hub_counts(hub) == laptop
    assert hub.rig.rows("SELECT COUNT(*) FROM adoption") == [(1,)]


# --- cut after the upload's reply -----------------------------------------------


def test_a_cut_after_the_upload_reply_leaves_the_laptop_unmarked_and_empty_undoes_it(
    home: LaptopHome,
    hub: InProcessHub,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    with pytest.raises(CutOff):
        adopt(
            hub.address,
            "alpha",
            code_reader(hub, "alpha"),
            hooks=AdoptHooks(after_upload_reply=_cut),
        )

    assert closed_mark_address(home.store_path) is None
    _local_write_works(home)
    # The hub holds the load, so it is not empty for a second adoption.
    code, document, _err = adopt_json(capsys, hub)
    assert (code, document.get("code")) == (1, "hub_not_empty"), document

    # The undo: a row written on the laptop meanwhile, the hub emptied, adopted again.
    _insert_note(home, "note-after-the-cut")
    laptop = home.counts()
    backups = tmp_path / "backups"
    backups.mkdir()
    write_hub_yaml(hub.rig.layout, backups)
    emptied = admin.empty(hub.rig.layout, NOW, confirmed=True)
    assert emptied.emptied
    code, document, _err = adopt_json(capsys, hub)

    assert code == EXIT_OK, document
    assert hub_counts(hub) == laptop
    assert hub.rig.rows("SELECT COUNT(*) FROM adoption") == [(1,)]
    notes = hub.rig.rows(
        "SELECT COUNT(*) FROM messages WHERE message_id = 'note-after-the-cut'"
    )
    assert notes == [(1,)]


# --- cut after the mark ---------------------------------------------------------


def test_a_cut_after_the_mark_closes_every_write_and_list_still_reads(
    home: LaptopHome, hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(CutOff):
        adopt(
            hub.address,
            "alpha",
            code_reader(hub, "alpha"),
            hooks=AdoptHooks(after_mark=_cut),
        )

    assert closed_mark_address(home.store_path) == hub.address
    with pytest.raises(LocalStoreClosedError, match=hub.address):
        _local_write_works(home)
    standing = json.loads(run_cli(capsys, "list", "standing", "-j")[1])
    assert len(standing["standing"]) == 2


def test_after_a_cut_after_the_mark_join_set_aside_local_joins_the_hub(
    home: LaptopHome, hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(CutOff):
        adopt(
            hub.address,
            "alpha",
            code_reader(hub, "alpha"),
            hooks=AdoptHooks(after_mark=_cut),
        )

    code, out, _err = run_cli(
        capsys, "join", *join_words(hub), "--set-aside-local", "-j"
    )

    assert code == EXIT_OK, out
    standing = json.loads(run_cli(capsys, "list", "standing", "-j")[1])
    assert len(standing["standing"]) == 2
    assert home.layout.client_file.exists()


def test_after_a_cut_after_the_mark_leave_puts_the_machine_back_on_its_own_store(
    home: LaptopHome, hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    before = home.counts()
    with pytest.raises(CutOff):
        adopt(
            hub.address,
            "alpha",
            code_reader(hub, "alpha"),
            hooks=AdoptHooks(after_mark=_cut),
        )

    code, out, _err = run_cli(capsys, "leave", "-j")

    assert code == EXIT_OK, out
    assert json.loads(out)["cleared_mark"] is True
    assert closed_mark_address(home.store_path) is None
    _local_write_works(home)
    assert home.counts() == before


# --- too slow -------------------------------------------------------------------


def test_a_hub_too_slow_for_the_time_allowed_stops_adopt_and_marks_nothing(
    tmp_path: Path, home: LaptopHome
) -> None:
    before = home.counts()
    times = UploadTimes(upload_seconds=TOO_SLOW_SECONDS, chunk_bytes=SLOW_CHUNK_BYTES)
    slow = UploadHooks(after_chunk=lambda: time.sleep(SLOW_CHUNK_PAUSE_SECONDS))
    with InProcessHub(
        tmp_path / "slow-hub", seeded=False, upload_hooks=slow, upload_times=times
    ) as slow_hub:
        with pytest.raises(HubUnreachableError) as stopped:
            adopt(
                slow_hub.address,
                "alpha",
                code_reader(slow_hub, "alpha"),
                door_times=ONE_ATTEMPT,
                upload_times=times,
            )

        assert hub_counts(slow_hub) == dict.fromkeys(hub_counts(slow_hub), 0)
    assert f"{TOO_SLOW_SECONDS:g} s" in str(stopped.value)
    assert re.search(r"upload of \d+ bytes", str(stopped.value))
    assert closed_mark_address(home.store_path) is None
    assert not home.layout.adoption_copy.exists()
    _local_write_works(home)
    assert home.counts() == before
