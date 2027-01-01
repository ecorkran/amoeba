"""Layering of the packages under ``src/amoeba`` (slice 222, Component Structure).

```
cli ──► operations ──► store, config, upstream
             └────────► answering ──► committed_files ──► upstream
                            └────────────────┴──► store.answer_values and
                                                  config.setting_types
```

``store`` imports nothing from ``config``, ``answering``, ``committed_files``,
``operations`` or ``cli``. ``answering`` and ``committed_files`` take from ``store``
only the stored answer types (``answer_values``) and from ``config`` only the setting
types (``setting_types``), and neither of those packages imports them (slice 320, D1).
``committed_files`` does not import ``answering``. Outside the package, only the pause
path (``PAUSE_PATH``) imports ``answering``. ``upstream`` imports nothing from
``answering``, ``committed_files`` or the packages above them. ``config`` imports only
``store.vocabulary`` (the closed vocabularies, a leaf module:
``default_consumed`` is a ``ConsumedMode``) and ``upstream.squadron.launch``, whose
check a model alias must pass.
``operations`` does not import ``cli``.
``look_ups`` runs ``git``, ``cf``, ``sq`` and ``gh`` for the judge. Its shapes
(``look_ups.models``) are a leaf, and all of it that ``store`` or a step may import
(slice 322, D1).
An import of a package that no longer exists is not checked here: it fails pyright.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

SRC = Path(__file__).parents[1] / "src" / "amoeba"
ROOT = "amoeba"

#: package -> the ``amoeba`` packages (or modules) it may not import.
FORBIDDEN: dict[str, tuple[str, ...]] = {
    "answering": ("amoeba.operations", "amoeba.cli"),
    "store": (
        "amoeba.answering",
        "amoeba.committed_files",
        "amoeba.config",
        "amoeba.operations",
        "amoeba.cli",
    ),
    "upstream": (
        "amoeba.answering",
        "amoeba.committed_files",
        "amoeba.config",
        "amoeba.store",
        "amoeba.operations",
        "amoeba.cli",
    ),
    "operations": ("amoeba.cli",),
    # The client talks to the hub over the wire; it never touches a store (260).
    "client": ("amoeba.store", "amoeba.hub", "amoeba.upstream"),
    # The hub takes its store opener and operations from the commands that run it.
    "hub": (
        "amoeba.client",
        "amoeba.upstream",
        "amoeba.cli",
        "amoeba.mcp",
        "amoeba.wiring",
        "amoeba.wiring_door",
        "amoeba.wiring_gather",
        "amoeba.wiring_messages",
        "amoeba.wiring_presence",
        "amoeba.wiring_registry",
        "amoeba.wiring_steps",
        "amoeba.operations.work_start",
        "amoeba.wiring_results",
    ),
}
#: package -> the only ``amoeba`` modules outside itself it may import.
ONLY_ALLOWED: dict[str, tuple[str, ...]] = {
    "config": ("amoeba.store.vocabulary", "amoeba.upstream.squadron.launch"),
    "committed_files": (
        "amoeba.store.answer_values",
        "amoeba.config.setting_types",
        "amoeba.upstream",
    ),
    # The client and the hub's shared package depends on nothing of ours (slice 260).
    "wire": (),
}
#: package -> package it may import from -> the only modules of it (slice 320, D1).
ONLY_THESE_OF: dict[str, dict[str, tuple[str, ...]]] = {
    "answering": {
        "amoeba.store": ("amoeba.store.answer_values",),
        "amoeba.config": ("amoeba.config.setting_types",),
    },
    "store": {"amoeba.look_ups": ("amoeba.look_ups.models",)},
}


#: The modules that answer a paused run: the only ones outside ``answering`` that may
#: import from it (slice 320, D1). The two for standing answers check the pipeline's
#: own size limit, which ends with the pipeline.
PAUSE_PATH = frozenset(
    f"operations/{name}.py"
    for name in (
        "answering_run",
        "answering_settle",
        "member_answering",
        "pause_claim",
        "pause_context",
        "pause_existing",
        "program_sources",
        "resume",
        "standing_fit",
        "standing_sources",
        "steps/settle",
    )
)


#: The development package beside ``amoeba``.
REPLAY = ("replay",)


def _imported_names(source: str) -> set[str]:
    """Every module path and every ``module.name`` an import statement mentions."""
    names: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
            names.update(f"{node.module}.{alias.name}" for alias in node.names)
    return names


def _mentions(names: set[str], prefix: str) -> bool:
    return any(name == prefix or name.startswith(prefix + ".") for name in names)


def forbidden_imports(source: str, forbidden: tuple[str, ...]) -> list[str]:
    """The ``forbidden`` packages ``source`` imports from."""
    names = _imported_names(source)
    return [prefix for prefix in forbidden if _mentions(names, prefix)]


def disallowed_imports(
    source: str, package: str, allowed: tuple[str, ...]
) -> list[str]:
    """The ``amoeba`` imports of ``source`` outside ``package`` and not allowed."""
    own = f"{ROOT}.{package}"
    return sorted(
        name
        for name in _imported_names(source)
        if (name == ROOT or name.startswith(ROOT + "."))
        and not _mentions({name}, own)
        # ``from amoeba import x`` names a module of the root package: x is checked
        # through the ``amoeba.x`` entry, so the bare root is skipped.
        and name != ROOT
        and not any(
            _mentions({name}, ok) or ok.startswith(name + ".") for ok in allowed
        )
    )


def stray_imports(source: str, package: str, allowed: tuple[str, ...]) -> list[str]:
    """The imports of ``source`` from ``package`` (``amoeba.x``) that are not of an
    ``allowed`` module. ``from amoeba.x import y`` is checked as ``amoeba.x.y``."""
    return sorted(
        name
        for name in _imported_names(source)
        if _mentions({name}, package)
        and not any(
            _mentions({name}, ok) or ok.startswith(name + ".") for ok in allowed
        )
    )


def _modules(package: str) -> list[Path]:
    files = sorted((SRC / package).rglob("*.py"))
    assert files, f"amoeba.{package} has no source"
    return files


@pytest.mark.parametrize("package", sorted(FORBIDDEN))
def test_package_does_not_import_what_it_may_not(package: str) -> None:
    for path in _modules(package):
        found = forbidden_imports(path.read_text(encoding="utf-8"), FORBIDDEN[package])
        assert not found, f"{path.relative_to(SRC)} imports {found}"


@pytest.mark.parametrize("package", sorted(ONLY_ALLOWED))
def test_package_imports_only_what_it_is_allowed(package: str) -> None:
    for path in _modules(package):
        found = disallowed_imports(
            path.read_text(encoding="utf-8"), package, ONLY_ALLOWED[package]
        )
        assert not found, f"{path.relative_to(SRC)} imports {found}"


@pytest.mark.parametrize(
    ("package", "source_package"),
    [(package, of) for package, rules in ONLY_THESE_OF.items() for of in rules],
)
def test_package_takes_only_these_modules_of_another(
    package: str, source_package: str
) -> None:
    allowed = ONLY_THESE_OF[package][source_package]
    for path in _modules(package):
        found = stray_imports(path.read_text(encoding="utf-8"), source_package, allowed)
        assert not found, f"{path.relative_to(SRC)} imports {found}"


def test_nothing_that_ships_imports_the_replay() -> None:
    """``src/replay`` is a development tool and not in the wheel (321, D1)."""
    for path in sorted(SRC.rglob("*.py")):
        found = forbidden_imports(path.read_text(encoding="utf-8"), REPLAY)
        assert not found, f"{path.relative_to(SRC)} imports {found}"


@pytest.mark.parametrize(
    "source",
    ["import replay", "from replay import files", "import replay.count as count"],
)
def test_the_replay_rule_catches_an_import(source: str) -> None:
    assert forbidden_imports(source, REPLAY) == ["replay"]


def test_only_the_pause_path_imports_answering() -> None:
    importers = {
        path.relative_to(SRC).as_posix()
        for path in sorted(SRC.rglob("*.py"))
        if path.relative_to(SRC).parts[0] != "answering"
        and forbidden_imports(path.read_text(encoding="utf-8"), ("amoeba.answering",))
    }

    assert importers == PAUSE_PATH


def _module_file(name: str) -> Path | None:
    base = SRC.parent.joinpath(*name.split("."))
    for candidate in (base.with_suffix(".py"), base / "__init__.py"):
        if candidate.exists():
            return candidate
    return None


def _reached_from(package: str) -> dict[str, str]:
    """Every ``amoeba`` module ``package`` reaches by following imports, each with
    the module that imported it first."""
    reached: dict[str, str] = {}
    pending = [
        (f"{ROOT}.{package}", f"amoeba.{package}"),
        *(
            (".".join(path.relative_to(SRC.parent).with_suffix("").parts), "")
            for path in _modules(package)
        ),
    ]
    while pending:
        name, importer = pending.pop()
        path = _module_file(name)
        if name in reached or path is None:
            continue
        reached[name] = importer
        for imported in _imported_names(path.read_text(encoding="utf-8")):
            if imported.startswith(ROOT + "."):
                pending.append((imported, name))
    return reached


def test_the_hub_reaches_no_client_module_through_any_import() -> None:
    # Direct imports are checked above; this follows them through ``operations``,
    # ``store`` and the rest, so a hub never depends on the client indirectly.
    reached = _reached_from("hub")
    leaked = sorted(name for name in reached if name.startswith("amoeba.client"))

    assert not leaked, {name: reached[name] for name in leaked}


#: Modules the hub part uses to look up callers and members (slice 261, D5, D6): they
#: import nothing from ``upstream``, so they never run ``cf``, ``git`` or ``sq``. A rule
#: about one module is its own test: the tables above are per package.
HUB_SIDE_MODULES = (
    "operations/caller.py",
    "operations/here_document.py",
    "operations/runs_document.py",
    "operations/rules_document.py",
)


@pytest.mark.parametrize("module", HUB_SIDE_MODULES)
def test_a_hub_side_lookup_module_imports_nothing_from_upstream(module: str) -> None:
    source = (SRC / module).read_text(encoding="utf-8")

    assert forbidden_imports(source, ("amoeba.upstream",)) == []


def test_the_forbidden_rule_catches_each_way_of_importing() -> None:
    forbidden = ("amoeba.answering",)

    assert forbidden_imports("import amoeba.answering.gate\n", forbidden)
    assert forbidden_imports("from amoeba.answering import gate\n", forbidden)
    assert forbidden_imports(
        "from amoeba.answering.gate import evaluate_gate\n", forbidden
    )


def test_the_forbidden_rule_ignores_unrelated_imports() -> None:
    forbidden = ("amoeba.answering",)

    assert not forbidden_imports(
        "from amoeba.upstream.squadron import launch\n", forbidden
    )
    assert not forbidden_imports(
        "from amoeba import answering_notes\nimport json\n", forbidden
    )


def test_the_allow_list_rule_catches_a_stray_amoeba_import() -> None:
    allowed = ONLY_ALLOWED["config"]

    assert disallowed_imports(
        "from amoeba.store.store import Store\n", "config", allowed
    )
    assert disallowed_imports("import amoeba.operations\n", "config", allowed)
    assert disallowed_imports(
        "from amoeba.answering.settings import AnswererSettings\n", "config", allowed
    )
    assert disallowed_imports(
        "from amoeba.upstream.git_read import git_read\n", "config", allowed
    )
    assert not disallowed_imports(
        "from amoeba.store.vocabulary import ConsumedMode\n"
        "from amoeba.upstream.squadron.launch import param_problem\nimport yaml\n",
        "config",
        allowed,
    )
    assert not disallowed_imports(
        "from amoeba.config.home import x\n", "config", allowed
    )


def test_the_answering_rules_catch_a_stray_store_or_config_import() -> None:
    of_store = ONLY_THESE_OF["answering"]["amoeba.store"]
    of_config = ONLY_THESE_OF["answering"]["amoeba.config"]

    assert stray_imports("import amoeba.store.said\n", "amoeba.store", of_store)
    assert stray_imports("from amoeba.store import said\n", "amoeba.store", of_store)
    assert stray_imports(
        "from amoeba.config.user_config import UserConfig\n", "amoeba.config", of_config
    )
    assert not stray_imports(
        "from amoeba.store.answer_values import PassageKind\n"
        "from amoeba.store import answer_values\n",
        "amoeba.store",
        of_store,
    )
    assert not stray_imports(
        "from amoeba.config.setting_types import ModelAlias\n",
        "amoeba.config",
        of_config,
    )


@pytest.mark.parametrize("package", ["store", "config", "upstream"])
@pytest.mark.parametrize(
    "source",
    [
        "from amoeba.answering.gate import evaluate_gate\n",
        "from amoeba.committed_files.source_files import SourceFile\n",
    ],
)
def test_a_lower_package_may_not_import_answering_or_the_reader(
    package: str, source: str
) -> None:
    assert (
        disallowed_imports(source, package, ONLY_ALLOWED[package])
        if package in ONLY_ALLOWED
        else forbidden_imports(source, FORBIDDEN[package])
    )


def test_the_reader_rule_catches_a_stray_import() -> None:
    allowed = ONLY_ALLOWED["committed_files"]

    for stray in (
        "from amoeba.answering.passages import PassageSet\n",
        "from amoeba.store.store import Store\n",
        "from amoeba.config.user_config import UserConfig\n",
        "from amoeba.operations.rules_choice import rules_choice\n",
    ):
        assert disallowed_imports(stray, "committed_files", allowed), stray
    assert not disallowed_imports(
        "from amoeba.store.answer_values import PassageKind\n"
        "from amoeba.config.setting_types import RulesChoice\n"
        "from amoeba.upstream.git_read import git_read\n",
        "committed_files",
        allowed,
    )


#: The client part (slice 261, D5): the modules that run ``cf``, ``git`` or ``sq``.
#: The hub never runs those, so it never reaches them through any import.
CLIENT_PART_MODULES = (
    "amoeba.operations.here",
    "amoeba.operations.naming",
    "amoeba.operations.run_gather",
    "amoeba.operations.run_lookups",
    "amoeba.operations.add_gather",
    "amoeba.operations.rules_gather",
    "amoeba.operations.plan_gather",
    "amoeba.operations.plan_look",
    "amoeba.operations.plan_reads",
    "amoeba.operations.plan_runs",
    "amoeba.operations.mandate_words",
)
#: The functions that run ``cf``; only the client part's modules import them.
CF_CALL_FUNCTIONS = frozenset({"project_of", "project_details"})
CF_CALLERS = frozenset(
    {
        "operations/here.py",
        "operations/naming.py",
        "operations/plan_look.py",
        "operations/run_gather.py",
        "operations/run_lookups.py",
    }
)


def _reached_from_module(name: str) -> dict[str, str]:
    """Every ``amoeba`` module ``name`` reaches by following imports (parents
    included, as importing a module imports its package), with its first importer."""
    reached: dict[str, str] = {}
    pending = [(name, "")]
    while pending:
        current, importer = pending.pop()
        path = _module_file(current)
        if current in reached or path is None:
            continue
        reached[current] = importer
        parts = current.split(".")
        pending.extend((".".join(parts[:i]), current) for i in range(2, len(parts)))
        for imported in _imported_names(path.read_text(encoding="utf-8")):
            if imported.startswith(ROOT + "."):
                pending.append((imported, current))
    return reached


def test_only_the_client_part_imports_the_functions_that_run_cf() -> None:
    """Direct imports of ``project_of`` and ``project_details``
    (``operations.add_gather`` reaches them through ``here``). A type-only import
    (``CFProject``, ``CFProjectNotFound``) is allowed: ``working_directory`` keeps its
    ``CFProject`` shape."""
    importers: set[str] = set()
    for path in sorted(SRC.rglob("*.py")):
        if "upstream" in path.relative_to(SRC).parts:
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom) and any(
                alias.name in CF_CALL_FUNCTIONS for alias in node.names
            ):
                importers.add(str(path.relative_to(SRC)))

    assert importers == CF_CALLERS


def test_the_hub_reaches_no_client_part_module_through_any_import() -> None:
    reached = _reached_from("hub")
    leaked = sorted(name for name in CLIENT_PART_MODULES if name in reached)

    assert not leaked, {name: reached[name] for name in leaked}


def test_served_reaches_no_client_part_module_through_any_import() -> None:
    reached = _reached_from_module("amoeba.operations.served")
    leaked = sorted(name for name in CLIENT_PART_MODULES if name in reached)

    assert not leaked, {name: reached[name] for name in leaked}


def test_the_walk_finds_an_import_it_should() -> None:
    """The walk itself: ``wiring_gather`` imports the client part, so it reaches it."""
    reached = _reached_from_module("amoeba.wiring_gather")

    assert "amoeba.operations.here" in reached
    assert "amoeba.operations.run_gather" in reached


# --- slice 262: steps and the client-run modules --------------------------------

#: A module that is not a package: the modules a client-run command is made of reach
#: the store only through ``Steps`` (262 D3), so none imports ``amoeba.store.store``.
#: The table grows module by module as each one moves onto steps. ``FORBIDDEN`` above
#: is keyed by package; this one is keyed by file and checked by the same walk.
MODULE_FORBIDDEN: dict[str, tuple[str, ...]] = {
    f"operations/{name}.py": ("amoeba.store.store",)
    for name in (
        "resume",
        "resume_attempt",
        "handle_pause",
        "pause_eligibility",
        "pause_class",
        "pause_claim",
        "pause_held",
        "pause_existing",
        "pause_results",
        "pause_context",
        "claim_waiting",
        "answering_settle",
        "wake_run",
        "prune",
    )
}
#: What runs ``cf``, ``sq``, ``git`` or a model: the whole ``upstream`` package, the
#: module that starts children and the stand-in's calls of Claude Code (321, D7). A step
#: runs on the hub, which has none of these tools.
RUNS_EXTERNAL_TOOLS = (
    "amoeba.upstream",
    "amoeba.operations.processes",
    "amoeba.operations.deps",
    "amoeba.operations.claude_call",
    "amoeba.operations.stand_in_judge",
    "amoeba.operations.stand_in_check",
    "amoeba.operations.stand_in_decide",
    "amoeba.look_ups",
)
#: The one ``upstream`` module that runs nothing: it only cuts text to a bound.
UPSTREAM_ALLOWED_TO_STEPS = ("amoeba.upstream.bounded_text",)
#: The one ``look_ups`` module that runs nothing: the shapes a request holds (322).
LOOK_UPS_ALLOWED_TO_STEPS = ("amoeba.look_ups.models",)
#: The only ``answering`` module a step may reach: it reads no file. Others of
#: ``answering`` read a scratch directory, and ``committed_files`` reads a checkout.
#: Only the client has either.
ANSWERING_ALLOWED_TO_STEPS = frozenset({"amoeba.answering.gate"})


@pytest.mark.parametrize("module", sorted(MODULE_FORBIDDEN))
def test_a_client_run_module_does_not_import_what_its_row_forbids(module: str) -> None:
    source = (SRC / module).read_text(encoding="utf-8")

    assert forbidden_imports(source, MODULE_FORBIDDEN[module]) == []


#: What reads a record of the user's words (slice 271). ``said_models`` is not one:
#: it holds shapes and reads nothing.
SAID_READERS = (
    "amoeba.store.said",
    "amoeba.store.sql_said",
    "amoeba.operations.said",
)
#: The ``operations`` files that make, list or gather precedent (271 D9), as patterns,
#: so that a new file of a family is covered without an edit here.
PRECEDENT_MODULES = ("decisions.py", "standing*.py", "pause_context.py", "list_*.py")


@pytest.mark.parametrize("pattern", PRECEDENT_MODULES)
def test_precedent_modules_read_no_record_of_the_users_words(pattern: str) -> None:
    files = sorted((SRC / "operations").glob(pattern))
    assert files, f"no operations module matches {pattern}"
    for path in files:
        found = forbidden_imports(path.read_text(encoding="utf-8"), SAID_READERS)
        assert not found, f"{path.relative_to(SRC)} imports {found}"


#: What gathers precedent reads no case either (320 D6): a case quotes the user's
#: words. A rule of its own, because ``decisions.py`` must read cases.
CASE_READERS = ("amoeba.store.cases", "amoeba.store.sql_cases")
CASELESS_MODULES = ("standing*.py", "pause_context.py")


@pytest.mark.parametrize("pattern", CASELESS_MODULES)
def test_modules_that_gather_precedent_read_no_case(pattern: str) -> None:
    files = sorted((SRC / "operations").glob(pattern))
    assert files, f"no operations module matches {pattern}"
    for path in files:
        found = forbidden_imports(path.read_text(encoding="utf-8"), CASE_READERS)
        assert not found, f"{path.relative_to(SRC)} imports {found}"


def _step_sources() -> list[Path]:
    return sorted((SRC / "operations" / "steps").glob("*.py"))


def _modules_that_read_files() -> tuple[str, ...]:
    """Every module of ``answering`` and ``committed_files`` a step may not import:
    all but the allowed ones."""
    names = (
        f"{ROOT}.{package}.{path.stem}"
        for package in ("answering", "committed_files")
        for path in _modules(package)
        if path.stem != "__init__"
    )
    return tuple(name for name in names if name not in ANSWERING_ALLOWED_TO_STEPS)


def _tools_imported(source: str) -> list[str]:
    """What of ``RUNS_EXTERNAL_TOOLS`` a step's ``source`` imports."""
    allowed = (*UPSTREAM_ALLOWED_TO_STEPS, *LOOK_UPS_ALLOWED_TO_STEPS)
    return [
        prefix
        for prefix in RUNS_EXTERNAL_TOOLS
        if stray_imports(source, prefix, allowed)
    ]


def test_steps_import_no_module_that_runs_cf_sq_or_git() -> None:
    assert _step_sources()
    for path in _step_sources():
        found = _tools_imported(path.read_text(encoding="utf-8"))
        assert not found, f"{path.relative_to(SRC)} imports {found}"


@pytest.mark.parametrize(
    "source",
    [
        "from amoeba.look_ups.files import read_file\n",
        "from amoeba.look_ups import server\n",
        "import amoeba.look_ups.table\n",
    ],
)
def test_the_rules_catch_a_look_up_in_a_step_or_the_store(source: str) -> None:
    of_look_ups = ONLY_THESE_OF["store"]["amoeba.look_ups"]

    assert _tools_imported(source) == ["amoeba.look_ups"]
    assert stray_imports(source, "amoeba.look_ups", of_look_ups)


def test_the_shapes_of_a_look_up_are_allowed_to_a_step_and_the_store() -> None:
    source = "from amoeba.look_ups.models import LookUp\n"

    assert _tools_imported(source) == []
    assert not stray_imports(source, "amoeba.look_ups", LOOK_UPS_ALLOWED_TO_STEPS)


def _own_imports(source: str) -> set[str]:
    return {name for name in _imported_names(source) if _mentions({name}, ROOT)}


def test_the_shapes_of_a_look_up_import_nothing_of_amoeba() -> None:
    source = (SRC / "look_ups" / "models.py").read_text(encoding="utf-8")

    assert _own_imports(source) == set()
    assert _own_imports("from amoeba.store.vocabulary import ConsumedMode\n")
    assert (SRC / "look_ups" / "__init__.py").read_text(encoding="utf-8") == ""


def test_steps_import_no_module_that_reads_a_file_of_the_client() -> None:
    forbidden = _modules_that_read_files()
    assert "amoeba.answering.passages" in forbidden
    assert "amoeba.committed_files.source_files" in forbidden
    for path in _step_sources():
        found = forbidden_imports(path.read_text(encoding="utf-8"), forbidden)
        assert not found, f"{path.relative_to(SRC)} imports {found}"


#: What ``wiring_presence`` may take from the store: the error types and the closed
#: vocabularies the channel event is built from (a leaf module of enums).
WIRING_PRESENCE_STORE_ALLOWED = ("amoeba.store.errors", "amoeba.store.vocabulary")
#: Functions only the session steps may call (263 D2): the one hub side of a session.
SESSION_STORE_FUNCTIONS = (
    "delete_session",
    "member_high_seq",
    "push_rows_after",
    "prune_stale_sessions",
    "upsert_session",
)
SESSION_STEPS = SRC / "operations" / "steps" / "session.py"


def test_wiring_presence_takes_only_error_types_and_vocabulary_from_the_store() -> None:
    source = (SRC / "wiring_presence.py").read_text(encoding="utf-8")
    store = [
        name for name in _imported_names(source) if _mentions({name}, "amoeba.store")
    ]
    assert store
    stray = [
        name
        for name in store
        if not any(_mentions({name}, ok) for ok in WIRING_PRESENCE_STORE_ALLOWED)
    ]
    assert not stray, f"wiring_presence imports {stray}"


#: What ``wiring_presence`` may take from the client: the error types the tick
#: handles and the client-file loader the machine name comes from (263 D6).
WIRING_PRESENCE_CLIENT_ALLOWED = ("amoeba.client.errors", "amoeba.client.client_file")


def test_wiring_presence_takes_only_errors_and_the_client_file_from_the_client() -> (
    None
):
    source = (SRC / "wiring_presence.py").read_text(encoding="utf-8")
    client = [
        name for name in _imported_names(source) if _mentions({name}, "amoeba.client")
    ]
    assert client
    stray = [
        name
        for name in client
        if not any(_mentions({name}, ok) for ok in WIRING_PRESENCE_CLIENT_ALLOWED)
    ]
    assert not stray, f"wiring_presence imports {stray}"


def test_mcp_imports_nothing_from_the_client() -> None:
    for path in sorted((SRC / "mcp").rglob("*.py")):
        found = forbidden_imports(path.read_text(encoding="utf-8"), ("amoeba.client",))
        assert not found, f"{path.relative_to(SRC)} imports {found}"


def test_the_session_store_functions_are_called_only_from_the_session_steps() -> None:
    assert SESSION_STEPS.exists()
    for path in sorted(SRC.rglob("*.py")):
        if path == SESSION_STEPS or "store" in path.relative_to(SRC).parts[:1]:
            continue
        names = {
            node.id if isinstance(node, ast.Name) else node.attr
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
            if isinstance(node, ast.Name | ast.Attribute)
        }
        found = sorted(names & set(SESSION_STORE_FUNCTIONS))
        assert not found, f"{path.relative_to(SRC)} uses {found}"
