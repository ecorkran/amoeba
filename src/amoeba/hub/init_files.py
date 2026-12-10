"""The files ``amoeba hub init`` generates, and the one thing it reads back from an
old ``compose.yaml``: where the backups directory is (slice 265, D1, D2).

The two templates are package files. A generated file starts with ``GENERATED_HEADER``.
Compose reads ``$`` as the start of a variable, so a literal one is written ``$$``.
"""

from __future__ import annotations

import json
from importlib import resources
from pathlib import Path, PurePosixPath
from string import Template
from typing import Final, cast

import yaml

DOCKERFILE_NAME: Final = "Dockerfile"
COMPOSE_NAME: Final = "compose.yaml"
DOCKERIGNORE_NAME: Final = ".dockerignore"
DOCKERFILE_TEMPLATE: Final = "hub.Dockerfile"
COMPOSE_TEMPLATE: Final = "hub.compose.yaml"
GENERATED_HEADER: Final = (
    "# Written by `amoeba hub init`; an edit is lost at the next run.\n"
)
#: The build sends the builder no file of the hub directory, which holds the hub's
#: private key and can hold the backups.
DOCKERIGNORE_PATTERN: Final = "*"
#: A volume source that starts with one of these is a path; any other is a named
#: volume, which a generated file would not declare.
_PATH_STARTS: Final = ("/", ".", "~")


class ComposeFileError(Exception):
    """An existing ``compose.yaml`` cannot be read; the message names the file."""


def _template_text(name: str) -> str:
    return resources.files(__package__).joinpath(name).read_text(encoding="utf-8")


def dockerfile_text() -> str:
    return GENERATED_HEADER + _template_text(DOCKERFILE_TEMPLATE)


def dockerignore_text() -> str:
    return f"{GENERATED_HEADER}{DOCKERIGNORE_PATTERN}\n"


def _quoted_part(value: str) -> str:
    """``value`` as it goes inside a double-quoted YAML scalar of a compose file."""
    return json.dumps(value, ensure_ascii=False)[1:-1].replace("$", "$$")


def render_compose(  # noqa: PLR0913 - one argument per placeholder
    version: str,
    published_port: int,
    container_port: int,
    backups_source: str,
    backup_dir: str,
    uid: int,
    gid: int,
) -> str:
    mount = f"{_quoted_part(backups_source)}:{_quoted_part(backup_dir)}"
    return GENERATED_HEADER + Template(_template_text(COMPOSE_TEMPLATE)).substitute(
        version=_quoted_part(version),
        published_port=published_port,
        container_port=container_port,
        backups_mount=mount,
        uid=uid,
        gid=gid,
    )


def _mapping(value: object) -> dict[object, object]:
    return cast("dict[object, object]", value) if isinstance(value, dict) else {}


def _hub_volumes(path: Path, text: str) -> list[object]:
    try:
        document: object = yaml.safe_load(text)
    except yaml.YAMLError as error:
        raise ComposeFileError(f"{path}: not YAML: {error}") from error
    hub = _mapping(_mapping(document).get("services")).get("hub")
    if not isinstance(hub, dict):
        raise ComposeFileError(f"{path}: no services.hub")
    volumes = _mapping(cast("object", hub)).get("volumes", [])
    if not isinstance(volumes, list):
        raise ComposeFileError(f"{path}: services.hub.volumes is not a list")
    return cast("list[object]", volumes)


def _source_and_target(path: Path, volume: object) -> tuple[str, str]:
    """The two paths of a volume in the short form, ``source:target[:mode]``."""
    parts = volume.split(":") if isinstance(volume, str) else []
    unreadable = ComposeFileError(
        f"{path}: cannot read the volume {volume!r}; each must be `source:target` "
        "or `source:target:mode`, with a path as the source and no variable"
    )
    if len(parts) not in (2, 3):
        raise unreadable
    source, target = parts[0], parts[1]
    plain = source.replace("$$", "")
    if not source.startswith(_PATH_STARTS) or "$" in plain:
        raise unreadable
    return source.replace("$$", "$"), target.replace("$$", "$")


def backups_source(path: Path, text: str, backup_dir: str | None) -> str | None:
    """The source of the mount at ``backup_dir`` in the compose ``text``, as written
    (a leading ``~`` kept), or ``None`` when nothing is mounted there. With no
    ``backup_dir`` the text is only checked, and the answer is ``None``.

    Raises:
        ComposeFileError: The text is not YAML, has no ``services.hub``, or has a
            volume in another form.
    """
    mounts = [_source_and_target(path, volume) for volume in _hub_volumes(path, text)]
    if backup_dir is None:
        return None
    wanted = PurePosixPath(backup_dir)
    return next(
        (source for source, target in mounts if PurePosixPath(target) == wanted), None
    )
