---
docType: review
layer: project
reviewType: slice
slice: one-switch
targetKind: slice
rulesSource: project
conventionsSource: AGENTS.md
projectRules: []
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/266-slice.one-switch.md
aiModel: claude-opus-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: ed662a1c754db44fa5b09bfb7e4071b11d53d46d
reviewedBlob: 46afcd7bd5b6429001f1b0d915a7fbe5ade9c234
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 60
injected:
  - key: input
    path: "project-documents/user/slices/266-slice.one-switch.md"
    chars: 15295
    sha256: 990b3dde2741d20403d44b8d6544feefb872f1ed9aa047111bb13aeff3ff5136
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.the-hub.md"
    chars: 47683
    sha256: ee240ffdc67d783bc5971afd8f9b8ce729e122c621a4b250e53c343018296cb3
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 24525
    sha256: 2387512002bb2a73aa247bc36bc98d7162c5b5110ded41f56319d098d282ddbc
    whole: true
filesRead:
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/wiring_presence.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/mcp/server.py"
  - "src/amoeba/mcp/tick.py"
  - "src/amoeba/operations/state_move.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/cli/init_command.py"
  - "tests/test_store_opened_only_by_state_move.py"
  - "tests/test_old_command_names_gone.py"
  - "tests/test_import_boundaries.py"
  - "tests/test_wiring.py"
  - "tests/operations/test_store_guard.py"
  - "tests/hub/test_set_aside.py"
  - "src/amoeba/wiring_pause.py"
  - "docs/store-contract.md"
  - "src/amoeba/operations/state_move_dirs.py"
  - "src/amoeba/operations/store_steps.py"
  - "src/amoeba/store/sql.py"
  - "project-documents/user/architecture/260-slices.the-hub.md"
  - "src/amoeba/operations/served.py"
searches:
  - "grep client_file_path\\(\\)|isinstance\\([^)]*(DoorSteps|LocalSteps)|def joined|WAY_DOOR|WAY_LOCAL|def way_of|local_served_edges|handle_pause_locally|prepare_home|legacy_home|legacy_state_home in src"
  - "list_files src/amoeba/operations/state_move*.py in ."
  - "grep client_file(_path\\(\\))?\\.exists\\(\\)|client_path\\.exists|\\.client_file\\b in src"
  - "grep joined\\(\\)|prepare_home|way_of|WAY_DOOR|WAY_LOCAL|isinstance\\(.*Steps in src/amoeba"
  - "grep \\bway\\b in src/amoeba"
  - "grep \"init\"|def init|INIT\\b in src/amoeba/cli"
  - "grep Store\\.open\\(|open_state_store|prepare_state_home|state_move in src"
  - "grep ^def |^class |Store\\.open|sqlite3\\.connect in src/amoeba/store/relocate.py"
  - "list_files tests/test_{store_opened*,old_command*,import_bound*,contract_docs}.py in ."
  - "grep relocate|backup_store|summarize_store|_open_read_only|open_read_only in src"
  - "grep StoreRelocateError in src"
  - "grep handle_pause_locally|local_served_edges|way_of|WAY_DOOR|WAY_LOCAL|prepare_home|legacy_home|state_move in tests"
  - "grep handle_pause_locally|local_served_edges|way_of|WAY_DOOR|WAY_LOCAL|prepare_home|legacy_home|state_move in tests"
  - "grep state_move_support|relocate_support in tests"
  - "grep ^def  in tests/operations/state_move_support.py"
  - "grep handle_pause_locally in tests"
  - "grep handle_pause_locally|clock in tests/operations/handle_rig.py"
  - "grep state_move|legacy_home|way_of|local_served_edges|handle_pause_locally|prepare_home|state-move|legacy- in docs"
  - "grep legacy|state-move|228 in tests/test_contract_docs.py"
  - "grep state_move|legacy_home|prepare_home|state-move in scripts"
  - "grep ^version in pyproject.toml"
  - "grep ^##  in CHANGELOG.md"
  - "grep class \\w*Steps|def run\\b|def work_waiting|Steps\\]|: Steps\\b in tests"
  - "grep def run\\[ in tests"
  - "grep def run\\[ in src"
  - "grep ^ in src/amoeba"
  - "grep relocat|228 in src/amoeba/store/sql.py"
  - "grep PRAGMA_INTEGRITY_CHECK|INTEGRITY_CHECK_OK|SIDECAR_SUFFIXES in src"
  - "grep relocate|state_move|open_state_store|summarize_store|compare_stores|legacy_home|way_of|WAY_ in project-documents/user/slices"
  - "grep 266|one switch in project-documents/user/architecture/260-slices.the-hub.md"
  - "grep open_state_store|state_move|relocate in project-documents/user/slices/264-slice.adoption.md"
  - "grep relocate in project-documents/user/slices/264-slice.adoption.md"
  - "grep .{0,200}relocate.{0,200} in project-documents/user/slices/264-slice.adoption.md"
  - "grep .{0,120}(count_rows|SELECT_USER_TABLE_NAMES|row counts).{0,120} in project-documents/user/slices/264-slice.adoption.md"
  - "grep SELECT_USER_TABLE_NAMES|count_rows|COUNT_RESUME_LOGS_UNDER|REWRITE_RESUME in src"
  - "list_files tests/load/*door* in ."
  - "grep SERVED_OPERATIONS\\b in src"
  - "grep OperationName\\.\\w+ in src/amoeba/wiring_gather.py"
sectionsInDocument: 36
sectionsCovered: 36
turns: 61
promptTokens: 2544042
cachedTokens: 2442576
cacheWriteTokens: 101402
completionTokens: 23998
durationSeconds: 293.5
costUsd: 1.78321
costBasis: provider
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: concern
    category: verification
    summary: "D1's list of places that make the decision is incomplete, and the \"no client-file path test outside `joined()`\" rule fails on code the design keeps"
    location: "project-documents/user/slices/266-slice.one-switch.md:97-113"
  - id: F002
    severity: concern
    category: verification
    summary: "The D1 table is wrong about `mcp/server.py:280`"
    location: "project-documents/user/slices/266-slice.one-switch.md:106"
  - id: F003
    severity: concern
    category: interfaces
    summary: "Replacing `isinstance` in `handle_pause_in` with `steps.way` can't type-check"
    location: "project-documents/user/slices/266-slice.one-switch.md:103"
  - id: F004
    severity: concern
    category: integration
    summary: "New `Steps` protocol members break the test fakes, and today's default behavior isn't kept"
    location: "project-documents/user/slices/266-slice.one-switch.md:108-111"
  - id: F005
    severity: concern
    category: verification
    summary: "Deleting `handle_pause_locally` changes the clock and config the tests run on"
    location: "project-documents/user/slices/266-slice.one-switch.md:140"
  - id: F006
    severity: concern
    category: under-specification
    summary: "Removing `StateLayout.legacy_home` leaves `join`'s check and the new refusal with no source or test seam"
    location: "project-documents/user/slices/266-slice.one-switch.md:124,131"
  - id: F007
    severity: concern
    category: sequencing
    summary: "`join --set-aside-local` on a machine with old state ends silently with that state left behind"
    location: "project-documents/user/slices/266-slice.one-switch.md:120-134"
  - id: F008
    severity: concern
    category: state-exit
    summary: "Leftovers from a half-done or partial move have no exit"
    location: "project-documents/user/slices/266-slice.one-switch.md:85-90"
  - id: F009
    severity: concern
    category: integration
    summary: "Deleting relocate's SQL takes the query 264 plans to use"
    location: "project-documents/user/slices/266-slice.one-switch.md:123"
  - id: F010
    severity: concern
    category: verification
    summary: "The migration plan's test list is incomplete, and \"fix the code, not the test\" can't hold"
    location: "project-documents/user/slices/266-slice.one-switch.md:169-171"
  - id: F011
    severity: concern
    category: operator-walkthrough
    summary: "The walkthrough grep fails as written, and the scan's directories don't match"
    location: "project-documents/user/slices/266-slice.one-switch.md:206,217"
  - id: F012
    severity: concern
    category: proportionality
    summary: "Cleaning up `.state-move.lock` costs more than it delivers"
    location: "project-documents/user/slices/266-slice.one-switch.md:132,89,199"
  - id: F013
    severity: concern
    category: integration
    summary: "The 267 integration claim understates what serving an operation needs"
    location: "project-documents/user/slices/266-slice.one-switch.md:210"
  - id: F014
    severity: note
    category: error-handling
    summary: "`invoke` would load the client file twice and could raise before its `try`"
    location: "project-documents/user/slices/266-slice.one-switch.md:101"
  - id: F015
    severity: note
    category: interfaces
    summary: "Changing the way to an enum touches `mcp/presence.py`"
    location: "project-documents/user/slices/266-slice.one-switch.md:79"
  - id: F016
    severity: pass
    category: alignment
    summary: "Fits the architecture's amended principles and its plan entry"
    location: "project-documents/user/slices/266-slice.one-switch.md#Technical Scope"
---

# Review: slice — slice 266

**Verdict:** CONCERNS
**Model:** claude-opus-5-5

## Findings

### [CONCERN] D1's list of places that make the decision is incomplete, and the "no client-file path test outside `joined()`" rule fails on code the design keeps

The table at lines 99-106 leaves out these client-file existence tests in `src/`:
- `wiring_presence.machine_name` (`src/amoeba/wiring_presence.py:128-131`). It is called on every tick at `mcp/tick.py:185`.
- `wiring_door.join` (`src/amoeba/wiring_door.py:202`, `layout.client_file.exists()`).
- `hub/store_open.py:77`, which must stay. Its own test says it may not import `client`.
- `refuse_local_store_if_joined` (`operations/state_move.py:102`), which D2 moves unchanged into `local_store.py`.
- `client/join.py:100`.

`DoorSteps.run` also reads `client_file_path()` directly (`wiring_steps.py:131`).

Line 113 says that after this change "no source file tests the client file's path outside `joined()`", and line 205 makes that a test. As specified, that test fails on the hub opener, the moved local guard and `join`. The design should do two things:
- List these sites and give each its after-state.
- Word the rule so it names what is allowed: the opener guards, `join`/`leave` and the hub opener.

Line 27's "six modules" also doesn't match the table, which lists four modules that change.

### [CONCERN] The D1 table is wrong about `mcp/server.py:280`

`src/amoeba/mcp/server.py:280` is `wiring.prepare_home()`. The `wiring.joined() is None` test is on line 279. That block is not "Unchanged": D2 deletes its first statement, which leaves only `check_deadline`. Also, `cli/commands.py:202` calls `joined()` directly, not `wiring.joined()`.

### [CONCERN] Replacing `isinstance` in `handle_pause_in` with `steps.way` can't type-check

`wiring_pause.handle_pause_in` (`src/amoeba/wiring_pause.py:53-58`) uses the `isinstance` checks to narrow the type, not only to pick a way:
- `_door_register(steps, …)` needs a `DoorSteps`, because `route()` takes `steps: DoorSteps` (`wiring_door.py:87`).
- `in_process_register(steps.store, …)` needs `LocalSteps.store`, which the `Steps` protocol doesn't have.

A comparison like `steps.way is Way.DOOR` does not narrow the type for pyright strict, so both calls fail type checking. That collides with line 204 (pyright strict passes) and line 205 (no `isinstance` of a `Steps`). The design needs a way through. One option: `steps_for` yields the register callable alongside the steps. Another: the protocol gains the member these calls need. Either has to be stated, along with the layering it implies, since `operations` cannot call `wiring_door.route`.

### [CONCERN] New `Steps` protocol members break the test fakes, and today's default behavior isn't kept

Three test classes implement `Steps` with `run` only:
- `_DeadHub` in `tests/operations/test_status_open_runs.py:19`
- `_DeadHub` in `tests/operations/test_work_start.py:153`
- `FaultySteps` in `tests/operations/test_wake_run_faults.py:33`

Adding `way` and `work_waiting` to the protocol makes them stop matching it under pyright strict.

Today, a `Steps` that is neither class gets `WAY_LOCAL` from `way_of` and "no work waiting" from `_work_waiting` (`wiring_steps.py:270-272`). Each fake now has to pick values, and `FaultySteps` wraps a `LocalSteps`, so it would get a real read where it gets `False` today. The design should name these fakes and say what they return. That also contradicts line 236's "existing tests … run unchanged".

### [CONCERN] Deleting `handle_pause_locally` changes the clock and config the tests run on

The two functions are not "the same body" (line 140):
- `handle_pause_locally` builds `LocalSteps(store, StepEdges(deps.clock, lambda: config))` on a store and config the caller supplies (`wiring_pause.py:62-72`).
- `handle_pause_in` goes through `steps_for`, which opens its own store from a layout and uses `datetime.now(UTC)` for the step clock (`wiring_steps.py:177-178`).

`tests/operations/handle_rig.py:115` passes the rig's open store, an in-memory config and `deps` with a controllable clock (`hub_rig.follows = deps.clock`, line 230). Moving the rig to `handle_pause_in` means three changes:
- The tests' store moves to a layout-opened file.
- A `config.yaml` has to be written.
- Step times come from the wall clock.

Any time-dependent assertion in the pause tests then changes. That conflicts with line 200 ("passes every assertion"). Either keep a seam that injects the clock, store and config, or show that no assertion depends on the fake clock.

### [CONCERN] Removing `StateLayout.legacy_home` leaves `join`'s check and the new refusal with no source or test seam

`amoeba join`'s legacy check, which line 131 says stays (260 D4), reads `layout.legacy_home` (`src/amoeba/wiring_door.py:172-175`). That field is deleted at line 124, and the design doesn't say where `join` gets the path afterwards.

The new opener refusal would have to call `legacy_state_home()` from inside the opener. That breaks `StateLayout`'s rule that paths are "built once at the process boundary and passed down" (`config/home.py:235`). It also can't be tested:
- `legacy_state_home` returns `None` under `AMOEBA_HOME`, which the tests set (`tests/test_wiring.py:101`), and for a dev build (`config/home.py:172`). The design mentions only `AMOEBA_HOME` (lines 131, 198).
- The existing tests plant a legacy path through the layout: `tests/hub/test_set_aside.py:280-293` and `tests/operations/test_store_guard.py:75-102`, via `seed_legacy_home`.

Either keep one layout field (the old store's path) or name the seam the refusal and `join` use.

### [CONCERN] `join --set-aside-local` on a machine with old state ends silently with that state left behind

`wiring_door.join`'s `between()` calls `prepare_state_home(layout)` (`src/amoeba/wiring_door.py:213`). D2 deletes that function without naming this caller. Here is what happens on a machine with a pre-228 store after this slice:
1. `amoeba join <line>` refuses because of the legacy store and says to use `--set-aside-local` (`wiring_door.py:178-181`).
2. With that flag, nothing moves the store. `_migrate_before_marking` and `_set_aside_local` find no store at the store path (`wiring_door.py:152-157,165`), and the join succeeds.
3. The old store stays under `~/.config`, and nothing reads it or reports it.

So `join`'s own advice leads to a silent hand-over of nothing. The design should either make `join` give the same "install release X" refusal or say what `--set-aside-local` does with the old store.

### [CONCERN] Leftovers from a half-done or partial move have no exit

The table at lines 87-90 lists only the lock file and an old store. The move this slice deletes also concerned or left behind:
- `~/.config/amoeba/answering` and `logs/` with no store. `has_legacy_state` counts these (`operations/state_move_dirs.py:32-37`), but the new check tests the store file only.
- `amoeba.sqlite3.moving` and `.<name>.moving` temporaries in the state home from a killed move. Today a rerun finishes them (`docs/store-contract.md:60`).
- An old store left in place when both stores exist.

Removing the legacy root from `run_gather.scratch_roots` also means old answering scratch under `~/.config` is never pruned again. Each of these is now state that never ends, and some of it is under `~/.config`, which breaks the "every state has an exit" and "state never lives under `~/.config`" rules. Two options:
- Widen the refusal to anything `has_legacy_state` finds and to `*.moving` files.
- Or state why each one is bounded and left alone.

### [CONCERN] Deleting relocate's SQL takes the query 264 plans to use

D2 deletes "their SQL in `store/sql.py`", which is the "relocating a store" block (`src/amoeba/store/sql.py:25-49`). That block holds `SELECT_USER_TABLE_NAMES` and `count_rows`. The 264 design relies on `sql.SELECT_USER_TABLE_NAMES` for its table-list test (`264-slice.adoption.md:193`), and adoption checks row counts. Line 57 says 266 can be built before 264, so this deletion would remove something 264 needs.

`relocate.SIDECAR_SUFFIXES` is used by `store/set_aside.py:20,39,81,222`, so it also has to stay. Line 123's "what stays" list doesn't mention it. Name each item that stays.

### [CONCERN] The migration plan's test list is incomplete, and "fix the code, not the test" can't hold

These tests aren't in the deletion list and break:
- `tests/operations/state_move_support.py` is deleted, but it provides `make_layout` to tests that stay: `tests/hub/test_set_aside.py:12`, `tests/operations/test_naming.py:36`, `tests/operations/test_store_guard.py:20` and `tests/store/test_migration_013.py:12`.
- `tests/store/relocate_support.py` is deleted, but `seed_store` is imported by `tests/mcp_server/test_server_main.py:16` and by the `backup_store` cases kept in `tests/store/test_relocate.py:15`.
- These must change their assertions, not only their imports:
  - `tests/test_wiring.py:107` asserts `unset == ["legacy_home"]`.
  - `tests/operations/test_store_guard.py:68-69,75-85` call `prepare_state_home`.
  - `tests/hub/test_set_aside.py:280-293` is the legacy-store `join` case.
  - `tests/operations/test_run_gather.py:211` tests the legacy scratch root.
  - `tests/operations/pause_support.py:173` passes `legacy_home=None`.
- `test_naming.py:393` monkeypatches `state_move.name_members`.
- Other imports of `open_state_store` from `state_move`: `tests/store/test_acting_machine.py:17` and `tests/scripts/test_update_live.py:35`.
- `src/amoeba/cli/hub_commands.py:37` imports `refuse_local_store_if_joined` from `state_move`, and D2 doesn't list it as a consumer.

Line 171 and the slice plan's "assertions unchanged" (260-slices:202) can't both be true. List each of these with its change.

### [CONCERN] The walkthrough grep fails as written, and the scan's directories don't match

`grep -rn "…way_of…"` matches existing test names that have nothing to do with `way_of`:
- `tests/mcp_server/test_boundary.py:89` (`each_way_of_importing`)
- `tests/test_environment_passing.py:44`
- `tests/test_import_boundaries.py:197`

So "only test_old_command_names_gone.py" is false from a clean start. D4's new name pattern needs word boundaries for the same reason. Also, `test_old_command_names_gone.py` scans `src`, `docs`, `README.md` and `tests` (line 19), not `scripts`, but lines 206 and 217 include `scripts`. Use `grep -rnw`, and make the test scan the same directories the criterion names.

### [CONCERN] Cleaning up `.state-move.lock` costs more than it delivers

The contract already says that deleting the file is harmless (`docs/store-contract.md:61-62`). The file is empty, nothing reads it once the move is gone, and it is bounded at one file. A check-and-delete on every local open forever, plus its own success criterion, is more than that needs. On a joined machine the opener is never reached, so the "Ends by" at line 89 isn't even true there. Cut it, and record the file as bounded and inert in the state table.

### [CONCERN] The 267 integration claim understates what serving an operation needs

`operations/served.py:113-116` says a new served operation also needs:
- an entry in the `SERVED` registry
- `WRITING_CALLS` and `UNKNOWN_ADVICE` entries in `wire/protocol.py` when it writes

Line 210 lists only `SERVED_OPERATIONS` and `wiring._dispatch`. Either restate it correctly or narrow it to "nothing that depends on the way".

### [NOTE] `invoke` would load the client file twice and could raise before its `try`

Swapping `client_file_path().exists()` for `joined()` at `wiring.py:198` loads and validates the client file. That line sits before the `try`/`finally` that runs the after-step, and `route()` calls `joined()` again at `wiring_door.py:100`. A `ClientFileError` then comes from line 198 rather than from inside `route`. The result is about the same, but calling `joined()` once and passing the value to `route` would be cleaner and gives one point of decision per call.

### [NOTE] Changing the way to an enum touches `mcp/presence.py`

`PresenceState.way: str | None` (`src/amoeba/mcp/presence.py:75`) and `tick.py:98,133,142` hold the way as `str`. The Component Structure row lists only `server` and `tick`. The way isn't sent over the wire (it only gates `last_seen` at `tick.py:152`), so nothing outside changes.

### [PASS] Fits the architecture's amended principles and its plan entry

The scope matches 260-arch lines 55, 61, 218-232 and 310, and the slice plan entry (260-slices:192-206): one switch, the 228 move deleted with a message, the opener moved, the `Store.open` rule and the documents. The rejected option (lines 115) rightly keeps `LocalSteps`/`place_served`. Dependencies point the right way: `operations` gains `Way`, and `wiring` and `mcp` read it. Checked claims that hold:
- `joined()` re-reads the file on every call (`wiring_door.py:66-78`).
- `local_served_edges` has no caller in `src/`.
- `handle_pause_locally` is called only by the four test files named.
- `StoreRelocateError` is raised in `store/set_aside.py`.
- `backup_store` is used by `hub/backups.py`.
- The `Store.open` rule test exists at `tests/test_store_opened_only_by_state_move.py`.
- `test_contract_docs.py:215-216` pins the two strings D5 removes.

### Run Digest

- Response length: 18742 chars
- Response is newline-free: no
- Tool calls made: 60
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: backend default
- Turns: 61
- Tokens — prompt / cached / cache write / completion / reasoning: 2544042 / 2442576 / 101402 / 23998 / not computed
- Duration: 293.5 s
- Cost: $1.78 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 16
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 16
- Finding-shaped matches — surviving validation: 16
