"""The look-up on what the package registries have (slice 322, D2, D4).

The packages are those that the main branch names, as committed: a working tree cannot
point the look-up at another.
"""

from __future__ import annotations

import json
import tomllib
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from pydantic import BaseModel, ConfigDict, ValidationError

from amoeba.look_ups import programs
from amoeba.look_ups.models import Found, LookUpRepo, LookUpSources, NotKnown
from amoeba.look_ups.programs import checkout, git_text, require_live
from amoeba.look_ups.refs import read_refs
from amoeba.look_ups.words import near_versions, same_version, some_of
from amoeba.upstream.git_read import (
    parse_tree_directories,
    parse_tree_listing,
    show_object_args,
)
from amoeba.upstream.registry_read import (
    NoSuchPackage,
    Package,
    Registry,
    RegistryFailure,
    is_package_name,
    read_package,
)

_PYPROJECT: Final = "pyproject.toml"
_PACKAGE_JSON: Final = "package.json"
#: Where a repo with several packages has them, beside its root.
_PACKAGES: Final = "packages"
#: The most packages that are asked about, and how many at a time.
_PACKAGES_MAX: Final = 20
_AT_A_TIME: Final = 10
_NAMES: Final = 5


class _Manifest(BaseModel):
    model_config = ConfigDict(hide_input_in_errors=True)

    name: str | None = None


class _PackageJson(_Manifest):
    private: bool = False


class _Pyproject(_Manifest):
    project: _Manifest = _Manifest()


@dataclass(frozen=True)
class _Named:
    """A package that the repo makes."""

    registry: Registry
    name: str


def published(
    sources: LookUpSources, repo: LookUpRepo | None, *, version: str | None = None
) -> Found:
    """For each package of the repo, whether its registry has the version."""
    require_live(sources)
    packages, unread = _packages(checkout(repo))
    if not packages and not unread:
        return Found(
            "The main branch names no package that is published.",
            "the repo names no package that is published",
        )
    addresses = {Registry.PYPI: sources.pypi, Registry.NPM: sources.npm}

    def ask(package: _Named) -> tuple[str, bool]:
        answer = read_package(
            package.registry,
            addresses[package.registry],
            package.name,
            programs.PROGRAM_SECONDS,
        )
        if isinstance(answer, RegistryFailure):
            # What is no package's name can be any text, and the agent is given this.
            is_name = is_package_name(package.registry, package.name)
            called = package.name if is_name else "a package"
            return f"{called}: not known, because {answer.why}", False
        return _said(package, answer, version), True

    with ThreadPoolExecutor(_AT_A_TIME) as pool:
        answers = list(pool.map(ask, packages[:_PACKAGES_MAX]))
    lines = [line for line, _ in answers]
    known = all(told for _, told in answers) and not unread
    if len(packages) > _PACKAGES_MAX:
        lines.append(f"{len(packages) - _PACKAGES_MAX} more packages were not asked")
        known = False
    lines += [f"{path} could not be read on the main branch" for path in unread]
    if not any(told for _, told in answers):
        raise NotKnown("; ".join(lines))
    return Found("\n".join(lines), "; ".join(lines), known=known)


def _said(package: _Named, answer: Package | NoSuchPackage, version: str | None) -> str:
    where = package.registry.value
    if isinstance(answer, NoSuchPackage):
        return f"{package.name}: {where} has no such package"
    newest = f"the newest is {answer.newest}" if answer.newest else "it has no newest"
    if version is None:
        return f"{package.name}: on {where} {newest}"
    found = next((one for one in answer.versions if same_version(one, version)), None)
    if found is not None:
        yanked = ", but it was yanked" if found in answer.yanked else ""
        return f"{package.name} {found} is on {where}{yanked}; {newest}"
    near = near_versions(answer.versions, version)
    also = f", near it {some_of(near, _NAMES)}" if near else ""
    return f"{package.name}: {where} does not have this version; {newest}{also}"


# --- which packages ---------------------------------------------------------------


def _packages(root: Path) -> tuple[list[_Named], list[str]]:
    """The packages the main branch names, and the files that could not be read."""
    main = read_refs(root).main
    if main is None:
        raise NotKnown("which branch is the main one is not known")

    def listed(directory: str) -> str:
        return git_text(root, show_object_args(main.commit, directory))

    top = listed("")
    places = [("", top)]
    if _PACKAGES in parse_tree_directories(top):
        for name in parse_tree_directories(listed(_PACKAGES)):
            directory = f"{_PACKAGES}/{name}"
            places.append((f"{directory}/", listed(directory)))
    found: list[_Named] = []
    unread: list[str] = []
    for prefix, entries in places:
        for file in (_PYPROJECT, _PACKAGE_JSON):
            if file not in parse_tree_listing(entries):
                continue
            text = listed(f"{prefix}{file}")
            try:
                package = _READERS[file](text)
            except (ValidationError, ValueError):
                # Not the format its name says: the answer names the file and goes on.
                unread.append(f"{prefix}{file}")
                continue
            if package is not None and package not in found:
                found.append(package)
    return found, unread


def _of_pyproject(text: str) -> _Named | None:
    name = _Pyproject.model_validate(tomllib.loads(text)).project.name
    return _Named(Registry.PYPI, name) if name else None


def _of_package_json(text: str) -> _Named | None:
    package = _PackageJson.model_validate(json.loads(text))
    if package.private or not package.name:
        return None
    return _Named(Registry.NPM, package.name)


_READERS: Final[dict[str, Callable[[str], _Named | None]]] = {
    _PYPROJECT: _of_pyproject,
    _PACKAGE_JSON: _of_package_json,
}
