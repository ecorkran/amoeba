"""The hub's side of adoption's first call, ``adopt_begin`` (slice 264, D2).

The laptop sends its schema version and its ``config.yaml`` text. The hub refuses unless
it holds no record and is on the same schema, then writes the config, so the laptop's
store is never copied to a hub that would refuse it. The upload and the load follow in
``hub/upload.py`` and ``hub/adoption_load.py``.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from pydantic import ValidationError

from amoeba.config.home import CONFIG_FILE_NAME, StateLayout
from amoeba.config.user_config import ConfigError, user_config_from_text
from amoeba.operations.errors import MALFORMED_CALL, CallRefused
from amoeba.store.adoption import non_empty, record_counts
from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION
from amoeba.store.relocate import SIDECAR_SUFFIXES
from amoeba.store.set_aside import clear_loading_mark
from amoeba.store.store import Transaction
from amoeba.wire.atomic_file import PRIVATE_FILE_MODE, write_through_rename
from amoeba.wire.protocol import (
    ADOPT_CONFIG_KEY,
    ADOPT_OUTCOME_KEY,
    ADOPT_OUTCOME_READY,
    AdoptBeginDocument,
    AdoptConfig,
    RefusalCode,
)


@dataclass(frozen=True)
class AdoptionPaths:
    """The three paths adoption writes on the hub; ``handle_call`` knows no path."""

    config_path: Path
    upload_path: Path
    store_path: Path


def adoption_paths(layout: StateLayout) -> AdoptionPaths:
    """The hub's ``config.yaml`` (beside ``hub.yaml``), the upload and the store."""
    return AdoptionPaths(
        config_path=layout.hub_file.with_name(CONFIG_FILE_NAME),
        upload_path=layout.adoption_upload,
        store_path=layout.store_path,
    )


def delete_upload(upload_path: Path) -> None:
    """Delete the upload and its side files; one that is not there is no problem."""
    for candidate in (
        upload_path,
        *(Path(f"{upload_path}{suffix}") for suffix in SIDECAR_SUFFIXES),
    ):
        candidate.unlink(missing_ok=True)


def clear_after_crash(layout: StateLayout) -> None:
    """At the hub's start: no load can be running, so a left-over upload is deleted
    and a `loading` mark is cleared (D3). Runs on a store step 7 has migrated."""
    delete_upload(layout.adoption_upload)
    clear_loading_mark(layout.store_path)


def not_empty_message(held: dict[str, int]) -> str:
    tables = ", ".join(f"{name} ({count})" for name, count in held.items())
    return (
        f"the hub already holds records: {tables}. Either keep the hub's records "
        "with `amoeba join <address> --id <machine> --set-aside-local` (the "
        "laptop's records stay in the set-aside store and are on no hub), or keep "
        "the laptop's: run `amoeba hub empty --yes` on the hub machine, make a new "
        "code with `amoeba hub invite <machine>`, and then the same "
        "`amoeba adopt <address> --id <machine>` again"
    )


def _document_of(document: object) -> AdoptBeginDocument:
    try:
        return AdoptBeginDocument.model_validate(document)
    except ValidationError as error:
        raise CallRefused(MALFORMED_CALL, f"adopt_begin: {error}") from error


def _write_config(path: Path, text: str) -> AdoptConfig:
    """Put ``text`` at ``path`` and say what happened; ``same`` writes nothing."""
    data = text.encode("utf-8")
    try:
        existing = path.read_bytes() if path.exists() else None
        if existing == data:
            return AdoptConfig.SAME
        write_through_rename(path, data, PRIVATE_FILE_MODE)
    except OSError as error:
        raise CallRefused(
            RefusalCode.HUB_ERROR, f"the hub cannot write {path}: {error}"
        ) from error
    return AdoptConfig.WRITTEN if existing is None else AdoptConfig.REPLACED


def adopt_begin(
    transaction: Transaction, document: object, paths: AdoptionPaths
) -> dict[str, object]:
    """Refuse a hub that is not empty or on another schema, validate and write the
    laptop's config, and answer ``ready`` with what happened to the hub's own.

    Raises:
        CallRefused: ``malformed_call`` for a document that does not fit,
            ``hub_not_empty``, ``schema_differs`` or ``hub_error`` (a config that
            does not load, or a file that cannot be written).
    """
    begin = _document_of(document)
    held = non_empty(record_counts(transaction))
    if held:
        raise CallRefused(RefusalCode.HUB_NOT_EMPTY, not_empty_message(held))
    if begin.schema_version != EXPECTED_SCHEMA_VERSION:
        side = (
            "the hub"
            if begin.schema_version > EXPECTED_SCHEMA_VERSION
            else "the laptop"
        )
        raise CallRefused(
            RefusalCode.SCHEMA_DIFFERS,
            f"the laptop's store is at schema {begin.schema_version} and the hub's "
            f"is at {EXPECTED_SCHEMA_VERSION}; upgrade amoeba-ai on {side}"
            " and run `adopt` again",
        )
    try:
        user_config_from_text(paths.config_path, begin.config)
    except ConfigError as error:
        raise CallRefused(RefusalCode.HUB_ERROR, str(error)) from error
    outcome = _write_config(paths.config_path, begin.config)
    return {ADOPT_OUTCOME_KEY: ADOPT_OUTCOME_READY, ADOPT_CONFIG_KEY: outcome.value}
