"""A home whose installed amoeba knows nothing, for commands that call it first."""

from __future__ import annotations

from pathlib import Path

import pytest
from installed_stub import install_amoeba, nothing_known


@pytest.fixture
def bare_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """``HOME`` and ``AMOEBA_HOME`` in a temporary directory, with no logs."""
    home = tmp_path.resolve() / "home"
    home.mkdir()
    for name in ("HOME", "AMOEBA_HOME"):
        monkeypatch.setenv(name, str(home))
    monkeypatch.setenv("UV_TOOL_BIN_DIR", str(home / "bin"))
    install_amoeba(home / "bin", nothing_known())
    return home
