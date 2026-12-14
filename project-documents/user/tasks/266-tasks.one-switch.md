---
docType: tasks
slice: one-switch
project: amoeba
lld: user/slices/266-slice.one-switch.md
dependencies:
- 260-slice.hub-and-door
- 261-slice.members-by-name
- 262-slice.local-work-through-the-hub
- 263-slice.sessions-across-machines
projectState: Slices 260 to 265 and 268 to 270 are complete and merged on main. Package
  version 0.3.8 (also the newest on PyPI). The design of 20261127 was reviewed on
  20261129 (CONCERNS) and not revised since; 0.1 lists the changes. Code
  checked at breakdown, 20261213.
dateCreated: 20261213
dateUpdated: 20261213
status: complete
turns: 45
promptTokens: 3532803
cachedTokens: 3246219
cacheWriteTokens: 286542
completionTokens: 43709
durationSeconds: 1009.5
costUsd: 3.816258
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 3.8162581999999996
    completionTokens: 43709
---

# Tasks: One Switch

## Context Summary

- Working on slice 266 (design: `user/slices/266-slice.one-switch.md`; decisions D1 to D5 are cited by number, review findings as F001 to F015 from `user/reviews/266-review.slice.one-switch.md`). One function decides whether a call goes through the door or to the local store; the 228 state move is deleted and a machine that still has old state is told which release moves it; code only tests call is deleted. Next slice: 267, members in several programs.
- Nothing changes for a joined machine, or for one that is not joined and has no pre-228 store.
- Paths: no prefix means under `src/amoeba/`. `tests/`, `docs/`, `scripts/` are from the repo root; `user/` means `project-documents/user/`.
- 0.1 brings the design up to date with the code and settles its review; after it the design is the record of what is built and why, and the tasks say only what to do.
- **New modules:** `operations/local_store.py`. **New tests:** `tests/operations/layout_support.py`, `tests/operations/test_local_store.py`, `tests/hub/test_one_switch.py`, `tests/cli/test_old_state_cli.py`. **Renamed:** `tests/test_store_opened_only_by_state_move.py` to `tests/test_store_opened_only_by_openers.py`.
- **Existing tests: a rule, not a list.** The task that makes a change also updates, mechanically, every test that builds a changed type, calls a changed signature, imports or patches a moved or deleted name, or pins a set, count or text the change alters (example: `tests/operations/test_naming.py` patches `state_move.name_members`). A test changes what it asserts only where D1 to D5, as 0.1 leaves them, reverses the behavior it pins; note each such test under the task. Any other failure is a fault in the code.
- Checks, from the repo root: `uv run ruff format --check .`, `uv run ruff check .`, `uv run pyright`, `uv run pytest -q`. "Checks pass" means all four pass, with no failure beyond the baseline noted in 0.2. `pytest` includes the load tests.
- No task touches the PM's live store or config. Tests and walkthroughs use temporary homes and remove what they make.
- Work on branch `266-slice.one-switch` (0.2). Commit only at `**Commit**:` markers.

## 0. Setup (effort 1)

- [x] **0.1 Target and design text**
  - [x] Read `cf config get git.integration_branch`; the target is its value, or `main` if empty. `git checkout {target}`. The design and this task file are committed there, with no other uncommitted change
  - [x] **Technical Scope and Dependencies:** `amoeba adopt` is no longer excluded: 264 is merged, and `adopt` refuses on old state. The "can be built before 264" text goes. `README.md` and `CHANGELOG.md` join the documents
  - [x] **D1, the switch:** `steps_for` moves to `wiring_door` beside `joined()`, because `wiring_door` imports `wiring_steps`. `wiring.invoke` makes no test of its own: `route()` already asks `joined()` and returns `None` when the machine is not joined (F014). `wiring_presence.machine_name` moves to `joined()`. In the table, drop the line numbers and correct the `mcp/server.py` row: its block keeps the `joined()` test and loses `prepare_home` (F002)
  - [x] **D1, the rule (F001):** it reads "no source file outside a named list tests the client file". The list is `joined()` and the functions that only refuse or report: `wiring_door.join`, `refuse_local_store_if_joined`, `operations/adopt_local.check_laptop`, `hub/store_open.open_hub_store`, `cli/hub_commands._refuse_admin_on_a_client`, `cli/hub_container.hub_container_command`, `cli/init_command._hub_address`, `client/join.change_address` and `client/hub_version.hub_version`. Code in `client/` that handles a path it was given (`load_client_file`, `remove_client_files`) is outside the rule
  - [x] **D1, types and clock:** each class declares `way` as a `Literal` of its own member and `steps_for` yields `DoorSteps | LocalSteps`, so pyright narrows on `steps.way` (F003, tried at breakdown). `steps_for` takes a `clock`, and `handle_pause_in` passes `deps.clock`, the clock `handle_pause_locally` used (F005; tried at breakdown, the pause-rig tests under `tests/operations` passed with no assertion changed)
  - [x] **D2, the old path (F006):** `StateLayout.legacy_home` is replaced by `StateLayout.old_store: Path | None`, the pre-228 store file's path, which `state_layout()` fills from `legacy_state_home()`. It is `None` with `AMOEBA_HOME` set and for a development build
  - [x] **D2, who refuses:** besides the opener, `join` with or without `--set-aside-local` (F007: with the flag it would join and leave the old store behind), `adopt`, the `amoeba-mcp` start, and `amoeba init` before it touches `config.yaml` (a key this release adds would stop the older release from loading it). The start calls `wiring.check_local_home()` in place of `prepare_home`, which also refused a hub's home
  - [x] **D2, the waits:** the three bounds that count "the legacy-move lock" (`wiring.ANSWER_STORE_WAITS`, `wiring_messages.MESSAGE_STORE_WAITS`, `operations/wake.WAKE_BOUND_SECONDS`) keep their values, because lowering one changes which configs pass the deadline check. The wait is described as the opener's own write (it makes the machine `local` and names members)
  - [x] **State Management (F008):** add, as bounded because nothing reads or adds to them, what a move can leave beside a store already in place: an old store, `answering/` and `logs/` under `~/.config/amoeba`, and, in the state home, `*.moving` and `amoeba.sqlite3.legacy-<UTC stamp>` (an old store that differed, set aside by the move; its data is the person's to keep or delete). With no store in place the refusal sends the person to the release that finishes the move. The lock file stays on a joined machine, empty and unread (F012)
  - [x] **D4 and the walkthrough (F011):** the name scan uses word boundaries and covers `scripts` too; it replaces the walkthrough's grep
  - [x] **D5:** the store contract keeps one sentence on `amoeba.sqlite3.legacy-<UTC stamp>`, and its pin stays
  - [x] **Migration Plan (F010):** replace "If any other test fails, the code is fixed, not the test" with the existing-tests rule above. `make_layout` and `seed_store` outlive the move's tests
  - [x] **Success Criteria:** the way changing between two calls is tested by new tests (2.5), except the tick's appearing file, which has one. For old state, "nothing is created or moved" becomes "no store is created and nothing is moved": `handle-pause` still writes its calls-log line, as for every failed call. The lock file is gone after the next command on a machine that is not joined. Delete the Integration Requirement about 267, which only 267 can check (F013)
  - [x] Update Component Structure, Amendments and Operator Walkthrough to match, and set `dateUpdated`
  - [x] Success: the design names what this file builds; list the sections touched under this task
  - Sections touched: Technical Scope, Dependencies, Component Structure, State Management, D1, D2, D4, D5, Amendments, Migration Plan, API Contracts, Success Criteria, Verification Walkthrough, Development Approach, Operator Walkthrough, `dateUpdated`

**Commit**: `docs: update slice 266 design to match the task breakdown` (a planning commit on the target, before 0.2 branches from it)

- [x] **0.2 Branch and baseline**
  - [x] `git checkout -b 266-slice.one-switch {target}`; if it exists, `git checkout 266-slice.one-switch`
  - [x] Run the checks once and list, by test name, any failure already there. Do not fix them
  - [x] Success: `git branch --show-current` prints the slice branch; the baseline is noted
  - Baseline: no failure. Format, lint and pyright clean; `pytest -q` 6567 passed (18 min 38 s)

- [x] **0.3 Test support that outlives the move**
  - [x] Create `tests/operations/layout_support.py` with `make_layout(tmp_path)`, moved from `tests/operations/state_move_support.py` with the same result
  - [x] Point every user at it: `tests/operations/test_store_guard.py`, `tests/operations/test_naming.py`, `tests/hub/test_set_aside.py`, `tests/store/test_migration_013.py`, and the state-move tests until section 4 deletes them
  - [x] Success: checks pass; `make_layout` is defined once

**Commit**: `test: move make_layout out of the state-move support`

## 1. The way of a `Steps` (D1; effort 2)

- [x] **1.1 `Way` and the two new members**
  - [x] In `operations/store_steps.py` add `Way(StrEnum)` with `DOOR = "door"` and `LOCAL = "local"` (the values `wiring_presence` uses today)
  - [x] The `Steps` protocol gains a read-only property `way -> Way` and `work_waiting() -> bool`
  - [x] `LocalSteps` declares `way: Literal[Way.LOCAL]`; its `work_waiting` is unchanged
  - [x] `DoorSteps` (`wiring_steps.py`) declares `way: Literal[Way.DOOR]`; its `work_waiting` returns the flag its last reply carried (`self.last.work`), and `False` when none did. It makes no call
  - [x] The test fakes of `Steps` gain both members: `_DeadHub` in `tests/operations/test_status_open_runs.py` and in `tests/operations/test_work_start.py` (door, no work waiting), and `FaultySteps` in `tests/operations/test_wake_run_faults.py` (the inner steps' way, no work waiting, as it gets today). Pyright names any other

- [x] **1.2 The after-step asks the steps**
  - [x] `wiring_steps._work_waiting` keeps its first rule (the holder's flag when a reply carried one) and otherwise returns `steps.work_waiting()`. The `isinstance` goes

- [x] **1.3 Tests** (in `tests/test_after_step.py`)
  - [x] `DoorSteps.work_waiting` is `True`, `False` and `False` for a holder whose flag is `True`, `False` and `None`, with no door call made
  - [x] `way` is `Way.DOOR` and `Way.LOCAL` on the two classes
  - [x] Success: checks pass; the existing after-step tests pass with their assertions unchanged

**Commit**: `refactor: give steps their way and their work flag`

## 2. One function decides (D1; effort 3)

- [x] **2.1 `steps_for` moves beside `joined()`**
  - [x] Move `steps_for` from `wiring_steps.py` to `wiring_door.py`. It tests `joined() is not None`, and its yield type is `DoorSteps | LocalSteps`
  - [x] Add a keyword parameter `clock: Callable[[], datetime]`, defaulting to the current UTC time, used for the local steps' `StepEdges`
  - [x] Update the importers: `wiring.py`, `wiring_pause.py`, `cli/resume_command.py`, `cli/wake_command.py`, and the tests (`tests/hub/test_door_steps.py`, `test_joined_entry_points.py`, `test_sessions_work.py`, `session_door_support.py`). Update the docstrings of `wiring_steps.py` and `wiring_door.py` that say where it lives
  - [x] A client file that does not load now raises `ClientFileError` when the steps are picked instead of at the first step: the same error, earlier. Confirm the session paths still handle it (`mcp/tick.TICK_ERRORS` and the after-step's errors both hold `ClientFileError`)
  - Confirmed: `TICK_ERRORS` and `AFTER_STEP_ERRORS` both hold `ClientFileError`; `wake-run` and `resume-run` now get it before their first step and report it through the CLI's operational errors, exit 3 as before

- [x] **2.2 `wiring.invoke`**
  - [x] Delete the `client_file_path().exists()` test. Start with the door steps as `steps`. When `route` returns `None` the machine is not joined: set `steps` to `None` before opening the store, then to the local steps, as today
  - [x] The after-step still runs on every path, a raise included. A store that fails to open still gets no after-step; a client file that does not load still raises from inside `route`

- [x] **2.3 `wiring_pause.handle_pause_in`**
  - [x] Pick the register callable by `steps.way`; both `isinstance` tests and the `AssertionError` branch go. Pass `clock=deps.clock` to `steps_for`

- [x] **2.4 The session tick**
  - [x] `wiring_presence.py`: delete `way_of`, `WAY_DOOR` and `WAY_LOCAL`; re-export `Way`; `machine_name` returns the machine of `joined()`, or `LOCAL_MACHINE_NAME` when it is `None`
  - [x] `mcp/tick.py` reads `steps.way`. `TickOutcome.way`, `Baseline.way`, the `way` parameter of `_request`, and `PresenceState.way` in `mcp/presence.py` become `Way` (or `Way | None`). `amoeba.mcp` takes `Way` from `wiring_presence`, as it does its other types
  - [x] `tests/mcp_server/test_tick.py::test_a_changed_way_takes_a_new_baseline_and_sends_nothing` sets the way to `"another-way"`; it sets `Way.DOOR` instead. Its assertions stay

- [x] **2.5 Tests: the way changes between two calls** (new `tests/hub/test_one_switch.py`, on `InProcessHub`)
  - [x] For each of `wiring.invoke`, `steps_for` and `handle_pause_in`: a client file that appears between two calls sends the second through the door, and one that goes away (`leave`) sends the next to the local store. Joining beside a store uses `set_aside_local=True`. For `handle_pause_in`, record `steps.way` by wrapping `wiring_pause.handle_pause_with`
  - [x] For the tick, a client file that goes away starts a new baseline on the local way with no event (the other direction is already `tests/hub/test_session_door.py::test_a_client_file_appearing_between_two_ticks_is_a_new_baseline_with_no_event`)
  - [x] A client file that does not load raises `ClientFileError` from `steps_for`, and no local store is created

- [x] **2.6 The two rules** (in `tests/test_import_boundaries.py`, in its style; that file is 472 lines, so put both in a new `tests/test_one_switch_rules.py` if it grows past about 520)
  - [x] No source file tests the client file's existence except in a fixed set of (module, function) pairs: the list D1 gives (0.1). The scan walks the parsed source under `src/amoeba` for `.exists()` and `.is_file()` on `client_file_path()`, on a name bound to it, on a name `client_file` or `client_path`, and on any `.client_file` attribute. Each pair has a one-line reason, and a pair that no longer makes the test fails
  - [x] No source file calls `isinstance` with `Steps`, `DoorSteps` or `LocalSteps`, a tuple or union holding one included
  - [x] Each rule has a self-test that a planted violation is caught and an unrelated call is not
  - [x] Success: checks pass
  - In `tests/test_one_switch_rules.py`, as `test_import_boundaries.py` would have passed 520 lines
  - Checks: format, ruff and pyright clean; 6569 tests outside `tests/load` pass under `pytest -n 6` (`uv run --with pytest-xdist`, no project change), and the 27 load tests pass serially

**Commit**: `refactor: decide which way a call goes in one function`

## 3. The local opener's new home (D2; effort 4)

The move's modules stay until section 4. After this section nothing in `src/` outside them calls the move.

- [x] **3.1 Move the guards, changing nothing**
  - [x] Create `operations/local_store.py` with `refuse_joined_or_hub_home`, `refuse_hub_home` and `refuse_local_store_if_joined`, moved from `state_move.py` as they are. `state_move.py` imports the ones it uses; `local_store` never imports `state_move`
  - [x] Importers: `operations/adopt_local.py` (`refuse_hub_home`) and `cli/hub_commands.py` (`refuse_local_store_if_joined`)
  - [x] The allowed pair for `refuse_local_store_if_joined` in 2.6's rule names the new module
  - [x] Success: checks pass with no other test changed
  - Checks: format, ruff and pyright clean; 1959 tests of the touched areas pass with no test changed but the rule's pair

**Commit**: `refactor: move the local store guards to their own module`

- [x] **3.2 The old store's path on the layout**
  - [x] `StateLayout` gains `old_store: Path | None`: where the store was before slice 228, or `None`. For now `layout_under` fills it from its `legacy_home` parameter (that directory and `STORE_FILE_NAME`); 4.3 removes `legacy_home`
  - [x] `tests/config/test_home.py`: `old_store` is `<legacy home>/amoeba.sqlite3` for the installed build, and `None` with `AMOEBA_HOME` set and for a development build

- [x] **3.3 The refusal and the opener**, in `operations/local_store.py`
  - [x] `LAST_RELEASE_THAT_MOVES_STATE`: one constant, the `version` in `pyproject.toml` when this task is done. Check `git tag -l "v<version>"` prints it and PyPI lists it. If that version was never released, use the newest released one and say so under this task
  - [x] `refuse_old_store(layout)`: raises `StoreError` when there is no store at `store_path`, no set-aside store beside it (that refusal comes first and names `amoeba leave`), and a file exists at `layout.old_store`. It only looks. The message names the old file, gives the command that installs that release (`uv tool install`, then `PACKAGE_NAME` and the constant joined by `==`), says to run `amoeba list` once, then to upgrade with `UPGRADE_COMMAND` (`wire/protocol.py`)
  - [x] Move `_refuse_set_aside_without_store` and `open_state_store` here. The opener runs the joined and hub guards, the set-aside guard, `refuse_old_store`, then the lock-file cleanup, then opens as today. It no longer calls `prepare_state_home`
  - [x] The cleanup deletes `<state home>/.state-move.lock` when it is an empty regular file, and leaves one that holds anything. Name its constant `LEFTOVER_MOVE_LOCK_NAME`; a missing state home or a file another process just deleted is no error
  - [x] Importers of the opener: `wiring.py`, `wiring_door.py`, `operations/adopt_local.py`
  - [x] Rename `tests/test_store_opened_only_by_state_move.py` to `tests/test_store_opened_only_by_openers.py` (D4); its openers are `operations/local_store.py` and `hub/store_open.py`. Keep its self-test and correct its docstring

- [x] **3.4 Tests of the opener** (new `tests/operations/test_local_store.py`, and `test_store_guard.py`)
  - [x] Old store and no store: `open_state_store` raises `StoreError` naming the old file, the release, `amoeba list` and `UPGRADE_COMMAND`; nothing is created, moved or changed, the state home included
  - [x] Old store beside a store at the store path: opens. Old store beside a set-aside store: the set-aside refusal, naming `amoeba leave`. `old_store` is `None`: a new store is made
  - [x] An empty `.state-move.lock` is gone after an open; one with content stays; with no state home the open works
  - [x] `test_store_guard.py`: the `prepare_state_home` assertions go, and the case about a client file stopping a move is deleted (D2); every assertion about the two openers stays
  - [x] Tests that stay and need an old store write it with `seed_store(layout.old_store.parent)` (`tests/store/relocate_support.py`), here and in 3.6, so nothing that stays uses `state_move_support.seed_legacy_home`, which 4.1 deletes
  - [x] Replace `tests/cli/test_legacy_move_cli.py` with `tests/cli/test_old_state_cli.py` (D2 reverses what it pinned; keep its throwaway `HOME`, with `AMOEBA_HOME` unset and `installed_build`). It runs one command line for every `OperationName`, plus `wake-run` and `resume-run`, and fails when an `OperationName` has none. Each exits 3 with the old file and the release on stderr, the old store's bytes are unchanged and no store is made. For `handle-pause` the calls log is the only thing written
  - [x] In the same file: with `AMOEBA_HOME` set, a store under `<HOME>/.config/amoeba` is not looked for
  - [x] `tests/mcp_server/test_server_main.py::test_two_first_calls_at_once_both_succeed_and_the_state_moves_once` is deleted: `invoke` no longer moves state (D2)
  - [x] Success: checks pass; the state-move tests still pass, as they call `prepare_state_home` directly

**Commit**: `refactor: open the local store from its own module and refuse old state`

- [x] **3.5 The other callers**
  - [x] `wiring.py`: delete `prepare_home` and its `__all__` entry; add `check_local_home()`, which runs `refuse_joined_or_hub_home` and `refuse_old_store` on `state_layout()`
  - [x] `mcp/server.py::main`: call `wiring.check_local_home()` where `prepare_home` was, still only when `joined()` is `None`. Correct its docstring
  - [x] `wiring_door.py`: `join`, when the machine was not joined before, calls `refuse_old_store` first, with or without `--set-aside-local` and before the hub is called; delete its `prepare_state_home` call. `_refuse_a_local_store` then looks only at the store path
  - [x] `operations/adopt_local.py`: `check_laptop` calls `refuse_old_store` before it returns `NO_STORE`; add `StoreError` to its `Raises`
  - [x] `cli/init_command.py::_set_up_config`: on a machine that is not joined, call `refuse_old_store` before the config is written or completed
  - [x] Update comments and docstrings that name the move or the opener's old home: `wiring.py` (the module docstring, `open_store` and `invoke`), `operations/naming.py`, and the three waits D2 names (0.1) with `tests/test_message_timing.py` and `tests/load/test_messages_load.py`. No bound's value changes

- [x] **3.6 Tests of the callers**
  - [x] `tests/cli/test_old_state_cli.py`: `amoeba init` exits 3 with the same message, no store is made, and a `config.yaml` with a key missing keeps its bytes
  - [x] `tests/hub/test_set_aside.py::test_a_legacy_store_stops_a_join_without_the_flag_and_is_not_moved`: parametrize over the flag; each raises the old-state `StoreError`, no code is used, no client file is written and the old store stays (it pinned `--set-aside-local` as the way on, which F007 reverses)
  - [x] `tests/hub/test_adopt_refused.py`: `adopt` with only an old store raises the same error before the hub is called
  - [x] `tests/mcp_server/test_server_main.py`: delete `test_the_legacy_state_is_moved_before_the_server_serves` and `test_a_failed_move_exits_non_zero_with_the_clis_text_and_serves_nothing`, with the `_Serve` and `LegacyWorld` fields only they read. Add that an old store refuses the start with one stderr line and serves nothing. The hub-home test passes unchanged
  - [x] In the same file, `test_a_config_whose_bound_is_not_below_the_deadline_names_the_key` stops using `legacy_world`, whose old store would now refuse the start first: it writes only a config, at `config_path()` in the test's home. Its assertions stay
  - [x] Success: checks pass; `grep -rnE "prepare_state_home|prepare_home" src` prints only lines in `operations/state_move.py`
  - Note: the reversed pin in test_set_aside is now test_a_pre_228_store_stops_a_join_with_or_without_the_flag (F007).

**Commit**: `refactor: refuse old state at init, join, adopt and the MCP start`

## 4. Delete the 228 state move (D2; effort 2)

Before each deletion, `grep -rnw` the names in `src/`, `tests/` and `scripts/` and update every hit in the same task.

- [x] **4.1 The move's modules**
  - [x] Delete `operations/state_move.py`, `state_move_store.py`, `state_move_dirs.py` and `state_move_types.py`
  - [x] Delete their tests: `tests/operations/test_state_move.py`, `test_state_move_concurrent.py`, `test_state_move_directories.py`, `state_move_support.py` and `state_move_worker.py`
  - [x] Reword the comment in `hub/calls.py` that compares its fault seam to `MoveHooks`
  - [x] Success: checks pass

**Commit**: `refactor: delete the 228 state move`

- [x] **4.2 What only the move used in the store**
  - [x] `store/relocate.py` keeps `SIDECAR_SUFFIXES`, `open_read_only` and `backup_store`. Every other function goes. Rewrite its module docstring, and the sentence in `backup_store`'s that names the state move
  - [x] `store/sql.py`: delete `PRAGMA_INTEGRITY_CHECK`, `INTEGRITY_CHECK_OK`, `SELECT_USER_TABLE_NAMES`, `_RESUME_LOG_UNDER`, `COUNT_RESUME_LOGS_UNDER`, `REWRITE_RESUME_LOGS_UNDER`, `count_rows` (the unrelated test helper of that name in `tests/operations/test_send_note.py` stays) and `select_all_rows`, with the section heading. `SELECT_MAX_ANSWER_SEQ` stays (`store/decisions.py` uses it)
  - [x] `StoreRelocateError` stays; its docstring says what raises it now: setting a store aside and putting it back (`store/set_aside.py`)
  - [x] `tests/store/test_relocate.py` keeps three cases, the first two now on `backup_store`: the source is not modified and the copy has every row; a missing source raises `sqlite3.Error` and makes no target; `StoreRelocateError` is a `StoreError`. `backup_store` keeps raising what SQLite raises, which `operations/adopt_local.py` catches. The rest go. The file's table-name query becomes its own constant
  - [x] `tests/store/relocate_support.py` keeps `seed_store` and what it needs; reword its docstring
  - [x] Success: checks pass

**Commit**: `refactor: delete the store copy checks only the move used`

- [x] **4.3 `legacy_home`**
  - [x] `config/home.py`: `StateLayout.legacy_home` goes. `layout_under`'s third parameter becomes `old_store: Path | None`, still required; `state_layout()` passes the store file under `legacy_state_home()`, or `None`. `legacy_state_home` stays; its docstring says it is where the old-state check looks
  - [x] `operations/deps.py`: `Deps.legacy_home` and the `production_deps` parameter go, and `wiring.default_deps` stops passing it
  - [x] `operations/run_gather.py`: `scratch_roots` goes, and `gather_machine_runs` passes the answering directory alone. Delete its two legacy tests in `tests/operations/test_run_gather.py`
  - [x] `make_layout` passes the old store's path. `tests/test_wiring.py::test_default_deps_sets_every_field` expects no unset field
  - [x] Success: checks pass; `grep -rnw legacy_home src tests scripts` prints nothing

**Commit**: `refactor: drop the pre-228 home from the layout and the deps`

## 5. Code nothing calls (D3; effort 2)

- [x] **5.1 `wiring_door.local_served_edges`**: confirm with `grep -rnw` that nothing in `src/`, `tests/` or `scripts/` calls it, then delete it and the imports only it used

- [x] **5.2 `wiring_pause.handle_pause_locally`**
  - [x] `tests/operations/handle_rig.py` gains one helper that calls `handle_pause_in` for a store the test holds: the layout is `layout_under` of the store file's own directory (`store.path.parent`) for both homes, and the config comes from a callable. The rig's store file is already named `amoeba.sqlite3`, and the test's `AMOEBA_HOME`, where `joined()` looks, has no client file, so the command opens that same store
  - [x] `World.handle` on the local way, `test_wrong_checkout.py`, `test_prune_wiring.py` and `test_pause_held.py` (two threads, each opening its own) use the helper. Their assertions do not change
  - [x] Delete `handle_pause_locally`, its imports and its mention in the module docstring
  - [x] Success: checks pass; `handle_pause_in` is the only way the pause tests reach the local path

**Commit**: `refactor: delete two functions only tests called`

## 6. The deleted names stay gone (D4; effort 1)

- [x] **6.1 The scan** (`tests/test_old_command_names_gone.py`)
  - [x] Add a second pattern with word boundaries for the deleted modules, functions, classes and constants: `state_move`, `state_move_store`, `state_move_dirs`, `state_move_types`, `prepare_state_home`, `prepare_home`, `MoveHooks`, `MoveReport`, `MoveStep`, `MOVE_LOCK_NAME`, `has_legacy_state`, `move_directories`, `move_store`, `copy_store`, `verify_copy`, `compare_stores`, `summarize_store`, `legacy_home`, `scratch_roots`, `way_of`, `WAY_DOOR`, `WAY_LOCAL`, `local_served_edges`, `handle_pause_locally`, and the SQL names 4.2 deletes except `count_rows` (a test helper of `tests/operations/test_send_note.py` has that name)
  - [x] Scan `scripts` as well. If that finds an old command name in `scripts`, correct it there
  - [x] Self-tests: each name is found as a word; `each_way_of_importing` and `LEFTOVER_MOVE_LOCK_NAME` are not matched
  - [x] Success: checks pass

**Commit**: `test: keep the deleted names out of the code and docs`

## 7. Documents (D5; effort 2)

- [x] **7.1 `docs/store-contract.md`**: delete "Moving a pre-228 install". Where the state home is described, keep one sentence: `amoeba.sqlite3.legacy-<UTC stamp>` is an old store that the move of an earlier release set aside because it differed; nothing reads it, and deleting it is its exit. Where the homes are described, say the store is opened only by the local opener and the hub's opener

- [x] **7.2 `docs/cli-contract.md`**
  - [x] Replace the paragraph on the first command after a pre-228 upgrade with the refusal: when it happens, exit 3, what the message names, and that nothing is moved or deleted. It covers `join` and `adopt`
  - [x] Add a short section, before "The hub and joined machines", on a machine with no hub: it runs on its own store and its own `config.yaml`, `amoeba init` is all the set-up, and `amoeba join` or `amoeba adopt` is how it starts using a hub

- [x] **7.3 `docs/mcp-server.md`**: the same short section, before "On a joined machine". Under "Start-up", the state-move bullet becomes two reasons not to start (a hub's home; state from before 228), and the later sentence that mentions the state move is corrected

- [x] **7.4 `README.md`**: the "before slice 228" line says this release does not move that state and the error names the release that does. Its pointer to "Moving a pre-228 install" goes

- [x] **7.5 `CHANGELOG.md`**, under `[Unreleased]`: a `Removed` line for the move out of `~/.config/amoeba`, saying what a machine with old state is told

- [x] **7.6 Tests** (`tests/test_contract_docs.py`)
  - [x] Drop the pin for `.state-move.lock`, and the `StoreRelocateError` assertion on the store contract, whose only mention was in the deleted section (D5; note it). The cli contract's `StoreRelocateError` pin stays
  - [x] `CLI_CONTRACT`'s text contains the version that `LAST_RELEASE_THAT_MOVES_STATE` holds; the test imports the constant. `CLI_CONTRACT` and `MCP_DOC` each have the no-hub section, naming `amoeba init`, `amoeba join` and `amoeba adopt`
  - [x] Success: checks pass
  - Note: dropped the store contract's `StoreRelocateError` assertion and `.state-move.lock` pin; their only mention was in the deleted section (D5).

**Commit**: `docs: describe a machine with no hub and drop the 228 move`

## 8. Walkthrough and final validation (effort 2)

- [x] **8.1 One laptop, no hub**: with `AMOEBA_HOME` at a new `mktemp -d` directory, run `uv run amoeba init` and `uv run amoeba list`. Both exit 0 and the store and `config.yaml` are there. Remove the directory

- [x] **8.2 A machine with old state, start to end**
  - [x] Build a wheel into a temporary directory (`uv build --wheel --out-dir <dir>`). For every step below, set `HOME`, `UV_TOOL_DIR` and `UV_TOOL_BIN_DIR` to temporary directories, put that bin directory first on `PATH`, and keep `UV_CACHE_DIR` at the real cache, so neither the installed amoeba nor its homes are touched. `<version>` is the value of `LAST_RELEASE_THAT_MOVES_STATE`
  - [x] Make the old state with the named release: `uv tool install amoeba-ai==<version>`, then `amoeba init` with `AMOEBA_HOME=<HOME>/.config/amoeba`
  - [x] Install the wheel (`uv tool install --force <wheel>`). With `AMOEBA_HOME` unset, `amoeba list` exits 3 with the message, and the state home holds no store
  - [x] `uv tool uninstall amoeba-ai` first (the wheel can carry the same version number as the release, and uv could then keep it). Run the install command exactly as the message prints it, then `amoeba list`: it moves the store
  - [x] Install the wheel again (it stands in for the upgrade, as this release is not on PyPI yet). `amoeba list` exits 0 on the moved store, and `.state-move.lock` is gone
  - [x] Remove the temporary directories, pass or fail

- [x] **8.3 Final validation**
  - [x] Confirm the checks recorded in 2.5, 2.6, 3.4, 3.6, 5.2, 6.1 and 7.6 all passed, and mark the design's success criteria that they cover
  - [x] Success: checks pass; `git status` is clean after the commit below
  - Note: all passed; the final run was 6588 tests plus 27 load tests, ruff and pyright clean.

**Commit**: `docs: complete slice 266, one switch`
