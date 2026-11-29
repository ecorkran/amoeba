---
docType: review
layer: project
reviewType: slice
slice: adoption
targetKind: slice
rulesSource: project
conventionsSource: AGENTS.md
projectRules: []
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/264-slice.adoption.md
aiModel: claude-opus-5-5
aiProfile: sdk
status: complete
dateCreated: 20261127
dateUpdated: 20261127
reviewedSha: 1647a2812132b0ca11a4873e4a0c09d1cd9f7273
reviewedBlob: bae9f2762790d73f52a112e39909295fc0252743
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 69
injected:
  - key: input
    path: "project-documents/user/slices/264-slice.adoption.md"
    chars: 56965
    sha256: 498846a1f01492a9ad7bd8254412307a54393d6f35f9f777f95e40dcdb4304c7
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.the-hub.md"
    chars: 47600
    sha256: 9ce256dd9c3fdb4f94c64af5bef41e66a3e4ca543ae0bb69498906703ee7078d
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 24525
    sha256: 2387512002bb2a73aa247bc36bc98d7162c5b5110ded41f56319d098d282ddbc
    whole: true
filesRead:
  - "src/amoeba/store/set_aside.py"
  - "src/amoeba/store/sql_sessions.py"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/operations/state_move.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/wire/protocol.py"
  - "tests/wire/test_times.py"
  - "tests/wire/test_protocol.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/store/schema/011_hub_and_door.sql"
  - "src/amoeba/store/schema/001_baseline.sql"
  - "src/amoeba/store/store.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/hub/call_refusals.py"
  - "src/amoeba/hub/store_open.py"
  - "src/amoeba/operations/name_by_id.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/standing.py"
  - "src/amoeba/operations/decisions_models.py"
  - "src/amoeba/store/sql.py"
  - "tests/load/test_no_cf_under_write_lock.py"
  - "src/amoeba/operations/naming.py"
  - "docker/compose.example.yaml"
  - "src/amoeba/hub/start.py"
  - "src/amoeba/store/relocate.py"
  - "src/amoeba/cli/main.py"
  - "project-documents/user/architecture/260-slices.the-hub.md"
  - "src/amoeba/operations/list_registry.py"
  - "tests/store/test_schema.py"
  - "tests/hub/test_set_aside.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
searches:
  - "list_files src/amoeba/**/*.py in ."
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "list_files src/amoeba/{store,hub,wire,client}/*.py in ."
  - "list_files src/amoeba/*.py in ."
  - "list_files src/amoeba/{cli,operations}/*.py in ."
  - "grep PRUNE_STALE_SESSIONS|prune_stale_sessions|def open_state_store|EXPECTED_SCHEMA_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep class RefusalCode|REFUSAL_STATUS|DOOR_VERSION|call_id_reused|hub_error|malformed_call|STEP_CALLS|SERVED_OPERATIONS|WRITING_CALLS|PINNED in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/protocol.py"
  - "grep DOOR_VERSION|CALL_BOUND_SECONDS|RETRY_SECONDS in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep RefusalCode\\)|len\\(RefusalCode|list\\(RefusalCode|REFUSAL_STATUS in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep CREATE TABLE|DROP TABLE|RENAME TO in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep AUTOINCREMENT in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep closed_mark|CLOSED_MARK|LocalStoreClosedError in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def |SIDECAR_SUFFIXES in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/relocate.py"
  - "grep OPERATION_ERRORS\\b.*=|OPERATIONAL_ERRORS|CLI_ONLY_COMMANDS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep standing|open_state_store|Store\\.open in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "list_files src/amoeba/cli/*.py in ."
  - "grep def list_standing|include_withdrawn in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/standing.py"
  - "grep class StandingDocument|class StandingResult|class .*Document\\(|class .*Result\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/standing_models.py"
  - "grep standing in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/decisions_models.py"
  - "list_files tests/{hub_fixture.py,store/seed.py,load/test_no_cf_under_write_lock.py,test_contract_docs.py,laptop_home.py,store/test_vocabulary*.py,store/test_migrations.py} in ."
  - "grep sqlite_master|sqlite_sequence|STORE_TABLES|_table_names in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def call_result|run_served|def needs_config in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/call_work.py"
  - "list_files {config/starter_config.yaml,src/amoeba/config/*.yaml,docker/*,docs/cli-contract.md,docs/store-contract.md,docs/hub-setup.md} in ."
  - "grep def write_through_rename in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/atomic_file.py"
  - "grep def test_|RefusalCode|OPERATIONAL_ERRORS|CLI_ONLY in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep leave|put_back|cleared_mark in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/join_command.py"
  - "grep write_closed_mark|REPLACE_CLOSED_MARK|_write_mark\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep set aside for the hub|was set aside|takes no more writes in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep _open_read_only in /Users/manta/source/repos/manta/amoeba"
  - "grep BUSY_TIMEOUT_SECONDS: Final|class StoreBusyError|class HubStoreMissingError|class HubHomeError|class StoreError in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep 264|stand-in|stand_in in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep list_standing\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep STANDING|class OperationName in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/names.py"
  - "grep schema.{0,20}\\b14\\b|== 14\\b|version.*14\\) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep EXPECTED_SCHEMA_VERSION in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep closed_mark|hub_address, closed_at in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep Route|to_thread|await request|max_body|MAX_CALL_BYTES in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/app.py"
sectionsInDocument: 39
sectionsCovered: 39
turns: 70
promptTokens: 4737841
cachedTokens: 4576926
cacheWriteTokens: 160833
completionTokens: 45349
durationSeconds: 483.4
costUsd: 3.114102
costBasis: provider
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: concern
    category: integration
    summary: "The stand-in hook names `standing`, which records a standing answer; reading them is the `list` operation's standing view"
    location: "project-documents/user/slices/264-slice.adoption.md:345"
  - id: F002
    severity: concern
    category: consistency
    summary: "Departures row contradicts D2"
    location: "project-documents/user/slices/264-slice.adoption.md:321"
  - id: F003
    severity: concern
    category: proportionality
    summary: "Most of the departures table restates departures the architecture has already absorbed"
    location: "project-documents/user/slices/264-slice.adoption.md:317-334"
  - id: F004
    severity: concern
    category: correctness
    summary: "`sessions_to_restart` is keyed on door version, but D2's reasoning is keyed on release"
    location: "project-documents/user/slices/264-slice.adoption.md:173-178"
  - id: F005
    severity: concern
    category: correctness
    summary: "The first `adopt_check` sends the store's schema version before the store is migrated"
    location: "project-documents/user/slices/264-slice.adoption.md:91"
  - id: F006
    severity: concern
    category: concurrency
    summary: "The load's locking ignores the hub's call-order lock and the busy-handler starvation it exists to avoid"
    location: "project-documents/user/slices/264-slice.adoption.md:243-252"
  - id: F007
    severity: concern
    category: under-specification
    summary: "`STORE_TABLES` does not say what happens to `sqlite_sequence`"
    location: "project-documents/user/slices/264-slice.adoption.md:193-205"
  - id: F008
    severity: concern
    category: test-impact
    summary: "Existing tests and pins the design breaks are not named, and line 407's claim is false"
    location: "project-documents/user/slices/264-slice.adoption.md:407"
  - id: F009
    severity: concern
    category: operator-walkthrough
    summary: "The refusal names a script that does not exist when 264 is released alone"
    location: "project-documents/user/slices/264-slice.adoption.md:160"
  - id: F010
    severity: note
    category: correctness
    summary: "Row 5 switches on `holds_this` without comparing digests"
    location: "project-documents/user/slices/264-slice.adoption.md:133"
  - id: F011
    severity: note
    category: parent-accuracy
    summary: "The architecture's description of `join --set-aside-local` disagrees with the code"
    location: "project-documents/user/architecture/260-arch.the-hub.md:140"
  - id: F012
    severity: note
    category: testing
    summary: "The cf lock-probe case needs a seam the opener lacks"
    location: "project-documents/user/slices/264-slice.adoption.md:313"
  - id: F013
    severity: note
    category: accuracy
    summary: "Small path and placement slips"
    location: "project-documents/user/slices/264-slice.adoption.md:309"
  - id: F014
    severity: note
    category: operator-walkthrough
    summary: "The manual walkthrough's laptop home cannot be seeded as written"
    location: "project-documents/user/slices/264-slice.adoption.md:436"
  - id: F015
    severity: pass
    category: verification
    summary: "Claims about existing code check out"
    location: "project-documents/user/slices/264-slice.adoption.md#interfaces-required"
  - id: F016
    severity: pass
    category: alignment
    summary: "Fits the architecture and the slice plan entry"
    location: "project-documents/user/slices/264-slice.adoption.md#data-flow"
---

# Review: slice — slice 264

**Verdict:** CONCERNS
**Model:** claude-opus-5-5

## Findings

### [CONCERN] The stand-in hook names `standing`, which records a standing answer; reading them is the `list` operation's standing view

Lines 43, 84 and 345 say the hook "calls the `standing` operation through `wiring.invoke`". `operations/standing.py:30-56` is the *give* operation. It validates a `StandingRequest` and writes a row inside `store.write()`, and it is in `WRITING_CALLS` (`wire/protocol.py:42-57`). The only served read of standing answers is `list`'s standing view (`operations/list_registry.py:249`, `standing_view`).

`list` is a "client gathers" operation (arch line 173). On a joined machine it reads the cf project and the machine's Squadron runs, and it reports runs. The design should say that this cost is acceptable in an end-of-turn hook, or name a lighter read.

The hook's error handling also needs to change. `cli/stand_in_command.py:161-166` catches only `StoreError`. Through the door, a hub that is down raises `HubUnreachableError`, and only after the 30 s retry time. The design does not say what the hook returns, or how long it may block, when the hub cannot be reached.

### [CONCERN] Departures row contradicts D2

The row says "`adopt` also runs the naming fix first … The local opener that ran it is deleted". D2 (lines 165–171) says the opposite: `adopt` uses `open_state_store`, which is kept and runs `name_members` (`operations/state_move.py:175-201`), and "`adopt` runs no migration and no fix itself". This row is left over from the old design and should be deleted.

### [CONCERN] Most of the departures table restates departures the architecture has already absorbed

The "Parent says" column no longer matches the parent. The architecture amended on 20261127 already says each of these:
- the store stays at its path with nothing backed up (arch 243);
- the lock is held to step 6, with the mark in its transaction (240, 243);
- counts are checked before the hub's store is touched (241);
- the digest decides, and the hub's own digest must not have moved (247);
- sessions, runs and kept results do not count toward "empty" (238);
- the 239 s local lock (60);
- the upload is not JSON (116);
- the upload times are outside the pinned tuple (128);
- the read-only reopen (226);
- the adoption calls keep no result (63);
- the config directory is writable (85).

The table attributes text to the parent that the parent no longer has, which misleads a reader. Cut it down to the departures that are still real: the `machines`, `call_results` and `closed_mark` handling in `HUB_OWN_TABLES`, if anything.

### [CONCERN] `sessions_to_restart` is keyed on door version, but D2's reasoning is keyed on release

D2 says a program of an earlier release "must be restarted". Line 178 then classifies a row by whether it has "this release's `DOOR_VERSION`". D3 (line 213) keeps `DOOR_VERSION` at 3 (`wire/times.py:13`), so a 263-release `amoeba-mcp` has this release's door version and is classed "uses the hub from its next tick". That label is actually right: a 263 program decides its route on every call, so once the client file exists it reaches the hub at door version 3. But D2's prose ("its tools have been failing since … It must be restarted") and the operator walkthrough (line 483) say otherwise. One of them needs to change. The row's `client_version` column (`store/sql_sessions.py:23-26`) is there if the release really matters.

The other half of the justification, "a row with no door version … those are the sessions that must be restarted", is weak. `PRUNE_STALE_SESSIONS` (`sql_sessions.py:45`) deletes every row with no door version, and every session tick of this release runs it (`operations/steps/session.py:61`). So such rows are normally gone before `adopt` reads them. Say this, or drop the `FRESH_HEARTBEAT` split if it buys nothing.

### [CONCERN] The first `adopt_check` sends the store's schema version before the store is migrated

Step 2 reads the schema version on a read-only connection, before step 4's open migrates the store. On a machine where `adopt` is the first command of this release, the store is still at 14. The hub is at 15 and refuses with `schema_differs`, "saying which side to upgrade" (line 207). It would tell the PM to upgrade a laptop that is already current. Running any other command first would get past it, but the message is wrong.

The copy that is sent is always taken after step 4, so it is at this code's `EXPECTED_SCHEMA_VERSION`. Step 2 should send that version, not the stamped one.

### [CONCERN] The load's locking ignores the hub's call-order lock and the busy-handler starvation it exists to avoid

Every JSON call holds the process-wide `_CALL_ORDER` lock for its whole scope (`hub/calls.py:345-349, 377`). Its comment explains why: SQLite's busy handler "starves a waiter for seconds once dozens of sessions tick every half second (263 D18)".

The load's step 2 (`BEGIN IMMEDIATE` to set the mark) and step 5 (the backup into the hub's store, which needs its write lock) run from the upload route. The design never says whether they take `_CALL_ORDER`. Even after the mark is set, every tick still takes the write lock to read the mark and be refused (`store/store.py:210, 259-268`). Without `_CALL_ORDER`, step 2 can hit `StoreBusyError` after 5 s, and step 5 competes with every tick.

That puts both the load and the 2-second tick bound (line 263) at risk. Say that steps 2 and 5 each take `_CALL_ORDER` for their own short span, and not for the upload's body read.

### [CONCERN] `STORE_TABLES` does not say what happens to `sqlite_sequence`

"A test asserts the tuple holds exactly the tables of a freshly migrated store … it is then checked and digested unless it is marked here." A freshly migrated store has `sqlite_sequence`: `owners`, `machines` and five other tables use `AUTOINCREMENT` (migration 011 lines 16, 21, 24), and the owner row is inserted at migration time.

If the table is listed as a record table, every hub is "not empty", because `hub invite` bumps the `machines` sequence. The hub's digest would also move on every invite, which would make a second load `both_changed`. The existing `sql.SELECT_USER_TABLE_NAMES` (`store/sql.py:29-33`) excludes `sqlite_` tables, but the design should say that the tuple, the emptiness check and the digest all exclude SQLite's own tables. The counters themselves come across with the backup, which `inbox`'s highest number depends on (`store/sql_messages.py:143-146`).

### [CONCERN] Existing tests and pins the design breaks are not named, and line 407's claim is false

These would fail as written, and none is listed:
- `tests/wire/test_protocol.py:74` asserts `len(RefusalCode) == 7`. Four codes are added, so it becomes 11.
- `tests/store/test_schema.py:25-46` pins the `TABLES` set. `adoption` is added.
- `tests/store/test_schema_holds_no_mirrored_state.py:23` pins every column under a reason. This needs `closed_mark.reason` and the four `adoption` columns, each with a reason.
- `tests/hub/test_set_aside.py:368` runs `INSERT INTO closed_mark VALUES (1, 'other:1', ?)`, a positional insert. It fails once `reason` adds a fourth column. This is a `join --set-aside-local` test, so line 407 ("passes with its assertions unchanged, apart from the mark's text and the reason parameter") does not hold.

The fixes are small, but the design should list them.

### [CONCERN] The refusal names a script that does not exist when 264 is released alone

The slice plan says each of 264, 265 and 266 "can be released by itself" (260-slices line 145). Yet the `hub_not_empty` and `both_changed` refusals name `docker/hub-restore.sh --empty`, which is not in the repo (`docker/` holds only `Dockerfile` and `compose.example.yaml`). Line 515 admits this.

A refusal that points to a missing file is a dead end for anyone who follows it. In 264 the text should name the way that works now: an empty state directory and an empty `backup_dir`, which matches the message in `hub/start.py:123-128`. 265 then changes the text when it ships the script.

### [NOTE] Row 5 switches on `holds_this` without comparing digests

In row 5, `adopt_check` is called with no digest. Suppose the hub was restored from a backup taken between a first load and a second, and the second load's switch was cut off. Row 5 would then join a hub that is missing the laptop's last writes. Those writes are still in the marked store, and `leave` gets them back, so nothing is lost. Sending the digest here would cost nothing.

### [NOTE] The architecture's description of `join --set-aside-local` disagrees with the code

The architecture says the store is marked "where it is, with a dated backup beside it". `store/set_aside.py:141-191` instead copies the store aside and deletes the original. The slice describes this correctly (line 293). The architecture text should be fixed.

### [NOTE] The cf lock-probe case needs a seam the opener lacks

`open_state_store` passes `subprocess.run` directly (`operations/state_move.py:194`). `name_members` calls cf only when there is an unnamed member (`operations/naming.py:249-253`). So the case in D7 needs a monkeypatch or an injected runner, plus a fixture with an unnamed member. Otherwise it passes without ever probing.

### [NOTE] Small path and placement slips

- The starter config is at `src/amoeba/config/starter_config.yaml`, not `config/starter_config.yaml`.
- The start sequence that would clear a `loading` mark and delete a left-over upload lives in `hub/start.py::prepare_start`, not `serve` (line 80). It should run before `_first_timed_backup` (start.py:255), so the start's backup does not copy the mark.
- In D4 step 6, "if step 5 was not reached" should read "did not complete".

### [NOTE] The manual walkthrough's laptop home cannot be seeded as written

"Holds a seeded local store" names no command that makes it. Add `amoeba init` and `amoeba add` in a test repo, so a person can run the walkthrough from a clean start.

### [PASS] Claims about existing code check out

I checked each of these against the code, and each matches:
- `put_back` clears the mark in place when there is no set-aside store (`set_aside.py:243-247`).
- `REPLACE_CLOSED_MARK` and its two writers are as named.
- `relocate._open_read_only` is a `mode=ro` connect.
- `open_hub_store` defaults to `create=False` and raises `HubStoreMissingError`.
- `_check_without_store` admits `hello`, `SERVED_OPERATIONS` and `STEP_CALLS`.
- `call_result` falls back to `run_served`.
- `CALL_BOUND_SECONDS` is 43, so 43 + 153 + 43 = 239.
- `BUSY_TIMEOUT_SECONDS` is 5.
- `LIVE_SESSION` contains the heartbeat and door-version tests.
- `write_through_rename` exists.
- The compose config mount is not read-only.
- `DoorHooks`, `CLI_ONLY_COMMANDS` and `OPERATIONAL_ERRORS` exist where the design places them.
- Migration 015 is the next number.

### [PASS] Fits the architecture and the slice plan entry

- The flow, the re-run table, the loading mark and `leave` as the undo match arch lines 236–255.
- Every plan bullet for 264 is covered, including the stand-in hook and the documents.
- Dependency direction is right: `wire` imports nothing new, and the hub gets no client import.
- Kill points are each given a way on: the copy, the partial upload, the loading mark, the saved certificate and the handover lock.

### Run Digest

- Response length: 16740 chars
- Response is newline-free: no
- Tool calls made: 69
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: backend default
- Turns: 70
- Tokens — prompt / cached / cache write / completion / reasoning: 4737841 / 4576926 / 160833 / 45349 / not computed
- Duration: 483.4 s
- Cost: $3.11 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 16
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 16
- Finding-shaped matches — surviving validation: 16
