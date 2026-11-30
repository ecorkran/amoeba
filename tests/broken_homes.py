"""The ways finding amoeba's homes fails, for the hooks' process boundaries."""

from __future__ import annotations

from collections.abc import Callable
from importlib.metadata import PackageNotFoundError

import pytest

from amoeba.config import home as amoeba_homes


def _relative_home(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(amoeba_homes.HOME_VARIABLE, "relative/home")


def _no_package_metadata(monkeypatch: pytest.MonkeyPatch) -> None:
    """No ``AMOEBA_HOME``, and no install record to choose the default home by."""

    def missing() -> bool:
        raise PackageNotFoundError(amoeba_homes.PACKAGE_NAME)

    monkeypatch.delenv(amoeba_homes.HOME_VARIABLE)
    monkeypatch.setattr(amoeba_homes, "is_dev_build", missing)


#: Each leaves the process unable to name the state home.
BROKEN_HOMES: dict[str, Callable[[pytest.MonkeyPatch], None]] = {
    "relative-home": _relative_home,
    "no-package-metadata": _no_package_metadata,
}
