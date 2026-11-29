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
dateUpdated: 20261127
status: not_started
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
- Deleting the 228 state move, and the local opener's new home (D2).
- Deleting `local_served_edges` and `handle_pause_locally` (D3).
- The import rule for `Store.open`, and the deleted names added to `tests/test_old_command_names_gone.py` (D4).
- `docs/store-contract.md`, `docs/cli-contract.md` and `docs/mcp-server.md` (D5).

Excluded:

- Any change to what either way does. `LocalSteps`, `place_served`, `DoorSteps` and `route` stay.
- Routing a machine that is not joined through `handle_call`. It was looked at on 20261127 and rejected (D1).
- `amoeba adopt` and the release (264, 265).

## Dependencies

### Prerequisites

- Slices 260 to 263, complete. This slice does not need 264 or 265 and can be built before them. If 264 is already merged, `adopt` uses the local opener from its new module.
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
| | `local_store` (new) | `open_state_store` and its guards, moved from `state_move` (D2) |
| | `state_move`, `state_move_store`, `state_move_dirs`, `state_move_types` | Deleted (D2) |
| | `deps`, `run_gather` | `legacy_home` goes (D2) |
| `amoeba.store` | `relocate` | 228's copy, compare and verify functions go. `backup_store` and the read-only opener stay (D2) |
| `amoeba.config` | `home` | `StateLayout.legacy_home` goes. `legacy_state_home` stays for the one check in D2 |
| `amoeba` (wiring) | `wiring`, `wiring_steps`, `wiring_pause`, `wiring_presence`, `wiring_door` | The switch (D1). `prepare_home` and `local_served_edges` go |
| `amoeba.mcp` | `server`, `tick` | The start no longer moves state. The tick reads `steps.way` |

### Data Flow

Unchanged. A call asks `joined()` once. With a client file it goes through the door; without one it opens the local store and runs the same operation code in its own process.

### State Management

| State | Where | Ends by |
|---|---|---|
| The state move's lock file | `<state home>/.state-move.lock`, one empty file left by the move | The local opener deletes it when it finds it (D2) |
| State from before 228 | `~/.config/amoeba/` holding a store | Not moved any more. The local opener refuses and names the release that moves it (D2) |

## Technical Decisions

### D1 — One function decides the way
Status: decided

`wiring_door.joined()` is the one place that tests for the client file. Found on 20261127, the decision is made again in these places:

| Where | Today | After |
|---|---|---|
| `wiring.invoke` (`wiring.py:198`) | `client_file_path().exists()` | `joined()` |
| `wiring_steps.steps_for` (`wiring_steps.py:174`) | `client_file_path().exists()` | `joined()` |
| `wiring_pause.handle_pause_in` (`wiring_pause.py:53`) | `isinstance(steps, DoorSteps)` | `steps.way` |
| `wiring_steps._work_waiting` (`wiring_steps.py:270`) | `isinstance(steps, LocalSteps)` | `steps.work_waiting()` |
| `wiring_presence.way_of` (`wiring_presence.py:119`) | `isinstance(steps, DoorSteps)` | `steps.way`; `way_of` goes |
| `mcp/server.py:280`, `mcp/in_process.py:46`, `cli/commands.py` | `wiring.joined() is None` | Unchanged; these already ask the one function |

`Way` is an enum in `operations/store_steps.py` with two members, replacing the `WAY_DOOR` and `WAY_LOCAL` strings in `wiring_presence.py`. The `Steps` protocol gains two members, which both classes implement:

- `way`, the class's own `Way`.
- `work_waiting()`: `LocalSteps` reads the store, as it does today; `DoorSteps` returns the flag its last reply carried.

After this, no source file tests the client file's path outside `joined()`, and none asks `isinstance` of a `Steps`. A test in `tests/test_import_boundaries.py` pins both, in that file's existing style, each with a self-test that it catches a planted violation.

- Rejected: making a machine that is not joined call `handle_call` in its own process, so that `LocalSteps` and `place_served` could be deleted. The map of 20261127 found the two ways already share the operation code, and that the call handler would add things a single machine does not need: the write lock on every read, held across the many processes of one laptop (sessions, hooks, detached runs), where the hub's ordering lock works inside one process only; the store opened again on every call; a token the `local` machine does not have; kept call results; and operation errors turned into refusals that point at a hub log.

### D2 — The 228 state move is deleted
Status: decided

The move out of `~/.config` is finished on the PM's install: on 20261120 its `~/.config/amoeba` held `config.yaml` and nothing else. Deleted:

- `operations/state_move_store.py`, `state_move_dirs.py`, `state_move_types.py`, and from `state_move.py` everything but the opener and its guards: `prepare_state_home`'s move, `MoveHooks`, `MoveReport`, `MOVE_LOCK_NAME` and the move lock.
- 228's functions in `store/relocate.py` and their SQL in `store/sql.py`. `backup_store` stays, because `hub/backups.py` uses it, and so does the read-only opener.
- `StateLayout.legacy_home` and `layout_under`'s parameter for it, `Deps.legacy_home`, and the legacy root in `operations/run_gather.scratch_roots`.
- `wiring.prepare_home` and its call at `amoeba-mcp` start.

`StoreRelocateError` stays: `store/set_aside.py` raises it.

**The local opener** moves to `operations/local_store.py`: `open_state_store`, `refuse_joined_or_hub_home`, `refuse_local_store_if_joined` and `_refuse_set_aside_without_store`, with their behavior unchanged. `open_hub_store` is already in `hub/store_open.py`. The opener gains two small things:

- **A machine with old state is told.** When there is no store at the store path and a file exists at the old one (the store's file name under the directory `legacy_state_home` returns), the opener raises `StoreError` naming that file and the command that installs the last release that moves it, then to run any command once and upgrade again. That version is the one in `pyproject.toml` when this slice is built, held in one constant. `legacy_state_home` returns nothing when `AMOEBA_HOME` is set, and then there is no old path to test. This is a file-exists test; nothing is opened or moved. `amoeba join` keeps its own test of the same path (260 D4).
- **The move's lock file is cleaned up.** The opener deletes an empty `.state-move.lock` in the state home when it finds one.

The test stays because Amoeba is published on PyPI, so an install that is not the PM's can still have old state.

### D3 — Code nothing calls
Status: decided

- `wiring_door.local_served_edges` has no caller in `src/`: `place_served` builds its own edges. Deleted.
- `wiring_pause.handle_pause_locally` is called only by tests (`tests/operations/handle_rig.py`, `test_wrong_checkout.py`, `test_prune_wiring.py`, `test_pause_held.py`). Those tests call `handle_pause_in` in a home with no client file, which runs the same body, and the function is deleted.

Before each deletion its task runs `grep -rn` for the name in `src/`, `tests/` and `scripts/` and updates every hit.

### D4 — The rules that keep it so
Status: decided

- `Store.open` is called only in `hub/store_open.py` and `operations/local_store.py`. This replaces `tests/test_store_opened_only_by_state_move.py`, whose allowed opener is deleted.
- `tests/test_old_command_names_gone.py` matches command names only today. It gains a second pattern for function, class and module names, listing every name this slice deletes.

### D5 — Documents
Status: decided

- `docs/store-contract.md`: the pre-228 section is removed, and `tests/test_contract_docs.py` loses its pins for `legacy-<UTC stamp>` and `.state-move.lock`.
- `docs/cli-contract.md` and `docs/mcp-server.md` each get a short section on a machine with no hub: it runs on its own store and its own `config.yaml`, with nothing to set up but `amoeba init`, and `amoeba join` or `amoeba adopt` is how it starts using a hub.

### Amendments to 260 and 263

| Design says | This slice |
|---|---|
| 260 D12: `state_move.py` holds both openers | `hub/store_open.py` and `operations/local_store.py` |
| 260 D1: `prepare_state_home` moves legacy state before any command | Deleted. A machine with old state is told which release moves it (D2) |
| 263 D4: the tick records its way as `WAY_DOOR` or `WAY_LOCAL` | `Way`, read from `steps.way` (D1) |
| 264 design of 20261120, D6 and D7: with no client file every command fails with `NotJoinedError`, and the local-store way is deleted | Superseded. The way is kept (architecture, amended 20261127) |

## Implementation Details

### Migration Plan

- Each deletion and its consumers are one task, so the suite passes after each.
- The tests deleted with their code: `tests/cli/test_legacy_move_cli.py`, `tests/operations/state_move_support.py`, `state_move_worker.py`, `test_state_move*.py`, `tests/store/relocate_support.py`, the 228 cases of `tests/store/test_relocate.py`, the `legacy_home` cases of `tests/config/test_home.py`, and the start-time state-move cases of `tests/mcp_server/test_server_main.py`. The tests of the opener's guards and of its three fixes stay, with their import changed.
- If any other test fails, the code is fixed, not the test.

### API Contracts

No command, flag, result or call changes. One new refusal text, for a machine with old state (D2).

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

- A client file that appears between two calls sends the next call through the door, and one that goes away sends the next call to the local store: in `wiring.invoke`, in `steps_for`, in a session's tick and in `handle-pause`. Each is an existing test that passes with its assertions unchanged.
- A tick after the way changed starts a new baseline with no event, as today (263 D4).
- With no store at the store path and a file at the pre-228 path, every command that opens the local store fails naming that file and the release to install, and nothing is created or moved. With `AMOEBA_HOME` set there is no such test.
- A `.state-move.lock` file in the state home is gone after the next command.
- `handle_pause_in` in a home with no client file passes every assertion the `handle_pause_locally` tests made.

### Technical Requirements

- `ruff`, `pyright` strict and the full `pytest` run pass, and the door load test passes its bounds.
- No source file tests the client file's path outside `joined()`, none asks `isinstance` of a `Steps`, and `Store.open` is called in two modules only. Each rule is a test with a self-test.
- `grep -rn` for each deleted name under `src/`, `tests/`, `scripts/` and `docs/` finds only `tests/test_old_command_names_gone.py`.

### Integration Requirements

- 267 can add an operation by adding it to `SERVED_OPERATIONS` and to `wiring._dispatch`'s list, and a step by adding it to `run_step`, with nothing else to change for either way.

### Verification Walkthrough

```bash
uv run pytest tests/test_import_boundaries.py tests/test_old_command_names_gone.py
uv run pytest
grep -rn "state_move\|legacy_home\|way_of\|local_served_edges\|handle_pause_locally" src tests scripts docs   # only test_old_command_names_gone.py
```

By hand, in a throwaway home with no client file:

```bash
export AMOEBA_HOME=/tmp/one-laptop
amoeba init                      # writes config.yaml and makes the store
amoeba list                      # runs on the local store; no hub, no join
```

## Risk Assessment

### Technical Risks

- **A deleted function still has a caller** that only a rare path reaches.

### Mitigation Strategies

- Each deletion task greps for its names first, `pyright` strict fails on a missing name, and the existing tests of both ways run unchanged.

## Implementation Notes

### Development Approach

1. `Way`, `steps.way` and `steps.work_waiting()`, then the five call sites, then the two rules.
2. The local opener to `operations/local_store.py`, with the old-state message and the lock-file cleanup.
3. The 228 state move and `legacy_home`, one consumer group at a time.
4. `local_served_edges` and `handle_pause_locally`.
5. The `Store.open` rule and the deleted names.
6. The documents.

### Special Considerations

- **The PM's install.** Its state was moved long ago, so the old-state message never shows there. No task touches the live store or config.

## Operator Walkthrough

Done as the person running it.

- **A developer with one laptop.** `amoeba init`, then use it. Nothing in this slice shows.
- **A machine that is joined.** Nothing changes.
- **A machine that joins or leaves while a session is open.** The session's next call goes the new way, as before.
- **A machine with state from before 228** (an install that skipped every release since). Every command says where the old store is and gives the command that installs the last release that moves it. Run any command with that release, upgrade again, and carry on. Nothing is deleted meanwhile.
- **A lock file left by the old move.** It is deleted the next time any command opens the store.

**Dead ends found.** None. The one refusal this slice adds names the command that ends it.
