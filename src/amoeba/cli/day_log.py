"""Day files of JSON lines under ``<logs>/<name>/``, for the hook commands.

One line per event, one file per UTC day. Each write deletes the files past the keep
time, so a log ends with nobody clearing it. What a hook's children wrote can be kept
the same way, in one directory per day.
"""

from __future__ import annotations

import json
import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Final, cast

from amoeba.config.home import logs_dir

#: Day files and day directories older than this are deleted.
LOG_KEEP_DAYS: Final = 30
#: The key of a line's time.
AT_KEY: Final = "at"
_DAY_FORMAT: Final = "%Y-%m-%d"
_SUFFIX: Final = ".jsonl"
#: Under a log's directory: what the hook's children wrote.
CHILD_LOG_DIR_NAME: Final = "children"


def day_name(when: datetime) -> str:
    """The name of ``when``'s day, which a log's files and directories are named by."""
    return f"{when:{_DAY_FORMAT}}"


def _day_file_name(when: datetime) -> str:
    return f"{day_name(when)}{_SUFFIX}"


def append_day_line(log_name: str, record: dict[str, Any], now: datetime) -> None:
    """Append ``record``, dated ``now``, and delete day files past the keep time.

    Raises:
        OSError: The log could not be written.
    """
    directory = logs_dir() / log_name
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / _day_file_name(now)).open("a", encoding="utf-8") as log:
        log.write(json.dumps({AT_KEY: now.isoformat(), **record}) + "\n")
    cutoff = _day_file_name(now - timedelta(days=LOG_KEEP_DAYS))
    for old in directory.glob(f"*{_SUFFIX}"):
        if old.name < cutoff:
            old.unlink(missing_ok=True)


def child_log_day_dir(log_name: str, now: datetime) -> Path:
    """Where a child started ``now`` writes, in a log whose children are kept by day."""
    return logs_dir() / log_name / CHILD_LOG_DIR_NAME / day_name(now)


def prune_child_logs(log_name: str, now: datetime) -> None:
    """Delete the day directories of ``child_log_day_dir`` past the keep time.

    Raises:
        OSError: One could not be deleted.
    """
    children = logs_dir() / log_name / CHILD_LOG_DIR_NAME
    if not children.is_dir():
        return
    oldest = day_name(now - timedelta(days=LOG_KEEP_DAYS))
    for entry in children.iterdir():
        if _is_day(entry.name) and entry.name < oldest and entry.is_dir():
            shutil.rmtree(entry, onexc=_gone_is_deleted)


def _is_day(name: str) -> bool:
    try:
        datetime.strptime(name, _DAY_FORMAT).replace(tzinfo=UTC)
    except ValueError:
        return False  # not a name this module gives
    return True


def _gone_is_deleted(_function: object, _path: str, error: BaseException) -> None:
    """Another hook that prunes at the same moment may have deleted it first."""
    if not isinstance(error, FileNotFoundError):
        raise error


def recent_lines(log_name: str, since: datetime) -> list[dict[str, Any]]:
    """The lines written at or after ``since`` (an aware UTC time), oldest first. A
    missing directory holds none.

    Raises:
        OSError: A day file could not be read.
    """
    directory = logs_dir() / log_name
    oldest = _day_file_name(since)
    found: list[tuple[datetime, dict[str, Any]]] = []
    for day_file in sorted(directory.glob(f"*{_SUFFIX}")):
        if day_file.name < oldest:
            continue
        for line in day_file.read_text(encoding="utf-8", errors="replace").split("\n"):
            dated = _dated_line(line)
            if dated is not None and dated[0] >= since:
                found.append(dated)
    found.sort(key=lambda dated: dated[0])
    return [record for _at, record in found]


def _dated_line(line: str) -> tuple[datetime, dict[str, Any]] | None:
    """The line's time and record; ``None`` for one that is not a whole dated line."""
    try:
        value = json.loads(line)
        if not isinstance(value, dict):
            return None
        record = cast("dict[str, Any]", value)
        at = datetime.fromisoformat(str(record.get(AT_KEY)))
    except ValueError:
        return None  # empty, or a line still being written
    return None if at.tzinfo is None else (at, record)
