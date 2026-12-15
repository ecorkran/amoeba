"""Fixtures for the live tests of the user's words on record (slice 271).

Collected only when the tier is named (``uv run pytest tests/live/said``). The session
model, ``AMOEBA_LIVE_CHANNEL_MODEL``, is read at collection, with the three
``AMOEBA_LIVE_*`` variables of the pause tier's world, whose repos these are.
"""

from __future__ import annotations

import os
from collections.abc import Iterator

import pytest
from live_settings import LiveSettings, read_channel_model

from live.messaging.conftest import toolchain
from live.pause.conftest import live_settings, pause_world
from live.said.harness import Sessions

__all__ = ["live_settings", "pause_world", "sessions", "toolchain"]

_CHANNEL_MODEL = read_channel_model(os.environ)


@pytest.fixture
def sessions(live_settings: LiveSettings) -> Iterator[Sessions]:
    """Runs headless sessions; removes what they left, pass or fail."""
    runner = Sessions(_CHANNEL_MODEL, live_settings.max_cost_usd)
    try:
        yield runner
    finally:
        runner.close()
