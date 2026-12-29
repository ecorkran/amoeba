"""What PyPI and npm have of one package, read over HTTPS (slice 322, D4).

Only the package's name is sent: the version that somebody asks about is looked for in
the reply. The request names no person, repo or machine.
"""

from __future__ import annotations

import http.client
import re
import time
import urllib.error
import urllib.request
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated, Final
from urllib.parse import quote, urlsplit

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    TypeAdapter,
    ValidationError,
)

PYPI_ADDRESS: Final = "https://pypi.org"
NPM_ADDRESS: Final = "https://registry.npmjs.org"
#: The largest reply that is read.
REPLY_MAX_BYTES: Final = 5_000_000

_CHUNK_BYTES: Final = 65_536
_NOT_FOUND: Final = 404
#: npm's short form: the versions and which is the newest, without the readme.
_NPM_SHORT: Final = "application/vnd.npm.install-v1+json"
_ANY_JSON: Final = "application/json"
#: The runs of characters that PyPI takes for one ``-`` in a name.
_PYPI_SEPARATORS: Final = re.compile(r"[-_.]+")
_PYPI_NAME: Final = re.compile(r"[A-Za-z0-9]([A-Za-z0-9._-]*[A-Za-z0-9])?")
_NPM_NAME: Final = re.compile(
    r"(@[a-z0-9~-][a-z0-9._~-]*/)?[a-zA-Z0-9~-][a-zA-Z0-9._~-]*"
)


class Registry(StrEnum):
    """The registries; the value is how each is called."""

    PYPI = "PyPI"
    NPM = "npm"


@dataclass(frozen=True)
class Package:
    """What a registry has of a package."""

    versions: tuple[str, ...]
    #: ``None`` when the registry names none.
    newest: str | None
    #: The versions that were taken back, but can still be had.
    yanked: frozenset[str] = frozenset()


@dataclass(frozen=True)
class NoSuchPackage:
    """The registry does not know the name."""


@dataclass(frozen=True)
class RegistryFailure:
    """The registry could not be asked; ``why`` is a text of this module's own."""

    why: str


type RegistryAnswer = Package | NoSuchPackage | RegistryFailure


class _Reply(BaseModel):
    model_config = ConfigDict(hide_input_in_errors=True)


class _PyPIInfo(_Reply):
    version: str | None = None


class _PyPIFile(_Reply):
    yanked: bool = False


class _PyPIReply(_Reply):
    info: _PyPIInfo
    releases: dict[str, tuple[_PyPIFile, ...]]


class _NpmReply(_Reply):
    tags: Annotated[dict[str, str], Field(alias="dist-tags")] = {}
    versions: dict[str, JsonValue] = {}


_PYPI_REPLY: Final = TypeAdapter(_PyPIReply)
_NPM_REPLY: Final = TypeAdapter(_NpmReply)


def is_package_name(registry: Registry, name: str) -> bool:
    """Whether a package of ``registry`` can have this name."""
    pattern = _PYPI_NAME if registry is Registry.PYPI else _NPM_NAME
    return pattern.fullmatch(name) is not None


def read_package(
    registry: Registry, address: str, name: str, timeout_seconds: float
) -> RegistryAnswer:
    """What ``registry``, at ``address``, has of the package ``name``."""
    if not is_package_name(registry, name):
        return RegistryFailure(f"its name cannot be one of {registry.value}'s")
    if registry is Registry.PYPI:
        path = f"pypi/{_PYPI_SEPARATORS.sub('-', name).lower()}/json"
        answer = _get(f"{address}/{path}", {"Accept": _ANY_JSON}, timeout_seconds)
    else:
        path = quote(name, safe="@")
        answer = _get(f"{address}/{path}", {"Accept": _NPM_SHORT}, timeout_seconds)
    if not isinstance(answer, bytes):
        return answer
    try:
        return _pypi(answer) if registry is Registry.PYPI else _npm(answer)
    except ValidationError:
        return RegistryFailure(f"{_host(address)} gave a reply that cannot be read")


def _pypi(reply: bytes) -> Package:
    document = _PYPI_REPLY.validate_json(reply)
    # A version whose files were all removed can no longer be had.
    there = {version: files for version, files in document.releases.items() if files}
    return Package(
        tuple(there),
        document.info.version,
        frozenset(v for v, files in there.items() if all(f.yanked for f in files)),
    )


def _npm(reply: bytes) -> Package:
    document = _NPM_REPLY.validate_json(reply)
    return Package(tuple(document.versions), document.tags.get("latest"))


def _host(address: str) -> str:
    return urlsplit(address).hostname or "the registry"


def _get(
    url: str, headers: Mapping[str, str], timeout_seconds: float
) -> bytes | NoSuchPackage | RegistryFailure:
    """The reply's bytes, all within ``timeout_seconds``."""
    host = _host(url)
    ends = time.monotonic() + timeout_seconds
    too_long = RegistryFailure(f"{host} did not answer in {timeout_seconds:g} seconds")
    # The address is a constant here, or a test's own.
    request = urllib.request.Request(url, headers=dict(headers))  # noqa: S310
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as reply:  # noqa: S310
            read = bytearray()
            while chunk := reply.read1(_CHUNK_BYTES):
                read += chunk
                if len(read) > REPLY_MAX_BYTES:
                    return RegistryFailure(f"the reply of {host} is over 5 MB")
                if time.monotonic() > ends:
                    return too_long
            return bytes(read)
    except urllib.error.HTTPError as error:
        with error:
            if error.code == _NOT_FOUND:
                return NoSuchPackage()
            return RegistryFailure(f"{host} answered with an error ({error.code})")
    except TimeoutError:
        return too_long
    except urllib.error.URLError as error:
        if isinstance(error.reason, TimeoutError):
            return too_long
        return RegistryFailure(f"{host} could not be reached")
    except (OSError, http.client.HTTPException):
        # The connection broke, or what answered speaks no HTTP: a state of the
        # network, and all there is to say of it is that the registry was not read.
        return RegistryFailure(f"{host} could not be read")
