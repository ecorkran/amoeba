"""The page of a machine with no hub, served on loopback (slice 380, D1, D2)."""

from __future__ import annotations

import os
import signal
import socket
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from hub_fixture import amoeba_script
from playwright.sync_api import expect

from browser.conftest import ContextMaker
from browser.page_support import no_hub_home, running_view

STOP_SECONDS = 30.0


def _refuses(port: int) -> bool:
    with socket.socket() as probe:
        probe.settimeout(2)
        return probe.connect_ex(("127.0.0.1", port)) != 0


def test_the_page_shows_the_local_machine_and_no_sessions_and_ctrl_c_ends_it(
    tmp_path: Path, make_context: ContextMaker
) -> None:
    environment = no_hub_home(tmp_path / "no-hub-home")
    with running_view(amoeba_script(), environment) as (child, link):
        port = urlsplit(link).port
        assert port is not None
        page = make_context().new_page()
        page.goto(link)

        expect(page.get_by_text("live", exact=True)).to_be_visible()
        machines = page.get_by_role("region", name="Machines")
        expect(machines.get_by_text("local", exact=True)).to_be_visible()
        expect(machines.get_by_text("this machine")).to_be_visible()
        expect(page.get_by_text("No session is running.")).to_be_visible()
        assert "#code=" not in page.url

        child.send_signal(signal.SIGINT)
        assert child.wait(timeout=STOP_SECONDS) == 0

    with pytest.raises(ProcessLookupError):
        os.kill(child.pid, 0)
    assert _refuses(port)
