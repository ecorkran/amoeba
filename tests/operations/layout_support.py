"""A state layout under a test's throwaway directory.

Both homes are explicit paths under ``tmp_path``; none is ``Path.home``.
"""

from __future__ import annotations

from pathlib import Path

from amoeba.config.home import STORE_FILE_NAME, StateLayout, layout_under


def make_layout(tmp_path: Path) -> StateLayout:
    state = tmp_path / "state"
    return layout_under(state, state, tmp_path / "legacy" / STORE_FILE_NAME)
