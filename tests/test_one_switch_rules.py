"""One function decides whether a machine is joined (slice 266, D1).

No source file tests the client file's existence except the functions listed here,
which decide the way (``joined``) or only refuse or report, and none asks
``isinstance`` of a ``Steps``: a caller reads ``steps.way``. Code in ``client`` that
checks a path it was handed, under another name, is outside the first rule. Both scans
walk the parsed source, so a call split across lines is still found.
"""

from __future__ import annotations

import ast
from collections.abc import Iterator
from pathlib import Path
from typing import Final

import pytest

SRC = Path(__file__).parents[1] / "src" / "amoeba"

PATH_FUNCTION: Final = "client_file_path"
#: A local or parameter with one of these names is the client file.
CLIENT_FILE_NAMES: Final = frozenset({"client_file", "client_path"})
CLIENT_FILE_ATTRIBUTE: Final = "client_file"
EXISTENCE_METHODS: Final = frozenset({"exists", "is_file"})
STEPS_CLASSES: Final = frozenset({"Steps", "DoorSteps", "LocalSteps"})

#: (module, function) -> why it may test for the client file.
ALLOWED: Final = {
    ("wiring_door.py", "joined"): "decides the way",
    ("wiring_door.py", "join"): "a first join refuses a local store",
    ("operations/local_store.py", "refuse_local_store_if_joined"): "refuses",
    ("operations/adopt_local.py", "check_laptop"): "refuses a joined machine",
    ("hub/store_open.py", "_refuse_client_home"): "refuses a client's home",
    ("cli/hub_commands.py", "_refuse_admin_on_a_client"): "refuses",
    ("cli/hub_container.py", "hub_container_command"): "refuses a client's home",
    ("cli/init_command.py", "_hub_address"): "reports the hub's address",
    ("client/join.py", "change_address"): "refuses a machine that is not joined",
    ("client/hub_version.py", "hub_version"): "reports that there is no hub",
}


def _called_name(node: ast.expr) -> str | None:
    """The last name of what is called or referred to: ``a.b`` and ``b`` give ``b``."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _is_path_call(node: ast.AST | None) -> bool:
    return isinstance(node, ast.Call) and _called_name(node.func) == PATH_FUNCTION


def _names_bound_to_the_path(tree: ast.Module) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(tree):
        targets: list[ast.expr] = []
        if isinstance(node, ast.Assign) and _is_path_call(node.value):
            targets = node.targets
        elif isinstance(node, ast.AnnAssign | ast.NamedExpr) and _is_path_call(
            node.value
        ):
            targets = [node.target]
        names.update(t.id for t in targets if isinstance(t, ast.Name))
    return names


def _is_client_file(node: ast.expr, bound: set[str]) -> bool:
    if _is_path_call(node):
        return True
    if isinstance(node, ast.Name):
        return node.id in CLIENT_FILE_NAMES or node.id in bound
    return isinstance(node, ast.Attribute) and node.attr == CLIENT_FILE_ATTRIBUTE


def _with_function(node: ast.AST, function: str) -> Iterator[tuple[str, ast.AST]]:
    """Every node under ``node`` with the name of the innermost function holding it."""
    for child in ast.iter_child_nodes(node):
        inside = (
            child.name
            if isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef)
            else function
        )
        yield inside, child
        yield from _with_function(child, inside)


def client_file_tests(source: str) -> set[str]:
    """The functions of ``source`` that test whether the client file exists."""
    tree = ast.parse(source)
    bound = _names_bound_to_the_path(tree)
    return {
        function
        for function, node in _with_function(tree, "<module>")
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr in EXISTENCE_METHODS
        and _is_client_file(node.func.value, bound)
    }


def asks_isinstance_of_steps(source: str) -> bool:
    """Whether ``source`` passes a ``Steps`` class to ``isinstance``, alone or in a
    tuple or union."""
    return any(
        _called_name(part) in STEPS_CLASSES
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.Call)
        and _called_name(node.func) == "isinstance"
        and len(node.args) > 1
        for part in ast.walk(node.args[1])
        if isinstance(part, ast.expr)
    )


def _sources() -> list[tuple[str, str]]:
    modules = sorted(SRC.rglob("*.py"))
    assert modules, "amoeba has no source"
    return [
        (path.relative_to(SRC).as_posix(), path.read_text(encoding="utf-8"))
        for path in modules
    ]


def test_only_the_listed_functions_test_for_the_client_file() -> None:
    found = {
        (module, function)
        for module, source in _sources()
        for function in client_file_tests(source)
    }

    assert found - set(ALLOWED) == set(), "a new test of the client file"
    assert set(ALLOWED) - found == set(), "listed, but no longer tests the client file"


def test_no_source_file_asks_isinstance_of_a_steps() -> None:
    asking = [m for m, source in _sources() if asks_isinstance_of_steps(source)]

    assert asking == []


@pytest.mark.parametrize(
    "source",
    [
        "def f():\n    return client_file_path().exists()\n",
        "def f():\n    return home.client_file_path().is_file()\n",
        "def f():\n    path = client_file_path()\n    return path.exists()\n",
        "def f(client_path):\n    return client_path.exists()\n",
        "def f(client_file):\n    return client_file.is_file()\n",
        "def f(layout):\n    return (\n        layout.client_file\n    ).exists()\n",
    ],
)
def test_the_client_file_scan_catches_a_planted_test(source: str) -> None:
    assert client_file_tests(source) == {"f"}


def test_the_client_file_scan_ignores_unrelated_calls() -> None:
    source = (
        "def f(layout, client_file):\n"
        "    layout.hub_file.exists()\n"
        "    path = layout.store_path\n"
        "    path.exists()\n"
        "    return client_file.machine, client_file_path()\n"
    )

    assert client_file_tests(source) == set()


@pytest.mark.parametrize(
    "source",
    [
        "isinstance(steps, DoorSteps)\n",
        "isinstance(steps, store_steps.LocalSteps)\n",
        "isinstance(x, (int, Steps))\n",
        "isinstance(x, DoorSteps | LocalSteps)\n",
    ],
)
def test_the_steps_scan_catches_a_planted_check(source: str) -> None:
    assert asks_isinstance_of_steps(source)


def test_the_steps_scan_ignores_unrelated_calls() -> None:
    assert not asks_isinstance_of_steps(
        "isinstance(result, SetUpResult)\nDoorSteps(last)\nissubclass(x, Steps)\n"
    )
