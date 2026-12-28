"""``show``: one entry with its label and results, for the user to read (slice 321).
The only text of a hand-off that a command prints."""

from __future__ import annotations

import json
from collections.abc import Iterator

from pydantic import BaseModel

from replay.errors import ReplayError
from replay.files import SetFiles
from replay.kept import read_entry, read_results
from replay.shown import entry_sections, sections
from replay.standings import Standing, read_standings


def entry_text(files: SetFiles, entry_id: str) -> str:
    """Everything the set has of one entry.

    Raises:
        ReplayError: There is no such entry, or it cannot be read.
    """
    if entry_id not in files.entry_ids():
        raise ReplayError(f"there is no entry {entry_id!r}")
    found = read_standings(files, [read_entry(files, entry_id)])
    return "\n\n".join([*_parts(found.by_id[entry_id]), *_results(files, entry_id)])


def _parts(found: Standing) -> Iterator[str]:
    entry = found.entry
    state = f"{found.state}" + (f", {found.left_out}" if found.left_out else "")
    yield f"entry {entry.id}: {state}"
    if entry.known is not None:
        yield sections(entry_sections(entry))
    yield sections({"What its log line or case held": _json(entry.record)})
    if found.label is not None:
        yield sections({"Its label": _json(found.label)})


def _results(files: SetFiles, entry_id: str) -> Iterator[str]:
    """The entry's judgements in each run that has it."""
    for run_id in files.run_ids():
        found = [run for run in read_results(files, run_id) if run.entry == entry_id]
        if found:
            text = "\n".join(_json(run) for run in found)
            yield sections({f"Its results in run {run_id}": text})


def _json(model: BaseModel) -> str:
    return json.dumps(model.model_dump(mode="json"), indent=2, ensure_ascii=False)
