"""``amoeba hub empty`` (slice 264, D5): the records go, the machines stay."""

from __future__ import annotations

import ast
import json
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from store.seed_all import seed_every_table

from amoeba.cli.main import EXIT_ERROR, EXIT_OK, EXIT_REJECTED, main
from amoeba.config.home import StateLayout, state_layout
from amoeba.hub import admin
from amoeba.hub.start import prepare_start
from amoeba.hub.store_open import open_hub_store
from amoeba.store.adoption import record_counts
from amoeba.store.errors import HubStoreMissingError
from amoeba.store.machines import (
    hash_token,
    machine_for_token,
    write_closed_mark,
)
from amoeba.store.said import NewSaid, record_said
from amoeba.store.store import Store
from amoeba.store.view_sign_ins import (
    CodeFound,
    find_code,
    insert_code,
    insert_sign_in,
)
from amoeba.store.vocabulary import ClosedMarkReason
from amoeba.wire.protocol import RefusedReply
from hub.call_support import (
    ALPHA_TOKEN,
    BETA_TOKEN,
    NOW,
    HubRig,
    machine_with_token,
    result_of,
)
from hub.start_support import complete_state, free_port, write_hub_yaml

SOURCE_ROOT = Path(__file__).resolve().parents[2] / "src" / "amoeba"
EMPTY_CHECKED_FILES = (
    "store/adoption.py",
    "hub/adoption.py",
    "hub/adoption_load.py",
    "hub/admin.py",
)
#: Every table `hub empty` leaves with rows, by name.
KEPT_TABLES = ("machines", "machine_runs", "owners", "schema_meta")


@pytest.fixture
def backups(tmp_path: Path) -> Path:
    directory = tmp_path / "backups"
    directory.mkdir()
    return directory


@pytest.fixture
def hub_home(backups: Path) -> StateLayout:
    """The AMOEBA_HOME as a started hub with ``alpha`` and ``beta`` invited and a row
    in every table."""
    layout = state_layout()
    write_hub_yaml(layout, backups, free_port())
    complete_state(layout)
    with open_hub_store(layout) as store:
        with store.write() as transaction:
            machine_with_token(transaction, "alpha", hash_token(ALPHA_TOKEN), NOW)
            machine_with_token(transaction, "beta", hash_token(BETA_TOKEN), NOW)
        with store.read() as transaction:
            alpha = machine_for_token(transaction, hash_token(ALPHA_TOKEN))
        assert alpha is not None
        store.act_as(alpha)
        seed_every_table(store)
        # `seed_every_table` leaves the two view tables empty: one row in each here.
        with store.write() as transaction:
            insert_code(transaction, hash_token("a-code"), NOW)
            found = find_code(transaction, hash_token("a-code"), NOW)
            assert isinstance(found, CodeFound)
            insert_sign_in(transaction, hash_token("a-cookie"), found.owner_id, NOW, 72)
        assert _rows_in_store(store, "view_codes") == 1
        assert _rows_in_store(store, "view_sign_ins") == 1
    return layout


def _rows_in_store(store: Store, table: str) -> int:
    with store.read() as transaction:
        row = transaction.execute(f"SELECT COUNT(*) FROM {table}").fetchone()  # noqa: S608 - a table name from this test's own calls
    return int(row[0])


def _run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    code = main(["hub", "empty", *argv])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def _counts(layout: StateLayout) -> dict[str, int]:
    with open_hub_store(layout) as store, store.read() as transaction:
        return record_counts(transaction)


def _rows_in(layout: StateLayout, table: str) -> int:
    with closing(sqlite3.connect(layout.store_path)) as connection:
        return int(connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])  # noqa: S608 - a table name from this test's own tuples


def test_with_no_flag_nothing_changes_and_the_counts_print(
    hub_home: StateLayout, backups: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    before = _counts(hub_home)
    modified = hub_home.store_path.stat().st_mtime_ns

    code, out, _err = _run(capsys)

    assert code == EXIT_REJECTED
    assert "--yes" in out
    for table, count in before.items():
        if count:
            assert f"{table}: {count}" in out
    assert _counts(hub_home) == before
    assert hub_home.store_path.stat().st_mtime_ns == modified
    assert not list(backups.iterdir())


def test_with_no_flag_json_has_the_counts_and_no_backup(
    hub_home: StateLayout, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out, _err = _run(capsys, "-j")

    document = json.loads(out)
    assert code == EXIT_REJECTED
    assert document["emptied"] is False
    assert document["backup"] is None
    assert document["counts"] == {
        table: count for table, count in _counts(hub_home).items() if count
    }


def test_yes_backs_up_then_empties_every_record_and_hub_table(
    hub_home: StateLayout, capsys: pytest.CaptureFixture[str]
) -> None:
    before = _counts(hub_home)

    code, out, _err = _run(capsys, "--yes", "-j")

    document = json.loads(out)
    assert code == EXIT_OK
    assert document["emptied"] is True
    assert document["counts"] == before
    assert Path(document["backup"]).is_dir()
    assert set(_counts(hub_home).values()) == {0}
    assert before["memberships"] > 0
    assert _rows_in(hub_home, "memberships") == 0
    for table in (
        "sessions",
        "session_reports",
        "machine_rules",
        "call_results",
        "adoption",
        "view_codes",
        "view_sign_ins",
    ):
        assert _rows_in(hub_home, table) == 0
    for table in KEPT_TABLES:
        assert _rows_in(hub_home, table) > 0
    with closing(sqlite3.connect(hub_home.store_path)) as connection:
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []


def test_yes_text_prints_the_backup_path_and_the_counts(
    hub_home: StateLayout, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out, _err = _run(capsys, "--yes")

    assert code == EXIT_OK
    assert "backup: " in out
    assert "programs: " in out


def test_the_machines_and_their_tokens_still_work(
    hub_home: StateLayout, capsys: pytest.CaptureFixture[str]
) -> None:
    _run(capsys, "--yes")

    rig = HubRig(hub_home)
    reply = result_of(rig.call("decisions", {}, token=BETA_TOKEN, call_id="c-beta"))
    assert not isinstance(reply, RefusedReply), reply
    assert rig.machine(ALPHA_TOKEN) is not None


def test_starting_from_the_backup_brings_the_records_back(
    hub_home: StateLayout, capsys: pytest.CaptureFixture[str]
) -> None:
    before = _counts(hub_home)
    _code, out, _err = _run(capsys, "--yes", "-j")
    backup = Path(json.loads(out)["backup"])
    assert set(_counts(hub_home).values()) == {0}
    # A restore refuses a directory holding a working hub: the operator moves the
    # store file away first (264 D5).
    moved = backup.parent / "emptied-store.sqlite3"
    hub_home.store_path.rename(moved)

    prepared = prepare_start(
        hub_home,
        now=NOW,
        start_log=lambda _config: None,
        from_backup=backup,
    )
    prepared.listener.close()

    assert _counts(hub_home) == before


def test_a_loading_mark_refuses_it_with_exit_3_and_deletes_nothing(
    hub_home: StateLayout, capsys: pytest.CaptureFixture[str]
) -> None:
    with open_hub_store(hub_home) as store, store.write() as transaction:
        write_closed_mark(transaction, "hub:1", NOW, ClosedMarkReason.LOADING)
    before = _counts(hub_home)

    code, _out, err = _run(capsys, "--yes")

    assert code == EXIT_ERROR
    assert "adoption is loading" in err
    assert _counts(hub_home) == before


def test_on_a_hub_with_no_store_it_fails_and_writes_no_file(backups: Path) -> None:
    layout = state_layout()
    write_hub_yaml(layout, backups, free_port())

    with pytest.raises(HubStoreMissingError):
        admin.empty(layout, NOW, confirmed=True)

    assert not layout.store_path.exists()
    assert not list(backups.iterdir())


# --- SQL composes from constants only (264, the design rules) -----------------------


def _module_level_names(tree: ast.Module) -> set[str]:
    names: set[str] = set()
    for node in tree.body:
        match node:
            case ast.Assign(targets=targets):
                names.update(t.id for t in targets if isinstance(t, ast.Name))
            case ast.AnnAssign(target=ast.Name(id=name)):
                names.add(name)
            case ast.ImportFrom() | ast.Import():
                names.update(
                    (alias.asname or alias.name).split(".")[0] for alias in node.names
                )
            case _:
                pass
    return names


def _names_in(node: ast.AST) -> set[str]:
    return {item.id for item in ast.walk(node) if isinstance(item, ast.Name)}


def _loop_variables(tree: ast.Module, constants: set[str]) -> set[str]:
    """Names bound by iterating only over module-level constants."""
    bound: set[str] = set()
    for node in ast.walk(tree):
        pairs: list[tuple[ast.expr, ast.expr]] = []
        if isinstance(node, ast.For):
            pairs.append((node.target, node.iter))
        elif isinstance(node, ast.comprehension):
            pairs.append((node.target, node.iter))
        for target, source in pairs:
            if _names_in(source) <= constants:
                bound.update(_names_in(target))
    return bound


def _is_constant_sql(node: ast.expr, constants: set[str]) -> bool:
    match node:
        case ast.Constant(value=str()):
            return True
        case ast.Name(id=name):
            return name in constants
        case ast.Subscript(value=value):
            return _is_constant_sql(value, constants)
        case ast.Attribute(value=ast.Name(id=name)):
            return name in constants
        case _:
            return False


def _execute_calls(path: Path) -> Iterator[tuple[int, ast.expr]]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    constants = _module_level_names(tree)
    constants |= _loop_variables(tree, constants)
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "execute"
            and node.args
            and not _is_constant_sql(node.args[0], constants)
        ):
            yield node.lineno, node.args[0]


@pytest.mark.parametrize("relative", EMPTY_CHECKED_FILES)
def test_no_execute_takes_sql_built_at_run_time(relative: str) -> None:
    offenders = [
        f"{relative}:{line}"
        for line, _argument in _execute_calls(SOURCE_ROOT / relative)
    ]
    assert offenders == []


def test_the_sql_check_sees_a_built_statement(tmp_path: Path) -> None:
    sample = tmp_path / "sample.py"
    sample.write_text(
        'TABLE = "t"\n'
        "def f(transaction, name):\n"
        '    transaction.execute(f"DELETE FROM {name}")\n'
        '    transaction.execute("DELETE FROM " + name)\n'
        "    transaction.execute(TABLE)\n",
        encoding="utf-8",
    )

    assert [line for line, _ in _execute_calls(sample)] == [3, 4]


def test_the_backup_is_taken_while_the_write_lock_is_held(
    hub_home: StateLayout, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No call can commit between the backup and the delete."""
    held: list[bool] = []
    real_backup = admin.take_backup

    def _probing_backup(*args: Any, **kwargs: Any) -> Path:
        with (
            closing(sqlite3.connect(hub_home.store_path, timeout=0)) as probe,
            pytest.raises(sqlite3.OperationalError, match="locked"),
        ):
            probe.execute("BEGIN IMMEDIATE")
        held.append(True)
        return real_backup(*args, **kwargs)

    monkeypatch.setattr(admin, "take_backup", _probing_backup)

    emptied = admin.empty(hub_home, NOW, confirmed=True)

    assert held == [True]
    assert emptied.emptied
    assert emptied.backup is not None
    assert emptied.backup.is_dir()


def test_a_record_written_after_emptying_gets_a_number_above_the_old_ones(
    hub_home: StateLayout, capsys: pytest.CaptureFixture[str]
) -> None:
    with closing(sqlite3.connect(hub_home.store_path)) as connection:
        [(highest,)] = connection.execute("SELECT max(id) FROM said_records").fetchall()

    _run(capsys, "--yes")

    assert _rows_in(hub_home, "said_records") == 0
    with open_hub_store(hub_home) as store:
        with store.read() as transaction:
            alpha = machine_for_token(transaction, hash_token(ALPHA_TOKEN))
        assert alpha is not None
        store.act_as(alpha)
        with store.write() as transaction:
            number = record_said(
                transaction,
                NewSaid("s-2", "u-2", None, "/d", "words", False, None, False),
                now=NOW,
                expires_at=NOW + timedelta(days=1),
            )
    assert number > highest
