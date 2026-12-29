"""What the stand-in's live tests share."""

from __future__ import annotations

import re
import shutil
import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest

from live.claude_sessions import TRANSCRIPTS_ROOT


@pytest.fixture
def model_call_folders_removed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[None]:
    """Claude Code makes a project folder for the empty directory each model call runs
    in. The directory is made under ``tmp_path``, so its folder is known and removed."""
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    yield
    prefix = re.sub(r"[^A-Za-z0-9]", "-", str(tmp_path.resolve()))
    for folder in TRANSCRIPTS_ROOT.glob(f"{prefix}-*"):
        shutil.rmtree(folder)
