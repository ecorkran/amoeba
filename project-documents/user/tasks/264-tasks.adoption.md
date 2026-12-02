---
docType: tasks
slice: adoption
project: amoeba
lld: user/slices/264-slice.adoption.md
dependencies:
- 260-slice.hub-and-door
- 261-slice.members-by-name
- 262-slice.local-work-through-the-hub
- 263-slice.sessions-across-machines
projectState: Slices 260 to 263, 268 and 269 are complete and merged on main. Package
  version 0.2.17, store schema 14 (migrations 001 to 014), DOOR_VERSION 5, 20 store
  tables. Checked at breakdown, 20261201.
dateCreated: 20261201
dateUpdated: 20261202
status: complete
turns: 63
promptTokens: 7477166
cachedTokens: 7275984
cacheWriteTokens: 201064
completionTokens: 52623
durationSeconds: 549.8
costUsd: 4.116964
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 4.116964200000001
    completionTokens: 52623
---

# Tasks: Adoption

## Context Summary

- Working on slice 264 (design: `user/slices/264-slice.adoption.md`; decisions D1 to D8 are cited by number, success criteria by their opening words). `amoeba adopt <line>` copies the laptop's store and `config.yaml` to an empty hub and joins the machine. The handed-over store stays at its path with the closed mark (reason `handed_over`), and `amoeba leave` is the undo. `amoeba hub empty` empties a hub so a cut-off adoption can be run again. The stand-in hook reads standing answers through `wiring.invoke`. Next slice: 265 (hub basics), which names `adopt` and `hub empty` on its set-up page.
- Paths: no prefix means under `src/amoeba/`. `tests/`, `docs/` are from the repo root; `user/` means `project-documents/user/`.
- **Existing names this file uses, checked at breakdown:** `store/migrations.py::EXPECTED_SCHEMA_VERSION` (14), `store/store.py` (`Store.write`, `call_scope`, `_refuse_if_closed`, `BUSY_TIMEOUT_SECONDS`), `store/sql_machines.py` (`SELECT_CLOSED_MARK`, `REPLACE_CLOSED_MARK`, `DELETE_CLOSED_MARK`), `store/machines.py` (`write_closed_mark`, `LOCAL_MACHINE_NAME`, `machine_for_token`, `hash_token`), `store/set_aside.py` (`_write_mark`, `_mark_of`, `_clear_mark`, `put_back`, `set_aside_stores`), `store/relocate.py` (`_open_read_only`, `backup_store`, `SIDECAR_SUFFIXES`), `store/vocabulary.py`, `operations/state_move.py` (`open_state_store`, `refuse_joined_or_hub_home`), `config/home.py` (`StateLayout`, `layout_under`), `config/user_config.py` (`load_user_config`, `user_config_from_text`), `wire/protocol.py` (`RefusalCode`, `REFUSAL_STATUS`, `HELLO_CALL`, `CALL_PATH_PREFIX`), `wire/times.py` (`DoorTimes`), `wire/atomic_file.py::write_through_rename`, `hub/calls.py` (`handle_call`, `_check_without_store`, `_operation_reply`, `_CALL_ORDER`), `hub/call_work.py::call_result`, `hub/call_refusals.py::Refuser`, `hub/app.py::create_app`, `hub/start.py::prepare_start`, `hub/admin.py` (`backup`, `AdminRejection`), `hub/store_open.py`, `cli/hub_commands.py` (`run_hub`, `run_serve`, `hub_config_loader`), `client/join.py::join` (its `between` runs after `hello` and before the client file), `client/call.py::call`, `wiring_door.py` (`leave`, `LeaveReport`), `cli/join_command.py::_left_lines`, `cli/wake_command.py::CLI_ONLY_COMMANDS`, `cli/stand_in_command.py::gather_standing`, `operations/list_view.py::ListSubject.STANDING`, `tests/hub/in_process_hub.py`, `tests/hub/call_support.py` (`HubRig`, `build_rig`), `tests/hub_fixture.py`, `tests/load/lock_probe.py::write_lock_is_held`, `tests/load/door_load_support.py::MAX_TICK_SECONDS` (2.0).
- **Where the design and the code differ, found at breakdown** (small conflicts under the Amoeba Design Rules; 0.1 updates the design text):
  - `store/vocabulary.py` already has `ClosedReason` (a question's). The mark's enum is `ClosedMarkReason`.
  - A store set aside by an older release has `closed_mark` without `reason`, and `_mark_of` reads it on a read-only connection with no migration. So `SELECT_CLOSED_MARK` keeps its two columns, and a new `SELECT_CLOSED_MARK_REASON` is read only by `Store._refuse_if_closed`, which runs on a migrated store.
  - `hub/serve.py` holds no layout. The start's clean-up (a `loading` mark, a left-over upload) goes in `hub/start.py::prepare_start`, after step 7.
  - `adopt_begin` must write the hub's `config.yaml`, and `handle_call` knows no path. `handle_call` gains a required `adoption: AdoptionPaths` keyword (config path, upload path, store path; built from the layout by `adoption_paths`), and passes it on to `call_result`. `create_app` gains the upload route handler.
  - `client.join.join` needs no change: `adopt`'s steps run as its `between`, and they make their calls with a probe client file, as `join` makes its `hello` call.
  - `gather_standing` takes the hook's `cwd`, because `list` needs a directory.
  - The starter config is at `src/amoeba/config/starter_config.yaml`.
  - D8 names `LoadHooks` with one seam. 3.1 adds `before_copy` (between steps 5 and 6, so a writer can wait on the copy) and `before_reply` (so a test can lose the upload's reply after the load). 3.5 adds `UploadHooks.after_chunk`, so a test can make the hub read slowly.
  - Only write transactions check the closed mark, and `Store.read()` does not. So after a cut past the mark, every **write** on the laptop names the hub, while a read (`list`, the stand-in hook) still shows the store as it was handed over. The design's "every command" (D1's cut-off table, the walkthrough) becomes "every write".
  - A retry of the upload must not be refused by its own first attempt. So the route waits for an upload in progress, up to `upload_seconds`, instead of refusing it at once, and once it holds the flag it checks the repeat from the `HEADER_STORE_SHA256` value, before reading the body (D2's case table, D3 step 2). It refuses as `hub_error` only when the wait runs out.
  - `adopt` reads the local `config.yaml` before `join`'s `hello`, so a missing or bad config stops it before the hub is called (Data Flow steps 2 and 3 swap).
  - `wiring.invoke` gains a `door_times` keyword, which it passes to `client.call`. The stand-in hook passes `TICK_TIMES` (one attempt, at most `TICK_BOUND_SECONDS`), so a dead hub cannot push the hook past its 120-second limit (D7).
  - Two design statements are wrong. The walkthrough says a `cf` failure exits "before anything is sent", but by then `adopt_begin` has written the hub's config. The State Management row says a failed `adopt` leaves a saved certificate, but `join` removes it on any failure, so only a killed `adopt` leaves one.
- **New modules:** `store/schema/015_adoption.sql`, `store/adoption.py`, `hub/adoption.py` (`adopt_begin`, `AdoptionPaths`, start clean-up), `hub/adoption_load.py` (the load, D3: added by this breakdown to keep `hub/adoption.py` under 300 lines), `hub/upload.py`, `client/adopt.py`, `operations/adopt_local.py`, `wiring_adopt.py`, `cli/adopt_command.py`. **New tests:** `tests/store/schema_14.py`, `tests/store/test_migration_015.py`, `tests/store/test_store_tables.py`, `tests/hub/upload_support.py`, `tests/hub/test_adopt_begin.py`, `tests/hub/test_adoption_load.py`, `tests/hub/test_adopt_upload.py`, `tests/load/test_adopt_upload_load.py`, `tests/hub/test_hub_empty.py`, `tests/client/test_adopt_client.py`, `tests/laptop_home.py`, `tests/hub/test_adopt.py`, `tests/hub/test_adopt_cut_off.py`.
- `calls.py` is 385 lines and `wire/protocol.py` 358. Each gets names and call sites only; new logic goes into the new modules.
- Closed values are defined once and imported: `STORE_TABLES` and the record-table names in `store.adoption`; `ClosedMarkReason` in `store.vocabulary`; `ADOPT_BEGIN_CALL`, `ADOPT_UPLOAD_PATH`, `HEADER_STORE_SHA256`, `HEADER_ROW_COUNTS`, the three refusal codes and the `AdoptConfig` values (`written`, `same`, `replaced`) in `wire.protocol`; `UploadTimes`, `ADOPT_UPLOAD_SECONDS` (120) and `UPLOAD_IDLE_SECONDS` (30) in `wire.times`; the two file names in `config.home`; `AdoptRejectCode` in `operations.adopt_local`, whose two hub values are taken from `RefusalCode`.
- SQL (Design Rules): values bind with `?`. An f-string builds SQL only from module-level constants, such as `STORE_TABLES`. No table name read from `sqlite_master` or from a request goes into SQL.
- Checks, from the repo root: `uv run ruff format --check .`, `uv run ruff check .`, `uv run pyright`, `uv run pytest -q`. "Checks pass" means all four pass, with no failure beyond the baseline noted in 0.2.
- Tests use the autouse `AMOEBA_HOME` fixture, `tests/store/seed.py`, `tests/store_open.py`, `tests/cf_stub.py`, `tests/fault_injection.py`, `tests/hub/in_process_hub.py` and `tests/hub/call_support.py`. Destructive SQL (`hub empty`, the load) runs only on stores a test made.
- **Existing tests: a rule, not a list.** The task that makes a change also updates, mechanically, every test that builds a changed type, calls a changed signature, patches a moved name, or pins a set, count or text the change alters (table sets, the contract's table count, the closed mark's text, `write_closed_mark`'s new parameter, `handle_call`'s and `create_app`'s new parameters, `gather_standing`'s argument). Note under that task the modules it touched. A test changes what it asserts only where a decision reverses the behavior it pins: D4 (the mark's text for each reason, `leave`'s output line) and D7 (where the stand-in hook reads). Note each such test under its task. Every other existing test of `join`, `join --set-aside-local` and `leave` passes with its assertions unchanged.
- `tests/test_contract_docs.py` requires every table and column in `docs/store-contract.md`, so the task that adds one adds its entry there. 8.1 writes the prose.
- Production state: no task writes the live store or config. Migration 015 reaches the live store with the next release.
- Work on branch `264-slice.adoption` (0.2). Commit only at `**Commit**:` markers. Update this file through the `task-checker` agent. Do not merge or push.

## 0. Setup (effort 1)

- [x] **0.1 Target, prerequisites and design text**
  - [x] Read `cf config get git.integration_branch`; the target is its value, or `main` if empty. `git checkout {target}`. The design and this task file are committed there, with no other uncommitted change
  - [x] Confirm the prerequisites: `store/schema/014_sessions_across_machines.sql` exists, `EXPECTED_SCHEMA_VERSION` is 14, `DOOR_VERSION` is 5, and `grep -rn` finds each name in the Context Summary's list
  - [x] Update the design text for each difference listed in the Context Summary, in the section it names (D1 to D8, Component Structure, Data Flow, State Management, the Operator Walkthrough, Success Criteria). Note each section touched under this task
  - [x] Success: the target is checked out and clean; the design names what this file builds
  - Note: design sections updated in `user/slices/264-slice.adoption.md`: Component Structure, Data Flow, State Management, D1, D2, D3, D6, D7, D8, Operator Walkthrough, Success Criteria. The branch was at main's head (`20ff2087`) and clean when 0.1 was verified. The design edits and the 1.x changes are uncommitted now and commit at the task markers.
  - If a prerequisite is missing, write `BLOCKED: <what is missing>` under this task and stop.
- [x] **0.2 Branch and baseline**
  - [x] `git checkout -b 264-slice.adoption {target}`; if it exists, `git checkout 264-slice.adoption`
  - [x] Run the checks once and list, by test name, any failure that is already there before this slice. Do not fix them
  - [x] Success: `git branch --show-current` prints the slice branch; the baseline is noted
  - Note: baseline before the slice: `ruff format`, `ruff check` and `pyright` clean; `pytest` 6249 passed, no failures.

## 1. Migration 015, the store tables and the mark's reason (D2, D4, D6; effort 3)

- [x] **1.1 `store/schema/015_adoption.sql` and the pins**
  - [x] Table `adoption`: `adoption_key INTEGER PRIMARY KEY CHECK (adoption_key = 1)` (at most one row, as `closed_mark`), `loaded_sha256 TEXT NOT NULL`, `loaded_at TEXT NOT NULL`, `counts TEXT NOT NULL` (JSON)
  - [x] `ALTER TABLE closed_mark ADD COLUMN reason TEXT CHECK (reason IS NULL OR reason IN ('handed_over', 'loading'))`
  - [x] `store/vocabulary.py`: `ClosedMarkReason(StrEnum)`, `HANDED_OVER` and `LOADING`. Add `"closed_mark.reason": ClosedMarkReason` to `ENUM_FOR_COLUMN` in `tests/store/test_vocabulary_pinning.py`
  - [x] `EXPECTED_SCHEMA_VERSION` becomes 15
  - [x] `tests/hub/test_set_aside.py` (about line 368) inserts into `closed_mark` by position (`INSERT INTO closed_mark VALUES (1, 'other:1', ?)`), which fails once the table has four columns. Give it the column list `(mark_key, hub_address, closed_at)`. `tests/store/test_migration_011.py` stops at schema 11 and needs no change
  - [x] Pins, updated mechanically: `TABLES` in `tests/store/test_schema.py` gains `adoption`; the table count in `tests/test_contract_docs.py` goes from 20 to 21; `COLUMN_REASONS` in `tests/store/test_schema_holds_no_mirrored_state.py` gets the four `adoption` columns and `closed_mark.reason`, under the reason `closed_mark`'s columns have (ownership)
  - [x] `docs/store-contract.md`: migration 015 in the Migrations list, with `EXPECTED_SCHEMA_VERSION` (15); a `### adoption (migration 015, slice 264)` table entry; `closed_mark.reason`, saying that null is read as `handed_over`; the new columns in "Why each column exists"
  - Note: small conflict, resolved under the Design Rules. `_documented` in `tests/store/test_schema_holds_no_mirrored_state.py` had a regex that rejected digits, so it failed on the `loaded_sha256` column. The regex now allows digits in a column name. `tests/store/schema_11.py`'s `TABLES` gained `adoption`. `tests/hub/test_set_aside.py` got the column list above.
- [x] **1.2 The mark's reason and texts** (D4, D6)
  - [x] `REPLACE_CLOSED_MARK` takes the reason as a third parameter. `write_closed_mark(transaction, hub_address, now, reason: ClosedMarkReason)` and `set_aside._write_mark` take it, with no default. `set_aside` passes `HANDED_OVER`. Update every caller and test (`tests/store/test_closed_mark.py` holds the test callers)
  - [x] `SELECT_CLOSED_MARK` keeps `hub_address, closed_at`, so `_mark_of` still reads a store from before 015. Add `SELECT_CLOSED_MARK_REASON` (address and reason) for `Store._refuse_if_closed`
  - [x] `_refuse_if_closed` raises `LocalStoreClosedError` with one text for each reason. A null reason is `HANDED_OVER`. `HANDED_OVER` names the hub, says `amoeba leave` puts the machine back on this store, and says `amoeba join <line> --set-aside-local` finishes joining. `LOADING` says an adoption is loading into this hub and to run the command again
  - [x] Rename `relocate._open_read_only` to `open_read_only` and update its callers. `_mark_of` uses it in place of its own connect
  - [x] Add `DELETE_MARK_WITH_REASON` (`DELETE FROM closed_mark WHERE reason = ?`) to `sql_machines.py`, and `clear_loading_mark(path)` in `set_aside.py`, which binds `ClosedMarkReason.LOADING` in one transaction on a plain connection, as `_clear_mark` does. 3.1 and 3.2 use it
  - [x] `config/home.py`: `ADOPTION_COPY_FILE_NAME` (`adoption-copy.sqlite3`) and `ADOPTION_UPLOAD_FILE_NAME` (`adoption-upload.sqlite3`). `StateLayout` gains `adoption_copy` and `adoption_upload` under the state home, built in `layout_under`
  - [x] Pull the `HubHomeError` raise out of `refuse_joined_or_hub_home` into `refuse_hub_home(layout)` in `operations/state_move.py`, which `refuse_joined_or_hub_home` calls. 6.2 calls it on its own (D1 row 1 comes before row 2)
  - Note: modules touched: `store/sql_machines.py`, `store/machines.py`, `store/store.py`, `store/set_aside.py`, `store/relocate.py`, `config/home.py`, `operations/state_move.py`.
- [x] **1.3 `store/adoption.py`** (D2, D5)
  - [x] `TableKind(StrEnum)`: `RECORD`, `HUB_KEPT`, `HUB_EMPTIED`, `FIXED_ROW`. `STORE_TABLES: Final`: a module-level tuple of `(name, kind)` for every table in D2's table, 21 in all. `RECORD_TABLES` and `EMPTIED_TABLES` (record tables plus `sessions`, `call_results`, `adoption`) are derived from it
  - [x] Module-level statements built from those constants only: a `SELECT COUNT(*)` for each record table, and a `DELETE` for each emptied table
  - [x] `record_counts(transaction) -> dict[str, int]` (every record table, in `STORE_TABLES` order); `non_empty(counts) -> dict[str, int]` (only the tables that have rows); `empty_records(transaction) -> dict[str, int]`. The last runs `PRAGMA defer_foreign_keys = ON`, then every emptied table's `DELETE`, and returns the record tables' counts it deleted. The caller's write transaction holds the lock
  - [x] The `adoption` row: `read_adoption(transaction) -> AdoptionRow | None` (SHA-256, time, counts) and the insert statement, which the load runs on a plain connection
  - [x] `holds_other_machines(transaction) -> bool`: whether the store holds a machine other than `LOCAL_MACHINE_NAME` (6.2)
- [x] **1.4 Store tests**
  - [x] `tests/store/schema_14.py` (modeled on `schema_13.py`) and `tests/store/test_migration_015.py`: a schema-14 store migrates and its row counts are unchanged; the `adoption` table is empty; a second `adoption` row is refused; `closed_mark.reason` exists; a mark written before the migration reads as `handed_over`
  - [x] Review fix (20261202, CONCERNS): migration 015 sets an older mark's reason to `handed_over` (`UPDATE closed_mark SET reason = 'handed_over'`), so the reason is never null in a migrated store; `Store._refuse_if_closed` refuses a null as `StoreError` (damage) instead of reading it as `handed_over`. `test_migration_015.py` asserts the set value and the refusal of a null; the null-reads-as-handed-over test in `test_closed_mark.py` is removed; `docs/store-contract.md` and design D6 say so. A `loading` mark's `hub_address` holds the hub's store path (documented in `docs/store-contract.md` and the design's 260 table)
  - [x] `tests/store/test_store_tables.py`: the names in `STORE_TABLES` equal the tables of a freshly migrated store (read from `sqlite_master` in the test only, leaving out names that start with `sqlite_`, as `tests/store/test_schema.py` does); `record_counts` is right on a seeded store; a `sessions` row alone gives `non_empty` nothing; `empty_records` on a fully seeded store (every record table, `sessions`, `call_results`, `adoption`) commits, empties exactly the emptied tables, keeps `machines`, `machine_runs`, `owners` and `schema_meta`, and leaves `PRAGMA foreign_key_check` clean
  - [x] Mark texts: a write on a marked store fails with `LocalStoreClosedError`, with the `handed_over` text naming the hub and both commands, and with the `loading` text for `LOADING`. A store set aside by `set_aside` reads as `handed_over`. `_mark_of` reads a schema-14 store's mark
  - [x] Note under this task each existing test whose asserted mark text changed (D4)
  - [x] Success: checks pass
  - Note: no existing test's asserted mark text changed. `test_the_message_names_both_ways_out` still passes; only the call arguments changed. Checks: `ruff format`, `ruff check` and `pyright` clean; full `pytest` 6275 passed, plus the one `schema_11` pin fixed afterwards and verified.

**Commit**: `feat: add migration 015, the store table list and the closed mark's reason`

## 2. The wire names and `adopt_begin` (D2; effort 3)

- [x] **2.1 Wire names**
  - [x] `wire/protocol.py`: `ADOPT_BEGIN_CALL` (`adopt_begin`); `ADOPT_UPLOAD_PATH` (`/adopt/store`); `HEADER_STORE_SHA256` (`Amoeba-Store-Sha256`) and `HEADER_ROW_COUNTS` (`Amoeba-Row-Counts`); `RefusalCode` gains `HUB_NOT_EMPTY` and `SCHEMA_DIFFERS` (409) and `COPY_DAMAGED` (422) in `REFUSAL_STATUS`; `AdoptConfig(StrEnum)` (`written`, `same`, `replaced`); the reply keys and the outcome values `ready` and `loaded`
  - [x] `wire/times.py`: `ADOPT_UPLOAD_SECONDS` (120.0), `UPLOAD_IDLE_SECONDS` (30.0), and a frozen `UploadTimes` dataclass (`upload_seconds`, `idle_seconds`, `chunk_bytes`) whose defaults are the constants. The chunk size is a module constant too. They stay out of the pinned tuple in `tests/wire/test_times.py`, whose test stays as it is
  - [x] Update any test that pins the set of `RefusalCode` values or `REFUSAL_STATUS` (`tests/wire/test_protocol.py`)
- [x] **2.2 `hub/adoption.py`: `adopt_begin`**
  - [x] `AdoptionPaths` (frozen: `config_path`, `upload_path`, `store_path`) and `adoption_paths(layout)`. The config path is the one `cli/hub_commands.py::hub_config_loader` reads (`layout.hub_file.with_name(CONFIG_FILE_NAME)`). Move that rule into `adoption_paths`, and have the loader use it, so the path is defined once
  - [x] `adopt_begin(transaction, document, paths) -> dict`. The document is a Pydantic model that forbids other fields: `schema_version: int`, `config: str`
    1. Counts from `record_counts`. Any row gives `CallRefused(HUB_NOT_EMPTY)`, naming every table with rows and its count, and both ways on (D1): `amoeba join <line> --set-aside-local`, or `amoeba hub empty --yes` on the hub machine and then the same `adopt`
    2. A `schema_version` that is not `EXPECTED_SCHEMA_VERSION` gives `CallRefused(SCHEMA_DIFFERS)`, with both versions and which side to upgrade
    3. `user_config_from_text(paths.config_path, config)`. A failure gives `CallRefused(HUB_ERROR)` with the loader's message
    4. Compare with the file that is there, then `write_through_rename(path, text.encode("utf-8"), PRIVATE_FILE_MODE)`. Answer `ready` with `config` set to `written`, `same` or `replaced`. On `same`, nothing is written. An `OSError` gives `HUB_ERROR`, naming the path
  - [x] `hub/calls.py`: `_check_without_store` admits `ADOPT_BEGIN_CALL` beside `HELLO_CALL`. `handle_call` takes `adoption: AdoptionPaths` and passes it through `_serve` and `_operation_reply` to `call_result`, which sends `ADOPT_BEGIN_CALL` to `adopt_begin`. `_needs_config` and `_writes` are already false for it, so no result is kept and no config is loaded first. It runs in the call scope, so a `loading` mark refuses it with no check of its own
  - [x] Pass `adoption_paths(layout)` from `run_serve`, `HubRig.call` and `InProcessHub.start`. Update mechanically the other tests that call `handle_call` (`tests/hub/test_handle_call.py`)
- [x] **2.3 `adopt_begin` tests** (`tests/hub/test_adopt_begin.py`, on `HubRig`, with the seeded programs deleted first so the hub is empty, or a rig variant that seeds none)
  - [x] No `config.yaml` gives `written`, and the file holds the text with mode `0600`. The same call again gives `same`. A different valid text gives `replaced`
  - [x] A hub with one member is refused as `hub_not_empty`. The message names `members` with its count and both commands, and no file is written. A `sessions` row of `beta` alone does not make the hub non-empty
  - [x] A wrong schema version gives `schema_differs`, with both numbers. A config that does not load gives `hub_error`, with the loader's text. An unwritable config directory gives `hub_error`, naming the path. A document with an extra field gives `malformed_call`
  - [x] With a `loading` mark set by hand, the call is refused as `hub_error` with the loading text. `call_results` stays empty after every case
  - [x] Success: checks pass; note the modules updated for `handle_call`'s parameter
  - Note: `build_rig(root, seeded=False)` is the new `seeded` keyword (default True). A `sessions` row cannot exist without a member (foreign key), so the "`sessions` alone" test uses a `machine_runs` row and the two invited machines instead. The hub's non-emptiness is by record tables only, and `sessions` is not among them. Modules updated for `handle_call`'s parameter: `hub/calls.py`, `hub/call_work.py`, `cli/hub_commands.py`, `tests/hub/call_support.py`, `tests/hub/in_process_hub.py`, `tests/hub/test_handle_call.py`. Checks: `ruff format`, `ruff check` and `pyright` clean; full `pytest` 6287 passed.

**Commit**: `feat: add the adopt_begin call`

## 3. The load and the upload route (D2, D3; effort 5)

- [x] **3.1 `hub/adoption_load.py`: the load** (D3 steps 2 to 7)
  - [x] `LoadHooks` (frozen): `after_loading_mark`, `before_copy` and `before_reply`. Production passes none
  - [x] `load(paths, open_store, clock, machine, sha256, counts, hooks)`: the upload file at `paths.upload_path` has been received and its SHA-256 checked. The route (3.7) calls it in a worker thread
  - [x] Step 2: when `read_adoption` holds this SHA-256, answer `loaded` with the stored counts and load nothing. Step 3: in one `store.write()`, refuse unless `record_counts` is all zero (`hub_not_empty`), read every machine (name, token hash, the version and time columns), and set the mark with reason `LOADING`; commit
  - [x] Step 4, in one transaction on a plain connection to the upload file: delete every row of `sessions`, `machine_runs` and `call_results`; rename the `local` machine to the calling machine's name and set its token hash to the hub's; insert each other hub machine with a new id, the copy's owner and its other columns; insert the `adoption` row (SHA-256, the clock's time, the counts JSON)
  - [x] Step 5: `record_counts` on the upload must equal the given counts, or `copy_damaged`. `before_copy`. Step 6: open the hub store with `mode=rw` (never created) and copy the upload into it with the backup call in one step. Step 7: `before_reply`, then answer `loaded` with the counts. In a `finally`, if step 6 was not reached, `clear_loading_mark(store_path)`
  - [x] Every statement comes from `store.adoption` or `store/sql_machines.py` constants. Under 300 lines
- [x] **3.2 The start's clean-up** (D3)
  - [x] `hub/adoption.py::clear_after_crash(layout)`: delete `adoption_upload` and its side files, and `clear_loading_mark` on the store. `prepare_start` calls it after `_open_store` (step 7), so it runs on a migrated store
- [x] **3.3 Load tests** (`tests/hub/test_adoption_load.py`, calling `load` directly on a `HubRig` store, with an upload file made from a seeded laptop store)
  - [x] Counts equal. `local` now has the calling machine's name and its token works. `beta` keeps its token and can call. No `sessions`, `machine_runs` or `call_results` row from the copy is there. The `adoption` row holds the SHA-256
  - [x] At `before_copy`, start a writer (its own connection with a long busy timeout) and a reader that has begun a transaction. The writer waits and then sees the new rows. The reader keeps its old view until its transaction ends. The `AUTOINCREMENT` counters came with the copy
  - [x] The same file again answers `loaded` and loads nothing (the `adoption` row's time is unchanged). Counts off by one give `copy_damaged`, and the hub store is as it was, with no mark
  - [x] During `after_loading_mark`: a `beta` call (`HubRig.call`) is refused as `hub_error` and nothing of it is stored; `admin.rm_machine` raises `LocalStoreClosedError` with the loading text. After the load, both work
  - [x] A loading mark and an upload file left behind: `prepare_start` clears the mark and deletes the file
  - [x] Success: checks pass
  - [x] Review fix F001/F009: the calling machine removed from the hub during the upload is refused as `hub_error` with no `loading` mark left and the hub taking writes; a store path with characters a URI escapes (`#`, `?`, `%20`, a space) is loaded
  - Note: the load's SQL constants (machine read, copy runtime deletes, rename of `local`, insert of other hub machines) are in `store/adoption.py`; `hub/adoption.py::not_empty_message` is now public (the load reuses it) and `delete_upload` is shared with the route (3.7). The writer/reader test checks atomic landing (a watcher thread sees 0 or all N rows, never between; a reader keeps its old view) instead of forcing a writer to arrive mid-copy, which cannot be timed. `load` does not delete the upload; the route's finally does (3.7). Also tested: a non-store file, a failed copy step, a lost reply, another copy on a loaded hub (`hub_not_empty`).

**Commit**: `feat: add the adoption load`

- [x] **3.4 `tests/hub/upload_support.py`** (test infrastructure for 3.6 and 3.8)
  - [x] A raw sender over the pinned TLS context (`http.client`, `putrequest` and `send`) that can send the whole body, stop partway and close, stall, or set any header. The route tests need cases the real client never makes
  Note: `RawUpload` takes the full header dict (a test deletes a key to leave it out, or passes `sha256=`/`length=` to `upload_headers` to send a wrong one). It has no test of its own; 3.6 and 3.8 exercise it against the route.

**Commit**: `test: add the raw upload sender`

- [x] **3.5 `hub/upload.py`: the route, up to the body** (D2's case table)
  - [x] `UploadHandler`: holds the `AdoptionPaths`, the store opener, the clock, `UploadTimes`, `LoadHooks`, `UploadHooks` and a `threading.Lock` that is the "upload in progress" flag. `UploadHooks` (frozen) has one seam, `after_chunk`, which tests use to make the hub read slowly. `create_app` gains `upload: UploadHandler` and registers `POST ADOPT_UPLOAD_PATH` beside the call route. Pass the handler from `run_serve` and `InProcessHub.start`. `InProcessHub` takes `load_hooks`, `upload_hooks` and `upload_times`
  - [x] Every reply is the call door's envelope (`done_reply`, or a refusal through `Refuser`, so each refusal is one hub log line) and carries `Amoeba-Door-Version`, so the client reads it with `parse_reply`
  - [x] In order, before any body byte is read: `Content-Length`, `Authorization`, `HEADER_STORE_SHA256` and `HEADER_ROW_COUNTS` are all present, or `malformed_call`. The counts header must parse as a JSON object whose keys are exactly `RECORD_TABLES` and whose values are non-negative integers, or `malformed_call`. The token is checked against the store in a worker thread (`machine_for_token`), or `bad_token`
  - [x] Take the flag in a worker thread, waiting up to `upload_seconds`. If the wait runs out, refuse with `hub_error`, saying an adoption is loading. Once it holds the flag, the route answers `loaded` with the stored counts, without reading the body, when the `adoption` row holds the header's SHA-256
- [x] **3.6 Tests, up to the body** (`tests/hub/test_adopt_upload.py`)
  - [x] No `Content-Length`, or a missing header, gives `malformed_call`. A counts header with an unknown table, or one table missing, gives `malformed_call`. A bad token is refused before the body is read (the sender sends headers only). Each refusal is a hub log line
  - [x] A second upload of the same file, sent while the first is held at `LoadHooks.after_loading_mark`, waits. Then it answers `loaded`, and the load ran once. A second upload that is still waiting when a short `upload_seconds` runs out gets `hub_error`
- [x] **3.7 `hub/upload.py`: the body and the load**
  - [x] The body is read with `request.stream()`, and each chunk is written and hashed in `anyio.to_thread.run_sync`. Each wait for a chunk is under `anyio.fail_after(idle_seconds)`. If it is idle too long, or the stream ends short of `Content-Length`, the partial file and its side files are deleted, one log line is written, and the connection is closed with no reply. The file is created with mode `0600`. An `OSError` gives `hub_error` with its message and the path, after the file is deleted
  - [x] Receiving the body never holds `calls._CALL_ORDER` or a store lock. The flag is released, and the upload deleted, in a `finally`
  - [x] A SHA-256 that is not the header's gives `copy_damaged`. Otherwise `load` (3.1) runs in a worker thread with the calling machine's name, and its result is the reply
- [x] **3.8 Tests, the body** (`tests/hub/test_adopt_upload.py`)
  - [x] A good upload loads, and the counts on the hub equal the copy's. A body cut partway, and a stall past a short `idle_seconds`, each leave no file in the hub state directory and the store as it was. A write that raises `OSError(errno.ENOSPC)` (patched) gives `hub_error` with the path, and the store is as it was. A wrong SHA-256 gives `copy_damaged`
  - [x] Review fixes F002/F003: in `tests/hub/test_adopt_upload_limits.py`: a declared length over `UploadTimes.max_bytes` (`ADOPT_MAX_BYTES`, 1 GiB) is refused as `malformed_call` before the body with no file; a body that trickles past `upload_seconds` is stopped and its file deleted; the flag is released when deleting the upload raises (the next upload is not refused as still loading)
- [x] **3.9 Load test** (`tests/load/test_adopt_upload_load.py`)
  - [x] Review fix (20261202, CONCERNS): a fault inside the load is a `hub_fault` reply with the traceback in the hub log (`_load` logs through `Refuser.for_exception`); test in `tests/hub/test_adopt_upload_limits.py`
  - [x] While a raw upload trickles bytes slowly, a session ticks every 0.5 s. Every tick is answered within `MAX_TICK_SECONDS`
  - [x] Success: checks pass, `tests/load/test_door_load.py` included, unchanged

  Note: small decisions under the Design Rules. (1) `hub/upload_headers.py` is new (header checks), to keep `upload.py` near 300 lines (272). (2) A stopped upload (idle too long, or the stream short) answers an empty-body 408 with `Connection: close`, because ASGI cannot close a connection with nothing sent; it is not the door's envelope, so the client reads it as no reply (260 D6). The design's D2 table now says so. (3) A client that closes its TLS socket with no close-notify is seen only when the idle time runs out, so the cut-body test shortens `idle_seconds`. (4) Made public for the route: `hub/app.py` `declared_length`, `peer_of`, `response_of`; `hub/calls.py` `header_of`, `token_hash_of`, `BAD_TOKEN_MESSAGE`; `adoption_load.repeated_answer`. (5) `create_app` wraps the handler in a function, since Starlette treats a callable object as an ASGI app. (6) `tests/hub/test_door_operations.py` pin renamed `test_only_the_hub_call_handlers_catch_call_refused`: it now lists `hub/calls.py` and `hub/upload.py`. (7) The SHA-256 header must be 64 lowercase hex digits (`malformed_call` otherwise), since the hub stores it.

**Commit**: `feat: add the adoption upload route`

## 4. `amoeba hub empty` (D5; effort 2)

- [x] **4.1 The command**
  - [x] `hub/admin.py::empty(layout, now, *, confirmed: bool) -> Emptied` (`emptied`, `backup`, `counts`). Without `confirmed`, it reads `record_counts` and `non_empty` and changes nothing. With it, it runs `admin.backup(layout, now)` first, then `empty_records` in one `store.write()`
  - [x] `cli/hub_commands.py`: an `empty` action with `--yes` and `-j`. With no flag, print each table that has rows and its count, then a line saying to add `--yes`; exit 1. With `--yes`, print the backup path and the counts deleted; exit 0. The JSON is `{"emptied", "backup", "counts"}`. A `loading` mark makes the write raise `LocalStoreClosedError`, which is exit 3 through the existing boundary
- [x] **4.2 Tests** (`tests/hub/test_hub_empty.py`, on a fixture hub)
  - [x] With no flag: nothing changes, the counts print, exit 1. With `--yes`: a backup path prints; every record table, `sessions`, `call_results` and `adoption` is empty; the machines and their tokens still work (a `beta` call succeeds). Starting once with `--from-backup <path>` brings the records back
  - [x] Refused with exit 3 while a `loading` mark is set
  - [x] AST test: no `execute` call in `store/adoption.py`, `hub/adoption.py`, `hub/adoption_load.py` or `hub/admin.py` has a first argument built at run time. It must be a module-level constant name, a subscript of one, or a string literal (use `tests/ast_strings.py` if it fits)
  - [x] Success: checks pass
  - [x] Review fix F005: the backup is taken while the write lock is held (a probe connection with no wait sees the lock inside `take_backup`)
  - Note: `hub empty` without `--yes` on a hub with no records prints that it holds none and still exits 1 (the design says no flag exits 1). `admin.empty(confirmed=True)` takes the backup before it writes, so a run refused by a `loading` mark leaves a backup behind; harmless, the hub's own timed backups are bounded by `backups_kept`.
  - Note: dead end found and fixed in the design (D5, Operator walkthrough, Verification): a restore refuses a state directory that holds a working hub, so the undo is: stop the hub, move `amoeba.sqlite3` out of the state directory, then start once with `--from-backup <path>`. The restore test does that.
  - Note: `tests/cli/test_help_format.py::test_hub_help_lists_the_hubs_commands` now lists `empty` after `backup`.
  - Note: the AST test is `tests/hub/test_hub_empty.py::test_no_execute_takes_sql_built_at_run_time`; it accepts a string literal, a module-level name, a subscript or attribute of one, or a loop variable over module-level constants only.

**Commit**: `feat: add amoeba hub empty`

## 5. The client's upload (D2; effort 3)

- [x] **5.1 `client/adopt.py`**
  - [x] Factor out of `client/call.py::call` the handling of one reply (the door-version check, a refusal raising `HubRefusedError`, a certificate error never retried) into a function that both `call` and the upload use. `call`'s behavior is unchanged
  - [x] `upload(client_file, cert_path, copy_path, sha256, counts, door_times, upload_times) -> dict`: send the same `Authorization`, door-version and client-version headers as `call`, plus the two adoption headers, and stream the file in `chunk_bytes`. Before each chunk, and before reading the reply, set the socket timeout to what is left of `upload_seconds` since the attempt's first byte. When none is left, end the attempt. When a send fails, read the reply before counting the attempt as unanswered, because the hub may have refused before reading the body and closed the connection. A reply that parses is handled as any reply. Retry as `call` does, within `door_times.retry_seconds`
  - [x] When the attempts run out, raise `HubUnreachableError`, naming the address, the file's size and the time allowed, and the ways on: a faster connection, or `amoeba join <line> --set-aside-local`
- [x] **5.2 Tests** (`tests/client/test_adopt_client.py`, in-process hub)
  - [x] A good upload returns `loaded` with the counts. A reply lost through `LoadHooks.before_reply`, which drops the connection once, is retried: the second attempt answers `loaded` and the load ran once
  - [x] With `upload_seconds` set small and a hub that reads slowly, the attempt is stopped by the client, and the error names the size and the time allowed. A refusal (`copy_damaged`) raises `HubRefusedError` with its code. A bad token, with a file larger than the socket buffers (a few MB), raises `HubRefusedError` (`bad_token`) and not `HubUnreachableError`
  - [x] Every existing test of `client/call.py` passes unchanged
  - [x] Success: checks pass
  - [x] Review fix F008: a failed send on a connection with no socket (`after_failed_send`) is an unanswered attempt, `(None, None)`, not a crash
  - [x] Review fix (20261202, CONCERNS): `require_loaded` makes `upload` raise `HubRefusedError` (`hub_fault`) for a reply that does not say `loaded`, so the laptop is not marked on any other answer; tests: a reply of `{}` or `ready`, and a bare 408 found after a failed send is `(None, None)`
  - Note: `client/call.py` now exports `result_of_reply(client_file, reply, version_header)` (door-version check, refusal raised, result returned), plus `certificate_error` and `address_hint` (renamed from private names); `call` uses `result_of_reply`.
  - Note: added `UploadSourceError` to `client/errors.py` and `wiring.OPERATIONAL_ERRORS` (and its pin in `tests/test_wiring.py`) for a copy the client cannot read, so a local read failure is never mistaken for 'no reply' and retried. The client package imports nothing from `store`, so `AdoptStoreError` could not be used here.
  - Note: a `before_reply` hook that raises `Exception` is turned into a `hub_fault` reply by the route, so the lost-reply test uses `LostReply(BaseException)` / `LoseFirstReply` in `tests/hub/upload_support.py`; uvicorn answers a plain 500, which the client reads as no reply. Task 6.5's lost-reply tests reuse it.
  - Note: `upload` ends an attempt by the clock when `upload_seconds` is used up (a send that times out, or no time left before a chunk or before the reply is read); after a send fails with another OSError it reads the reply for `door_times.read_seconds` before counting the attempt as unanswered.
  - Note: review of 20261202 (FAIL): F001 fixed (`_calling` is resolved before the `loading` mark is written); F002 (flag acquired under a shield and released in its own `finally`); F003 (hub `ADOPT_MAX_BYTES` and a total `upload_seconds` deadline for the body, design D2 updated); F004 (`declare` returns a typed `HeaderRefusal`); F005 (backup inside the write transaction); F006 (documented: a lost reply is retried only while the retry time from the first attempt's start has not run out, design D2 updated); F007 (separate messages for an ended body and a closed connection); F013 (module docstring corrected); `_after_failed_send` made public as `after_failed_send` for its test. F010, F011, F012, F014, F015 are notes and need no change.

**Commit**: `feat: add the client's store upload`

## 6. `amoeba adopt` on the laptop (D1, Data Flow, D8; effort 5)

- [x] **6.1 `tests/laptop_home.py`** (test infrastructure)
  - [x] A fixture home that is not joined: a store with two members in a program, an open question and its answer, and a wake (seeded with `tests/store/seed.py`), a note (`store/notes.py::insert_note`), a request (`store/messages.py::insert_request`), two standing answers (`store/standing.py::give_standing`), and one row each in `sessions`, `machine_runs` and `call_results` for the `local` machine, so the load's deletes are seen. One member is left with no name so the opener calls `cf`, a `config.yaml` copied from `src/amoeba/config/starter_config.yaml`, no client file, and the `cf` stub on `PATH`. Helpers give each record table's count and the store path
  - [x] Success: a smoke test opens the home's store and reads the seeded counts
    - Note: the smoke test is `tests/test_laptop_home.py` (top level, beside `laptop_home.py`). It opens the store through the real opener `open_state_store`, which calls the stub once for the unnamed member.
    - Note: `make_laptop_home(tmp_path, monkeypatch)` builds on `store/seed_all.seed_every_table` (a row in every record table and in sessions, machine_runs and call_results), then adds a second standing answer, a note, deletes the `adoption` row (a laptop has none) and nulls one member's name. The `cf` stub is its own script in `<tmp>/laptop-bin/cf`: it answers `list projects --json` with that member's id and a name, and logs `held` or `free` (a second connection's `BEGIN IMMEDIATE` with no wait) with its arguments, for 6.4 and 6.6. `LaptopHome` has `counts()`, `cf_calls()` and `cf_calls_with_the_lock_held()`.

**Commit**: `test: add the laptop home fixture`

- [x] **6.2 `operations/adopt_local.py`** (the laptop's side; under 300 lines)
  - [x] `AdoptRejectCode(StrEnum)`: `already_joined`, `no_store`, `store_closed`, and `hub_not_empty` and `schema_differs` with their values taken from `RefusalCode`. `AdoptRejected(code, message)`
  - [x] `check_laptop(layout) -> AdoptRejected | None`, D1 rows 1 to 4 in order, writing nothing: `refuse_hub_home(layout)` raises `HubHomeError`; a client file gives `already_joined`, naming the hub from `read_client_address`; no store gives `no_store`, naming `amoeba join` (and naming the newest `set_aside_stores` file and `amoeba leave` when there is one); a mark (read by `closed_mark_address(path) -> str | None`, added to `store/set_aside.py` over `_mark_of`) gives `store_closed`, naming the hub and both commands
  - [x] `AdoptHooks` (frozen): `after_upload_reply`, `after_mark`. `hand_over(layout, hub_address, upload, now, hooks) -> HandOver` (counts and upload result), steps 5 to 8 of the Data Flow:
    1. `layout.store_path.exists()`, then `open_state_store(layout)`. A store holding a machine other than `local` (`holds_other_machines`, 1.3) raises `AdoptStoreError` (added to `store/errors.py` as a `StoreError`, so it is in `OPERATION_ERRORS` and exits 3), saying the store already holds other machines and cannot be adopted
    2. Take `store.write()` and hold it. `record_counts` in that transaction. Delete a copy a crash left, with its side files. Create `layout.adoption_copy` empty with mode `0600`, then `backup_store(store_path, copy)` (a read-only second connection). Then take the file's SHA-256. A `sqlite3.Error` or `OSError` from the copy or the hash becomes `AdoptStoreError`, naming the copy's path, as `set_aside` wraps its copy
    3. `upload(copy, sha256, counts)` (injected). `after_upload_reply`. `write_closed_mark(transaction, hub_address, now, HANDED_OVER)`. Leaving the `with` commits the mark and releases the lock. `after_mark`
    4. In a `finally`, delete the copy and its side files. Any failure before the commit rolls back, so nothing is marked
- [x] **6.3 `wiring_adopt.py` and `cli/adopt_command.py`**
  - [x] `wiring_adopt.adopt(line_text, *, hooks, upload_times) -> AdoptReport | AdoptRejected`. Run `check_laptop` first. Parse the line. Load the local config with `load_user_config(config_path())` (a missing file's message names `amoeba init`), and keep its text. Then call `client.join.join(line, client_path, cert_path, between=...)`. Its `between` runs steps 4 to 8 with a probe client file (`MACHINE_PLACEHOLDER`), as `join` does for `hello`: call `ADOPT_BEGIN_CALL` with `EXPECTED_SCHEMA_VERSION` and the file's text, then `hand_over` with `client.adopt.upload` bound in. A `HubRefusedError` whose code is `hub_not_empty` or `schema_differs` becomes `AdoptRejected`. Every other error propagates. `AdoptReport`: `hub`, `machine`, `counts`, `config` and `store`
  - [x] `cli/adopt_command.py`: register `adopt LINE [-j]` in `cli/parser.py::build_parser`, dispatch it in `cli/main.py`'s CLI-only chain, and add `ADOPT_COMMAND` to `CLI_ONLY_COMMANDS`. The result is `outcome: adopted`, `hub`, `machine`, `counts`, `config` and `store`. The text ends with the line about agent sessions (API Contracts). A rejection prints `rejected:` and its message, with `-j` gives `{"outcome": "rejected", "code", "message"}`, and exits 1. Operational errors exit 3 through the existing boundary
- [x] **6.4 Tests** (`tests/hub/test_adopt.py`, on the laptop home and an in-process hub with `laptop` and `beta` invited)
  - [x] "A fixture laptop store … is adopted": exit 0. Every record table's count on the hub equals the laptop's. `list` and `list standing`, run from the joined laptop, show the seeded records. The laptop's own session rows, runs and kept results are not on the hub
  - [x] "The laptop's machine on the hub has the name in the join line": its checkouts, questions and wakes have that machine. `beta`, invited before, joins with its line afterwards. A `beta` session that ticked during the adoption did not block it
  - [x] Config: the hub's `config.yaml` is written (`written`); a hub with a different file reports `replaced`; the laptop's file is byte-for-byte unchanged
  - [x] Refusals, each leaving no new file (no copy, no client file, no certificate) and the store's rows as they were: a hub holding a member (`hub_not_empty` from `adopt_begin`, with the store never opened: its file's modification time and the `cf` stub's call log are unchanged); a joined home (`already_joined`); no store (`no_store`, and the set-aside variant); a marked store (`store_closed`); a home with `hub.yaml` (`HubHomeError`, exit 3); a hub on another schema (`schema_differs`, set up by patching the hub's `EXPECTED_SCHEMA_VERSION` view in `hub.adoption`)
  - [x] No local `config.yaml`, and one that does not load: each is exit 3, and the hub was never called (no certificate saved, no `hello` and no `adopt_begin` in the hub's log, no config written)
  - [x] A laptop-side copy that fails (`backup_store` patched to raise `OSError(errno.ENOSPC)`): exit 3, naming the copy's path. No copy is left, nothing is marked, and a local write works
  - [x] Success: checks pass
    - Note: the 6.4 tests are in two files, `tests/hub/test_adopt.py` (the adoption, the machine name, the config) and `tests/hub/test_adopt_refused.py` (the refusals and the exit-3 cases), with helpers in `tests/hub/adopt_support.py`; D8 names `tests/hub/test_adopt*.py`. The laptop's machine on the in-process hub is `alpha` (its join line's name); `beta` is the other invited machine. A `beta` that ticked before the adoption is a `machine_runs` row (a `sessions` row needs a member, so cannot exist on an empty hub).
    - Note: `adopt` reads the config with `read_config_text` then `user_config_from_text` (the two halves of `load_user_config`), so the text sent is the text that was validated, from one read. `AdoptStoreError` was added to `store/errors.py`; `closed_mark_address` to `store/set_aside.py`; `delete_adoption_copy` is public in `operations/adopt_local.py` for task 7's `leave`. The 'other machines' check runs inside the write transaction.
    - Note: `check_laptop` reads the mark on a read-only connection, which makes SQLite leave `amoeba.sqlite3-wal`/`-shm` beside a WAL store; the 'no new file' assertions (`tests/hub/adopt_support.tree_of`) ignore only those two names, not the copy's. A rejection prints `rejected: <message>` on stdout (JSON with -j), exit 1.

**Commit**: `feat: add amoeba adopt`

- [x] **6.5 Cut-off tests** (`tests/hub/test_adopt_cut_off.py`)
  - [x] A command waiting on the lock: a thread starts a `store.write()` with a long busy wait during `after_upload_reply`. After the mark commits, it fails with `LocalStoreClosedError` naming the hub, and the counts do not change
  - [x] Lost reply: `LoadHooks.before_reply` drops the first reply. `adopt` finishes, and the hub loaded once
  - [x] Cut after the upload's reply (`after_upload_reply` raises): the laptop is unmarked and a local write works; `adopt` again is `hub_not_empty`. Write one row locally, run `admin.empty(confirmed=True)`, then `adopt` again: it adopts, and the hub holds one copy of the data with the new row
  - [x] Cut after the mark (`after_mark` raises): every write names the hub, and `list` still reads the store as it was handed over. `join <line> --set-aside-local` leaves the machine joined with the hub's records. On a fresh laptop home and hub with the same cut, `leave` puts the machine back on its own store
  - [x] Too slow: with `upload_times.upload_seconds` small and a hub that reads slowly, `adopt` exits 3, naming the size and the time allowed. The lock is released (a local write succeeds), and nothing is marked or left (no copy)
- [x] **6.6 No `cf` under the write lock** (`tests/load/test_no_cf_under_write_lock.py`, a new case)
  - [x] The laptop home's unnamed member makes the opener call `cf`. The `cf` stub records `write_lock_is_held(store_path)` at each call. `adopt` succeeds, at least one `cf` call happened, and none had the lock held
  - [x] Success: checks pass
    - Note: the cut-off tests are in `tests/hub/test_adopt_cut_off.py` (7 tests). The CLI cannot take `AdoptHooks`, so the cut tests call `wiring_adopt.adopt(line, hooks=..., door_times=..., upload_times=...)` directly; a cut is an exception raised from the hook. The 'waiting on the lock' test starts a thread in `after_upload_reply` that opens a store with a 30 s busy wait and calls `store.write()`; it fails with `LocalStoreClosedError` naming the hub once the mark commits.
    - Note: `admin.empty` needs a `hub.yaml` for its backup, so the cut-after-reply test writes one into the in-process hub's layout with `write_hub_yaml`. Cut after the mark leaves a marked store with no client file, so `leave` (which needs no client file) clears the mark, and `join --set-aside-local` joins.
    - Note: the too-slow test uses `UploadHooks.after_chunk` sleeping 1.5 s per hub-side chunk (uvicorn gives the hub about 2 chunks for the 240 KB copy, not one per `chunk_bytes`) with `upload_seconds=1.0` and `DoorTimes(retry_seconds=0.0)` so the first attempt is the answer; `adopt` raises `HubUnreachableError` naming `1 s` and the byte size.
    - Note: 6.6 is a new case in `tests/load/test_no_cf_under_write_lock.py` using `make_laptop_home` and an in-process hub: `adopt` succeeds, the stub logged at least one call and `cf_calls_with_the_lock_held()` is empty.

**Commit**: `test: add the adoption cut-off and lock tests`

## 7. `leave` and the stand-in hook (D4, D7; effort 2)

- [x] **7.1 `leave`**
  - [x] `wiring_door.leave` deletes `layout.adoption_copy` and its side files, when there, and adds each path to `LeaveReport.removed`
    - Note: `wiring_door.leave` extends `LeaveReport.removed` with `delete_adoption_copy(layout.adoption_copy)`.
  - [x] `cli/join_command.py::_left_lines`: when `cleared_mark` is true, the line says the machine is back on its own store as it was when it was handed over, and that what the hub recorded since is not in it. It replaces "the local store's closed mark was cleared". Note any test whose assertion of that line changed (D4)
    - Note: the phrase is `BACK_ON_OWN_STORE_LINE` in `cli/join_command.py` ('this machine is back on its own store, as it was when it was handed over; what the hub recorded since is not in it'), for the task 8 contract test. No existing test asserted the old line 'the local store's closed mark was cleared'; no test changed.
  - [x] Tests (in `tests/hub/test_adopt.py`): after an adoption, `leave` clears the mark and deletes the client file, the certificate and a left-over copy, and prints the new line. `list` then shows the records as they were at adoption. `adopt` with a new line for the same hub is `hub_not_empty`. Against a second, empty in-process hub, it adopts
    - Note: `tests/hub/test_adopt.py::test_leave_after_an_adoption_puts_the_machine_back_on_its_own_store` covers the leave, the left-over copy, `list`, `hub_not_empty` for the same hub and the adoption onto a second hub.
- [x] **7.2 The stand-in hook**
  - [x] `wiring.invoke` gains `door_times: DoorTimes = DoorTimes()`, passed through `wiring_door.route` to `client.call`. Every existing caller keeps today's times
    - Note: `wiring_door.route` also takes `door_times` (default `DoorTimes()`).
  - [x] `gather_standing(cwd)` calls `wiring.invoke(OperationName.LIST, {"subject": "standing"}, cwd, Door.CLI, after_step=False, door_times=TICK_TIMES)` and builds `- [reach] text` from each `StandingView` row. A rejected result, or any of `OPERATIONAL_ERRORS` (a hub that cannot be reached included), gives the existing could-not-read line with the error's text, logged as today. `judge` passes its `cwd`
    - Note: `AmoebaHomeError` is re-raised from `gather_standing`, not turned into the could-not-read line, so a broken `AMOEBA_HOME` still fails the hook before the model is asked (existing test `test_a_home_that_cannot_be_found_is_one_stderr_line`). `list` loads `config.yaml`, so a machine with no config gives the could-not-read line where the old direct store read did not; the new tests write the starter config. `wiring_door.route` also takes `door_times` (default `DoorTimes()`).
  - [x] Update mechanically the tests that patch `gather_standing` (`lambda: ""` becomes `lambda _cwd: ""` in `tests/cli/test_stand_in_command.py`). Note under this task the test whose read source changed (D7)
    - Note: the three tests patching `gather_standing` in `tests/cli/test_stand_in_command.py` now patch it with a typed `_no_standing(_cwd)` (pyright strict rejects an untyped lambda). No test read the standing source directly before, so none changed its read source; the new `tests/cli/test_stand_in_standing.py` covers it.
    - [x] Review fix (20261202, CONCERNS): `gather_standing` gives the "could not be read" line for a result that is not the standing view or a rejection, where it raised `TypeError`; test in `tests/cli/test_stand_in_standing.py`
  - [x] Tests: on a machine that is not joined it reads the local store's active answers, and leaves withdrawn ones out. On a joined machine (two-homes or in-process hub) it reads the hub's. With the hub stopped, it returns the could-not-read line within `TICK_BOUND_SECONDS` plus one second, and the hook goes on
    - Note: the joined-machine test joins an in-process hub that has one standing answer the laptop lacks; the hub-stopped test checks the line within `TICK_BOUND_SECONDS` + 1 s and that `judge` still builds its prompt with the line.
  - [x] Success: checks pass

**Commit**: `feat: make leave undo an adoption and the stand-in read through invoke`

## 8. Documents and the walkthrough (effort 2)

- [x] **8.1 Contract documents**
  - [x] `docs/cli-contract.md`: a `### amoeba adopt LINE [-j]` section under "The hub and joined machines" (the flow, the result fields, the five rejection codes, exit 3 cases, the closing line about sessions); `amoeba hub empty [--yes]` in the hub command table; `hub_not_empty`, `schema_differs` and `copy_damaged` where the refusal codes are listed; `leave`'s new line and its deleting the copy; the mark's two texts
  - [x] `docs/store-contract.md`: in "Machines, owners and who writes them", rows for `adopt` (the mark with `handed_over`), the load (the `loading` mark, the `adoption` row) and `hub empty` (what it deletes and keeps)
  - [x] `tests/test_contract_docs.py`: a test that the CLI contract names `amoeba adopt`, `amoeba hub empty`, `--yes`, the three refusal codes, every `AdoptRejectCode` and every `AdoptConfig` value, in backticks, and `leave`'s new line about being back on the store as it was handed over (the phrase defined once in `cli/join_command.py` and imported by the test)
    - Note: the test is appended to `tests/test_contract_docs.py` as the task names, though the file was already over 300 lines. `docs/cli-contract.md` also gained an `AdoptStoreError` row in the error table and an `amoeba adopt` row in the joined-machine table; `leave`'s new line is on one line of its own so the test can match it.
  - [x] Success: checks pass
- [x] **8.2 Verification walkthrough** (done by the implementing agent, with throwaway homes under `/tmp`)
  - [x] Run the design's Verification Walkthrough: the four named test files, then the full suite, then the by-hand sequence (a hub home set up with `hub.yaml` as 260's set-up gives, a laptop home seeded by `tests/laptop_home.py`'s helpers). Note each command's result in a `## Slice Notes` section of the design, with any dead end found
  - [x] Success: each step gives the result the design states, or the cause is in the notes and fixed in the task it belongs to
  - Note: walkthrough run 20261202: the four named test files 37 passed; `tests/hub` 520 passed and the rest 5877 passed (6397, 0 failed; run in two halves to stay inside the shell's 10-minute limit). By hand, in `/tmp/walk264` (removed afterwards): serve, invite, `list standing`, `adopt -j` (adopted, counts, `config: written`), `list standing` from the hub, `leave` (new line, removed client file and certificate), `adopt -j` (rejected `hub_not_empty`), `hub empty` (counts, exit 1), `hub empty --yes` (backup path, counts), `adopt` (adopted, `config: same`), `leave`; then the undo: `hub empty --yes`, stop the hub, move `amoeba.sqlite3*` out, `hub serve --from-backup <path>`, and `hub empty` shows the records back. Results are in the design's Verification Walkthrough and Slice Notes. No dead end.

**Commit**: `docs: add adopt and hub empty to the contracts`
