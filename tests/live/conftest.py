"""The live tier: real ``sq``, real models, real spend (slice 140, D10).

``--ignore=tests/live`` keeps a bare ``uv run pytest`` out of this directory, so
this file loads only when the tier is named: ``uv run pytest tests/live``. The
``answering`` sub-tier reads its own settings in its own ``conftest.py``; only what
every sub-tier needs lives here.
"""

from __future__ import annotations

import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

# The tier's shared modules live beside the other harnesses in ``tests/``.
_TESTS_DIRECTORY = str(Path(__file__).parent.parent)
if _TESTS_DIRECTORY not in sys.path:
    sys.path.insert(0, _TESTS_DIRECTORY)

from live_run_cleanup import prune_runs_under  # noqa: E402 - needs the path above


@pytest.fixture(autouse=True)
def squadron_runs_removed(
    tmp_path_factory: pytest.TempPathFactory,
) -> Iterator[None]:
    """After each test, pass or fail, prune the run records it left in the real
    Squadron run folder: every run started under this session's temporary directory.
    """
    yield
    prune_runs_under(tmp_path_factory.getbasetemp())


@pytest.fixture(autouse=True)
def fake_cf_on_path() -> None:
    """The live tier runs the real ``cf``: this replaces the recorded one that
    ``tests/conftest.py`` puts first on ``PATH`` for every other test."""
