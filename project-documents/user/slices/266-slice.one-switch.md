---
docType: slice-design
slice: one-switch
project: amoeba
parent: user/architecture/260-slices.the-hub.md
dependencies:
- 260
- 261
- 262
- 263
interfaces:
- 267
- 300
dateCreated: 20261127
dateUpdated: 20261213
status: complete
---

# Slice Design: one switch

This slice takes the place of the deletions in the 264 design of 20261120. That design deleted the way a machine runs with no client file. On 20261127 the PM kept that way, so that a developer with one laptop needs no hub (architecture, "One code path, run in two places"). What is left is to tidy it.

## Overview

A machine runs one of two ways, decided on every call by whether it has a client file. Both ways already run the same operation code: `run_served` and `run_step`. This slice changes nothing about that. It does three things:

- Makes one function decide the way. Today the decision is repeated as file-exists tests and type checks in six modules.
- Deletes the 228 state move, which is finished on the PM's install, and tells a machine that still has old state which release moves it.
- Deletes code that no source file calls.

No behavior changes for a machine that is joined, or for one that is not and has no state from before 228.

## Value

Developer value. 267 and 300 add an operation or a step in one place, and nothing has to ask which way it is running by looking at a type. About 700 lines that move state out of `~/.config` go away with their tests.

## Technical Scope

Included:

- The switch (D1).
- Deleting the 228 state move, the local opener's new home, and the refusal on old state by every caller that needs it, `adopt` included (D2).
- Deleting `local_served_edges` and `handle_pause_locally` (D3).
- The rule for `Store.open`, and the deleted names added to `tests/test_old_command_names_gone.py` (D4).
- `docs/store-contract.md`, `docs/cli-contract.md`, `docs/mcp-server.md`, `README.md` and `CHANGELOG.md` (D5).

Excluded:

- Any change to what either way does. `LocalSteps`, `place_served`, `DoorSteps` and `route` stay.
- Routing a machine that is not joined through `handle_call`. It was looked at on 20261127 and rejected (D1).
- The release (265).

## Dependencies

### Prerequisites

- Slices 260 to 263, complete. 264 is merged: `adopt` uses the local opener from its new module, and refuses on old state.
- No new package.

### Interfaces Required

- 260: `wiring_door.joined()`, which loads the client file on every call and never caches it (D2).
- 262: the `Steps` protocol with its one method `run`, `DoorSteps` and `LocalSteps`.
- 263: `mcp.tick`, which records the way of each pass (D4).

## Architecture

### Component Structure

| Package | Modules | Change |
|---|---|---|
| `amoeba.operations` | `store_steps` | `Way`, an enum of the two ways. `Steps` gains `way` and `work_waiting` (D1) |
| | `local_store` (new) | `open_state_store`, its guards and `refuse_old_store` (D2) |
| | `state_move`, `state_move_store`, `state_move_dirs`, `state_move_types` | Deleted (D2) |
| | `adopt_local` | Refuses on old state (D2) |
| | `deps`, `run_gather` | `legacy_home` goes (D2) |
| `amoeba.store` | `relocate`, `sql` | 228's copy, compare and verify functions and their SQL go. `backup_store` and the read-only opener stay (D2) |
| `amoeba.config` | `home` | `StateLayout.legacy_home` is replaced by `old_store`. `legacy_state_home` stays for the one check in D2 |
| `amoeba` (wiring) | `wiring`, `wiring_steps`, `wiring_pause`, `wiring_presence`, `wiring_door` | The switch (D1). `prepare_home` and `local_served_edges` go; `check_local_home` is new |
| `amoeba.cli` | `init_command` | Refuses on old state before it touches `config.yaml` (D2) |
| `amoeba.mcp` | `server`, `tick`, `presence` | The start no longer moves state. The tick reads `steps.way` |

### Data Flow

Unchanged. A call asks `joined()` once. With a client file it goes through the door; without one it opens the local store and runs the same operation code in its own process.

### State Management

| State | Where | Ends by |
|---|---|---|
| The state move's lock file | `<state home>/.state-move.lock`, one empty file left by the move | The local opener deletes it when it finds it (D2). On a joined machine the opener never runs: the file stays, empty and read by nothing |
| State from before 228 | `~/.config/amoeba/` holding a store | Not moved any more. The local opener refuses and names the release that moves it (D2) |

What a move can leave beside a store that is already in place is bounded, because nothing reads or adds to any of it:

- an old store, `answering/` and `logs/` under `~/.config/amoeba`;
- in the state home, `*.moving` files;
- in the state home, `amoeba.sqlite3.legacy-<UTC stamp>`: an old store that differed from the store in place, set aside by the move. Its data is the person's to keep or delete.

With no store in place, the refusal sends the person to the release that finishes the move.

## Technical Decisions

### D1 — One function decides the way
Status: decided

`wiring_door.joined()` is the one place that decides the way. Found on 20261127, the decision is made again in these places:

| Where | Today | After |
|---|---|---|
| `wiring.invoke` | `client_file_path().exists()` | No test of its own: `route()` already asks `joined()` and returns `None` when the machine is not joined |
| `wiring_steps.steps_for` | `client_file_path().exists()` | Moves to `wiring_door`, beside `joined()`, and tests it |
| `wiring_pause.handle_pause_in` | `isinstance(steps, DoorSteps)` | `steps.way` |
| `wiring_steps._work_waiting` | `isinstance(steps, LocalSteps)` | `steps.work_waiting()` |
| `wiring_presence.way_of` | `isinstance(steps, DoorSteps)` | `steps.way`; `way_of` goes |
| `wiring_presence.machine_name` | its own client-file test | `joined()` |
| `mcp/server.py` | `wiring.joined()` around `prepare_home` | The block keeps the `joined()` test and loses `prepare_home` |
| `mcp/in_process.py`, `cli/commands.py` | `wiring.joined() is None` | Unchanged; these already ask the one function |

`steps_for` moves because `wiring_door` imports `wiring_steps`.

`Way` is an enum in `operations/store_steps.py` with two members, replacing the `WAY_DOOR` and `WAY_LOCAL` strings in `wiring_presence.py`. The `Steps` protocol gains two members, which both classes implement:

- `way`, the class's own `Way`.
- `work_waiting()`: `LocalSteps` reads the store, as it does today; `DoorSteps` returns the flag its last reply carried.

**Types and clock.** Each class declares `way` as a `Literal` of its own member and `steps_for` yields `DoorSteps | LocalSteps`, so pyright narrows on `steps.way`. `steps_for` takes a `clock`, and `handle_pause_in` passes `deps.clock`, the clock `handle_pause_locally` used.

**The rule.** No source file outside a named list tests the client file. The list is `joined()` and the functions that only refuse or report:

- `wiring_door.join`
- `refuse_local_store_if_joined`
- `operations/adopt_local.check_laptop`
- `hub/store_open.open_hub_store`
- `cli/hub_commands._refuse_admin_on_a_client`
- `cli/hub_container.hub_container_command`
- `cli/init_command._hub_address`
- `client/join.change_address`
- `client/hub_version.hub_version`

Code in `client/` that handles a path it was given (`load_client_file`, `remove_client_files`) is outside the rule. No source file asks `isinstance` of a `Steps`. A test pins both, in the style of `tests/test_import_boundaries.py`, each with a self-test that it catches a planted violation.

- Rejected: making a machine that is not joined call `handle_call` in its own process, so that `LocalSteps` and `place_served` could be deleted. The map of 20261127 found the two ways already share the operation code, and that the call handler would add things a single machine does not need: the write lock on every read, held across the many processes of one laptop (sessions, hooks, detached runs), where the hub's ordering lock works inside one process only; the store opened again on every call; a token the `local` machine does not have; kept call results; and operation errors turned into refusals that point at a hub log.

### D2 — The 228 state move is deleted
Status: decided

The move out of `~/.config` is finished on the PM's install: on 20261120 its `~/.config/amoeba` held `config.yaml` and nothing else. Deleted:

- `operations/state_move.py`, `state_move_store.py`, `state_move_dirs.py` and `state_move_types.py`, after the opener and its guards have moved out.
- 228's functions in `store/relocate.py` and their SQL in `store/sql.py`. `backup_store` stays, because `hub/backups.py` uses it, and so does the read-only opener.
- `StateLayout.legacy_home` and `layout_under`'s parameter for it, `Deps.legacy_home`, and the legacy root in `operations/run_gather.scratch_roots`.
- `wiring.prepare_home` and its call at `amoeba-mcp` start.

`StoreRelocateError` stays: `store/set_aside.py` raises it.

**The local opener** moves to `operations/local_store.py`: `open_state_store`, `refuse_joined_or_hub_home`, `refuse_hub_home`, `refuse_local_store_if_joined` and `_refuse_set_aside_without_store`, with their behavior unchanged. `open_hub_store` is already in `hub/store_open.py`. The opener gains two small things:

- **A machine with old state is told.** `StateLayout.old_store` is the pre-228 store file's path, or `None`. `state_layout()` fills it from `legacy_state_home()`, so it is `None` with `AMOEBA_HOME` set and for a development build. When there is no store at the store path, no set-aside store beside it (that refusal comes first and names `amoeba leave`), and a file exists at `old_store`, `refuse_old_store` raises `StoreError` naming that file and the command that installs the last release that moves it, then to run `amoeba list` once and upgrade again. That version is held in one constant, `LAST_RELEASE_THAT_MOVES_STATE`. This is a file-exists test; nothing is opened or moved.
- **The move's lock file is cleaned up.** The opener deletes an empty `.state-move.lock` in the state home when it finds one.

**Who refuses.** Besides the opener:

- `amoeba join`, with or without `--set-aside-local`: with the flag it would join and leave the old store behind.
- `amoeba adopt`.
- The `amoeba-mcp` start, which calls `wiring.check_local_home()` in place of `prepare_home`. That also refuses a hub's home, as `prepare_home` did.
- `amoeba init`, before it touches `config.yaml`: a key this release adds would stop the older release from loading it.

**The waits.** The three bounds that count "the legacy-move lock" (`wiring.ANSWER_STORE_WAITS`, `wiring_messages.MESSAGE_STORE_WAITS`, `operations/wake.WAKE_BOUND_SECONDS`) keep their values, because lowering one changes which configs pass the deadline check. The wait is described as the opener's own write: it makes the machine `local` and names members.

The test for old state stays because Amoeba is published on PyPI, so an install that is not the PM's can still have old state.

### D3 — Code nothing calls
Status: decided

- `wiring_door.local_served_edges` has no caller in `src/`: `place_served` builds its own edges. Deleted.
- `wiring_pause.handle_pause_locally` is called only by tests (`tests/operations/handle_rig.py`, `test_wrong_checkout.py`, `test_prune_wiring.py`, `test_pause_held.py`). Those tests call `handle_pause_in` in a home with no client file, which runs the same body, and the function is deleted.

Before each deletion its task runs `grep -rn` for the name in `src/`, `tests/` and `scripts/` and updates every hit.

### D4 — The rules that keep it so
Status: decided

- `Store.open` is called only in `hub/store_open.py` and `operations/local_store.py`. `tests/test_store_opened_only_by_openers.py` replaces `tests/test_store_opened_only_by_state_move.py`, whose allowed opener is deleted.
- `tests/test_old_command_names_gone.py` matches command names only today. It gains a second pattern for function, class, module and constant names, with word boundaries, listing every name this slice deletes, and it scans `scripts` as well.

### D5 — Documents
Status: decided

- `docs/store-contract.md`: the pre-228 section is removed. One sentence stays on `amoeba.sqlite3.legacy-<UTC stamp>`, and `tests/test_contract_docs.py` keeps its pin. The pin for `.state-move.lock` goes.
- `docs/cli-contract.md` and `docs/mcp-server.md` each get a short section on a machine with no hub: it runs on its own store and its own `config.yaml`, with nothing to set up but `amoeba init`, and `amoeba join` or `amoeba adopt` is how it starts using a hub. Both describe the old-state refusal.
- `README.md` says this release does not move pre-228 state and the error names the release that does.
- `CHANGELOG.md` records the removal.

### Amendments to 260 and 263

| Design says | This slice |
|---|---|
| 260 D12: `state_move.py` holds both openers | `hub/store_open.py` and `operations/local_store.py` |
| 260 D1: `prepare_state_home` moves legacy state before any command | Deleted. A machine with old state is told which release moves it (D2) |
| 260 D4: `join --set-aside-local` is the way past a local or legacy store | A legacy store stops `join` with or without the flag (D2) |
| 263 D4: the tick records its way as `WAY_DOOR` or `WAY_LOCAL` | `Way`, read from `steps.way` (D1) |
| 264 design of 20261120, D6 and D7: with no client file every command fails with `NotJoinedError`, and the local-store way is deleted | Superseded. The way is kept (architecture, amended 20261127) |

## Implementation Details

### Migration Plan

- Each deletion and its consumers are one task, so the suite passes after each.
- The tests deleted with their code: `tests/cli/test_legacy_move_cli.py` (replaced by `tests/cli/test_old_state_cli.py`), `tests/operations/state_move_support.py`, `state_move_worker.py`, `test_state_move*.py`, the 228 cases of `tests/store/test_relocate.py`, the `legacy_home` cases of `tests/config/test_home.py`, and the start-time state-move cases of `tests/mcp_server/test_server_main.py`. The tests of the opener's guards stay, with their import changed.
- `make_layout` and `seed_store` outlive the move's tests, in `tests/operations/layout_support.py` and `tests/store/relocate_support.py`.
- **Existing tests.** The task that makes a change also updates, mechanically, every test that builds a changed type, calls a changed signature, imports or patches a moved or deleted name, or pins a set, count or text the change alters. A test changes what it asserts only where D1 to D5 reverse the behavior it pins. Any other failure is a fault in the code.

### API Contracts

No command, flag, result or call changes. One new refusal text, for a machine with old state (D2). `join --set-aside-local` no longer gets past a pre-228 store (D2).

### Database / Storage Schema

None.

## Integration Points

### Provides to Other Slices

- **`steps.way` and `steps.work_waiting()`,** for any later code that must know how a call is running.
- **`operations/local_store.py`,** the one module that opens a store on a machine that is not joined.

### Consumes from Other Slices

260 to 263, as listed under Interfaces Required.

## Success Criteria

### Functional Requirements

- [x] A client file that appears between two calls sends the next call through the door, and one that goes away sends the next call to the local store: in `wiring.invoke`, in `steps_for`, in a session's tick and in `handle-pause`. These are new tests, except the tick's appearing file, which has one.
- [x] A tick after the way changed starts a new baseline with no event, as today (263 D4).
- [x] With no store at the store path and a file at the pre-228 path, every command that opens the local store fails naming that file and the release to install; no store is created and nothing is moved. `handle-pause` still writes its calls-log line, as for every failed call. With `AMOEBA_HOME` set there is no such test.
- [x] `init`, `join`, `adopt` and the `amoeba-mcp` start refuse the same way.
- [x] On a machine that is not joined, a `.state-move.lock` file in the state home is gone after the next command.
- [x] `handle_pause_in` in a home with no client file passes every assertion the `handle_pause_locally` tests made.

### Technical Requirements

- [x] `ruff`, `pyright` strict and the full `pytest` run pass, and the door load test passes its bounds.
- [x] No source file outside D1's list tests the client file, none asks `isinstance` of a `Steps`, and `Store.open` is called in two modules only. Each rule is a test with a self-test.
- [x] No deleted name is left under `src/`, `tests/`, `scripts/`, `docs/` or in `README.md`: `tests/test_old_command_names_gone.py` checks it.

### Verification Walkthrough

Run on 2026-12-13, from the repo root.

**1. Checks.**

```bash
uv run pytest tests/test_import_boundaries.py tests/test_old_command_names_gone.py   # 85 passed
uv run --with pytest-xdist pytest -n 6 --ignore=tests/load                            # 6588 passed
uv run pytest tests/load                                                              # 27 passed
uv run ruff check . && uv run ruff format --check . && uv run pyright                 # clean
```

A serial `uv run pytest` runs the same tests and takes about 18 minutes.

**2. One machine, no hub.**

```bash
export AMOEBA_HOME="$(mktemp -d)"
uv run amoeba init     # exit 0: "config: wrote ...", "store: ... created", "hooks: ... added"
uv run amoeba list     # exit 0: "Here: not in any program; ..." then "No members."
rm -rf "$AMOEBA_HOME"; unset AMOEBA_HOME
```

With `AMOEBA_HOME` set, the hooks go to `claude-settings.json` in that directory, so the real Claude Code settings are not touched.

**3. A machine with state from before 228.** Needs network access to PyPI. Every path below is throwaway, so the installed amoeba and its homes are not touched.

```bash
REPO="$PWD"; W="$(mktemp -d)"
uv build --wheel --out-dir "$W/dist"
export UV_CACHE_DIR="$(uv cache dir)"    # before HOME changes
export HOME="$W/home" UV_TOOL_DIR="$W/tools" UV_TOOL_BIN_DIR="$W/bin" PATH="$W/bin:$PATH"
unset AMOEBA_HOME
mkdir -p "$HOME" "$W/cwd" && cd "$W/cwd"

# Old state, made by the last release that moves it.
uv tool install amoeba-ai==0.3.8
AMOEBA_HOME="$HOME/.config/amoeba" amoeba init

# This build refuses it.
uv tool install --force "$W"/dist/*.whl
amoeba list                               # exit 3
ls -A "$HOME/.local/state/amoeba"         # no such directory

# The way on, as the message gives it.
uv tool uninstall amoeba-ai
uv tool install amoeba-ai==0.3.8
amoeba list                               # exit 0, moves the store
uv tool install --force "$W"/dist/*.whl   # stands in for the upgrade
amoeba list                               # exit 0

cd "$REPO" && rm -rf "$W"                  # then start a new shell: HOME was changed
```

The refusal printed:

```
error: StoreError: the store at <HOME>/.config/amoeba/amoeba.sqlite3 is from an amoeba older than this one can read, and nothing was changed. Run `uv tool install amoeba-ai==0.3.8`, then `amoeba list` once to move it, then `uv tool install --upgrade amoeba-ai`
```

The old store's checksum was the same before and after it. The move by 0.3.8 wrote `amoeba: moved state from <old> to <new> (store: moved, 0 directory entries)` and left `.state-move.lock` in the state home; the first `amoeba list` of this build removed it.

Caveat: the wheel built here still carries version 0.3.8, so uv can keep it when asked for `amoeba-ai==0.3.8`. That is why the walkthrough uninstalls first. A user upgrading from a published later release does not need the uninstall.

## Risk Assessment

### Technical Risks

- **A deleted function still has a caller** that only a rare path reaches.

### Mitigation Strategies

- Each deletion task greps for its names first, `pyright` strict fails on a missing name, and the existing tests of both ways run unchanged.

## Implementation Notes

### Development Approach

1. `Way`, `steps.way` and `steps.work_waiting()`, then the call sites, then the two rules.
2. The local opener to `operations/local_store.py`, with the old-state message and the lock-file cleanup, then the other callers that refuse.
3. The 228 state move and `legacy_home`, one consumer group at a time.
4. `local_served_edges` and `handle_pause_locally`.
5. The deleted names.
6. The documents.

### Special Considerations

- **The PM's install.** Its state was moved long ago, so the old-state message never shows there. No task touches the live store or config.

## Operator Walkthrough

Done as the person running it.

- **A developer with one laptop.** `amoeba init`, then use it. Nothing in this slice shows.
- **A machine that is joined.** Nothing changes.
- **A machine that joins or leaves while a session is open.** The session's next call goes the new way, as before.
- **A machine with state from before 228** (an install that skipped every release since). Every command, `init`, `join`, `adopt` and the MCP start included, says where the old store is and gives the command that installs the last release that moves it. Run `amoeba list` with that release, upgrade again, and carry on. Nothing is deleted meanwhile, and `config.yaml` is left as it was.
- **A machine with old state and a set-aside store.** The set-aside refusal comes first and names `amoeba leave`.
- **A lock file left by the old move.** It is deleted the next time any command opens the store. On a joined machine no command does, and the empty file stays, read by nothing.
- **What an earlier move set aside or left behind.** Nothing reads it; deleting it is its exit.

**Dead ends found.** None. The one refusal this slice adds names the command that ends it.
