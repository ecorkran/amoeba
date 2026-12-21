"""``amoeba hub ...``: the hub and its admin commands, CLI-only (slice 260, D13, D14).

They are no ``OperationName`` and have no MCP tool. ``init`` works on the hub directory
alone (``cli.hub_init_command``; slice 265). The first lines of every other one refuse
on a machine with a client file, before ``hub.yaml`` is read or any file is written.
This module builds the layout and hands the hub the opener bound to it, so the hub
never imports ``wiring``. A rejected request is exit 1; ``HubStartError``,
``BackupError`` and every operational error are exit 3 with one stderr line.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from typing import Any, Final

from amoeba.cli.exit_codes import EXIT_OK, EXIT_REJECTED
from amoeba.cli.help_format import add_command, add_commands
from amoeba.cli.hub_init_command import (
    HUB_CONTAINER,
    INIT,
    register_hub_init,
    run_hub_init,
)
from amoeba.cli.output import print_text_or_json
from amoeba.client.client_file import read_client_address
from amoeba.config.home import StateLayout, state_layout
from amoeba.config.user_config import UserConfig, load_user_config
from amoeba.hub import admin
from amoeba.hub.adoption import adoption_paths
from amoeba.hub.app import create_app
from amoeba.hub.backups import (
    BACKUP_CHECK_SECONDS,
    BackupSource,
    take_timed_backup_if_due,
)
from amoeba.hub.calls import handle_call
from amoeba.hub.hub_config import HubConfig
from amoeba.hub.hub_log import start_hub_log
from amoeba.hub.init import HubInitRejection
from amoeba.hub.join_exchange import handle_join
from amoeba.hub.serve import BackupCheck, make_server, run
from amoeba.hub.start import FROM_BACKUP_FLAG, prepare_start
from amoeba.hub.store_open import (
    open_hub_store,
    open_hub_store_for_reading,
    refuse_unless_a_ready_hub,
)
from amoeba.hub.upload import UploadHandler
from amoeba.hub.view_routes import view_handlers, view_routes
from amoeba.hub.view_sign_in import HTTPS
from amoeba.operations.local_store import refuse_local_store_if_joined
from amoeba.operations.status_machines import is_ahead_of_hub
from amoeba.store.errors import LocalStoreClosedError
from amoeba.wire.protocol import AHEAD_OF_THE_HUB
from amoeba.wire.times import DOOR_VERSION

HUB_COMMAND: Final = "hub"
ACTION: Final = "hub_action"
SERVE: Final = "serve"
INVITE: Final = "invite"
LIST: Final = "list"
RM: Final = "rm"
BACKUP: Final = "backup"
EMPTY: Final = "empty"
YES_FLAG: Final = "--yes"


def register_hub(commands: Any, json_parent: argparse.ArgumentParser) -> None:
    hub = add_command(commands, HUB_COMMAND, "run the hub, and manage its machines")
    hub.set_defaults(cli_only=HUB_COMMAND)
    actions = add_commands(hub, dest=ACTION, metavar="ACTION")
    register_hub_init(actions)
    serve = add_command(actions, SERVE, "serve the store over the network door")
    serve.add_argument(
        FROM_BACKUP_FLAG,
        dest="from_backup",
        type=Path,
        metavar="DIR",
        help="restore this backup into the state directory first (one start only)",
    )
    invite = add_command(
        actions,
        INVITE,
        "make a machine and print its one-time join code",
        parents=[json_parent],
    )
    invite.add_argument("machine", help="the machine's name")
    add_command(actions, LIST, "list the machines that may call", parents=[json_parent])
    remove = add_command(actions, RM, "end a machine's access", parents=[json_parent])
    remove.add_argument("machine", help="the machine's name")
    add_command(actions, BACKUP, "take a timed backup now", parents=[json_parent])
    empty = add_command(
        actions,
        EMPTY,
        "delete the hub's records, keeping its machines (so it can adopt)",
        parents=[json_parent],
    )
    empty.add_argument(
        YES_FLAG,
        dest="yes",
        action="store_true",
        help="do it, after a backup; without it nothing changes",
    )


def _now() -> datetime:
    return datetime.now(UTC)


#: How the hub's ``config.yaml`` is named in a missing-file message.
HUB_USER_CONFIG_KIND: Final = "hub config.yaml"


def hub_config_loader(layout: StateLayout) -> Callable[[], UserConfig]:
    path = adoption_paths(layout).config_path

    def load() -> UserConfig:
        return load_user_config(path, kind=HUB_USER_CONFIG_KIND)

    return load


def _timed_check(layout: StateLayout, config: HubConfig) -> BackupCheck:
    source = BackupSource(layout.store_path, layout.hub_cert, layout.hub_key)

    def check() -> object:
        return take_timed_backup_if_due(
            backup_dir=config.backup_path,
            source=source,
            keep=config.backups_kept,
            backup_hours=config.backup_hours,
            now=_now(),
        )

    return check


def run_serve(layout: StateLayout, from_backup: Path | None) -> int:
    """Start the hub (D14, steps 2 to 9) and serve until it is stopped."""

    def start_log(config: HubConfig) -> object:
        return start_hub_log(
            layout.hub_log, config.hub_log_max_bytes, config.hub_logs_kept
        )

    prepared = prepare_start(
        layout, now=_now(), start_log=start_log, from_backup=from_backup
    )
    if prepared.replaced is not None:
        sys.stderr.write(
            f"amoeba hub: the old files were moved to {prepared.replaced}\n"
        )
    config = prepared.config
    handle = partial(
        handle_call,
        open_store=partial(open_hub_store, layout),
        clock=_now,
        load_config=hub_config_loader(layout),
        adoption=adoption_paths(layout),
    )

    upload = UploadHandler(
        adoption_paths(layout), partial(open_hub_store, layout), _now
    )
    join = partial(handle_join, open_store=partial(open_hub_store, layout), clock=_now)
    view = view_routes(
        view_handlers(
            open_read_store=partial(open_hub_store_for_reading, layout),
            open_write_store=partial(open_hub_store, layout),
            clock=_now,
            load_config=hub_config_loader(layout),
            door_version=DOOR_VERSION,
            scheme=HTTPS,
        ),
        _now,
        DOOR_VERSION,
    )
    server = make_server(
        create_app(handle, _now, upload, join, view), layout.hub_cert, layout.hub_key
    )
    run(
        server,
        prepared.listener,
        bind=config.bind,
        port=config.port,
        check_seconds=BACKUP_CHECK_SECONDS,
        run_check=_timed_check(layout, config),
    )
    return EXIT_OK


def _run_invite(layout: StateLayout, arguments: argparse.Namespace) -> int:
    made = admin.invite(layout, arguments.machine, _now())
    ended = "(new)" if made.is_new else "(any earlier token or code has ended)"
    text = "\n".join(
        [
            f"machine: {made.machine} {ended}",
            f"on {made.machine} run: amoeba join {made.address} --id {made.machine}",
            f"code: {made.code}",
            f"good for one join, until {made.expires_at.isoformat()} "
            f"({made.minutes:g} minutes)",
        ]
    )
    print_text_or_json(
        text,
        {
            "machine": made.machine,
            "new": made.is_new,
            "address": made.address,
            "code": made.code,
            "expires_at": made.expires_at.isoformat(),
        },
        arguments.json,
    )
    return EXIT_OK


def _door_text(door_version: int | None) -> str:
    """A machine's door version and, when it differs from the hub's, which way."""
    if door_version is None:
        return "door: unknown"
    if door_version == DOOR_VERSION:
        return f"door: {door_version}"
    direction = (
        AHEAD_OF_THE_HUB if is_ahead_of_hub(door_version, DOOR_VERSION) else "behind"
    )
    return f"door: {door_version}  {direction}"


def _code_text(code_expires_at: datetime | None) -> str:
    """The line's tail for a machine with a waiting join code (270 D8)."""
    if code_expires_at is None:
        return ""
    return f"  code: until {code_expires_at.isoformat()}"


def _run_list(layout: StateLayout, arguments: argparse.Namespace) -> int:
    rows = admin.machines(layout, _now())
    heading = f"hub door version: {DOOR_VERSION}"
    lines = [
        f"{row.name}  token: {'yes' if row.has_token else 'no'}  last call: "
        f"{'never' if row.last_called_at is None else row.last_called_at.isoformat()}  "
        f"client: {row.client_version or 'unknown'}  {_door_text(row.door_version)}"
        f"{_code_text(row.code_expires_at)}"
        for row in rows
    ]
    text = "\n".join([heading, *(lines or ["no machines"])])
    print_text_or_json(
        text,
        [
            {
                "name": row.name,
                "has_token": row.has_token,
                "last_called_at": (
                    None
                    if row.last_called_at is None
                    else row.last_called_at.isoformat()
                ),
                "client_version": row.client_version,
                "door_version": row.door_version,
                "behind": admin.is_behind(row.door_version),
                "code_expires_at": (
                    None
                    if row.code_expires_at is None
                    else row.code_expires_at.isoformat()
                ),
            }
            for row in rows
        ],
        arguments.json,
    )
    return EXIT_OK


def _counts_text(counts: dict[str, int]) -> list[str]:
    return [f"  {name}: {count}" for name, count in counts.items()]


def _run_empty(layout: StateLayout, arguments: argparse.Namespace) -> int:
    result = admin.empty(layout, _now(), confirmed=arguments.yes)
    document = {
        "emptied": result.emptied,
        "backup": None if result.backup is None else str(result.backup),
        "counts": result.counts,
    }
    if result.emptied:
        lines = [f"backup: {result.backup}", "deleted:", *_counts_text(result.counts)]
        print_text_or_json("\n".join(lines), document, arguments.json)
        return EXIT_OK
    if result.counts:
        lines = ["the hub holds:", *_counts_text(result.counts)]
        lines.append(f"nothing was changed; add {YES_FLAG} to delete these")
    else:
        lines = [f"the hub holds no records; nothing to delete ({YES_FLAG} not needed)"]
    print_text_or_json("\n".join(lines), document, arguments.json)
    return EXIT_REJECTED


def _refuse_admin_on_a_client(layout: StateLayout, action: str) -> None:
    """An admin command works on the hub's own store. On a joined machine, say where
    to run it: the plain refusal says to `leave`, which would end the join."""
    if layout.client_file.exists():
        address = read_client_address(layout.client_file)
        raise LocalStoreClosedError(
            f"this machine is a client of the hub at {address}.\n"
            f"`amoeba hub {action}` runs on the hub host, which passes it to the "
            "hub's container. That is:\n"
            f"  docker exec {HUB_CONTAINER} amoeba hub {action}\n"
            "From here, `amoeba list machines` shows the machines."
        )


def run_hub(arguments: argparse.Namespace) -> int:
    """Run a hub command. Every action but ``init`` starts with the guard (D2)."""
    action: str = getattr(arguments, ACTION)
    try:
        if action == INIT:
            # Works on neither home, so it comes before both guards (265 D1).
            return run_hub_init(arguments)
        layout = state_layout()
        if action != SERVE:
            _refuse_admin_on_a_client(layout, action)
        refuse_local_store_if_joined(layout)
        if action != SERVE:
            refuse_unless_a_ready_hub(layout)
        if action == SERVE:
            return run_serve(layout, arguments.from_backup)
        if action == INVITE:
            return _run_invite(layout, arguments)
        if action == LIST:
            return _run_list(layout, arguments)
        if action == RM:
            admin.rm_machine(layout, arguments.machine, datetime.now(UTC))
            print_text_or_json(
                f"removed {arguments.machine}",
                {"removed": arguments.machine},
                arguments.json,
            )
            return EXIT_OK
        if action == EMPTY:
            return _run_empty(layout, arguments)
        made = admin.backup(layout, _now())
        print_text_or_json(str(made), {"path": str(made)}, arguments.json)
        return EXIT_OK
    except admin.AdminRejection as rejection:
        sys.stderr.write(f"rejected: {rejection}\n")
        return EXIT_REJECTED
    except HubInitRejection as rejection:
        for problem in rejection.problems:
            sys.stderr.write(f"rejected: {problem}\n")
        return EXIT_REJECTED
