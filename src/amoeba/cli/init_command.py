"""``amoeba init``: take a machine from nothing to a working Amoeba.

It writes the starter config when there is none, adds the keys an older config lacks,
creates the store, and writes Amoeba's Claude Code hooks (the stand-in and
``record-said``) into the Claude Code settings. A machine joined to a hub keeps its
config and store there, so neither is touched here. It is safe to repeat: a machine
that is already set up is left exactly as it is, and the command says so. It never
overwrites a value a person set. ``--remove-hooks`` takes Amoeba's hooks out and does
nothing else.

A CLI-only command: no ``OperationName`` and no MCP tool, since it sets up the machine
of the person at the keyboard.
"""

from __future__ import annotations

import argparse
import sys
from typing import Any, Final

from amoeba.cli.claude_hooks import BACKUP_SUFFIX, apply_hooks, wanted_commands
from amoeba.cli.exit_codes import EXIT_OK
from amoeba.cli.help_format import add_command
from amoeba.client.client_file import read_client_address
from amoeba.config.home import (
    claude_settings_path,
    config_path,
    state_layout,
    store_path,
)
from amoeba.config.starter import fill_missing_keys, starter_values, write_starter
from amoeba.operations.local_store import refuse_old_store
from amoeba.wiring import open_store

INIT_COMMAND: Final = "init"
#: Said wherever the starter config was just written.
PLACEHOLDER_MODELS_NOTE: Final = (
    "answer_model and check_model are placeholders; set them to Squadron "
    "model aliases before Amoeba answers a paused pipeline run"
)


def register_init(commands: Any) -> argparse.ArgumentParser:
    parser = add_command(
        commands,
        INIT_COMMAND,
        "set this machine up: write the starter config, create the store and "
        "add Amoeba's Claude Code hooks",
    )
    parser.add_argument(
        "--remove-hooks",
        action="store_true",
        help="take Amoeba's hooks out of the Claude Code settings and do nothing else",
    )
    parser.set_defaults(cli_only=INIT_COMMAND)
    return parser


def _hub_address() -> str | None:
    """The address of the hub this machine is joined to, or ``None``."""
    client_file = state_layout().client_file
    return read_client_address(client_file) if client_file.exists() else None


def _set_up_config() -> str:
    """Write or complete the config; the line that says what was done.

    A machine joined to a hub reads no local config (its config is the hub's), so
    none is written, completed or checked there (slice 265, D5).
    """
    address = _hub_address()
    if address is not None:
        return f"config: this machine uses the config of the hub at {address}\n"
    # Before any write: a machine with only a pre-228 store is left as it is.
    refuse_old_store(state_layout())
    path = config_path()
    if not path.exists():
        write_starter(path)
        return f"config: wrote {path}\n  {PLACEHOLDER_MODELS_NOTE}\n"
    added = fill_missing_keys(path, starter_values())
    if added:
        return f"config: added {', '.join(added)} to {path}\n"
    return f"config: {path} is already complete\n"


def _set_up_store() -> str:
    """Create the store, or bring an existing one up to date; the line saying which.

    A machine joined to a hub has no local store to open: its records are the hub's.
    """
    address = _hub_address()
    if address is not None:
        return (
            f"store: this machine is joined to the hub at {address}, which holds it\n"
        )
    existed = store_path().exists()
    with open_store(state_layout()):
        pass  # opening creates the file and applies any migration it lacks
    state = "is already there" if existed else "created"
    return f"store: {store_path()} {state}\n"


def _hooks_line(*, install: bool) -> str:
    """Install or remove the hooks; the line saying what was done."""
    path = claude_settings_path()
    if not apply_hooks(path, install=install):
        state = "already in" if install else "not in"
        return f"hooks: Amoeba's hooks are {state} {path}\n"
    done = "added or updated in" if install else "removed from"
    backup = path.with_name(path.name + BACKUP_SUFFIX)
    kept = f" (previous file kept as {backup})" if backup.exists() else ""
    *others, last = wanted_commands()
    return f"hooks: {', '.join(others)} and {last} {done} {path}{kept}\n"


def run_init(*, remove_hooks: bool = False) -> int:
    """Set the machine up, or only take the hooks out; the process exit code.

    Raises:
        ConfigError: An existing config has a fault that adding keys does not fix.
        AmoebaHomeError, StoreError: The home or the store cannot be used.
        ClaudeSettingsError: The Claude Code settings file cannot be edited safely.
    """
    if remove_hooks:
        sys.stdout.write(_hooks_line(install=False))
        return EXIT_OK
    sys.stdout.write(_set_up_config())
    sys.stdout.write(_set_up_store())
    sys.stdout.write(_hooks_line(install=True))
    sys.stdout.write("next: run `amoeba add` in a repo to register it\n")
    return EXIT_OK
