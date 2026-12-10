"""``hub.yaml``: how the hub listens, where it backs up and how much it logs
(slice 260, D14).

No key has a default in code. A missing key, an unknown key and a bad value each
fail, and ``load_hub_config`` reports every problem in one pass, naming the file and
the key, as ``load_user_config`` does.
"""

from __future__ import annotations

import math
import re
from importlib import resources
from pathlib import Path, PurePath
from typing import Annotated, Any, Final

import yaml
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictFloat,
    StrictInt,
    StrictStr,
    StringConstraints,
    ValidationError,
    field_validator,
)

from amoeba.config.starter import filled_text
from amoeba.config.user_config import (
    ConfigError,
    config_document,
    read_config_text,
    validation_problems,
)
from amoeba.wire.address import PORT_MAX, PORT_MIN, split_address

type NonBlankText = Annotated[
    StrictStr, StringConstraints(strip_whitespace=True, min_length=1)
]


HUB_CONFIG_KIND: Final = "hub config"
HUB_EXAMPLE_NAME: Final = "hub.yaml.example"
ADDRESS_KEY: Final = "address"
BACKUP_DIR_KEY: Final = "backup_dir"
#: A top-level ``address:`` line however it is spaced; an indented one is not it.
_ADDRESS_LINE: Final = re.compile(
    r"""^(?P<key>(?:address|"address"|'address')[ \t]*:)(?=[ \t\r\n]|\Z)"""
    r"""(?P<gap>[ \t]*)(?P<value>[^\r\n]*?)(?P<comment>[ \t]+\#[^\r\n]*)?"""
    r"""(?P<end>\r?)$""",
    re.MULTILINE,
)


class HubConfigError(ConfigError):
    """``hub.yaml`` cannot be used; the message names the file and each bad key."""


class HubConfig(BaseModel):
    """The nine keys of ``hub.yaml`` (D14; ``invite_minutes`` is slice 270)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The interface to listen on.
    bind: NonBlankText
    #: The port to listen on.
    port: Annotated[StrictInt, Field(ge=PORT_MIN, le=PORT_MAX)]
    #: ``host:port`` that clients are told to connect to, printed by ``invite``.
    address: NonBlankText
    #: Where backups go: absolute, and on another disk if the hub's store is to
    #: survive that disk.
    backup_dir: NonBlankText
    backup_hours: Annotated[StrictInt | StrictFloat, Field(gt=0)]
    backups_kept: Annotated[StrictInt, Field(ge=1)]
    hub_log_max_bytes: Annotated[StrictInt, Field(ge=1)]
    #: Counting the current file.
    hub_logs_kept: Annotated[StrictInt, Field(ge=2)]
    #: How long a join code waits, in minutes (read by `amoeba hub invite`).
    invite_minutes: Annotated[StrictInt | StrictFloat, Field(gt=0)]

    @field_validator("address")
    @classmethod
    def _host_and_port(cls, value: str) -> str:
        split_address(value)
        return value

    @field_validator("backup_dir")
    @classmethod
    def _absolute(cls, value: str) -> str:
        if not PurePath(value).is_absolute():
            raise ValueError("must be an absolute path")
        return value

    @property
    def backup_path(self) -> Path:
        return Path(self.backup_dir)


def load_hub_config(path: Path) -> HubConfig:
    """The hub config at ``path``.

    Raises:
        HubConfigError: The file is missing, unreadable, not YAML, not a mapping, or
            a key is missing, unknown or has a bad value. Every problem found is
            listed, one per line, naming the file and the key.
    """
    try:
        text = read_config_text(path, kind=HUB_CONFIG_KIND)
    except ConfigError as error:
        raise HubConfigError(str(error)) from error
    return hub_config_from_text(path, text)


def hub_config_from_text(path: Path, text: str) -> HubConfig:
    """The hub config in ``text``; ``path`` only names the file in each problem.

    Raises:
        HubConfigError: As ``load_hub_config``, for everything but reading the file.
    """
    try:
        return HubConfig.model_validate(config_document(path, text))
    except ConfigError as error:
        raise HubConfigError(str(error)) from error
    except ValidationError as error:
        raise HubConfigError("\n".join(validation_problems(path, error))) from error


def hub_example_text() -> str:
    """The shipped ``hub.yaml.example``, comments included."""
    example = resources.files(__package__).joinpath(HUB_EXAMPLE_NAME)
    return example.read_text(encoding="utf-8")


def fill_missing_hub_keys(path: Path, text: str) -> tuple[str, list[str]]:
    """``text`` with each key it lacks appended with the example's value, and the keys
    added. ``address`` and ``backup_dir`` are never added: the example's address is a
    placeholder, and an added path could name one nothing is mounted at.

    Raises:
        ConfigError: The text is not a mapping, lacks one of those two keys, or the
            result is not a valid hub config.
    """
    values: dict[str, Any] = {
        key: value
        for key, value in yaml.safe_load(hub_example_text()).items()
        if key not in (ADDRESS_KEY, BACKUP_DIR_KEY)
    }
    return filled_text(path, text, HubConfig.model_fields, values, hub_config_from_text)


def set_address(text: str, address: str) -> str:
    """``text`` with the top-level ``address`` set: the line's value is replaced, its
    trailing comment kept, or the line is appended when there is none."""
    # One YAML scalar on one line, quoted when the value needs it.
    scalar = yaml.safe_dump(address, default_flow_style=True, width=math.inf)
    scalar = scalar.splitlines()[0]

    def replaced(line: re.Match[str]) -> str:
        gap = line["gap"] or " "
        return f"{line['key']}{gap}{scalar}{line['comment'] or ''}{line['end']}"

    changed, count = _ADDRESS_LINE.subn(replaced, text)
    if count:
        return changed
    separator = "" if not text or text.endswith("\n") else "\n"
    return f"{text}{separator}{ADDRESS_KEY}: {scalar}\n"
