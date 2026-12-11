"""On the host ``amoeba hub init`` set up, a hub admin command runs in the container.

The hub's home is inside the container, so on the host itself `amoeba hub list`
would find no ``hub.yaml``. Rather than make the person remember the ``docker exec``
line, the host runs it for them and prints it, so they see what ran.
"""

from __future__ import annotations

import shlex
import subprocess
import sys

from amoeba.cli.exit_codes import EXIT_ERROR
from amoeba.cli.hub_init_command import HUB_CONTAINER
from amoeba.config.home import StateLayout, hub_directory
from amoeba.hub.init_files import COMPOSE_NAME

DOCKER: str = "docker"


def hub_container_command(layout: StateLayout, words: list[str]) -> list[str] | None:
    """The ``docker exec`` line for ``words``, or None when this is no hub host.

    A hub host is a machine whose own home is neither a hub's nor a client's and
    that holds the compose file ``amoeba hub init`` writes.
    """
    if layout.hub_file.exists() or layout.client_file.exists():
        return None
    if not (hub_directory() / COMPOSE_NAME).exists():
        return None
    return [DOCKER, "exec", HUB_CONTAINER, "amoeba", *words]


def run_in_hub_container(command: list[str]) -> int:
    """Run ``command``, saying first what runs; its exit code is the result."""
    sys.stderr.write(f"running in the hub's container:\n  {shlex.join(command)}\n")
    try:
        return subprocess.run(command, check=False).returncode
    except FileNotFoundError:
        # No docker on PATH: say so plainly; there is nothing else to try.
        sys.stderr.write(f"error: `{DOCKER}` was not found on this machine's PATH\n")
        return EXIT_ERROR
