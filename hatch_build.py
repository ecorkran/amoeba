"""Build hook: a wheel or a source archive ships the built page, or does not build.

``pnpm --dir page build`` writes the page to ``src/amoeba/hub/page/``, which git
ignores. A package built without it would serve a 503 at ``/view/``, so this hook stops
the build and names the command that makes it (slice 380, D13). An editable build, which
``uv sync`` makes, is skipped: a checkout with no built page still runs, and the Python
tests need no Node.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from hatchling.builders.hooks.plugin.interface import BuildHookInterface

PAGE_INDEX = Path("src/amoeba/hub/page/index.html")
BUILD_COMMAND = "pnpm --dir page install && pnpm --dir page build"
EDITABLE = "editable"


class PageBuildHook(BuildHookInterface):  # type: ignore[type-arg]
    """Fail a wheel or source archive build that has no built page."""

    PLUGIN_NAME = "custom"

    def initialize(self, version: str, build_data: dict[str, Any]) -> None:
        if version == EDITABLE:
            return
        if not (Path(self.root) / PAGE_INDEX).is_file():
            raise RuntimeError(
                f"the {self.target_name} has no page: {PAGE_INDEX} is missing. "
                f"Build it first with: {BUILD_COMMAND}"
            )
