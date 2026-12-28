"""The stand-in's day logs as releases before cases wrote them, for tests of the
replay. The keys, their order and their types are those of real lines."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Final

#: A log line's message and request were cut to this.
LOGGED_CHARS: Final = 2000


def log_line(
    session: str,
    at: datetime,
    cwd: Path | str,
    message: str,
    *,
    said: int | None = None,
    before_said: bool = False,
) -> dict[str, Any]:
    """One hand-off's line. ``before_said`` gives one from before 0.4.0, which has no
    ``said``."""
    line: dict[str, Any] = {
        "at": at.astimezone(UTC).isoformat(),
        "cwd": str(cwd),
        "session": session,
        "verdict": "for_pm",
        "text": "The logged judge left it to the user.",
        "said": said,
        "request": "Build the parser."[:LOGGED_CHARS],
        "message": message[:LOGGED_CHARS],
    }
    if before_said:
        del line["said"]
    return line


def write_day_log(directory: Path, *lines: dict[str, Any], tail: str = "") -> Path:
    """Add ``lines``, all of one UTC day, to that day's file; ``tail`` is a last line
    that cannot be read."""
    day = lines[0]["at"][:10]
    path = directory / f"{day}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as file:
        file.writelines(json.dumps(line) + "\n" for line in lines)
        file.write(tail)
    return path
