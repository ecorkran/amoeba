"""Only ``operations/local_store.py`` and ``hub/store_open.py`` call ``Store.open`` and
``Store.open_for_reading`` (slice 380, D4).

Every entry point on a machine that is not joined opens the store through
``open_state_store``, which refuses a joined machine, a hub's home, a set-aside store
and a pre-228 store first; a second caller of ``Store.open`` could create an empty
store past those refusals. The hub has its own opener, in ``hub``, so the hub never
imports ``client`` through ``operations`` (slice 260). The scan walks the parsed
source, so a call split across lines is still found.
"""

from __future__ import annotations

import ast
from pathlib import Path

SRC = Path(__file__).parents[1] / "src" / "amoeba"
OPENER = SRC / "operations" / "local_store.py"
HUB_OPENER = SRC / "hub" / "store_open.py"
OPENING_METHODS = ("open", "open_for_reading")


def calls_store_open(source: str) -> bool:
    return any(
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr in OPENING_METHODS
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "Store"
        for node in ast.walk(ast.parse(source))
    )


def test_no_module_but_the_two_openers_calls_store_open() -> None:
    modules = sorted(
        path for path in SRC.rglob("*.py") if path not in (OPENER, HUB_OPENER)
    )
    assert modules, "amoeba has no source"
    for path in modules:
        assert not calls_store_open(path.read_text(encoding="utf-8")), (
            f"{path.relative_to(SRC)} calls Store.open or Store.open_for_reading"
        )


def test_the_two_openers_do_call_it() -> None:
    for opener in (OPENER, HUB_OPENER):
        assert calls_store_open(opener.read_text(encoding="utf-8"))


def test_the_scan_catches_a_wrapped_call_and_ignores_other_opens() -> None:
    assert calls_store_open("Store.open(\n    path,\n)\n")
    assert not calls_store_open("path.open()\nopen('x')\n")


def test_the_scan_catches_the_reading_opener_too() -> None:
    assert calls_store_open("Store.open_for_reading(path)\n")
    assert calls_store_open("Store.open_for_reading(\n    path,\n)\n")
