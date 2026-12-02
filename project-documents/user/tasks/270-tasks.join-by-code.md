---
docType: tasks
slice: join-by-code
project: amoeba
lld: user/slices/270-slice.join-by-code.md
dependencies:
- 260-slice.hub-and-door
- 264-slice.adoption
projectState: Slices 260 to 264, 268 and 269 are complete and merged on main. Package
  version 0.2.17, store schema 15 (migrations 001 to 015), DOOR_VERSION 5, `hub.yaml`
  has eight keys, slice 265 (hub init) not built. Checked at breakdown, 20261202.
dateCreated: 20261202
dateUpdated: 20261202
status: not_started
turns: 44
promptTokens: 3753041
cachedTokens: 3601781
cacheWriteTokens: 151188
completionTokens: 41973
durationSeconds: 416.7
costUsd: 2.769931
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 2.7699311000000004
    completionTokens: 41973
---

# Tasks: Join by Code

## Context Summary

- Working on slice 270 (design: `user/slices/270-slice.join-by-code.md`; decisions D1 to D9 are cited by number, success criteria and test cases by their opening words). `amoeba hub invite` prints an address and an eight-character one-time code; `amoeba join <address> --id <machine>` and `amoeba adopt <address> --id <machine>` prove the code to the hub over `POST /join` and get the token back. The join line, its parser and `normalize_fingerprint` are deleted. Next slice: 265 (hub basics), which writes `invite_minutes` into a new `hub.yaml`.
- Paths: no prefix means under `src/amoeba/`. `tests/`, `docs/`, `scripts/` are from the repo root; `user/` means `project-documents/user/`.
- **Existing names this file uses, checked at breakdown:** `wire/join_line.py` (`JoinError`, `JoinLine`, `parse_join_line`, `format_join_line`), `wire/fingerprint.py` (`fingerprint`, `normalize_fingerprint`), `wire/address.py::split_address` (reads `::1` as host `:`, port 1), `wire/protocol.py` (`RefusalCode` with 10 members, `REFUSAL_STATUS`, `CALL_PATH_PREFIX`, `ADOPT_UPLOAD_PATH`, `MAX_CALL_BYTES`, `DoneReply`, `parse_reply`, `is_machine_name`, `done_reply`), `wire/times.py` (`DOOR_VERSION` 5, `DoorTimes`), `store/migrations.py::EXPECTED_SCHEMA_VERSION` (15), `store/machines.py` (`invite_machine`, `hash_token`, `MachineRow`, `list_machines`, `remove_machine`, `the_owner`), `store/sql_machines.py` (`INSERT_MACHINE_NO_TOKEN`, `SET_TOKEN_HASH`, `SELECT_MACHINES`), `store/adoption.py` (`SELECT_HUB_MACHINES`, `INSERT_HUB_MACHINE`, `RENAME_LOCAL_MACHINE`, `HubMachine`, `read_hub_machines`), `hub/admin.py` (`invite`, `Invited`, `machines`, `TOKEN_BYTES`), `hub/app.py::create_app(handle, clock, upload, door_version)`, `hub/calls.py` (`_CALL_ORDER`, `handle_call`, `_check_without_store`, `CallRequest`), `hub/call_refusals.py::Refuser`, `hub/hub_log.py::refusal_line`, `hub/hub_config.py::HubConfig`, `client/call.py` (`call`, `_attempt`, `result_of_reply`, `certificate_error`, `_unreachable`, `_refusal`), `client/adopt.py` (its own upload `_attempt` loop, which calls `result_of_reply` and `certificate_error`), `client/trust.py` (`pinned_context`, `fetch_certificate`), `client/join.py::join(line, *, client_path, cert_path, between, times)`, `wiring_door.py::join(line_text, *, set_aside_local, hooks)`, `wiring_adopt.py::adopt(line_text, *, hooks, door_times, upload_times)`, `cli/main.py::_run`, `cli/hub_commands.py` (`_run_invite`, `_run_machines`, `run_serve`), `scripts/hub_setup.py::invite`, `tests/hub/call_support.py::build_rig`, `tests/hub/in_process_hub.py::InProcessHub`, `tests/hub/join_support.py::line_for`, `tests/hub_fixture.py` (`FixtureHub.invite`, `.join`, `.tokens`, `write_hub_yaml`), `tests/hub/tls_server.py`, `tests/load/lock_probe.py::write_lock_is_held`, `tests/store/schema_14.py`.
- **Where the design and the code differ, found at breakdown** (small conflicts under the Amoeba Design Rules; 0.1 updates the design text):
  - `machine_with_token` does not exist in `tests/hub/call_support.py`; 2.3 adds it. `invite_machine` is used by 20 test modules (`call_support.py` among them), not 22.
  - `wire/protocol.py` is 398 lines. Only `JOIN_PATH` and `RefusalCode.JOIN_REFUSED` go there; the exchange's request and result models (`JoinRequest`, `JoinResult`) go in `wire/join_code.py`.
  - `adopt`'s `between` builds its probe client file from the line's token, which no longer exists before the exchange. `client.join.join`'s `between` takes the probe `ClientFile` (address, `MACHINE_PLACEHOLDER`, token) as its one argument.
  - The door-version refusal message is written inline in `calls._check_without_store`. 3.1 moves it into `door_version_message(door_version, sent)` in `hub/calls.py`, which the exchange imports, so "today's message" is defined once.
  - `certificate_error` and `result_of_reply` take a `ClientFile`; the exchange has none. Both take the address and the machine's name instead (D7's `result_of_reply` change applied to `certificate_error` too). `send` reports "no reply within the retry time" by raising `NoReplyError(elapsed_seconds)` (public in `client/call.py`, since `client/exchange.py` imports it), and lets `ssl.SSLCertVerificationError` pass out, so `call` and the exchange each build their own unreachable and certificate errors.
  - Data Flow step 1 reads the code after the local checks, but D5's "three values" would read it before. The CLI checks `--id`, a bad `--code`, and "no `--code` and no terminal" before it calls the wiring, so each is exit 2 whatever the local state. `wiring_door.join` and `wiring_adopt.adopt` take `address`, `machine` and a reader `Callable[[], str]` that only returns the checked `--code` or prompts at the terminal; they call it after their local checks and before the first network call.
  - Whether a waiting code has ended needs the hub's clock. `list_machines` returns the stored end time while the key is set; `admin.machines(layout, now)` nulls an ended one. `cli/hub_commands.py` passes its `_now()`.
  - No schema-15 fixture store exists. 2.2 adds `tests/store/schema_15.py`, modeled on `schema_14.py`.
- **New modules:** `wire/join_code.py`, `store/schema/016_join_by_code.sql`, `store/machine_invites.py`, `hub/join_exchange.py`, `client/exchange.py`. **New tests:** `tests/wire/test_join_code.py`, `tests/store/schema_15.py`, `tests/store/test_migration_016.py`, `tests/store/test_machine_invites.py`, `tests/hub/test_join_exchange.py`, `tests/hub/join_relay.py` (the relay server), `tests/client/test_exchange.py`, `tests/cli/test_join_cli.py`, `tests/wire/test_fingerprint.py`.
- Closed values are defined once and imported: the alphabet, length, group size, scrypt parameters, `SCRYPT_MAXMEM`, `INVITE_WRONG_TRIES_MAX`, the two proof labels and the salt prefix in `wire/join_code.py`; `DEFAULT_HUB_PORT` in `wire/address.py`; `JOIN_PATH` and `RefusalCode.JOIN_REFUSED` in `wire/protocol.py`; the five log causes as a `JoinRefusalCause` enum, the `join_refused` message and the fixed comparison key in `hub/join_exchange.py`; the code-was-used sentence in `client/join.py`.
- SQL (Design Rules): values bind with `?`; SQL is built only from module-level constants.
- Checks, from the repo root: `uv run ruff format --check .`, `uv run ruff check .`, `uv run pyright`, `uv run pytest -q`. "Checks pass" means all four pass, with no failure beyond the baseline noted in 0.2.
- **Existing tests: a rule, not a list.** The task that makes a change also updates, mechanically, every test that builds a changed type, calls a changed signature, imports a moved or deleted name, or pins a set, count or text the change alters (examples: `len(RefusalCode)` 11 and `REFUSAL_STATUS` in `tests/wire/test_protocol.py`; nine keys in `tests/hub/test_hub_config.py`; `create_app`'s callers; `refusal_line`'s callers; `invite_machine`'s 20 importers; message texts reworded in 7.1). Note under that task the modules it touched. A test changes what it asserts only where a decision reverses the behavior it pins: D3 (re-invite leaves no token; `tests/store/test_machines.py`), D5 (join and adopt take an address, a machine and a code), D8 (`invite` output and JSON), D9 (fixtures join by code). Note each such test under its task. Every other existing test of `join`, `adopt`, `leave` and the two-machine fixture passes with its assertions unchanged.
- `tests/test_contract_docs.py` requires every store column in `docs/store-contract.md` and every `hub.yaml` key in `docs/config-contract.md`, so the task that adds one adds its entry there. Section 8 writes the prose.
- Tests: the autouse `AMOEBA_HOME` fixture, `tests/store_open.py`, `tests/hub/call_support.py`, `tests/hub/in_process_hub.py`, `tests/hub/tls_server.py`, `tests/hub_fixture.py`. Nothing a test makes outside its temporary directory is left behind. No test reads the live store.
- Production state: no task writes the live store or config. Migration 016 reaches the live store and the PM's hub with the next release; `docs/hub-setup.md` gives the `invite_minutes` line to add first.
- Work on branch `270-slice.join-by-code` (0.2). Commit only at `**Commit**:` markers. Update this file through the `task-checker` agent. Do not merge or push.

## 0. Setup (effort 1)

- [x] **0.1 Target, prerequisites and design text**
  - [x] Read `cf config get git.integration_branch`; the target is its value, or `main` if empty. `git checkout {target}`. The design and this task file are committed there, with no other uncommitted change
  - [x] Confirm: `store/schema/015_adoption.sql` exists, `EXPECTED_SCHEMA_VERSION` is 15, `DOOR_VERSION` is 5, `grep -rn` finds each name in the Context Summary's list, and `python -c "import hashlib; hashlib.scrypt(b'x', salt=b'y', n=2**17, r=8, p=1, maxmem=256*1024*1024, dklen=32)"` succeeds
  - [x] Update the design text for each difference in the Context Summary, in the section it touches (Component Structure, D3, D5, D7, D8, D9). Note each section touched under this task
  - [x] Success: the target is checked out and clean apart from the design edits; the design names what this file builds
  - Design sections touched: Component Structure (protocol.py, calls.py, call.py, wiring rows), D3, D5, D8, D9.
  - If a prerequisite is missing, write `BLOCKED: <what is missing>` under this task and stop.

**Commit**: `docs: update slice 270 design to match the task breakdown` (a planning commit on the target, before 0.2 branches from it)

- [x] **0.2 Branch and baseline**
  - [x] `git checkout -b 270-slice.join-by-code {target}`; if it exists, `git checkout 270-slice.join-by-code`
  - [x] Run the checks once and list, by test name, any failure already there. Do not fix them
  - [x] Success: `git branch --show-current` prints the slice branch; the baseline is noted

## 1. The code and the default port (D1, D2, D5; effort 2)

- [x] **1.1 `wire/join_code.py`**
  - [x] Constants, each once: `CODE_ALPHABET` (Crockford base-32, no I, L, O, U), `CODE_LENGTH` 8, `CODE_GROUP` 4, `SCRYPT_N` 2**17, `SCRYPT_R` 8, `SCRYPT_P` 1, `SCRYPT_MAXMEM` 256 MiB, `KEY_BYTES` 32, `NONCE_BYTES` 32, `INVITE_WRONG_TRIES_MAX` 5, `SALT_PREFIX` `b"amoeba-join-1"`, `CLIENT_LABEL` `b"client"`, `HUB_LABEL` `b"hub"`
  - [x] `new_code()` (`secrets.choice`), `format_code(code)` (`K7QM-3XRT`), `normalize_code(text)` (upper-case, drop hyphens and spaces, `O`→`0`, `I` and `L`→`1`; raises `ValueError` naming the expected shape when the result is not eight alphabet characters)
  - [x] `derive_key(code, machine, certificate_pem)`: scrypt per D1, salt = prefix + machine UTF-8 + one zero byte + `bytes.fromhex(fingerprint(pem))`
  - [x] `client_proof(key, nonce)` and `hub_proof(key, nonce)`: HMAC-SHA256 over label + raw nonce bytes; `proofs_match(a, b)` with `hmac.compare_digest`
  - [x] Pydantic models `JoinRequest` (`machine` passing `is_machine_name`, `nonce` and `proof` each exactly 64 lower-case hex characters) and `JoinResult` (`token`, `hub_proof` 64 hex); extra keys forbidden
  - [x] Module docstring says any change to a constant above is a door version change
  - [x] Success: imports only the standard library, pydantic and `amoeba.wire`; pyright strict clean
  - JoinRequest/JoinResult hex type is `HexText` (public alias), fixtures `tests/fixtures/join/hub_certificate.pem` and `other_certificate.pem` added.
- [x] **1.2 Tests: `tests/wire/test_join_code.py`**
  - [x] One test pins every constant in 1.1 (the D2 pin)
  - [x] A vector: a fixed code, machine, certificate PEM (a fixture file under `tests/fixtures/`) and nonce give the key and both proofs written in the test as hex
  - [x] `k7qm3xrt`, `K7QM 3XRT`, `K7QM-3XRT`, `O` for `0`, `l` for `1`: accepted and equal; seven characters, `U`, `!`: `ValueError`
  - [x] `new_code()` gives eight alphabet characters; `format_code` round-trips through `normalize_code`
  - [x] The two proofs for one key and nonce differ; another certificate gives another key
  - [x] `JoinRequest` refuses a bad machine name, a 63-character nonce, upper-case or non-hex proof, an extra key
  - [x] Success: the file passes
- [x] **1.3 `wire/address.py`: `DEFAULT_HUB_PORT` and `with_default_port`**
  - [x] `DEFAULT_HUB_PORT` 8443. `with_default_port(text)` adds `:8443` when the text has no colon, or is `[...]` with nothing after the bracket; raises `ValueError` saying to write an IPv6 host in brackets when it has more than one colon and no brackets; otherwise returns the text unchanged
  - [x] Success: `split_address` is unchanged
- [x] **1.4 Tests: `tests/wire/test_address.py`**
  - [x] `host`→`host:8443`, `host:9000` unchanged, `[::1]`→`[::1]:8443`, `[::1]:9000` unchanged; `::1` and `::1:8443`: `ValueError` naming brackets; a join line's text: `ValueError` from `with_default_port` or `split_address`
  - [x] Success: the file passes; checks pass

**Commit**: `feat: add the join code and the default hub port to the wire package`

## 2. Migration 016, the invite store and `invite_minutes` (D2, D3; effort 3)

- [x] **2.1 Migration 016**
  - [x] `store/schema/016_join_by_code.sql`: `invite_key BLOB`, `invite_expires_at TEXT`, `invite_wrong_tries INTEGER NOT NULL DEFAULT 0` on `machines`
  - [x] `EXPECTED_SCHEMA_VERSION` 16; update every test that pins 15 as the latest version, mechanically
  - [x] Add the three columns to `docs/store-contract.md`'s `machines` entry (one line each, from the design's schema table)
  - [x] Success: a new store is at 16; `tests/test_contract_docs.py` passes
  - Also added the three columns to the pinned list in `tests/store/test_schema_holds_no_mirrored_state.py` and the migration list in `docs/store-contract.md`.
- [x] **2.2 Tests: migration 016**
  - [x] `tests/store/schema_15.py`, modeled on `schema_14.py`: migrate with the list cut at 15, insert an owner and a machine with a token by plain SQL
  - [x] `tests/store/test_migration_016.py`: a schema-15 store migrates to 16, the machine keeps its token hash, the new columns are null, null and 0
  - [x] Success: both pass
- [x] **2.3 `store/machine_invites.py` and `machine_with_token`**
  - [x] SQL constants in `store/sql_machines.py`. Functions, each in the caller's transaction:
    1. [x] `set_invite(transaction, name, key, expires_at, now) -> bool`: insert a new machine with a new `INSERT_INVITED_MACHINE` (name, owner, created_at and the code columns; `INSERT_MACHINE_NO_TOKEN` stays as the `local` machine's insert), or null the token hash and overwrite the key, end time and tries (0) of an existing one; returns whether it is new
    2. [x] `read_invite(transaction, name) -> MachineInvite | None`: `None` when there is no such machine; `MachineInvite(key, expires_at, wrong_tries)` with `key` `None` when no code waits
    3. [x] `count_wrong_try(transaction, name) -> int`: adds one, returns the new count
    4. [x] `clear_invite(transaction, name)`: key and end time null, tries 0
    5. [x] `spend_invite(transaction, name, token_hash)`: set the hash and clear the code in one statement
  - [x] `MachineRow` gains `code_expires_at: datetime | None` (the stored end time while `invite_key` is set); `SELECT_MACHINES` reads it
  - [x] `tests/hub/call_support.py`: `machine_with_token(transaction, name, token_hash, now) -> bool`, which calls `set_invite` with a throwaway key and then `spend_invite`; same arguments and result as `invite_machine`. Every test module that imports `invite_machine` calls `machine_with_token` instead (mechanical). `invite_machine` itself stays until 5.1, which removes its last caller
  - [x] Success: `grep -rn invite_machine tests` finds nothing; checks pass
  - Modules touched: `tests/readable_baseline.py` and the operations, store and hub modules that seeded a token (19 test modules plus `call_support.py`).
- [x] **2.4 Tests: `tests/store/test_machine_invites.py`**
  - [x] `set_invite` for a new name makes a machine with no token; for one with a token it nulls the hash. A second `set_invite` leaves no token and only the second key (D3; this replaces the re-invite assertion in `tests/store/test_machines.py`, noted under this task)
  - [x] `read_invite` for an unknown name, a machine with no code, and one with a code; `count_wrong_try` counts; `spend_invite` sets the hash and clears all three columns
  - [x] `list_machines` shows `code_expires_at` while the key is set and `None` after `clear_invite`
  - [x] `rm-machine`'s `remove_machine` deletes a machine with a waiting code (the row and its columns go together)
  - [x] Success: the file passes
  - `tests/store/test_machines.py`: the re-invite assertion was removed (replaced by "a second set_invite leaves no token and only the second key" in `test_machine_invites.py`); its other uses call `machine_with_token`.
- [x] **2.5 `invite_minutes` in `hub.yaml`**
  - [x] `HubConfig.invite_minutes`: `StrictInt | StrictFloat`, `gt=0`, required, no default; docstring says nine keys
  - [x] `hub/hub.yaml.example`: `invite_minutes: 10` with a one-line comment
  - [x] `docs/config-contract.md`: the key's entry, so the contract test passes
  - [x] Every test that writes a `hub.yaml` adds the key (examples: `tests/hub_fixture.py::write_hub_yaml`, `tests/hub/start_support.py`, `tests/hub/test_hub_config.py`, `tests/hub/test_hub_lifecycle.py`, `tests/hub/test_backup_loop.py`); `tests/hub/test_hub_config.py` changes its pin from eight keys to nine and gains: missing `invite_minutes` names it, `0` and `-1` are refused
  - [x] Success: checks pass
- [x] **2.6 The adoption load carries the code columns (D3)**
  - [x] `SELECT_HUB_MACHINES`, `HubMachine` (and its `values`), `INSERT_HUB_MACHINE` and `RENAME_LOCAL_MACHINE` carry `invite_key`, `invite_expires_at`, `invite_wrong_tries`
  - [x] Test in `tests/hub/test_adoption_load.py`: a hub machine other than the caller with a waiting code keeps its key, end time and tries in the loaded store
  - [x] Success: checks pass

**Commit**: `feat: add migration 016, the invite store and invite_minutes`

## 3. The hub's side (D1, D4, D8; effort 4)

- [x] **3.1 Shared pieces**
  - [x] `wire/protocol.py`: `JOIN_PATH = "/join"`; `RefusalCode.JOIN_REFUSED = "join_refused"` with status 403 in `REFUSAL_STATUS`
  - [x] `hub/calls.py`: `_CALL_ORDER` becomes `CALL_ORDER` (update `hub/upload.py`'s comment); the door-version message moves into `door_version_message(door_version, sent)`, which `_check_without_store` calls
  - [x] `refusal_line(time, peer, code, machine, cause=None)` writes ` cause=<cause>` at the end when given; `Refuser.refuse(..., machine=None, cause=None)` passes it on
  - [x] Tests: `tests/wire/test_protocol.py` (11 codes, `join_refused` 403); `tests/hub/test_hub_log.py` (with and without a cause)
  - [x] Success: checks pass
- [x] **3.2 `hub/join_exchange.py`**
  - [x] `JoinPost` (headers, body, peer) and `handle_join(post, *, open_store, clock, door_version=DOOR_VERSION) -> CallReply`; never raises
  - [x] D4's order: door-version header (refuse `door_version` with `door_version_message`); body parses as `JoinRequest`, else `malformed_call` with no store read; plain read with `read_invite` and no lock: no machine or no key → one `proofs_match` against the fixed key, refuse `join_refused` with cause `unknown_machine` or `no_code`
  - [x] With a key: `with CALL_ORDER, store.write()`, `read_invite` again, then: ended on `clock()` → `clear_invite`, cause `expired`; proof wrong → `count_wrong_try`, at `INVITE_WRONG_TRIES_MAX` also `clear_invite`, cause `tries_used_up`, else `wrong_code`; key gone on the re-read → `no_code`; proof right → `secrets.token_urlsafe(TOKEN_BYTES)`, `spend_invite` with `hash_token`, reply `done_reply({"token", "hub_proof"})`
  - [x] A refusal is returned after the transaction commits, so a counted try or a clear is kept. Any exception → `Refuser.for_exception` (rolls back; nothing spent)
  - [x] One `JOIN_REFUSED_MESSAGE` with a `<machine>` slot (D4's text); the machine is logged only when it passed `is_machine_name`; the code, nonce, proof and token are never logged. `TOKEN_BYTES` moves from `hub/admin.py` to this module, and `admin` imports it
  - [x] Success: imports nothing from `amoeba.client` (the import-boundary test passes); never calls `derive_key`
  - Verified through the app (tests/hub/test_app.py): over-limit body is `malformed_call`, `join_refused` travels as 403 with the door-version header.
- [x] **3.3 The route**
  - [x] `create_app(handle, clock, upload, join, door_version)`: `POST JOIN_PATH` checks the declared length as the call route does, reads the body, runs `join` in a worker thread, replies with the door-version header
  - [x] Callers: `cli/hub_commands.py::run_serve` (binds `handle_join` to `open_hub_store` and `_now`), `tests/hub/in_process_hub.py` (binds the rig's opener, clock and door version), and any test that calls `create_app`
  - [x] Success: checks pass
- [x] **3.4 Tests: `tests/hub/test_join_exchange.py`** (handler-level, on `build_rig` stores; codes set with `set_invite` and a key from `derive_key` against the rig's certificate)
  - [x] Right proof: token whose hash is stored, the code cleared, `hub_proof` correct for the nonce
  - [x] A right proof for A's code sent with B's name: refused; B's tries rise only when B has a code waiting
  - [x] Fifth wrong try clears the code, its log line has `cause=tries_used_up`, the first four `wrong_code`; the sixth, with the right proof, is refused with `cause=no_code`
  - [x] Expired code, right or wrong proof: refused, columns cleared, `cause=expired`
  - [x] Body not JSON, a nonce not 64 hex: `malformed_call`, no store read (an opener that fails the test if called). Body over the limit: `malformed_call` (through the app, 3.3)
  - [x] Another door version: `door_version`, the try count unchanged
  - [x] No code waiting: refused without taking a lock (another connection holds the store's write lock and the test holds `CALL_ORDER`; the reply still comes within one second)
  - [x] Two right proofs at once from two threads: one token, one `join_refused`
  - [x] The `loading` mark set (264's mark) with a code waiting: `hub_error`, the code still waits; after the mark is cleared the same proof gets the token
  - [x] `hashlib.scrypt` patched to raise: every case above still passes (the hub never stretches)
  - [x] The refused body's message is the same for unknown machine, no code, expired and wrong code
  - [x] Success: the file passes; checks pass

**Commit**: `feat: add the hub's join exchange route`

- [x] **3.5 `hub machines` shows a waiting code (D8)**
  - [x] `admin.machines(layout, now)` nulls a `code_expires_at` at or before `now`; it stays a read
  - [x] `_run_machines`: a machine with a code gets `  code: until <iso time>` at the end of its line; JSON gains `code_expires_at` (null when none or ended)
  - [x] Tests in `tests/hub/test_admin.py`: shown while waiting; not shown after `spend_invite`, after expiry (columns still set, and the store's file is unchanged after the command), or after `clear_invite`
  - [x] Success: checks pass

**Commit**: `feat: show a waiting code in hub machines`

## 4. The client's side of the exchange (D1, D7; effort 3)

- [x] **4.1 `client/call.py`: `send`**
  - [x] Move the retry loop out of `call` into `send(address, context, path, body, headers, times) -> tuple[Reply, str | None]`: same attempts, pauses and bound; raises `NoReplyError(elapsed_seconds)` at the retry time; lets `ssl.SSLCertVerificationError` pass out unretried
  - [x] `call` uses `send`, turning those into today's `_unreachable` and `certificate_error`. `result_of_reply(address, machine, reply, version_header)` and `certificate_error(address, machine)`; update `client/adopt.py`'s upload, which keeps its own loop
  - [x] Success: every existing test of `call` and the upload passes unchanged
- [x] **4.2 `client/trust.py`: a certificate held in memory**
  - [x] `pinned_context(cert_path=None, *, pem=None)`: exactly one given; `pem` loads through `cadata`
  - [x] Test in `tests/hub/test_trust.py`: a context from the PEM text connects to the in-process hub; from another certificate it fails verification
- [x] **4.3 `client/exchange.py`**
  - [x] `exchange(address, machine, code, pem, times) -> str` (the token): key from `derive_key`, a nonce from `secrets.token_bytes(NONCE_BYTES)`, the client's proof; `send` to `JOIN_PATH` over `pinned_context(pem=pem)` with the door-version, client-version and content-type headers, no `Authorization`, no call id
  - [x] `NoReplyError` → `HubUnreachableError` naming the address and adding that a hub older than this release does not serve join by code and must be upgraded. Certificate mismatch → `HubCertificateError`, not retried. A refusal → `result_of_reply`'s `HubRefusedError` with the hub's message, not retried
  - [x] A done result that is not a `JoinResult`, or whose hub proof does not match: `JoinError` saying the hub at the address does not know the code; not retried
  - [x] `JoinError` moves to `client/errors.py` here, so there is one class at every commit: `wiring.py`, `client/join.py` and `wiring_door.py` import it from there, and `wire/join_line.py` (which may not import `amoeba.client`) raises `ValueError`, which `wiring_door.join` and `wiring_adopt.adopt` turn into `JoinError` until 5.3 and 5.4 drop the line. `tests/wire/test_join_line.py` expects `ValueError` (mechanical)
    - Note: `wiring_door.join` and `wiring_adopt.adopt` call `client_join.parsed_line` (new, in `client/join.py`) for the `ValueError`-to-`JoinError` conversion.
  - [x] Success: imports nothing from `amoeba.hub` or `amoeba.store`
- [x] **4.4 Tests: `tests/client/test_exchange.py`** (an `InProcessHub`; `tests/hub/join_support.py` gains `code_for(hub, machine)`, which sets a waiting code through `set_invite` and returns it; `line_for` stays until 5.6)
  - [x] Right code: a token the hub knows; the same code again: `HubRefusedError` `join_refused`
  - [x] `tests/hub/join_relay.py`: a TLS server that presents its own certificate (or one it is given) and relays `/join` bodies to the real hub, with an option to drop the first reply after forwarding it. Through it: refused, one wrong try counted on the hub
  - [x] A server whose `/join` answers `done` with a wrong hub proof: `JoinError`
  - [x] A server with no `/join` route (`tests/hub/tls_server.py`, short `DoorTimes`): `HubUnreachableError` naming the upgrade
  - [x] A hub that presents another certificate at the POST than the PEM given: `HubCertificateError`, one attempt, no try counted
  - [x] The reply lost after the hub committed: the exchange posts through a relay that presents the hub's own certificate and key and drops the first reply; the repeat is `join_refused`
  - [x] Success: the file passes; checks pass

**Commit**: `feat: add the client's side of the join exchange`

## 5. Join, adopt and invite by code (D3, D5, D6, D8, D9; effort 5)

The switch from line to code is one commit: `invite` stops making a token in the same change that moves `join`, `adopt` and the fixtures, so no commit has an `invite` that the fixtures cannot use.

- [x] **5.1 `admin.invite` makes a code (D3, D8)**
  - [x] Order: check the name, open the store, read `hub.yaml` and the certificate, `new_code()`, `derive_key` (before any transaction, so no lock is held during the stretch), then one `store.write()` with `set_invite` and `now + invite_minutes`
  - [x] `Invited(machine, is_new, address, code, expires_at, minutes)`; the code is formatted and stored nowhere. Delete `invite_machine` and `SET_TOKEN_HASH` if nothing else uses it
  - [x] `_run_invite` prints D8's four lines (minutes with `:g`; `(new)` or `(any earlier token or code has ended)`); JSON `{"machine", "new", "address", "code", "expires_at"}`
  - [x] Success: `uv run pyright` and `uv run ruff check` report nothing in `hub/admin.py` and `cli/hub_commands.py`. The suite is not expected to pass until 5.6 and 5.7 have moved the fixtures and tests; run each of 5.2 to 5.6's checks as that task lands
- [x] **5.2 `client.join.join` takes the address, machine and code**
  - [x] `join(address, machine, code, *, client_path, cert_path, between, times)`: `fetch_certificate`, `exchange` (nothing saved before it passes), save the certificate, `hello` with a probe `ClientFile` holding the token, `between(probe)`, write the client file; the `finally` restore is unchanged
  - [x] After the exchange passed, an exception gets `add_note(code_used_sentence(machine))` (D6's text) as it re-raises
  - [x] Delete the fingerprint comparison and the `JoinLine` import; `change_address`'s message names `amoeba join <address> --id <machine>`
  - [x] Success: `uv run pyright` and `uv run ruff check` report nothing in `client/join.py`
- [x] **5.3 `wiring_door.join` and the `join` command (D5)**
  - [x] `join(address, machine, read_code, *, set_aside_local, hooks)`: hub-home and local-store checks, `with_default_port` then `split_address` (a `ValueError` becomes `JoinError`), `read_code()`, then `client_join.join`. The `between` closure takes the probe `ClientFile` as its parameter and does not use it
  - [x] `cli/join_command.py`: positional `hub_address` (nargs `?`), `--id`, `--code`, `--address` with dest `new_address`. Usage errors (exit 2), all found in `run_join` before the wiring is called: both or neither of address and `--address`; an address without `--id`; `--id` failing `is_machine_name`; `--code` failing `normalize_code`; no `--code` and stdin not a terminal (names `--code`); `--set-aside-local`, `--id` or `--code` with `--address`
  - [x] `read_code(parser, given) -> Callable[[], str]`, run by `run_join` before the wiring: with `given`, normalizes it now (a bad shape is a usage error) and returns a reader that returns it; with no `given` and no terminal, a usage error naming `--code`; with a terminal, returns a reader that writes `code: ` to stderr, reads one echoed line from stdin and normalizes it (a bad shape, or end of input, is a usage error naming `--code`, never an `EOFError` traceback)
    Note: the usage-error and code-reading logic is shared by `join` and `adopt` in the new `cli/join_input.py` (`machine_id`, `read_code`, `add_join_arguments`).
  - [x] Success: `uv run pyright` and `uv run ruff check` report nothing in `wiring_door.py` and `cli/join_command.py`
- [x] **5.4 `wiring_adopt.adopt` and the `adopt` command**
  - [x] `adopt(address, machine, read_code, *, hooks, door_times, upload_times)`: `check_laptop`, the address as in 5.3, the config read, `read_code()`, then `client_join.join`; `between(probe)` uses the probe it is given
  - [x] A `hub_not_empty` or `schema_differs` rejection's message ends with the code-was-used sentence (D6)
  - [x] `cli/adopt_command.py`: positional address, `--id`, `--code`, the same usage errors found before the wiring is called, and `read_code`
  - [x] Success: `uv run pyright` and `uv run ruff check` report nothing in `wiring_adopt.py` and `cli/adopt_command.py`
- [x] **5.5 The error boundary prints notes (D6)**
  - [x] `cli/main.py::_run`: after `error: <type>: <message>`, each of the exception's `__notes__` on its own line
  - [x] Test in `tests/cli/test_terminal_errors.py`: an operational error with a note prints both lines and exits 3
  - [x] Success: that test passes
- [x] **5.6 The fixtures move to the code (D9)**
  - [x] `tests/hub_fixture.py`: `invite` returns the code from `invite -j`; `join` runs `join <address> --id <machine> --code <code> -j`; `tokens[machine]` is read from the client file the join wrote
  - [x] `tests/hub/join_support.py`: `line_for` is deleted; `code_for` is the way to get a code
  - [x] Success: `uv run pyright` reports nothing in the two files; `grep -n "line_for\|join_line" tests/hub_fixture.py tests/hub/join_support.py` finds nothing
- [x] **5.7 Existing tests move to the code (D9)**, one directory at a time. Each module that joined or adopted by line, or passed `hub.invite()`'s result to `join`, passes the address, machine and code instead (the design's Migration Plan lists them)
  - [x] `tests/hub/` (among them `adopt_support.py`, `two_homes.py`, `test_join.py`, `test_set_aside.py`, `test_adopt*.py`, `test_door_*.py`, `test_rm_machine_work.py`); `tests/hub/test_admin.py`'s invite tests assert D8's output. Check: `grep -rn "line_for\|join_line\|parse_join_line" tests/hub` finds nothing
  - [x] `tests/operations/`, `tests/cli/`, `tests/load/`, `tests/store/`, `tests/wire/test_address.py`. Check: the same `grep` over those directories finds only `tests/wire/test_join_line.py`
  - [x] `tests/test_wiring.py`. Check: the same `grep` over it finds nothing
  - [x] Success: checks pass, with the 261 to 264 two-machine tests unchanged apart from how they join
    Note: `tests/scripts/test_hub_setup.py` still names `JOIN_LINE`; that is section 6.
- [x] **5.8 Tests: `tests/hub/test_join.py`**
  - [x] Two-machine fixture: `hub invite` and `join <address> --id <machine> --code <code>` leave a `0600` client file and the certificate; the next call is served
  - [x] Code typed lower case without hyphen and the port left off: joins; the client file holds `host:port`
  - [x] A wrong code: refused, no file on the client; after five wrong tries the right code is refused. A used code, an expired one (rig clock moved) and a replaced one: refused with the one message
  - [x] Through the relay (`tests/hub/join_relay.py`, its own certificate), against a server answering `done` with a wrong hub proof, and against a hub that presents another certificate at the POST than at the fetch: `join` fails, and neither the client file nor the certificate exists afterwards
  - [x] `invite` for a machine with a token: its next call is `bad_token`. `rm-machine` with a code waiting: the code is refused afterwards
  - [x] `hello` failing after the exchange on a new machine: no certificate, no client file, the printed error ends with the code-was-used sentence. On a joined machine, a refused exchange and a failing `hello` each leave the previous client file and certificate as they were
  - [x] Reply lost after the hub committed: nothing saved, `hub machines` shows `token: yes  last call: never`, a new `invite` and join pass
  - [x] A client joined before the upgrade (client file and certificate written directly, token seeded with `machine_with_token`): its next call is served
  - [x] No token and no fingerprint appear in the text or JSON output of `join` (`grep` the captured output for the token and `fingerprint(pem)`)
  - [x] Success: the file passes
- [x] **5.9 Tests: `tests/hub/test_adopt.py`**
  - [x] `adopt` into an empty hub passes 264's adoption tests; into one that is not empty: exit 1, the message names `amoeba hub invite`, no client file or certificate, the same code refused again
  - [x] An adoption load while another machine has a code waiting: that code joins afterwards
  - [x] No token and no fingerprint in the text or JSON output of `adopt`
  - [x] Success: the file passes
- [x] **5.10 Tests: `tests/hub/test_admin.py`**
  - [x] `invite` prints D8's four lines and JSON keys, with no token and no fingerprint in either
  - [x] `invite` on a hub whose `hub.yaml` lacks `invite_minutes`: `HubConfigError` naming the key, and the machine's token hash is unchanged
  - [x] Success: the file passes
- [x] **5.11 Tests: `tests/cli/test_join_cli.py`** (the `join` and `adopt` arguments)
  - [x] The prompt: `run_join` with a fake terminal stdin reads the typed code and joins; the prompt is on stderr and `-j` stdout is one JSON document
  - [x] Usage errors from 5.3 each exit 2 with no network call (a `fetch_certificate` patched to fail the test), including no `--code` on a non-terminal in a home with a local store, and `--id` or `--code` given with `--address`; end of input at the prompt: exit 2 naming `--code`, no traceback; `::1` without brackets and a join line as the address: `JoinError`, exit 3, no network call; nothing listening: `HubUnreachableError` naming the address, nothing saved
  - [x] Success: the file passes; checks pass
- [x] **5.12 Delete the join line**
  - [x] Delete `wire/join_line.py` and `tests/wire/test_join_line.py`; its `fingerprint()` test moves to `tests/wire/test_fingerprint.py`
  - [x] Success: `grep -rn join_line src tests` finds nothing; checks pass

**Commit**: `feat: join and adopt a hub by address, machine name and code`

## 6. Set-up script and the door load test (D8, Technical Requirements; effort 2)

- [x] **6.1 `scripts/hub_setup.py`**
  - [x] For each `--invite` it prints `amoeba hub invite`'s output as it is, with no join-line heading; the module docstring says so
  - [x] `tests/scripts/test_hub_setup.py`: the output holds `invite`'s four lines (from the stubbed command), no join line, and no token or fingerprint (the stub's lines carry neither, and nothing the script prints adds one)
- [x] **6.2 The door load test**
  - [x] `tests/load/test_door_load.py`: while the 16 clients call, one thread runs `hub.invite` and `hub.join` for a third machine; it joins, and `MAX_CALL_SECONDS` still holds for every call
  - [x] Success: checks pass

**Commit**: `feat: print invite's output from hub_setup and join during the door load test`

## 7. Messages and the fingerprint parser (Migration Plan; effort 2)

- [x] **7.1 Reword every message that names a join line**
  - [x] In each module the Migration Plan names (`wire/__init__.py`, `wire/address.py`, `wire/fingerprint.py`, `client/trust.py`, `client/call.py`, `client/adopt.py` `WAYS_ON`, `client/client_file.py` `JOIN_AGAIN_ADVICE`, `operations/adopt_local.py` `JOIN_COMMAND` and `JOIN_SET_ASIDE_COMMAND`, `hub/adoption.py::not_empty_message`, `hub/hub_config.py`, `hub/start.py`, `store/store.py`), and in the help texts and docstrings 5.1 to 5.4 left (`cli/hub_commands.py`'s `invite` help, `cli/join_command.py`'s `join` help and module docstring, `client/join.py`'s module docstring, the `join` and `adopt` docstrings in `wiring_door.py` and `wiring_adopt.py`), `join <line>` becomes `amoeba join <address> --id <machine>` and `adopt <line>` becomes `amoeba adopt <address> --id <machine>`; "join line" in a comment or docstring names the code
  - [x] `hub/calls.py::BAD_TOKEN_MESSAGE`, which says a bare `amoeba join`: it names `amoeba join <address> --id <machine>`
  - [x] Tests that pin those texts are updated mechanically
  - [x] Success: `grep -rniE "join[_ ]line|<line>" src scripts` finds nothing
- [x] **7.2 Delete `normalize_fingerprint`**
  - [x] Delete it from `wire/fingerprint.py` and its tests
  - [x] Success: checks pass

**Commit**: `refactor: reword join-line messages and delete normalize_fingerprint`

## 8. Documents (Integration Requirements; effort 2)

- [x] **8.1 Contracts**
  - [x] `docs/cli-contract.md`: `hub invite` (text and JSON), `hub machines` (`code: until`, `code_expires_at`), `join` and `adopt` with address, `--id`, `--code`, the prompt, exit codes, `join_refused`, the code-was-used sentence; no join line
  - [x] `docs/config-contract.md`: `invite_minutes` (required, above 0, example 10); `docs/store-contract.md`: prose for the three columns and when they are cleared; `EXPECTED_SCHEMA_VERSION` 16 and the migration list ending at `016_join_by_code.sql`; `token_hash` null also for an invited machine whose code is not yet used; the writers table says `amoeba hub invite` writes a `machines` row or the code columns with the token hash nulled, and gains a row for the join exchange, which writes the token hash and clears the code columns
- [x] **8.2 Runbook and examples**
  - [x] `docs/hub-setup.md`: invite and join by code; its upgrade section says to add `invite_minutes: 10` to `hub.yaml` before rebuilding, and what a hub started without it prints
  - [x] `hub.yaml.example`'s `address` comment, `README.md`, the comment block in `docker/compose.example.yaml`
  - [x] `user/architecture/260-arch.the-hub.md` was amended with the design; confirm `grep -n "join line"` there finds only amendment notes
  - [x] Success: `grep -rniE "join[_ ]line" src scripts docs README.md docker` finds nothing; checks pass

**Commit**: `docs: describe join by code in the contracts and the runbook`

## 9. Validation and walkthrough (effort 2)

- [x] **9.1 Final checks**
  - [x] Checks pass, with no failure beyond the 0.2 baseline; confirm each Success Criterion's check above is checked off
- [x] **9.2 Verification Walkthrough** (the design's steps 1 to 7, by the implementing agent)
  - [x] Step 1's tests pass
  - [x] Set-up for steps 2 to 5: `unset AMOEBA_HOME` (it would put the hub and the clients in one home), then `WORK=$(mktemp -d)`. Find the hub's `hub.yaml` path with `HOME=$WORK/hub uv run python -c 'from amoeba.config.home import hub_file_path; print(hub_file_path())'`, and copy `src/amoeba/hub/hub.yaml.example` there with `bind: 127.0.0.1`, `port` 8443 (or a free port when 8443 is taken), `address: 127.0.0.1:<port>`, `backup_dir: $WORK/backups` written out as an absolute path, and `invite_minutes: 10`. Start the hub with `HOME=$WORK/hub amoeba hub serve &` (`hub init` is slice 265, not built)
  - [x] Steps 2, 3 and 5 as the design gives them. When the port is not 8443, step 3 joins `127.0.0.1:<port>`, and leaving the port off is covered by step 1's tests
  - [x] Step 4 through a pseudo-terminal (Python `pty.spawn`, or `script -q /dev/null` on macOS): `code: ` appears on the terminal and the typed code joins
  - [x] Step 6: the `grep` finds nothing, and the captured output of steps 2 to 5 holds no token from the client files
  - [x] Step 7, pass or fail: stop the hub, `rm -rf $WORK`; `ls $WORK` fails
  - [x] Update the design's walkthrough with the commands as run and mark it refined; note any step that changed under this task
  - [x] Success: every step passed, or its failure is noted with the error text
    Note: the walkthrough needs the starter `config.yaml` in the hub's config home, as `scripts/hub_setup.py` writes it, or `decisions` prints the hub's ConfigError.
    Note: a development checkout uses `amoeba-dev` homes.
    Note: `docs/cli-contract.md` was corrected during the walkthrough: `join_refused` is a `HubRefusedError`, not a `JoinError`.

**Commit**: `docs: record the slice 270 verification walkthrough`
