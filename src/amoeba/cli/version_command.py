"""``amoeba --version``: this build's version, then the hub's (slice 265, D4).

The first line is printed before any network call, so whatever reads it keeps working.
A machine with a client file gets a second line. It reports and never fails.
"""

from __future__ import annotations

import sys
from typing import Final

from amoeba.client.hub_version import hub_version, hub_version_line
from amoeba.config.home import AmoebaHomeError, client_file_path, pinned_cert_path
from amoeba.program_version import program_version

#: The short flag first, as the help line lists them.
VERSION_FLAGS: Final = ("-v", "--version")


def print_version() -> None:
    """Print the installed version and, on a joined machine, the hub's line."""
    this_version = program_version()
    print(this_version, flush=True)
    try:
        outcome = hub_version(client_file_path(), pinned_cert_path())
    except AmoebaHomeError as error:
        # With no usable home there is no client file to ask through; say so.
        sys.stdout.write(f"hub: {error}\n")
        return
    line = hub_version_line(outcome, this_version)
    if line is not None:
        print(line)
