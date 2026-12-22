---
docType: tasks
slice: browser-door
project: amoeba
lld: user/slices/380-slice.browser-door.md
dependencies:
- 260
- 261
- 262
- 263
- 264
- 265
- 266
- 267
- 268
- 269
- 270
- 271
projectState: Slices 260 to 271 merged to main. The store is at schema 18, `DOOR_VERSION`
  is 7, the hub serves `/call/`, `/adopt/store` and `/join` only, and there is no
  Node toolchain, `page/` directory or browser test in the repo.
dateCreated: 20261220
dateUpdated: 20261221
status: complete
turns: 52
promptTokens: 5353547
cachedTokens: 5190514
cacheWriteTokens: 162935
completionTokens: 47943
durationSeconds: 425.2
costUsd: 3.301162
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 3.3011621999999994
    completionTokens: 47943
---

# Tasks: browser-door (slice 380)

## Context Summary

- Working on slice 380: `amoeba view` signs a browser in to a page the hub serves (or, with no hub, a loopback server), and the page shows machines and live sessions. Sections 1 to 8 build the Python side (the browser check, the store, the reads, the steps, the routes, the command); sections 9 to 14 build the React app, the package, CI, the browser tests, the load case, the documents and the walkthrough.
- **Order.** The design's step 6 (the app) could run beside 2 to 5; this file puts it after the Python side, so its fixtures are checked against result models that already exist (9.5).
- The design (D1 to D14, API Contracts, Database / Storage Schema, UI Specifications, Test Cases, Verification Walkthrough) is the reference; tasks point at it and do not repeat it.
- Dependencies 260 to 271 are merged. No design decision is pending.
- Branch `380-slice.browser-door` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- Next planned slices: 381 to 386 (`user/architecture/380-slices.hub-view.md`), each adding a panel to this page.

Code facts checked on 20261220 (the tasks rely on them). Source paths are under `src/amoeba/`.

- Every name in the design's Technical Scope and Interfaces Required exists where the design says: `STEP_CALLS`, `WRITING_STEPS`, `RefusalCode`, `REFUSAL_STATUS`, `MAX_CALL_BYTES` (`wire/protocol.py`); `STEP_MODELS` (`operations/steps/models.py`); `STEP_FUNCTIONS` (`operations/steps/dispatch.py`); `ListSubject`, `SUBJECT_ALIASES`, `ALL_NOT_ACCEPTED`, `PROGRAM_NOT_ACCEPTED`, `ListOutcome` (`operations/list_view.py`); `_LIST_VIEWS`, `run_served` (`operations/served.py`); `ServedResult` (`operations/served_types.py`); `OperationResult` (`wiring_results.py`); `STORE_TABLES`, `COPY_RUNTIME_TABLES` (`store/adoption.py`); `EXPECTED_SCHEMA_VERSION` 18 (`store/migrations.py`); `CALL_ORDER`, `handle_call` (`hub/calls.py`); `create_app` (`hub/app.py`), called only by `cli/hub_commands.py` and `tests/hub/in_process_hub.py`; `steps_for` (`wiring_door.py`); `read_machines` (`operations/status_machines.py`); `machines_view` (`operations/list_registry.py`); `_session_cells`, `SESSION_HEADERS` (`cli/render/sessions.py`); `MAX_TICK_SECONDS` 2.0, `MAX_GAP_SECONDS` 3.0 (`tests/load/door_load_support.py`).
- `machines_view` and `list_view`'s `machines` case each make exactly one `store.read()`; `subject` with `program` or `all` is refused before any read. So one read transaction per page read needs no new scope, provided `list_sessions` also reads in one `store.read()`.
- `Transaction.acting(table)` raises `NoActingMachineError` when no machine is set; `acting_machine_name` goes through it. 23 call sites use `.acting(`.
- `hub/calls.py` `_serve` sweeps with `delete_expired`, `clear_expired_invites` and `delete_expired_said` (lines 328 to 330). The file is 412 lines; it is not split.
- `tests/test_import_boundaries.py` forbids `hub` from importing `amoeba.cli` and the `wiring*` modules directly, and from reaching `amoeba.client` through any chain of imports. `operations/local_store.py` imports `amoeba.client.client_file`, so no `hub/` module may import it: the hub's page handlers take their openers as arguments (D4, Component Structure).
- `tests/test_store_opened_only_by_openers.py` matches `Store.open` and allows only `hub/store_open.py` and `operations/local_store.py`.
- Pins this slice moves: 23 tables (`tests/store/test_store_tables.py`, `tests/test_contract_docs.py`), the emptied set in `test_store_tables.py`, 11 refusal codes and 19 steps (`tests/wire/test_protocol.py`), the aliases (`tests/operations/test_list_view.py`), the `TABLES` set of `tests/store/test_schema.py`, the column lists of `tests/store/test_schema_holds_no_mirrored_state.py`, and `_step_documents()` of `tests/load/test_door_steps_load.py`, which holds a document for 15 of the 19 steps.
- `tests/store/schema_17.py` exists; there is no `schema_18.py`. `tests/hub/test_schema_17_start.py` is the model of a hub starting on an older store.
- `amoeba init` (`config.starter.fill_missing_keys`), `amoeba hub init` and `scripts/update_live.py`'s `add_missing_keys` add any key the starter has and a config lacks; tests exist for `said_keep_days` in each (`tests/cli/test_init_command.py`, `tests/hub/test_hub_init.py`, `tests/scripts/test_update_live.py`).
- `UPGRADE_HUB_NOTE` (`cli/render/machines.py`), printed by `status` and `list machines`, says the hub is the one to upgrade when a version is marked ahead. `UPGRADE_COMMAND` is in `wire/protocol.py`.
- A CLI-only command registers like `join` (`register_join`, defined in `cli/join_command.py`, called from `cli/parser.py`; it sets `cli_only=JOIN_COMMAND`, on which `cli/main.py` dispatches; `JOIN_COMMAND` is in `CLI_ONLY_COMMANDS` in `cli/wake_command.py`, which `tests/cli/test_parser_names.py` checks). Exit codes are in `cli/exit_codes.py` (1 rejected, 3 error).
- On this Mac: Node 22, `pnpm` 10, no iOS simulator runtime (`xcrun simctl list runtimes` is empty), and `playwright` is not installed.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass. At each `**Commit**:` marker the whole `uv run pytest` suite passes.
- **Existing tests.** Mechanical updates (a changed type, signature or field name, a moved name, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. The pins in the code facts are examples, not the whole list.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.
- **SQL** composes from module constants only; values bind with `?`.
- **No secret in a log or a row.** No log line, refusal, hub log entry or store row holds a code or a sign-in value; the store keeps SHA-256 hashes only. Each test that runs a sign-in asserts this for what it ran.
- **Processes and ports.** A test that starts a process uses `contained_popen` (`tests/process_containment.py`) and ends it, pass or fail. A test that serves binds port 0.
- New files stay under 300 lines and functions around 50.

---

## 1. The certificate in real browsers (D10, Mitigation; effort 2)

- [x] **1.1 Prepare the browsers**
  - [x] Install the iOS simulator runtime: `xcodebuild -downloadPlatform iOS`. Confirm `xcrun simctl list runtimes` lists an iOS runtime, and boot an iPad simulator
    - Decided: the runtime downloaded (`simctl runtime list`: Ready) but would not mount, so `simctl list runtimes` is empty and no simulator booted. Recorded as `not observed` in D10; the WebKit iPad-profile test of 11.2 stands for it.
    - Redone after the merge (20261221): the runtime was installed again from an exported bundle (`xcodebuild -downloadPlatform iOS -exportPath`), an iPad (A16) simulator booted, and Chrome, Safari and the simulator were checked with screenshots. D10 holds the results.
  - [x] Look for an Android emulator: `emulator -list-avds`. If none is listed, write that under this task; the Chromium phone test of 11.2 stands for it (D10)
    - Result: `avdmanager list avd` is empty and there is no `emulator`; the Chromium test stands for it.

- [x] **1.2 Open a throwaway hub in each browser**
  - [x] Start a hub as walkthrough step 6 does, up to its `grep 'serving on'` line (throwaway `HUB` home, `127.0.0.1:8443`). No `/view/` route exists yet; any reply past the warning is enough
  - [x] Open `https://127.0.0.1:8443/` in Chrome and Safari on the Mac and in Safari in the iPad simulator (and the Android emulator if 1.1 found one). In each, note the warning text, whether the certificate's SHA-256 fingerprint can be read, and whether there is a way past the warning
  - [x] Method: open the link with `open -a <browser>` on the Mac and `xcrun simctl openurl booted` in the simulator; read each screen from a screenshot (`screencapture`, `xcrun simctl io booted screenshot`); go past the warning or open the certificate's details with AppleScript UI scripting where the browser allows it. Write `not observed` for anything that could not be done this way. The page itself in Chromium and WebKit is covered by 11.2 and 11.3, which skip the warning
  - [x] Write the results under D10 in the design, dated. A browser with no way past is named there as a limit, for `docs/hub-setup.md` (13.1); it does not stop the slice
  - [x] Stop the hub and remove the throwaway home, pass or fail. `lsof -i :8443` prints nothing

**Commit**: `docs: record how each browser shows the hub's certificate`

## 2. The store of codes and sign-ins (D1, D3, D8, Database / Storage Schema; effort 3)

- [x] **2.1 `tests/store/schema_18.py`**
  - [x] Modeled on `schema_17.py`: migrate with the migration list cut at 18, then insert by plain SQL one program, a member with a membership, a session and one `said_records` row
  - [x] Success: a short test in a new `tests/store/test_migration_019.py` asserts the stamp is 18 and `PRAGMA foreign_key_check` is empty

**Commit**: `test: add the schema-18 fixture`

- [x] **2.2 Migration `019` and the table lists**
  - [x] `ls src/amoeba/store/schema`: the last file is `018_said_records.sql`. If `019` is taken, use the next number everywhere the design names it, and update the design
  - [x] `store/schema/019_view_sign_ins.sql`: `view_codes` and `view_sign_ins` as the design's table, each with an `owner_id` referencing `owners`, an owner-required trigger as `said_records_owner_required` is, named `view_codes_owner_required` and `view_sign_ins_owner_required` (trigger names are one namespace per database), and an index on `expires_at`. The migration only adds. `EXPECTED_SCHEMA_VERSION` 19
  - [x] `store/adoption.py`: both tables as `TableKind.HUB_EMPTIED` in `STORE_TABLES`, and both names in `COPY_RUNTIME_TABLES` (D8)
  - [x] `docs/store-contract.md`: a section for each table, each column under its reason in "Why each column exists", `019` in the migration list and 19 as the highest number; the same columns in `tests/store/test_schema_holds_no_mirrored_state.py`
  - [x] Counts and pins: 25 tables in `test_store_tables.py` and `test_contract_docs.py`, the emptied set in `test_store_tables.py`, the `TABLES` set in `tests/store/test_schema.py`, and any other list the suite shows pins the tables

- [x] **2.3 `store/sql_view_sign_ins.py` and `store/view_sign_ins.py`**
  - [x] `CODE_LIFETIME` (five minutes, D1) is a named constant here
  - [x] `insert_code(transaction, code_hash, now)`: owner from `transaction.acting("view_codes")`, `expires_at` now plus `CODE_LIFETIME`
  - [x] `find_code(transaction, code_hash, now)`: the code's owner, or a typed miss saying `expired` or `no_such_code` (D2's log causes)
  - [x] `spend_code(transaction, code_hash, now) -> int | None`: reads the row again, deletes it, returns its owner when it had not expired
  - [x] `insert_sign_in(transaction, sign_in_hash, owner_id, now, hours)`: the one insert that takes its owner as an argument and does not ask `Transaction.acting` (D5)
  - [x] `find_sign_in(transaction, sign_in_hash, now) -> int | None`: the owner of a sign-in whose `expires_at` is after `now`. It writes nothing (D3)
  - [x] `delete_expired_view(transaction, now)`: both tables. `sign_out_all(transaction, now) -> int`: deletes every code and sign-in and returns how many sign-ins had not expired
  - [x] Codes and sign-ins are made and hashed as a machine's token is: `secrets.token_urlsafe(TOKEN_BYTES)`, which is URL-safe text for the link's fragment, and `hash_token` (`store/machines.py`). `TOKEN_BYTES` moves from `hub/join_exchange.py` to `store/machines.py` beside `hash_token`, so both share one definition

- [x] **2.4 Tests**
  - [x] `test_migration_019.py`: the schema-18 store opens at 19, every other table's rows unchanged, both new tables empty, `foreign_key_check` empty. An insert with no `owner_id` is refused by each trigger
  - [x] `tests/hub/test_schema_18_start.py`, modeled on `test_schema_17_start.py`: a hub on a schema-18 store starts, with a backup for version 18 under `pre-migration/`
  - [x] `tests/store/test_view_sign_ins.py`: a code is spent once, the second spend gets `None`; an expired code is refused and logs as `expired`, a deleted one as `no_such_code`; a sign-in past its end but not swept is refused; `delete_expired_view` keeps a row that expires a second later; `sign_out_all` returns the count of live sign-ins only; the store holds hashes only
  - [x] `tests/hub/test_hub_empty.py`: `seed_every_table` writes no view rows, so the test inserts one code and one sign-in with `insert_code` and `insert_sign_in`, asserts both exist, runs `hub empty --yes`, and asserts both are gone. `tests/store/seed_all.py`'s module docstring and `seed_every_table`'s, which say it fills every table that can hold rows, are rewritten to name `view_codes` and `view_sign_ins` as the two it leaves empty. `tests/hub/test_adopt.py`: a laptop's code and sign-in rows are not in the hub's store after adoption, so `find_sign_in` on the hub misses the laptop's sign-in. 7.9 tests the cookie itself
  - [x] Success: checks pass

**Commit**: `feat: add the store of view codes and sign-ins`

## 3. The config key and the sweep (D8, D9; effort 1)

- [x] **3.1 `view_sign_in_hours`**
  - [x] `config/user_config.py`: a required whole number from 1 to `MAX_VIEW_SIGN_IN_HOURS` (8760), beside `said_keep_days`. `config/starter_config.yaml`: 72
  - [x] `docs/config-contract.md`: the Keys row (a change applies to new sign-ins) and the Example. `tests/user_configs.py` and `TOP_LEVEL_KEYS` in `tests/config/test_user_config.py`

- [x] **3.2 The hub's sweep**: `hub/calls.py` `_serve` calls `delete_expired_view(scope, clock())` beside `delete_expired_said`

- [x] **3.3 Tests**
  - [x] 0, 8761, `"72"` and 1.5 are refused, naming the key
  - [x] `amoeba init`, `amoeba hub init` and `add_missing_keys` each add the key to a config that lacks it and change nothing else, beside the `said_keep_days` tests
  - [x] A hub call after a code's and a sign-in's end deletes both rows (in-process hub, `tests/hub/call_support.py`)
  - [x] Success: checks pass

**Commit**: `feat: add view_sign_in_hours and sweep expired sign-ins`

## 4. Reading as the owner (D4, D5; effort 3)

- [x] **4.1 `Store.open_for_reading(path)`** (`store/store.py`)
  - [x] Opens `path.absolute().as_uri()` plus `?mode=rw` as a URI, as `refuse_unless_a_ready_hub` builds its URI, with `PRAGMA query_only=ON` and foreign keys on. Never creates, migrates or sets the journal mode. Raises `StoreSchemaError` when `read_schema_version` is not `EXPECTED_SCHEMA_VERSION`, and the existing typed errors for a missing or unreadable file. The module docstring's "no read-only mode" sentence changes to say what this is
  - [x] `tests/test_store_opened_only_by_openers.py`: the scan matches `open_for_reading` too, with a case for it; the two openers stay the only callers

- [x] **4.2 The owner as a caller**
  - Decided: `ActingMachine` and `ActingOwner` live in `store/callers.py`, not `store/machines.py`, because `store.store` needs them at runtime and `store.machines` imports `store.store` (a cycle); the tests import `ActingOwner` from `store.callers`. The one switch scan (`tests/test_one_switch_rules.py`) lists `_refuse_client_home`, which `open_hub_store` and the reading opener now share.
  - [x] `store/machines.py`: `ActingOwner` (frozen, `owner_id`). `Store.act_as_owner(owner_id)` beside `act_as`; the store holds one caller, `ActingMachine | ActingOwner | None`
  - [x] `Transaction.caller` returns it and never raises. `Transaction.acting` raises `NoActingMachineError` for an owner as for none, its message saying the caller is the owner with no machine
  - [x] Callers of `Transaction(...)` and `_acting_machine` change mechanically

- [x] **4.3 The two read openers**
  - [x] `open_hub_store_for_reading(layout)` in `hub/store_open.py`: the client-file guard and the missing-store guard of `open_hub_store`, then `Store.open_for_reading`. No `name_by_id`
  - [x] `open_state_store_for_reading(layout)` in `operations/local_store.py`: `refuse_joined_or_hub_home`, `_refuse_set_aside_without_store`, `refuse_old_store`, then `Store.open_for_reading`. No `act_as_local`, no `give_old_rows_the_machine`, no `name_members`. A missing store raises a `StoreError` saying `amoeba view` makes it

- [x] **4.4 `read_machines` for the owner** (`operations/status_machines.py`)
  - [x] Branches on `transaction.caller`: an `ActingMachine` is today's path; an `ActingOwner` lists every machine with a token plus `local` when the store has a machine of that name, with `calling` false on every row; `None` raises `NoActingMachineError` as today

- [x] **4.5 Tests** (`tests/store/test_open_for_reading.py`, `tests/operations/test_read_as_owner.py`)
  - [x] An `INSERT` on the reading connection is refused; a missing file is not created; a store at schema 18 raises `StoreSchemaError`
  - [x] A read completes while another connection holds `BEGIN IMMEDIATE` (Technical Requirements)
  - [x] A reading connection that closes last leaves no `-wal` file beside the store (Test Case; the same check as D4's of 20261217)
  - [x] A hub store with an unnamed member: a read through `open_hub_store_for_reading` answers with `name_by_id` patched to raise, and after the connection closes the store file's bytes and every row are unchanged (Test Case)
  - [x] `open_state_store_for_reading` refuses a joined home with the client-file message, a hub home, and a set-aside store (Test Case: the machine joins while its loopback page is open)
  - [x] `read_machines`: on a hub store with an owner caller, every machine with a token and none `calling`; on a local store, `local`; with no caller set, it raises (Test Case). `acting_machine_name` raises for an owner
  - [x] Success: checks pass

**Commit**: `feat: read the store as the owner on a connection that cannot write`

## 5. `list sessions` (D7, API Contracts; effort 3)

- [x] **5.1 `operations/list_sessions.py`**
  - [x] `SessionRow` extends `status`'s `SessionEntry` (`operations/status_models.py`) with `session_id`, `member_id`, `member_name` and `programs`. `SessionsView`: `hub_door_version` and `sessions`, oldest first
  - [x] `list_sessions(store, config, clock, hub_door_version)`: one `store.read()`; starts from `store.sessions.live_sessions` (with `clock()` and `config.session_stale_seconds`, as `status` does), drops a session whose member `get_member` no longer finds, reads `programs_of`. Directories whole
  - [x] Each row's `status` fields come from `status_sessions._entry`, made public as `session_entry`; `status` and `list_sessions` both call it
  - [x] `ListSubject.SESSIONS`, alias `session`; in `ALL_NOT_ACCEPTED` and `PROGRAM_NOT_ACCEPTED`; its `match` case in `list_view`; `SessionsView` in `ListOutcome`, `_LIST_VIEWS`, `ServedResult` and `OperationResult`

- [x] **5.2 Its text**
  - [x] `cli/render/sessions.py`: `_session_cells` becomes `session_cells`; `status` and the new renderer share it and `SESSION_HEADERS`, the new one adding a Programs column. `list sessions` has no `StatusScope` and no `calling` machine, so its renderer builds its own member and program cells and writes the Directory cell whole (D7). `render_result` (`cli/render/dispatch.py`) and `cli/render/commands.py` gain the view
  - [x] `mcp/tools.py`: the `list` description names `sessions`. `docs/cli-contract.md` (the subject, its fields in order, its text) and `docs/mcp-server.md`; `test_contract_docs.py` names each field

- [x] **5.3 A hub older than the machine**
  - [x] `HUB_OLDER_MESSAGE` in `wire/protocol.py`, one sentence: the hub is older than this machine and is the one to upgrade, naming `UPGRADE_COMMAND`. "The hub is the one to upgrade" is worded once: `UPGRADE_THE_HUB` moves from `client/call.py` to `wire/protocol.py` with the same text (`tests/hub/test_access.py` pins it), and `HUB_OLDER_MESSAGE`, `UPGRADE_HUB_NOTE` and the client's door-version refusal are built from it
  - [x] `served._list_result`: when the request's subject is `sessions` and the reply is a `malformed` rejection, the result's problems gain that sentence after the hub's own. A hub of this release never rejects the subject, so only an older one does
  - Decided: `served._list_result` adds `HUB_OLDER_MESSAGE` only when the request is a plain `sessions` (no `all`, no `program`), since this release rejects those two itself and an older hub is not the cause. The text renderer (`render_waiting`) prints that one line uncut, without the `rejected: malformed:` prefix, because the 100-column cut would drop the upgrade command.

- [x] **5.4 Tests**
  - [x] `tests/operations/test_list_sessions.py`: rows oldest first with every field of API Contracts; a member in two programs lists both; a member removed while its session runs is not listed (Test Case); `all` or `program` with `sessions` is refused; an empty store gives `sessions: []`
  - [x] `tests/operations/test_list_view.py`: the alias pin gains `session`. `tests/cli/test_list_cli.py`: the table with its Programs column and whole directories; a member name holding markup is printed as text
  - [x] On the two-machine fixture: `amoeba list sessions` from `alpha` gives the same document as the in-process read. An in-process hub whose handler is wrapped to reply as an older hub does (a `malformed` rejection naming the subject): the CLI prints the rejection and `HUB_OLDER_MESSAGE` (Test Case). A different door version is not this case; `tests/hub_version_support.py` covers that
  - [x] Success: checks pass

**Commit**: `feat: add list sessions`

## 6. The two steps (D2, D8, API Contracts; effort 2)

- [x] **6.1 `operations/steps/models_view.py` and `operations/steps/view.py`**
  - [x] `VIEW_CODE` (`writes=True, keeps_result=False, needs_config=True`): no request fields; reply `code`, `expires_at`. The function calls `delete_expired_view`, makes a code, stores its hash with `insert_code`
  - [x] `VIEW_SIGN_OUT_ALL` (`writes=True, keeps_result=False, needs_config=False`): reply `signed_out`, from `sign_out_all`
  - [x] Both in `STEP_MODELS`, `STEP_FUNCTIONS` and `STEP_CALLS`, not in `WRITING_STEPS`. Pins: 21 steps in `tests/wire/test_protocol.py`; a document for each in `_step_documents()` of `tests/load/test_door_steps_load.py`, held to its bound

- [x] **6.2 Tests** (`tests/operations/test_view_steps.py`, `tests/hub/test_door_steps.py`)
  - [x] Local: a code's hash is stored and the reply's code hashes to it; an expired row is gone after the next `view_code`; `view_sign_out_all` returns the count and leaves both tables empty
  - [x] Through the door: a repeated `view_code` makes a second code and `call_results` holds no code; a config that cannot load refuses `view_code` with the key's name
  - [x] Success: checks pass

**Commit**: `feat: add the view_code and view_sign_out_all steps`

## 7. The page's routes (D2, D3, D4, D6, API Contracts; effort 5)

- [x] **7.1 Protocol additions** (`wire/protocol.py`)
  - [x] `RefusalCode`: `SIGNED_OUT` (401), `SIGN_IN_REFUSED` (403), `WRONG_ORIGIN` (403) in `REFUSAL_STATUS`; 14 codes in `tests/wire/test_protocol.py`
  - [x] `CallReply` (`hub/call_refusals.py`) gains a `headers` field, empty by default, and `response_of` (`hub/app.py`) applies it beside `Amoeba-Door-Version`. The cookie, `Amoeba-Hub-Time` and the page's headers travel in it; `/call/` and `/join` replies are unchanged
  - [x] Path constants: `VIEW_PATH` (`/view/`), the sign-in path and the call prefix; `HEADER_HUB_TIME` (`Amoeba-Hub-Time`); the cookie's name stem `amoeba_view_`

- [x] **7.2 The own-page check and the cookie** (`hub/view_sign_in.py`)
  - [x] `refuse_wrong_origin(headers, scheme)`: the one function every `POST` under `/view/` calls first. `Origin` must equal `<scheme>://<Host>` (D3)
  - [x] The cookie: the attributes of D3's table. Its name is the stem plus the port in `Host` (the scheme's default when none). `Secure` only when the scheme is `https`

- [x] **7.3 The sign-in exchange** (`hub/view_sign_in.py`, a plain function as `handle_join`)
  - [x] Takes the post, a read opener, a write opener, the clock and `load_config`. Order: origin; body `{"code": ...}` within `MAX_CALL_BYTES`; `find_code` on the read opener (a miss is `sign_in_refused`, its cause logged, no lock taken); load the config (a failure is `hub_error` with its text, the code not spent); open the write store, then take `CALL_ORDER`, then in one `store.write()` `spend_code` and `insert_sign_in` (D2, D5). A done reply is empty and sets the cookie
  - [x] Every refusal goes through `Refuser`, one log line, with no code or sign-in value. An exception from either opener or from the transaction (`LocalStoreClosedError` when the machine joined since the page loaded, `StoreBusyError`) is a reply through `Refuser.for_exception`, as `handle_join` does: `hub_error` with its message, the code not spent

- [x] **7.4 Sign-in tests** (plain-function tests of the exchange in `tests/hub/test_view_sign_in.py`, over a temporary store holding a code)
  - [x] A good code: done, the cookie's attributes as D3; the store and the captured hub log hold no code or sign-in value
  - [x] The same code posted twice at once from two threads: one done, one `sign_in_refused` (Test Case). A used, an expired and a wrong code: `sign_in_refused`
  - [x] A wrong code while a thread holds `CALL_ORDER`: refused within a second (Test Case)
  - [x] The config breaks between `view_code` and the sign-in: `hub_error` naming the key; fixed, the same code signs in (Test Case)
  - [x] A missing or foreign `Origin`: `wrong_origin`, before the body is read
  - [x] The write opener raises `LocalStoreClosedError`: `hub_error` with its message, nothing raised, and the code still signs in with a working opener
  - [x] `docs/cli-contract.md` lists the three refusal codes and when each is sent
  - [x] Success: checks pass

**Commit**: `feat: add the page's sign-in exchange`

- [x] **7.5 `operations/page_calls.py`**
  - [x] `PAGE_CALLS`: operation name to a test of its document; one entry, `list`, true for subjects `machines` and `sessions` (and their aliases) with no other key
  - [x] `run_page_call(name, store, document, edges)`: refuses as `not_served` before the store is read for anything not in `PAGE_CALLS`; otherwise runs it with `run_served`

- [x] **7.6 The page calls** (`hub/view_calls.py`, a plain function taking the request, the read opener, the clock and the read edges)
  - [x] The gate, in order: origin; `PAGE_CALLS` (D6: refused before the store is read); one fresh read connection, used for the cookie and the read and closed in every case; the cookie (none, unknown, expired or ended is `signed_out`; a machine token in `Authorization` is ignored and the cookie still needed)
  - [x] The read: `act_as_owner(owner)` and `run_page_call`. Every error of the operations, a store error and a config that cannot load among them, is `hub_error` with its message, and anything else `hub_fault`, through `Refuser` as calls do. Done and refused replies carry `HEADER_HUB_TIME`
  - [x] Plain-function tests (`tests/hub/test_view_calls.py`, over a temporary store with a sign-in): a foreign origin and a name outside `PAGE_CALLS` are refused with the opener never called; no cookie, an unknown, an expired and an ended one are `signed_out`; a machine token without the cookie is `signed_out`; a good cookie runs `list machines` with no `calling` row; the opener raising a store error and `load_config` raising are `hub_error` with their messages, another exception `hub_fault`; the connection is closed after a done, a refused and a failed read; `HEADER_HUB_TIME` is on each reply

- [x] **7.7 The page files** (`hub/view_page.py`)
  - [x] The page directory is an argument, its value in production one constant (`PAGE_DIRECTORY`, `hub/page/` beside the module), so tests pass a temporary one
  - [x] Serves `index.html` at `/view/` and the files under `hub/page/assets/`, by name only (no path outside the directory). With no `index.html`, `/view/` answers 503 naming `pnpm --dir page build`
  - [x] Headers of API Contracts: `nosniff`, `Referrer-Policy: no-referrer`, the content security policy, `no-cache` on `index.html`; `no-store` on replies to `POST`s

- [x] **7.8 Mounting** (`hub/view_routes.py`, `hub/app.py`)
  - [x] `view_routes(...)` returns the four routes of API Contracts. Page reads run under their own limiter: `PAGE_READ_THREADS` (4) and `PAGE_READ_WAIT_SECONDS` (5) as named constants; a read that gets no thread in time is `hub_error` saying the hub is busy (D4). The sign-in exchange runs in the shared pool, as calls do
  - [x] Both `POST`s refuse a missing, invalid or over-`MAX_CALL_BYTES` `Content-Length` as `malformed_call` before reading the body, with `declared_length` as `call` and `join_exchange` do
  - [x] `create_app` takes the page handlers, their openers and the limiter as arguments and mounts the routes. Its two callers change: `cli/hub_commands.py` passes `open_hub_store_for_reading` and `open_hub_store`; `tests/hub/in_process_hub.py` passes the same over its own home
  - Decided: `create_app` takes the four routes as one `view` argument (built by `view_routes(view_handlers(...))` in `hub/view_routes.py`), because `view_routes` imports `declared_length` from `app.py` and `app.py` importing it back would be a cycle. The limiter is made inside `view_routes` from `ViewHandlers.read_threads`, and `read_wait_seconds` is an argument so a test can shorten the wait.
  - [x] No `hub/` module imports `operations.local_store`; `tests/test_import_boundaries.py` passes unchanged

- [x] **7.9 Route tests** (`tests/hub/test_view_routes.py` on the in-process hub): routes, origin, cookie and refusals
  - [x] A sign-in, then both reads: done, with `HEADER_HUB_TIME`, the cookie's attributes as D3, `no-store`. The store and the hub log hold no code or sign-in value
  - [x] A missing or foreign `Origin` on `/view/call/`: `wrong_origin`, before the cookie is read
  - [x] On `/view/sign-in` and `/view/call/list`, a missing `Content-Length` and one over `MAX_CALL_BYTES`: `malformed_call`, nothing read
  - [x] With a valid cookie, every name in `SERVED_OPERATIONS` and `STEP_CALLS`, `hello`, `adopt_begin`, and `list` with every other subject, is refused on `/view/call/` (the test walks the lists). The cookie on `/call/` and `/adopt/store` is refused; on `/join` it is ignored. A machine token on `/view/call/` is `signed_out`
  - [x] A sign-in past its end but not swept: `signed_out`. `view_sign_out_all` through the door: the next read is `signed_out`
  - [x] A laptop signs in on its own store, then is adopted: its cookie value on the hub is `signed_out` (Test Case)
  - [x] `/view/` with no built page: 503 naming the command; with a stand-in `index.html` in a temporary page directory: the file and its headers; `/view/assets/../x`: refused

- [x] **7.10 Load and failure tests** (`tests/hub/test_view_reads_under_load.py` on the in-process hub): the limiter, the lock, the config, adoption and restart
  - [x] Another thread holds `CALL_ORDER` and another connection holds `BEGIN IMMEDIATE`: both reads answer within a second (Technical Requirements)
  - [x] The hub's config breaks after a sign-in: a read is `hub_error` naming the key; fixed, the next read answers
  - [x] A sign-in still works after the in-process hub is stopped and started on the same home
  - [x] Four reads held inside the limiter and a fifth: the fifth is `hub_error` after `PAGE_READ_WAIT_SECONDS` (Test Case)
  - [x] A read during an adoption load answers or is `hub_error`, and a read after the load answers (Test Case)
  - [x] Success: checks pass

**Commit**: `feat: serve the page's sign-in and reads on the hub`

## 8. `amoeba view` (D1, D2, D10, API Contracts; effort 4)

- [x] **8.1 `cli/view_command.py`**
  - [x] `register_view` in `cli/view_command.py`, called from `cli/parser.py` (`--no-open`, `--port N`, `--sign-out-all`), setting `cli_only=VIEW_COMMAND`, dispatched in `cli/main.py`; `VIEW_COMMAND` joins `CLI_ONLY_COMMANDS`. CLI-only, no MCP tool
  - [x] Joined: `--port` exits 1 saying it is for a machine with no hub. Otherwise `view_code` through `steps_for`; print the three lines of walkthrough step 6 (link, end time, fingerprint: `wire/fingerprint.fingerprint` of the pinned certificate, written as upper-case colon pairs); open the link with `webbrowser` unless `--no-open`; exit 0
  - [x] `not_served` on `view_code`: the error names `HUB_OLDER_MESSAGE`. `HubUnreachableError`, `HubCertificateError`, a config that cannot load and `HubHomeError` are the existing operational errors: stderr, exit 3, no link and no browser, and no advice about an unknown outcome
  - [x] `--sign-out-all`: `view_sign_out_all` through `steps_for`, prints the count, on either kind of machine

- [x] **8.2 `cli/view_local.py`, the loopback server**
  - [x] Opens the store once with `open_state_store` (which acts as `local` and names members), binds `127.0.0.1` on `--port` or port 0 before anything is printed, then runs `view_code` locally, prints `http://127.0.0.1:<port>/view/#code=...` and that this is this machine's own store, opens the browser, and serves with `uvicorn` until Ctrl-C
  - [x] The app is `view_routes` alone, with `open_state_store_for_reading` as the read opener and `open_state_store` as the write opener. A port already taken: exit 3 naming the port, nothing printed
  - [x] Ctrl-C stops the server and closes the socket; no thread or child is left

- [x] **8.3 Tests** (`tests/cli/test_view_cli.py`, `tests/hub/test_view_joined.py`)
  - [x] Joined (two-machine fixture): the printed link signs in on the hub; the fingerprint equals the pinned certificate's; `--port` exits 1; `--no-open` opens nothing (the opener is injected)
  - [x] The hub's `config.yaml` without `view_sign_in_hours`: `amoeba view` on a joined machine exits 3 naming the key, no link. A machine with no hub whose own `config.yaml` lacks it: the same (Test Case)
  - [x] Hub down: exit 3 with `HubUnreachableError`'s text. A certificate that is not the pinned one: exit 3 with `HubCertificateError`'s, no link (Test Cases)
  - [x] On the two-machine fixture, signed in from `alpha`: the `/view/call/list` reply's `sessions` result document equals `amoeba list sessions -j` from `alpha` (Success Criterion), and its `machines` document equals `amoeba list machines -j` but for `calling`, false on every page row (D5)
  - [x] An in-process hub wrapped to refuse `view_code` as `not_served`, as an older hub does: the message says to upgrade the hub (Test Case)
  - Decided: tests/cli/test_view_cli.py uses `FixedJoinServer` (a TLS stand-in that answers every call with one refused reply) for the older hub, the hub-down and wrong-certificate cases; the joined and `tests/hub/test_view_joined.py` cases use the real two-machine hub. `view_handlers` also takes a required `scheme` (`https` on the hub, `http` on loopback).
  - [x] No hub, in a process started with `contained_popen`: the link signs in and both reads answer; `--sign-out-all` from a second process prints `1` and the next read is `signed_out`; after SIGINT the process exits 0 and the port accepts no connection (Success Criteria)
  - [x] `--port` on a taken port: exit 3 naming it, no link (Test Case). In a hub home: `HubHomeError`, exit 3
  - [x] `docs/cli-contract.md`: `amoeba view`, its flags, outputs and exit codes; `test_contract_docs.py` passes
  - [x] Success: checks pass

**Commit**: `feat: add amoeba view`

## 9. The app (D11, D12, UI Specifications, Working on it; effort 5)

Read first: `ai-project-guide/project-guides/rules/react.md` and `typescript.md`, `tool-guides/tailwindcss/guide.tailwindcss.v4.md` and `guide.themes.v4.md`, `tool-guides/manta-templates/knowledge.md`. For package APIs, context7. Every command below runs in `page/`.

- [x] **9.1 Scaffold**
  - [x] `page/package.json`: `engines.node` and `packageManager` (`pnpm@<version>`) at the current releases; scripts `dev`, `dev:fixtures`, `build`, `lint`, `typecheck`, `test`. React, TypeScript (strict, the newest major `typescript-eslint` supports), Vite, Tailwind 4, TanStack Query, Zod, Vitest, Testing Library, ESLint from `ai-project-guide/project-guides/lint/typescript/` (`eslint.config.mjs`, `required-rules.mjs`). `pnpm-lock.yaml` committed
  - [x] Vite: `base` `/view/`, `build.outDir` `../src/amoeba/hub/page`, emptied on build, hashed asset names. Source under `page/src/`, no directory named `lib`, `dist` or `build` (D11)
  - [x] `.gitignore`: `/src/amoeba/hub/page/` and `node_modules/`
  - [x] Success: `pnpm install`, `pnpm lint`, `pnpm typecheck`, `pnpm test` (one smoke test) and `pnpm build` pass, and `git status` shows no built file

**Commit**: `chore: scaffold the page app`

- [x] **9.2 The look** (`page/src/look/`)
  - [x] `tokens.css`: every color, type size, spacing step, radius and shadow as a CSS variable with its light and dark value; dark by `prefers-color-scheme`; the font in one variable. Colors start from `../manta-templates/packages/src/lib/ui-core/styles/radixColors.css` (the sibling checkout, a path from the repo root) and `semanticColors.css` (the teal scale), cut to what is used. Tailwind's theme reads these variables
  - [x] `cn.ts` and `Card` from manta-templates (`utils/cn.ts`, `components/ui/card.tsx`), then `StateMarker` (a state as text and a mark, never color alone), `ListRow` (stacks to two lines at a phone's width), `Section` (a heading and a list) and `Age` (an age from the hub's time, not the browser's). The pieces take props only: no fetching
  - [x] Tests: each piece renders its text; `StateMarker` shows its state in text; `Age` works from a given hub time; no piece reads a color outside `tokens.css` (a test greps `page/src` for color literals outside it)

**Commit**: `feat: add the page's look`

- [x] **9.3 Replies and reads** (`page/src/data/`)
  - [x] Zod schemas for the done reply of `list machines` and `list sessions` (API Contracts, `operations/list_sessions.py`, `MachineLine`) and for the refused reply. A reply that fails its schema shows as the hub's error
  - [x] One `post(path, body)`: same-origin credentials, a 15-second abort, reads `Amoeba-Hub-Time`. Nothing is stored in `localStorage` or `sessionStorage`
  - [x] TanStack Query: both reads every 5 seconds, not while the tab is hidden, at once when it is shown, the last good data kept
  - [x] Tests (Vitest, `fetch` stubbed, fake timers): a request with no answer is aborted at 15 seconds and counts as no answer; a done reply that fails its schema shows as the hub's error; after a sign-in and both reads, `localStorage` and `sessionStorage` are empty

- [x] **9.4 Signing in and the page** (`page/src/`)
  - [x] Start: read `code` from the fragment and remove it with `history.replaceState`; try the reads first, and post the code to `/view/sign-in` only when they are refused as `signed_out`, so a failed sign-in never signs out a signed-in browser (UI Specifications)
  - [x] The header (address, "read Ns ago", the state marker), Machines, and Sessions grouped by program, then machine, members in no program last, as the UI sketch. "no calls yet", and with no hub no last call or version
  - [x] Every row of the states table, with its words; `signed_out` stops the reads
  - [x] Tests (Vitest, `fetch` stubbed): each state of the table; a refused code; `hub_error` on sign-in; no answer to the sign-in; a used link while signed in keeps the lists; grouping, with a member in two programs under both; a path and a member name holding markup shown as text (Test Case); reads stop after `signed_out`

**Commit**: `feat: show machines and sessions on the page`

- [x] **9.5 Fixtures and the two development servers**
  - [x] `page/fixtures/full.json`, `empty.json`, `signed-out.json`, `unreachable.json`: for each route, the status and body the hub would give, `unreachable` dropping the connection. `full` as the design says (two machines, one behind, a member in two programs, one in none)
  - [x] `pnpm dev:fixtures` serves the page from them, `?fixture=<name>` picking a set. `pnpm dev` proxies `/view/sign-in` and `/view/call/` to `AMOEBA_VIEW_URL`, rewriting `Origin` and `Host` to it, and stops with a message when it is not set
  - [x] Tests: a Vitest test parses each done body with the app's schemas; `tests/test_page_fixtures.py` validates the same bodies into `MachinesView` and `SessionsView`. `pnpm dev` with no `AMOEBA_VIEW_URL` exits non-zero naming it
  - [x] Success: Python checks and `pnpm lint typecheck test build` pass

**Commit**: `feat: add the page's fixtures and development servers`

## 10. The package and CI (D13, CI and release; effort 3)

- [x] **10.1 The build**
  - [x] `pyproject.toml`: `src/amoeba/hub/page/**` in the wheel's `artifacts`; a `[tool.hatch.build.targets.sdist]` with the same artifacts; a custom build hook at `hatch_build.py`
  - [x] `hatch_build.py`: on a wheel or source archive build with no `src/amoeba/hub/page/index.html`, fail naming `pnpm --dir page install && pnpm --dir page build`; skip an editable build. `uv sync` with no built page still works

- [x] **10.2 The two wheel tests** (D13)
  - [x] A session fixture copies the tracked files (`git ls-files`) to a temporary directory, adds a stand-in `index.html` and asset, and runs `uv build` (source archive, then the wheel from it). `tests/test_wheel_contents.py` asserts the wheel has the page as well as what it asserts today; `tests/answering/test_wheel_contents.py` takes its wheel from the same fixture. The copy takes tracked files only, so `git add hatch_build.py` before running it
  - [x] A second copy without the page: `uv build` fails and names the command

- [x] **10.3 CI** (`.github/workflows/ci.yml`)
  - [x] Job `page`: set up `pnpm` and Node at `page/package.json`'s versions, `uv` and Python as `check` does, `uv sync --dev`, then `pnpm install --frozen-lockfile`, lint, typecheck, test and build. No step in it is named `Tests` (`tests/test_ci_gates_load.py` reads the step of that name)
  - [x] `publish`: `needs: [check, page]`, the same `pnpm` and Node set-up, `pnpm install --frozen-lockfile` and `pnpm build` before `uv build`
  - [x] `.claude/skills/release/SKILL.md`: the local checks gain the page's lint, typecheck, test and build
  - [x] Success: Python checks pass; `uv run python -c "import yaml; yaml.safe_load(open('.github/workflows/ci.yml'))"` loads the workflow

**Commit**: `feat: ship the built page in the package and build it in CI`

## 11. Browser tests (D10, D14, Success Criteria; effort 5)

- [x] **11.1 Set-up**
  - [x] `playwright` in the dev group; `--ignore=tests/browser` in `addopts`; `uv run playwright install chromium webkit`
  - [x] The `page` job gains `uv run playwright install --with-deps chromium webkit` and `uv run pytest tests/browser`. `tests/test_ci_gates_load.py`: the ignored list is `tests/live` and `tests/browser`, and a new test asserts the `page` job runs `uv run pytest tests/browser`
  - [x] `tests/browser/conftest.py`: fails with the build command when the page is not built; a browser context that ignores certificate errors; a helper that runs `amoeba view --no-open` in a fixture home and returns the link; sessions seeded with `session_tick` through the door. Every hub, process and browser is closed at the end, pass or fail

- [x] **11.2 Joined machine** (`tests/browser/test_hub_page.py`, on `two_machine_hub`)
  - [x] The link signs in; both machines and their sessions show under the right program and machine (Success Criterion)
  - [x] The used link in a new context: the refused message names `amoeba view`. The used link in the context already signed in: the lists show and the sign-in stays (Test Case)
  - [x] A link never loaded in one context signs in another (Test Case)
  - [x] The sign-in's reply lost (the route lets the request reach the hub, then aborts the reply): the page says to run `amoeba view` again, and a new link works (Test Case)
  - [x] `--sign-out-all` from `beta`: within one read the page asks for a sign-in. The hub restarted: the page shows it cannot reach the hub, then recovers with no new sign-in (Success Criteria)
  - [x] Reads: every five seconds; none while the tab's visibility is set hidden; one at once when it is shown again (Success Criterion; requests counted)
  - [x] An Android phone's profile in Chromium and an iPad's in WebKit: sign-in, both lists, `scrollWidth` not over the viewport (Test Case)

- [x] **11.3 No hub, development, the installed package**
  - [x] `tests/browser/test_loopback_page.py`: `amoeba view --no-open` in a throwaway home with no hub; the page shows `local` and no sessions; SIGINT leaves no process and the port refuses connections
  - [x] `tests/browser/test_live_look.py`: a copy of `page/` (with `node_modules` linked) under `tmp_path` runs `dev:fixtures`; a value in the copy's `tokens.css` changes, and every element that uses it changes with no reload (a marker on `window` survives) (Success Criterion)
  - [x] `tests/browser/test_installed_page.py`: the wheel from `uv build` into `tmp_path`, installed in a new virtual environment, runs `amoeba view --no-open` in a throwaway home with no Node on `PATH`; the page loads and every recorded request's host is `127.0.0.1` (Technical Requirements)
  - [x] Success: `uv run pytest tests/browser` passes; Python checks pass

**Commit**: `test: add browser tests for the page`

## 12. The load case (Technical Requirements; effort 2)

- [x] **12.1** Extend the existing `test_fifty_ticking_sessions_beside_the_sixteen_clients` (`tests/load/test_door_load.py`) with ten page readers, each signed in with its own code and making both reads every second over HTTPS with its cookie and `Origin`, through the whole run. Every tick within `MAX_TICK_SECONDS`, every gap within `MAX_GAP_SECONDS`, unchanged; the page reads answer
- [x] The CI gate is the `Tests` step of `ci.yml`, a bare `uv run pytest` that collects `tests/load`; `tests/test_ci_gates_load.py` pins it and still passes after 11.1's change to `addopts`
- [x] Success: `uv run pytest tests/load` passes

**Commit**: `test: hold the tick bounds with ten pages reading`

## 13. The documents (Technical Scope, Operator walkthrough; effort 2)

- [x] **13.1** `docs/hub-setup.md`: opening the page with `amoeba view`, comparing the fingerprint (one that differs: do not accept it, and check the address), a lost laptop (`--sign-out-all` from any joined machine, and its token ended with `amoeba hub rm`), a phone or tablet, the browsers 1.2 found with no way past the warning, `--sign-out-all` after a restore, not running an untrusted HTTPS service on the hub's host, and in "Go back a version" deleting `view_sign_in_hours` from the hub's `config.yaml`, with `scripts/update_live.py restore` as the only way back on a machine with no hub
- [x] **13.2** `README.md`: `amoeba view` in a few lines. `docs/cli-contract.md`, `config-contract.md`, `store-contract.md` and `mcp-server.md` are already done (sections 2, 3, 5, 7, 8); confirm `tests/test_contract_docs.py` passes
- [x] Success: Python checks pass

**Commit**: `docs: describe the browser page`

## 14. Walkthrough and final validation (effort 3)

- [x] **14.1 The design's Verification Walkthrough**, steps 1 to 11
  - [x] Run them as written, with one change: build into `"$(mktemp -d)"` with `uv build --out-dir` instead of `dist/`, which already holds files this walkthrough did not make; update steps 10 and 11 in the design to match. When a step fails, still run those that do not depend on it, fix the cause and run it again. Put the real outputs in the design
  - [x] Step 6 runs with no terminal: take the code from `amoeba hub invite alpha`'s `code:` line and pass it to `amoeba join` with `--code`; update step 6 in the design to match
  - [x] Browser steps run with a short Playwright script (certificate errors ignored) in place of a person's clicks; the warning screens of step 6 are read from screenshots as in 1.2. Step 1's color change is the check of 11.3's `test_live_look.py`. Write `not observed` for any step that could not be done
  - [x] Step 7's `amoeba-mcp` session runs in a temporary checkout registered in the joined home, and is stopped in step 11
  - [x] Step 11 runs whatever happened before it: the hub stopped, every throwaway home, temporary build directory and test environment removed. Confirm with `lsof -i :8443` and `ps` that nothing of the walkthrough is left, and that `~/.config/amoeba` and `~/.local/state/amoeba` were not changed. The walkthrough starts no `sq` run

- [x] **14.2 Final validation**
  - [x] `uv run ruff format --check`, `uv run ruff check`, `uv run pyright`, `uv run pytest` (which includes `tests/load`), and `uv run pytest tests/browser` pass; in `page/`, `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build` pass
  - [x] `DOOR_VERSION` is 7. Each Success Criterion and each Test Case of the design is covered by a test recorded above; add the test in its file if one is missing

**Commit**: `docs: complete slice 380, the browser door`
