"""A copy of the tracked files, built as a source archive and then a wheel (380 D13).

The checkout has no built page in the Python job, and a wheel with no page does not
build, so the wheel tests build a copy of what git tracks (the page's source is there,
its output is not), with or without a stand-in page.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).parents[1]
BUILD_TIMEOUT_SECONDS = 600
#: Where the build hook looks for the page, and a stand-in asset beside it.
PAGE_DIRECTORY = Path("src/amoeba/hub/page")
STAND_IN_INDEX = PAGE_DIRECTORY / "index.html"
STAND_IN_ASSET = PAGE_DIRECTORY / "assets" / "stand-in.js"
BUILD_COMMAND = "pnpm --dir page install && pnpm --dir page build"


def copy_tracked_files(destination: Path) -> Path:
    """Copy every file git tracks into ``destination / "tree"``; return that path.

    A tracked file that is deleted in the working tree is skipped, and so is a
    submodule's directory entry, which is not a file.
    """
    tracked = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=REPOSITORY_ROOT,
        check=True,
        capture_output=True,
        stdin=subprocess.DEVNULL,
        timeout=BUILD_TIMEOUT_SECONDS,
    ).stdout.decode("utf-8")
    tree = destination / "tree"
    for name in filter(None, tracked.split("\0")):
        source = REPOSITORY_ROOT / name
        if not source.is_file():
            continue
        target = tree / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    return tree


def add_stand_in_page(tree: Path) -> None:
    """Put the files a built page leaves, as stand-ins, into ``tree``."""
    (tree / STAND_IN_INDEX).parent.mkdir(parents=True, exist_ok=True)
    (tree / STAND_IN_INDEX).write_text("<!doctype html><title>stand-in</title>\n")
    (tree / STAND_IN_ASSET).parent.mkdir(parents=True, exist_ok=True)
    (tree / STAND_IN_ASSET).write_text("// stand-in\n")


def build_all(tree: Path, out_directory: Path) -> subprocess.CompletedProcess[str]:
    """``uv build`` in ``tree``: the source archive, then the wheel made from it."""
    return subprocess.run(
        ["uv", "build", "--out-dir", str(out_directory)],
        cwd=tree,
        check=False,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=BUILD_TIMEOUT_SECONDS,
    )
