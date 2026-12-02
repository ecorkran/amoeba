"""Helpers for the `amoeba adopt` tests: the command through the CLI, a hub's counts,
the files of a home (slice 264, D8)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from amoeba.cli.main import main
from amoeba.config.home import STORE_FILE_NAME
from amoeba.store.adoption import record_counts
from amoeba.store.relocate import SIDECAR_SUFFIXES
from hub.in_process_hub import InProcessHub
from hub.join_support import files_of, join_words

LAPTOP_MACHINE = "alpha"


def run_cli(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    """``main(argv)`` and what it printed on stdout and stderr."""
    code = main(list(argv))
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def adopt_json(
    capsys: pytest.CaptureFixture[str],
    hub: InProcessHub,
    words: list[str] | None = None,
) -> tuple[int, dict[str, object], str]:
    """``amoeba adopt <address> --id alpha --code <code> -j`` (or ``words``): the exit
    code, its JSON document, and stderr."""
    code, out, err = run_cli(capsys, "adopt", *(words or join_words(hub)), "-j")
    document: dict[str, object] = json.loads(out) if out.strip() else {}
    return code, document, err


def hub_counts(hub: InProcessHub) -> dict[str, int]:
    with hub.rig.open_store() as store, store.read() as transaction:
        return record_counts(transaction)


#: Files SQLite keeps beside the store while a connection has been open on it, even a
#: read-only one. Not an `adopt` write; the copy's own side files are not excused.
STORE_SIDECARS = tuple(f"{STORE_FILE_NAME}{suffix}" for suffix in SIDECAR_SUFFIXES)


def tree_of(root: Path) -> list[str]:
    """Every file under ``root``, minus the store's own SQLite side files."""
    return [name for name in files_of(root) if name not in STORE_SIDECARS]
