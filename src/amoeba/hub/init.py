"""``amoeba hub init``: plan the whole hub directory, then write it (slice 265, D1, D3).

``plan_hub_init`` works out all five files in memory, validates both configs and
raises every problem it found at once, having written nothing. ``write_hub_init`` then
writes each file whole, so a run cut off between writes is finished by running it
again. Neither opens a store nor looks at either of this machine's Amoeba homes.
"""

from __future__ import annotations

import os
import stat
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from amoeba.config.starter import filled_text, starter_text, starter_values
from amoeba.config.user_config import (
    ConfigError,
    UserConfig,
    config_document,
    read_config_text,
    user_config_from_text,
)
from amoeba.hub.hub_config import (
    ADDRESS_KEY,
    BACKUP_DIR_KEY,
    HubConfig,
    fill_missing_hub_keys,
    hub_config_from_text,
    hub_example_text,
    set_address,
)
from amoeba.hub.init_files import (
    COMPOSE_NAME,
    DOCKERFILE_NAME,
    DOCKERIGNORE_NAME,
    ComposeFileError,
    backups_source,
    dockerfile_text,
    dockerignore_text,
    render_compose,
)
from amoeba.hub.init_owner import owner_problem
from amoeba.wire.address import split_address
from amoeba.wire.atomic_file import PUBLIC_FILE_MODE, write_through_rename

CONFIG_DIR_NAME: Final = "config"
STATE_DIR_NAME: Final = "state"
HUB_YAML_NAME: Final = "hub.yaml"
CONFIG_YAML_NAME: Final = "config.yaml"
#: The mode of a directory this makes: the state holds the hub's private key.
DIRECTORY_MODE: Final = 0o700
ROOT_UID: Final = 0
ROOT_REFUSED: Final = (
    "the hub runs as the user who runs this, and it does not run as root: run "
    "`amoeba hub init` as an ordinary user, without sudo"
)
WRITTEN: Final = "written"
KEPT: Final = "kept"

#: What each flag is for, said when the run cannot do without it.
ADDRESS_NEEDED: Final = (
    "--address is needed: the name or address other machines reach this machine at, "
    "and the port, as host:port"
)
BACKUP_DIR_NEEDED: Final = (
    "--backup-dir is needed: the directory the hub's backups go to. Any directory "
    "will do; put it on another disk than the hub directory, because a backup on the "
    "disk it protects is lost with it"
)


class HubInitRejection(Exception):
    """The hub directory cannot be written as asked (exit 1); nothing was written."""

    def __init__(self, problems: list[str]) -> None:
        super().__init__("\n".join(problems))
        self.problems = problems


@dataclass(frozen=True)
class PlannedFile:
    """One file of the hub directory: where it goes, what it will hold, and what that
    does to it."""

    name: str
    target: Path
    data: bytes
    mode: int
    outcome: str
    #: False for a config the run leaves byte for byte as it was.
    changed: bool


@dataclass(frozen=True)
class HubInitPlan:
    hub_dir: Path
    state_dir: Path
    backups_dir: Path
    #: Whether the backups directory was read from the old ``compose.yaml``.
    backups_from_compose: bool
    starter_written: bool
    files: tuple[PlannedFile, ...]


@dataclass(frozen=True)
class _Backups:
    #: As it goes into ``compose.yaml``.
    source: str
    directory: Path
    from_compose: bool


def _existing_text(path: Path) -> str | None:
    """The text of ``path``, or ``None`` when there is no such file."""
    try:
        return read_config_text(path)
    except ConfigError as error:
        if isinstance(error.__cause__, FileNotFoundError):
            return None
        raise


def _config_file(
    path: Path, before: str | None, text: str, notes: list[str]
) -> PlannedFile:
    """The plan for a config: its mode and its link are kept when it is there."""
    if before is None:
        mode, outcome = PUBLIC_FILE_MODE, WRITTEN
    else:
        mode = stat.S_IMODE(path.stat().st_mode)
        outcome = "; ".join(notes) or KEPT
    return PlannedFile(
        name=f"{CONFIG_DIR_NAME}/{path.name}",
        target=path.resolve(),
        data=text.encode("utf-8"),
        mode=mode,
        outcome=outcome,
        changed=text != before,
    )


def _added(keys: list[str]) -> list[str]:
    return [f"added {', '.join(keys)}"] if keys else []


def _plan_hub_yaml(path: Path, address: str | None) -> tuple[PlannedFile, HubConfig]:
    """``hub.yaml``: the existing text, or the example's, with the address set.

    Raises:
        ConfigError: The file cannot be used; ``address`` is never taken from the
            example and ``backup_dir`` is never added to an existing file.
    """
    before = _existing_text(path)
    if before is None and address is None:
        raise ConfigError(ADDRESS_NEEDED)
    text = hub_example_text() if before is None else before
    notes: list[str] = []
    if address is not None:
        with_address = set_address(text, address)
        if with_address != text:
            notes.append(f"{ADDRESS_KEY} set to {address}")
        text = with_address
    present = config_document(path, text)
    if ADDRESS_KEY not in present:
        raise ConfigError(f"{path}: lacks {ADDRESS_KEY}. {ADDRESS_NEEDED}")
    if BACKUP_DIR_KEY not in present:
        raise ConfigError(
            f"{path}: lacks {BACKUP_DIR_KEY}, the path in the container where the "
            "backups directory is mounted; add it to the file"
        )
    text, added = fill_missing_hub_keys(path, text)
    config = hub_config_from_text(path, text)
    example_address = config_document(path, hub_example_text())[ADDRESS_KEY]
    # The host alone: a placeholder with an edited port is still a placeholder.
    if split_address(config.address)[0] == split_address(str(example_address))[0]:
        raise ConfigError(
            f"{path}: {ADDRESS_KEY} still has the example's placeholder host. "
            f"{ADDRESS_NEEDED}"
        )
    return _config_file(path, before, text, [*notes, *_added(added)]), config


def _plan_config_yaml(path: Path) -> PlannedFile:
    """``config.yaml``: the starter, or the existing file with its missing keys."""
    before = _existing_text(path)
    if before is None:
        return _config_file(path, before, starter_text(), [])
    text, added = filled_text(
        path, before, UserConfig.model_fields, starter_values(), user_config_from_text
    )
    return _config_file(path, before, text, _added(added))


def _source_in_compose(path: Path, backup_dir: str | None) -> str | None:
    """The backups source the existing ``compose.yaml`` has, if there is such a file
    and mount. It is read even with ``--backup-dir``: a file that cannot be read is
    never replaced.

    Raises:
        ConfigError, ComposeFileError: The file cannot be read.
    """
    text = _existing_text(path)
    if text is None:
        return None
    # With no valid hub.yaml there is no mount to look for; the reading still counts.
    return backups_source(path, text, backup_dir or "")


def _resolve_backups(
    hub_dir: Path, flag: str | None, config: HubConfig | None
) -> _Backups | None:
    """Where the backups go: ``--backup-dir``, else what ``compose.yaml`` mounts at
    ``hub.yaml``'s ``backup_dir``. There is no default.

    Returns:
        ``None`` when only an invalid ``hub.yaml`` stands in the way of reading it.

    Raises:
        ConfigError, ComposeFileError: Neither names a directory that can be used.
    """
    compose = hub_dir / COMPOSE_NAME
    found = _source_in_compose(compose, None if config is None else config.backup_dir)
    if flag is not None:
        source = str(Path(flag).expanduser().absolute())
    elif found is not None:
        source = found
    elif config is None and compose.exists():
        return None
    else:
        missing = (
            ""
            if config is None or not compose.exists()
            else f"{compose}: nothing is mounted at {config.backup_dir}. "
        )
        raise ConfigError(f"{missing}{BACKUP_DIR_NEEDED}")
    # A relative source in a compose file is relative to the file's directory.
    directory = hub_dir / Path(source).expanduser()
    if ":" in source:
        raise ConfigError(f"{source}: a backups directory cannot hold a colon")
    if directory.exists() and not directory.is_dir():
        raise ConfigError(f"{directory}: the backups directory is not a directory")
    # Only the last part is made, so a disk that is not mounted never gets a
    # directory made on the system disk in its place. The hub directory is made.
    if directory.parent != hub_dir and not directory.parent.is_dir():
        raise ConfigError(
            f"{directory.parent}: no such directory; the backups directory is made "
            "only in a directory that exists"
        )
    return _Backups(source, directory, from_compose=flag is None)


def _checked[T](problems: list[str], part: Callable[[], T]) -> T | None:
    """``part``'s result, or ``None`` with its problem added to ``problems``."""
    try:
        return part()
    except (ConfigError, ComposeFileError) as error:
        # Collected, not lost: the run is rejected with every problem at once.
        problems.append(str(error))
    except OSError as error:
        # The same: a path that cannot even be looked at is one of the problems.
        problems.append(f"{error.filename}: {error.strerror}")
    return None


def _generated(hub_dir: Path, name: str, text: str) -> PlannedFile:
    return PlannedFile(
        name=name,
        target=hub_dir / name,
        data=text.encode("utf-8"),
        mode=PUBLIC_FILE_MODE,
        outcome=WRITTEN,
        changed=True,
    )


def plan_hub_init(  # noqa: PLR0913 - the directory, the two flags and who runs it
    hub_dir: Path,
    address: str | None,
    backup_dir: str | None,
    uid: int,
    gid: int,
    version: str,
) -> HubInitPlan:
    """Work out the hub directory at ``hub_dir``; writes nothing.

    Raises:
        HubInitRejection: Every problem found.
    """
    problems: list[str] = []
    config_dir, state_dir = hub_dir / CONFIG_DIR_NAME, hub_dir / STATE_DIR_NAME
    hub_part = _checked(
        problems, lambda: _plan_hub_yaml(config_dir / HUB_YAML_NAME, address)
    )
    config_part = _checked(
        problems, lambda: _plan_config_yaml(config_dir / CONFIG_YAML_NAME)
    )
    hub_config = None if hub_part is None else hub_part[1]
    backups = _checked(
        problems, lambda: _resolve_backups(hub_dir, backup_dir, hub_config)
    )
    owned = [config_dir, state_dir, *([] if backups is None else [backups.directory])]
    if uid == ROOT_UID:
        # No owner check: its commands would hand the directories to root.
        problems.append(ROOT_REFUSED)
    else:
        owner = _checked(problems, lambda: owner_problem(owned, uid, gid))
        if owner is not None:
            problems.append(owner)
    if problems or hub_part is None or config_part is None or backups is None:
        raise HubInitRejection(problems)
    hub_file, config = hub_part
    compose = render_compose(
        version,
        split_address(config.address)[1],
        config.port,
        backups.source,
        config.backup_dir,
        uid,
        gid,
    )
    return HubInitPlan(
        hub_dir=hub_dir,
        state_dir=state_dir,
        backups_dir=backups.directory,
        backups_from_compose=backups.from_compose,
        starter_written=config_part.outcome == WRITTEN,
        files=(
            hub_file,
            config_part,
            _generated(hub_dir, COMPOSE_NAME, compose),
            _generated(hub_dir, DOCKERFILE_NAME, dockerfile_text()),
            _generated(hub_dir, DOCKERIGNORE_NAME, dockerignore_text()),
        ),
    )


def _make_directory(path: Path) -> None:
    """Make ``path``, its last part only, with ``DIRECTORY_MODE`` when missing."""
    if not path.is_dir():
        path.mkdir(mode=DIRECTORY_MODE)
        # The umask can narrow the mode asked of mkdir.
        os.chmod(path, DIRECTORY_MODE)


def write_hub_init(plan: HubInitPlan) -> None:
    """Write what ``plan`` holds.

    Raises:
        ConfigError: A directory cannot be made or a file cannot be written.
    """
    path = plan.hub_dir
    try:
        path.mkdir(parents=True, exist_ok=True)
        for path in (plan.state_dir, plan.backups_dir):
            _make_directory(path)
        for planned in plan.files:
            path = planned.target
            if planned.changed:
                write_through_rename(path, planned.data, planned.mode)
    except OSError as error:
        raise ConfigError(f"{path}: cannot write: {error}") from error
