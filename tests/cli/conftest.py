"""Fixtures for the CLI's tests."""

from __future__ import annotations

from typing import Any

import pytest

from cli.stand_in_support import HANDOFF, Stop, run_stop


@pytest.fixture
def stop(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> Stop:
    """End a turn with ``message``, ``HANDOFF`` when none is given."""

    def end(
        hook_input: dict[str, Any], message: str = HANDOFF, **more: Any
    ) -> tuple[int, str, str]:
        document = {**hook_input, "last_assistant_message": message}
        return run_stop(monkeypatch, capsys, document, **more)

    return end
