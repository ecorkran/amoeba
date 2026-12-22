"""The installed package serves the page with no Node and no outside request (slice 380,
D13, Technical Requirements).

``uv build`` makes the wheel of this checkout (the built page in it); it is installed
into a new virtual environment, and ``amoeba view --no-open`` runs from there on a
``PATH`` with no Node, in a throwaway home with no hub.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import Request, expect
from process_containment import contained_popen

from browser.conftest import ContextMaker
from browser.page_support import ROOT, no_hub_home, running_view

STEP_SECONDS = 600
LOOPBACK = "127.0.0.1"
#: The system's own programs, which hold no ``node``; the check below says so.
SYSTEM_PATH = os.pathsep.join(["/usr/bin", "/bin"])


def _run(*command: str) -> None:
    child = contained_popen(
        list(command),
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    out, _ = child.communicate(timeout=STEP_SECONDS)
    assert child.returncode == 0, out


def _installed_script(root: Path) -> str:
    out_directory, venv = root / "dist", root / "venv"
    _run("uv", "build", "--out-dir", str(out_directory))
    wheels = list(out_directory.glob("*.whl"))
    assert len(wheels) == 1, wheels
    _run("uv", "venv", "--python", sys.executable, str(venv))
    _run(
        "uv", "pip", "install", "--python", str(venv / "bin" / "python"), str(wheels[0])
    )
    return str(venv / "bin" / "amoeba")


def test_the_installed_wheel_serves_the_page_with_no_node_and_no_outside_request(
    tmp_path: Path, make_context: ContextMaker
) -> None:
    script = _installed_script(tmp_path)
    environment = no_hub_home(tmp_path / "home")
    environment["PATH"] = os.pathsep.join([str(Path(script).parent), SYSTEM_PATH])
    assert shutil.which("node", path=environment["PATH"]) is None, "Node is on the PATH"

    with running_view(script, environment) as (_, link):
        page = make_context().new_page()
        requests: list[Request] = []
        page.on("request", requests.append)
        page.goto(link)

        expect(page.get_by_text("live", exact=True)).to_be_visible()
        expect(page.get_by_text("this machine")).to_be_visible()

    hosts = {urlsplit(request.url).hostname for request in requests}
    assert len(requests) >= 3, "the page, its script and a read"
    assert hosts == {LOOPBACK}, hosts
