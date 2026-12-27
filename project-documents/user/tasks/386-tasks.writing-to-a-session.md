---
docType: tasks
slice: writing-to-a-session
project: amoeba
lld: user/slices/386-slice.writing-to-a-session.md
dependencies:
- 380
- 381
- 382
- 383
- 384
- 385
projectState: Slices 260 to 271 merged to main. Slices 380 (browser door), 381 (session
  report), 382 (agents board), 383 (needs you), 384 (activity) and 385 (what Amoeba
  knows) are designed and broken into tasks but not built; this slice starts after
  all six are merged. On main today the store is at schema 18 and `DOOR_VERSION` is
  7; after 385 the store is at 24, the door version is 9, and `PAGE_CALLS` with its
  writes, `Transaction.owner_for`, `needs_you`, `session`, `activity` and `page/`
  exist.
dateCreated: 20261221
dateUpdated: 20261227
status: complete
turns: 72
promptTokens: 3863080
cachedTokens: 3261713
cacheWriteTokens: 601325
completionTokens: 66777
durationSeconds: 520.9
costUsd: 6.799329
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 6.799329
    completionTokens: 66777
---

# Tasks: writing-to-a-session (slice 386)

## Context Summary

- Working on slice 386: the PM types a message on a session's page, and only that session gets it. It is a third kind of message, `user`, with the id `user:<said number>`. The agent reads it with `inbox` under `user_messages` and answers with `reply`, action `answer`. A message whose session ends first comes back under "Needs you". Migration `025`; the door version goes to 10.
- **Precondition.** Slices 380 to 385 are merged to `main`. Check with `git log main --oneline | grep -iE "complete slice 38(0|1|2|3|4|5)"` (six lines) and `ls src/amoeba/store/schema/024_*`. If any is missing, write `BLOCKED: slice 380, 381, 382, 383, 384 or 385 is not merged` here and stop.
- The design (D1 to D9, State Management, API Contracts, Database / Storage Schema, UI Specifications, Test Cases, Verification Walkthrough, Operator walkthrough) is the reference; tasks point at it and do not repeat it.
- Branch `386-slice.writing-to-a-session` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- This is the last slice of 380's plan. Next planned: initiative 400 (delivering into a running turn).

Code facts checked on 20261221 against `main` and the 380 to 385 task files. Source paths are under `src/amoeba/`. Names those slices create are marked (380) to (385); confirm each once they are merged, and where one differs, follow the code and note it under the task.

- `messages` has 22 columns at schema 18, the trigger `messages_owner_required`, the four indexes of `006`, and two of `023` (384): (`created_at`, `message_id`), and a partial one on (`state_changed_at`, `message_id`) for the four ended states. `deliveries.message_id` references it. The migration runner turns foreign keys off, runs `foreign_key_check` and turns them on; create, copy, drop, rename leaves that check empty and the reference naming `messages` (tried on SQLite 3.50.4).
- `said_records` has `UNIQUE (session_id, entry_uuid)`, `said_records_expires`, `said_records_place`, 384's index on `written_at`, an owner trigger and `AUTOINCREMENT`. Nothing references it. 383's `022` shows how a table's `sqlite_sequence` value is carried.
- SQLite uses a partial index only for a query that repeats its condition. 384's `request_ended` names four states with `INDEXED BY`, so against the six-state index it fails with `no query solution`: it changes in the same task as the migration.
- `_TERMINAL` (`store/sql_messages.py`, public after 384) lists a request's four ended states. Every query on requests has `kind = 'request'` but `SELECT_HELD_WORK` (`store/sql_local_work.py`), which looks up a held question's request by its id alone (3.3), and `SET_WAKE_MARK`, which is only given a request's id; `prune_oldest_finished_from` cannot pick a `user` row. `get_message` (`store/messages.py`) is read by `cancel`, `send_write`, `send_note`, `reply`, `status_runs`, `steps/begin.py`, `steps/pause.py` and the store's own modules.
- `SendRequest.kind` is typed `MessageKind`, so a new member would be accepted by `send`. The ids of `CancelRequest` and `SendRequest`, and `parent`, use `RequestId`, whose pattern has no colon. `ReplyAction` is matched exhaustively in `reply._fields` and indexed in `_ALLOWED_FROM` and `_RESULT`; the command's choices for `reply` come from the enum. `render_reply` takes a null `request` as a rejection.
- `sweep` and `sweep_due` (`store/message_sweep.py`) take `prune_after_days` as a value. `src` callers: `operations/message_sweep.py`, `cancel.py`, `send_write.py`, `send_note.py`, `reply.py`, `steps/begin.py`.
- Session rows are removed in `session_end`, in `session_tick` when it finds no member, in `_refresh` (prune, then upsert; all in `operations/steps/session.py`), in `remove_machine(transaction, name)` (`store/machines.py`, called by `rm_machine(layout, name, now)` in `hub/admin.py`), and by the adoption's load (`DELETE_COPY_RUNTIME`, `hub/adoption_load.py` `_prepare`). `write_behind_session` is called for a tick refused for its version. A row is behind when `differs_from_hub` says so, and `LIVE_SESSION` still counts it as live.
- `SELECT_PUSH_ROWS_AFTER` gives a null counterparty for a row with no sender, and `push_rows_after` refuses it. `write_delivery`, `insert_request` and `insert_note` take the owner from `transaction.acting(...)`; `Transaction.owner_for(table)` comes with (383).
- A tool call's path: `mcp/server.py` `call_tool`, `_run`, `run_in_process`, `_invoke_logged`, `wiring.invoke`, then `route` (`wiring_door.py`) or `_dispatch`; on the door, `place_served` gathers values and body keys (`wiring_gather.py`). `route` is also called by `wiring_pause.py`. The body-key names are held both in `operations/` and in `wire/protocol.py`, and a test keeps them equal. `PresenceState.session_id` exists from construction. `inbox` has no config today; `reply` has.
- `tests/store/test_vocabulary_pinning.py` maps one enum to each column and reads checks of the form `CHECK (source IN ('session', 'page'))`. `tests/test_page_fixtures.py` (380) validates each body in `page/fixtures/*.json` into its Python model.
- `tests/operations/message_placed.py` is how tests reach `inbox` and `reply`. `tests/hub_mcp.py` (`serve_mcp`) and `ClientHome.mcp` (`tests/hub_fixture.py`) start `amoeba-mcp` with an SDK client. `tests/live/channels/world.py` allows its session only `inbox` and `list`.
- (384) `ActivityEvent`, `ActivityKind`, `Source`, `seed_every_event`, `machine_is_known`, `activity_record.py`, `key_from_text`. (383) `NeedsYouKind`, `needs_you_in`, `needs_you_lines`, `run_page_write(name, store, document, edges)`, whose check of a named question applies to a constant set (384). (382) `SESSION_LIST_LIMIT` (50), `session_view.py`, `ADDRESSES`.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass; for page tasks, and for every task that changes a file under `page/` (a fixture or a schema in sections 2 and 9 to 11 included), also `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build`, each its own command, in `page/`. At each `**Commit**:` marker the whole `uv run pytest` suite passes.
- **Existing tests.** Mechanical updates (a changed type, signature or field, a moved name, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins: D2 (a push row may have no counterparty) and D5 (a record's session, machine and directory may be null). Note each such test under its task. `send`, `cancel`, notes, wakes and held questions behave as before, so what their tests assert does not change (Integration Requirements). The tests the design's Technical Requirements name are examples, not the whole list.
- **A result that gains a key** has its bodies in `page/fixtures/*.json`, its Zod schema and its contract document changed in the same task.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.
- **SQL** composes from module constants only; values bind with `?`.
- **Shown as text.** The user's text, the question, the answer and names are text on the page, and the CLI prints them through the helper that removes control characters.
- **Processes and ports.** A test that starts a process uses `contained_popen` (`tests/process_containment.py`) and ends it, pass or fail. A test that serves binds port 0. Walkthroughs and live tests remove their homes, checkouts, sessions and Context Forge projects.
- New files stay under 300 lines and functions around 50. Where a touched file is near 300 or over it (`mcp/server.py`, `wiring.py`, `send_write.py`, `cli/render/messages.py`), new code goes in a new module.

---

## 1. Migration `025` and the vocabulary (Database / Storage Schema; effort 4)

- [x] **1.1 `tests/store/schema_24.py`**, modeled on 385's `schema_23.py`: stop at 24 with the same helper, then insert by plain SQL what `schema_23.py` inserts, with a request in every state, a note, deliveries, two said records of which the one with the highest number is then deleted, and a stored `machine_rules` row
  - [x] Success: a short test asserts the stamp is 24 and `PRAGMA foreign_key_check` is empty

**Commit**: `test: add the schema-24 fixture`

- [x] **1.2 `store/vocabulary.py`**: `MessageKind.USER`, `UserMessageState` (`open`, `answered`, `cancelled`, `expired`, `undelivered`) and `SaidSource` (`session`, `page`). `RequestState` gains nothing
- [x] **1.3 `store/schema/025_user_messages.sql`: `messages`**
  - [x] `ls src/amoeba/store/schema`: the last file is `024_*`. If `025` is taken, use the next number everywhere the design names it, and update the design
  - [x] Rebuild as `013` and `022` do, every column, index and trigger carried, the trigger `messages_owner_required` made last. `from_member` and `subject` lose their `NOT NULL`. The new columns, the wider `kind` and `state`, and the partial indexes as the design gives them
  - [x] The table's check: a request or note still has a sender and a subject, has none of the new columns, and is never `answered` or `undelivered`; a `user` row has the form the design gives
- [x] **1.4 The same file: `said_records` and `deliveries`**: rebuild `said_records` with `source` and its check; `session_id`, `machine` and `directory` lose their `NOT NULL`. Its `UNIQUE`, its three indexes and the trigger `said_records_owner_required` (made last) are carried, and so is its `sqlite_sequence` value as `022` carries one (never `INSERT OR REPLACE`; insert when no row was copied). Add `deliveries.session_id`. `EXPECTED_SCHEMA_VERSION` 25
- [x] **1.5 What the new schema and enum break at once**
  - [x] One public constant in `store/sql_messages.py` holds the condition of the ended-state index (all six states); `request_ended` (`store/sql_activity.py`) uses it beside `kind = 'request'`. `_TERMINAL` stays a request's four
  - [x] `SendRequest.kind` accepts `request` and `note` only, in the model and the tool's schema
  - [x] `record_said` writes `source = 'session'`
  - [x] Every exhaustive `match` on `MessageKind` that `pyright` reports; `Message` keeps meaning a request or a note
  - Decided: `pyright` reports none (no exhaustive `match` on the kind exists). `source` is the last column of `said_records`, as added columns are.
- [x] **1.6 Tests of the migration**
  - [x] `tests/store/test_migration_025.py`: the schema-24 store opens at 25 with every row of every table unchanged, `source` `session` and every new column null, `foreign_key_check` empty; the next `said` number is above every number ever given, the deleted one included, and also when the table is empty (Technical Requirement)
  - [x] Inserts by plain SQL: each form of the check accepted, and one refused for each broken rule (a request with a session, a request `answered`, a note with no subject, a `user` row with a sender, a `page` record with a machine, a `session` record without one, no owner)
  - [x] `tests/hub/test_schema_24_start.py`, modeled on 385's `test_schema_23_start.py`: a hub on a schema-24 store starts, with a backup for 24 under `pre-migration/`
  - [x] 384's test that each activity source uses its index passes
  - Decided: the tests of migrations 017 to 024 migrate to the latest schema, so they take what `025` adds back out (`tests/store/table_dump.py`); what 023 itself makes is now read from a store at 23, since `025` widens one of its indexes.
- [x] **1.7 Tests of `send`**: `kind: "user"` is `malformed` in the operation, and the published tool offers `request` and `note` only
- [x] **1.8 Pins and the contract**: `tests/store/test_vocabulary_pinning.py` (`messages.state` against `RequestState` and `UserMessageState` together; `said_records.source`); `docs/store-contract.md` (the columns, the kinds and states, `025` in the migration list and 25 as the highest); `tests/test_contract_docs.py`
  - [x] Success: checks pass

**Commit**: `feat: add migration 025 for the user's messages`

## 2. Recorded words with a source (D5; effort 3)

- [x] **2.1 `store/said.py` and `sql_said.py`**: `SaidRecord` gains `source`; `session_id`, `machine` and `directory` become optional, and `_record` reads them so. `record_page_words(transaction, text, question, key, now, expires_at)` inserts a `page` record and returns its number. `record_said` and `record_page_words` take the owner from `owner_for`
- [x] **2.2 Tests** (`tests/store/test_said.py`): a page record is written under an owner with no acting machine and read back with its three nulls; `record_said` still needs a machine and writes `session`
- [x] **2.3 Where a record is shown**
  - [x] `SaidRecordView` and `AttachedRecord` (`operations/said_models.py`) gain `source` and the optional fields; `operations/stand_in_said.py` and `attached_said` follow. `SAID_NOTICE`'s first sentence says "in a session or on Amoeba's page"
  - [x] `cli/render/said.py` and `attached_said.py`: a page record says it was typed on Amoeba's page, in place of the machine, session and directory
  - [x] `user_said` (`store/sql_activity.py`) reads `source = 'session'` only (D7)
    - Note: the condition is in `store/sql_activity_sources.py`
- [x] **2.4 Tests of it**
  - [x] `tests/operations/test_said.py`: a page record is found by its number from any repo, and is not in the list of the session's project (Test Case)
  - [x] `tests/operations/test_send_said.py`: `send` with `said` naming a page record; the receiver's `inbox` has the words, the question and the source, with no machine (Test Case)
    - Note: the test is `test_words_typed_on_the_page_reach_the_receiver_with_no_machine` in `tests/operations/test_said_in_views.py`
  - [x] `tests/cli/render/test_said.py` and `test_attached_said.py`: the text of a page record, one with no question, one holding control characters
  - [x] `activity`: a page record is no `said` line; opened as a record by its id it still opens, with no machine, session or member
  - [x] `docs/cli-contract.md` (`said`, and `said` on requests and notes)
  - [x] Success: checks pass

**Commit**: `feat: record words typed on the page, with their source`

## 3. The user message in the store (D4, API Contracts; effort 3)

- [x] **3.1 `store/user_messages.py` and `store/sql_user_messages.py`: the row**
  - [x] One definition of the prefix `user:`, with a function that makes an id from a number and one that says whether an id is a user message's
  - [x] `UserMessage` (frozen): the columns a `user` row uses, `text` and `answer` in place of `body` and `result`, its machine and session, and the two fields every read fills from `sessions` (3.2): `session_live` and `session_heartbeat_at`, none with no such row. `insert_user_message` takes the owner from `owner_for`; `depth` is 1
  - [x] `user_message(transaction, id)`, `user_message_by_key(transaction, key)` (limited to `kind = 'user'`), and `user_messages_of_session(transaction, session_id, limit)`, newest first, `limit` none for all of them
  - [x] `change_user_message(transaction, message, state, now, answer, reason)`: compare-and-set on the state it was read in, as `change_state` does; no delivery, which its callers write (section 4)
- [x] **3.2 The state as read**: each read takes `now` and `stale_seconds`, and fills `session_live` (live for the message's member) and `session_heartbeat_at` by one SQL fragment built on `LIVE_SESSION`. `user_state(message, now)` gives the effective state: a stored `open` is `undelivered` when the session is not live, checked first, then `expired` past `expires_at`; any other state is the stored one. `undelivered_since(message)` is `state_changed_at` once recorded, else `session_heartbeat_at`. Every reader (7.1, 9.1, 10.1, 11.2) uses this one type and these two functions
- [x] **3.3 Request code never finds a `user` row** (D3): `get_message` leaves them out, and both lookups in `SELECT_HELD_WORK` gain `kind = 'request'`. A row that names a note stays due, now as one not found
- [x] **3.4 Tests** (`tests/store/test_user_messages.py`)
  - [x] Insert and read back; the key finds it; newest first, and the limit; a compare-and-set that lost writes nothing
  - [x] The effective state: session live, stale, gone, moved to another member; past expiry with the session live: `expired`; past expiry with it ended: `undelivered` (Test Case); each other stored state unchanged by any of these
  - [x] Two requests that name one page record are both stored, and the lookup by that record's key gives the user's message (Test Case)
  - [x] `get_message("user:1")` is none, and a question held with `amoeba-request: user:<n>` is answered as any unknown id (Test Case). A held row that names `user:<n>` is in `SELECT_HELD_WORK`'s result whatever the message's state, `undelivered` and `answered` included (`tests/operations/test_work_waiting.py`)
  - [x] The lookups by session and by key use their partial indexes (`EXPLAIN QUERY PLAN`)
  - [x] Success: checks pass

**Commit**: `feat: add the user message to the store`

## 4. Deliveries that name a session (D2; effort 3)

- [x] **4.1 Store**
  - [x] `write_delivery` gains a keyword `session_id`, default none, and takes its owner from `owner_for`; `Delivery` gains the field
  - [x] `member_high_seq`, `push_rows_after` and `deliveries_since` take the reader's session id or none, by one shared clause: deliveries that name no session, or this one. `received_notes` and the wake queries do not change
  - [x] `push_rows_after` reads the counterparty as optional; `PushRow` takes `str | None`
- [x] **4.2 Tests** (`tests/store/test_push_reads.py`, `test_deliveries.py`): two sessions of a member and one delivery for each of them and one for the member: what each session, and a reader with no session, gets from all three reads; the statements still search `deliveries_member_seq`
- [x] **4.3 The tick and the event**
  - [x] `session_tick` passes its session id to both reads. `TickEntry` and the `EventRow` protocol take `str | None`
  - [x] `channel_event._entry`: a branch for `MessageKind.USER` with the design's words for `sent`, `cancelled` and `expired`, and no text of the message. A request or note with no counterparty still raises
    - Decided: the third says `user message, expired`, since the user did not expire it. The design's sentence is updated
  - [x] `inbox` passes none, so `amoeba inbox` sees only the deliveries that name no session (section 7 gives it the id)
- [x] **4.4 Tests of the tick and the event**
  - [x] `tests/operations/test_session_steps.py`: a message to one of two sessions of a member; the other's tick has the same `high_seq` as before and no entry; its own next tick has one entry with no counterparty, and no error (Test Cases)
  - [x] `tests/mcp_server/test_channel_event.py`, `tick_rig.py`: the event's words for each of the three, alone and beside a request
  - [x] `docs/store-contract.md` (`deliveries.session_id`), `docs/mcp-server.md` (the event)
  - [x] Success: checks pass

**Commit**: `feat: let a delivery name one session`

## 5. Closing, expiry, pruning and removal (D4; effort 4)

- [x] **5.1 The functions** (`store/user_messages.py`, their SQL in `sql_user_messages.py`): `close_undelivered(transaction, now)` for every open message whose session and member have no row in `sessions`; `close_undelivered_of(transaction, session_id, now)` for every message stored as open to that session id, whether or not the session has a row, since `LIVE_SESSION` still counts a behind row as live; and the sweep's three of D4's table, in its order. None but the expiry writes a delivery, and that one names the session
  - Decided: they are in a module of their own, `store/user_message_ends.py`, which keeps `user_messages.py` under 300 lines. Their tests are in `tests/store/test_user_message_sweep.py` and `tests/operations/test_session_closes_messages.py`, for the same reason
- [x] **5.2 The sweep** (`store/message_sweep.py`): `sweep` and `sweep_due` gain `stale_seconds` and run them; every caller passes `config.session_stale_seconds`, the tests that call them too (`tests/live/waking/test_waking_live.py` is not in the default run)
- [x] **5.3 Tests of the sweep** (`tests/store/test_message_sweep.py`)
  - [x] Past expiry with the session live: `expired`, one delivery that names the session. Past expiry with it ended: `undelivered`, no delivery (Test Cases)
  - [x] `undelivered` and older than `prune_after_days`: kept with its text and question, though its `said` record is gone (Test Case, first half). `answered`, `cancelled` and `expired` that old: deleted, deliveries first
  - [x] `sweep_due` is true for each of the three alone, and false for an open message whose session is live
- [x] **5.4 Where a session's row goes** (D4's list): `session_end` and the tick that finds no member, after the delete; `_refresh`, after the upsert; `write_behind_session`, with `close_undelivered_of` as its last statement, after `upsert_session`. That raises for a session id of another machine, so nothing is closed then
- [x] **5.5 Tests of it** (`tests/operations/test_session_steps.py` or beside it, `tests/hub/test_session_calls.py`)
  - [x] The exit call; a tick with no member; a session that moves to another member; a refresh that prunes another session: each closes the right messages and no other
  - [x] With no hub, past `session_stale_seconds`: the session's own tick first, and the message is open; another command's sweep first, and it is undelivered, and stays so after the next tick (Test Case)
  - [x] The hub is on a newer door version: the session's first refused tick makes the message undelivered (Test Case). A refused tick from another machine with the same session id: the row is unchanged and the message stays open
  - [x] Success: checks pass

**Commit**: `feat: close a user message when its session ends`

- [x] **5.6 `hub rm`** (`store/machines.py`): `remove_machine` takes `now` and runs `close_undelivered` after the machine's sessions are deleted
- [x] **5.7 Tests of `hub rm`** (`tests/store/test_machines.py`, `tests/hub/test_rm_machine_work.py`): the message to a session there is undelivered and no delivery is written; one to a session of another machine stays open (Test Case, first half)
- [x] **5.8 `cancel_member_requests`** (`store/message_transitions.py`): open and undelivered messages to the member become `cancelled`, `member_removed`, with no delivery
- [x] **5.9 Test of it** (`tests/operations/test_set_up_remove.py`): a removed member with one of each: both cancelled with that reason, an answered one unchanged (Test Case)
  - [x] Success: checks pass

**Commit**: `feat: end user messages when a machine or member is removed`

- [x] **5.10 Adoption**: beside `RENAME_SAID_MACHINE`, a statement for `messages.to_machine` (`store/adoption.py`); `_prepare` (`hub/adoption_load.py`) runs it, and runs `close_undelivered` after the copy's sessions are deleted, since those rows are not carried
- [x] **5.11 Test of adoption** (`tests/hub/test_adoption_load.py`): messages in each state, page records and session records are kept under the laptop's new name; page records still have no machine; the open message is undelivered (Test Case)
  - [x] `docs/store-contract.md`: who writes the new states
  - [x] Success: checks pass

**Commit**: `feat: carry user messages into an adoption`

## 6. Whose call it is: the session id on `inbox` and `reply` (D3; effort 3)

- [x] **6.1 Client side**: `mcp/server.py` passes `PresenceState.session_id` with `inbox` and `reply` only, through `run_in_process`, `_invoke_logged`, `wiring.invoke`, `route` and `_dispatch`, as a keyword that is none by default. `wiring_gather.py` puts it in `ClientValues` and, on the door, under the body key `session` beside `here`
- [x] **6.2 Hub side**: the key's name in `operations/` and `wire/protocol.py`; `client_values_from_body` (`operations/served.py`) reads it for these two calls. Absent is none; a value that is not of a session id's shape is `malformed_call`. The runners pass it on. `inbox` and `reply` do not join `SESSION_CALLS`, and send no session header
  - Decided: the runners get the id in `ClientValues`; they hand it to `inbox` in 7.2 and to `reply` in 7.7, where those operations gain the parameter
- [x] **6.3 Tests**
  - [x] `tests/mcp_server/test_call_tool.py`, `tests/test_wiring.py`: the two tools pass the server's id, with a hub and without; every other tool passes none; `amoeba inbox` and `amoeba reply` send no `session` key
  - [x] No argument of either, in the tool's schema or the parser, names a session, and one written into the document is `malformed` (Success Criterion)
  - [x] Through the hub: a malformed id is `malformed_call`; with an id, the call still updates the machine's versions
  - [x] The test that keeps the two copies of the key names equal covers `session`
  - [x] `docs/cli-contract.md`: the body key, beside `here`
  - [x] Success: checks pass
  - Decided: the tests through the hub and without one are in `tests/hub/test_session_id_sent.py`, beside the other door tests, not in `tests/test_wiring.py`

**Commit**: `feat: send the server's session id with inbox and reply`

## 7. The agent's side: `inbox`, `reply`, version 10 (D3, D5, D9, API Contracts; effort 4)

- [x] **7.1 `operations/user_message_models.py`**: `UserMessageView` with every key of the design's table, made from a `UserMessage` and `now` so that its `state` is the effective one; `USER_NOTICE`, the design's text word for word
  - Decided: `state_changed_at` goes with the effective state: for one that only a read has worked out it is the last heartbeat or the expiry (`state_since`), so no reader shows "expired" beside the time it was sent
- [x] **7.2 `inbox`** is `needs_config` in `SERVED`, and its runner passes `session_stale_seconds`, the session id and the calling machine. `user_messages` and `user_notice` as in Changed results
  - [x] Whose messages, by D3; which of them, with and without `since`, by Changed results (`requests_changed_since` is the model). The member is the one `inbox` answers for, so another repo's `directory` finds none
  - [x] `deliveries` with `since` now takes the session id (4.1). `QUOTED_DATA_NOTICE` does not change
  - Decided: `user_messages` is oldest first, as `requests` is. A delivery that names the session is left out when its message is not one the caller may see (the same id from another machine)
- [x] **7.3 Tests of `inbox`** (`tests/operations/test_inbox.py` or `test_inbox_user_messages.py`)
  - [x] Two sessions of a member: the one written to has the message with and without `since`; the other has it in neither (Test Case)
  - [x] From the session written to, with another repo's `directory`: that repo's mail and none of the user's messages (Test Case). From one that has not ticked, and from the same session id with another machine's token: none (Test Cases)
  - [x] Past its expiry with the session live and nothing written: `expired`, with and without `since` (Test Case). Answered: still there without `since`, with its answer
  - [x] No messages: `user_messages` empty and `user_notice` null
- [x] **7.4 The text of a message**: `cli/render/user_message.py`, one block for a message (its number, whom it went to, times, state and reason, the question, his words, the answer), each with whose it is; the `inbox` text uses it with the notice
  - Decided: the texts are whole, not cut to the width, since the user may have to copy one that was not delivered
- [x] **7.5 Tests of the text** (`tests/cli/render/test_user_message.py`): a message in each state, with and without a question; text and an answer that hold control characters
  - [x] `docs/cli-contract.md` and `docs/mcp-server.md`: `inbox`'s keys and its second notice; `tests/test_contract_docs.py` covers every `UserMessageState` and every field of `UserMessageView`
  - [x] Success: checks pass

**Commit**: `feat: show a session the user's messages in inbox`

- [x] **7.6 `reply`: the request and the action**
  - [x] `ReplyRequest.id` gets a type of its own, one pattern that accepts `RequestId`'s form or `user:<n>` (the prefix from 3.1), so a bad id is still one problem. `RequestId` does not change
  - [x] `ReplyAction.ANSWER`; `_action_rules` requires `text` for it, 1 to 4,000 characters and not blank, and allows no `commit` or `version`. The result gains `user_message`, null for a request
  - [x] The request path (`operations/reply.py`): `_problem` refuses `answer` as `not_applicable`, naming the three other actions, after the addressee check and before it reads `_ALLOWED_FROM`. `_ALLOWED_FROM` and `_RESULT` get no entry for it, and its arm in `_fields` raises `AssertionError`
- [x] **7.7 `reply`: the path of a user message** (a new module, `operations/reply_user_message.py`), taken by the id after validation and before any request is loaded; one write transaction that sweeps, as the request path does
  - [x] Checks in order: no such message is `unknown_request`; another session, member or machine, or no session id, is `not_addressee`, saying that the session answers with its `reply` tool; another action is `not_applicable` naming `answer`; a state other than `open` or `undelivered` is `not_applicable` naming the state. Each refusal is recorded as the request path records one
  - [x] Otherwise `answered` with the text, and no delivery
- [x] **7.8 Tests of `reply`** (`tests/operations/test_reply_user_message.py`)
  - [x] Open: `answered`, with the text (Test Case, first part). `undelivered`: `answered`. `answered`, `cancelled` and `expired`: `not_applicable` naming the state, and the first answer stays (Test Case)
  - [x] `accept`, `decline` and `done` on `user:<n>`, and `answer` on a request in each state (Test Case). No session id, one that has not ticked, another session of the member, and the same id with another machine's token: `not_addressee`, and nothing changed (Test Cases)
  - [x] `cancel user:<n>` from the command line, and `send` with `user:<n>` as `id` or `parent`: `malformed` (Test Case)
  - [x] An answer blank, of 4,000 and of 4,001 characters
- [x] **7.9 `render_reply`** first asks for `user_message` and prints it with 7.4's block; a result with neither that nor a `request` is still the rejection
- [x] **7.10 Tests of it** (`tests/cli/render/test_message_results.py`): an applied answer, a rejected one, and a request as before
  - [x] `tests/mcp_server/test_message_tools.py` (the action and its rules in the schema); `docs/cli-contract.md` and `docs/mcp-server.md`: the id, the action and `user_message`
    - Note: the test is `test_the_reply_tool_offers_answer_and_takes_the_id_of_a_users_message` in `tests/mcp_server/test_tools.py`
  - [x] Success: checks pass

**Commit**: `feat: let a session answer the user's messages with reply`

- [x] **7.11 What an agent is told**: the `inbox` and `reply` descriptions (`mcp/message_tools.py`), the help of `amoeba reply`, and the server's instructions with the design's paragraph word for word
  - Decided: `INSTRUCTIONS` moved to its own module, `mcp/instructions.py`, since `mcp/server.py` was over 300 lines.
- [x] **7.12 `DOOR_VERSION` 10** (`wire/times.py`), and the test that pins it
- [x] **7.13 Tests and contracts**: the test that pins the instructions; `docs/cli-contract.md` and `docs/mcp-server.md` (version 10, what the instructions say)
  - [x] Success: checks pass

**Commit**: `feat: tell agents of the user's messages, door version 10`

## 8. The two page calls (D1, D5, D6, API Contracts; effort 4)

- [x] **8.1 `PAGE_CALLS`** (`operations/page_calls.py`): an entry can also hold a function and whether it needs the config. `run_page_write` runs that function; an entry with none goes the way it does today. `hub/view_calls.py` and `cli/view_local.py` load the config before they open the store when the entry says so. The entries of `write_to_session` and `cancel_message` both say so: each reads the effective state, which needs `session_stale_seconds`. Neither name joins the set whose question is checked (383, 384)
  - Decided: `cli/view_local.py` needs no change: it serves the page through `hub/view_calls.py`, which loads the config first for both.
- [x] **8.2 `operations/write_to_session.py`**, its request and results in `user_message_models.py`: one write transaction, which first looks for the key
  - [x] A message with that `key` is there: `sent` with it, nothing written, before any other check. `key` is a UUID in text form; `question` with `replaces`, or over 381's 200 characters (its constant), is `malformed`, never cut. `text` is kept as typed: it does not use `bounded_text`, which strips. Blank means whitespace only, and the limit counts every character
  - [x] Otherwise the design's checks: a live session of an active member (`no_such_session`), on the hub's version (`session_behind`), and for `replaces` an effectively undelivered message (`not_undelivered`) of the same member (`other_member`). A rejection writes nothing
  - [x] Then `record_page_words`, `insert_user_message` (its id from the number, its expiry from `request_open_ttl_hours`) and one `sent` delivery that names member and session. With `replaces`, the old question is used for both, and the old message becomes `cancelled`, `sent again as user:<n>`, with a `cancelled` delivery naming its session
  - Decided: the old message is ended by `cancel_for_user` in `store/user_message_ends.py`, which 8.5 uses too, so its delivery is written in one place. A `key` is stored in the UUID's one lower-case form.
- [x] **8.3 Tests** (`tests/operations/test_write_to_session.py`)
  - [x] The three rows and what they hold; a message with no question has none in either row (Test Case); 4,000 characters stored whole, 4,001 and blank `malformed` (Test Case); leading spaces and a last new line stored as typed, in both rows; whitespace only is blank; a question of 200 characters stored whole, of 201 `malformed`; each other rule of the request
  - [x] Each rejection, with every table unchanged after it. A session on an older version: `session_behind` (Test Case)
  - [x] The same key twice: one message, one delivery, `sent` both times, also when the session has ended in between; another key: a second message (Test Case, hub half). A key held by a request that names the record gives the user's message (section 3)
- [x] **8.4 Tests of sending again** (`tests/operations/test_send_again.py`)
  - [x] To a live session of the member: the new number, the old question, the old one `cancelled` with its reason (Test Case). Twice with two keys: the second is `not_undelivered` (Test Case). To a session that has ended: `no_such_session`, and the old one stays undelivered (Test Case)
  - [x] The old message is stored as open but its session went stale: accepted, with no sweep before it
  - [x] After its `said` record has expired: the new message has the question (Test Case, second half of 5.3's). After `hub rm`: to a session on another machine (Test Case, second half of 5.7's)
  - [x] An agent whose laptop slept answers first: `answered`, and sending again is `not_undelivered`. Sent on first: the answer is `not_applicable` (Test Case)
- [x] **8.5 `operations/cancel_message.py`**: `open` or `undelivered` as read becomes `cancelled`, with the delivery API Contracts gives; otherwise the design's rejections
- [x] **8.6 Tests** (`tests/operations/test_cancel_message.py`): each state; an id of no message, and a request's id; a message the agent has not read is `cancelled` in its next `inbox`, with and without `since` (Test Case)
- [x] **8.7 Tests of who can call** (`tests/hub/test_view_calls.py`, `test_view_routes.py`, `tests/test_page_only_calls.py`)
  - [x] Neither name is in `SERVED_OPERATIONS`, `STEP_CALLS`, `OperationName`, the parser or the published tools, and the machine door refuses both as `not_served` (Success Criterion, Technical Requirement)
  - [x] 380's walk of everything a sign-in is refused reaches the two calls (Technical Requirement). With another site's `Origin`: refused, and the store unchanged (Technical Requirement). With no sign-in: refused
  - [x] Through the hub and through `amoeba view` with no hub: a message is sent and cancelled
  - [x] `amoeba said <number>` in another repo gives the words, the question and the source `page` (Success Criterion)
    - Note: another repo is `test_words_of_the_page_are_found_by_number_and_in_no_list` in `tests/operations/test_said.py`; another machine is in `tests/hub/test_view_user_messages.py`
  - [x] `docs/cli-contract.md`: the two calls, that only the page has them and why, their results
  - [x] Success: checks pass
  - Decided: the tests through the hub are in `tests/hub/test_view_user_messages.py`, and those with no hub in `tests/cli/test_view_local.py`.

**Commit**: `feat: add the page's calls to write to a session`

## 9. "Needs you" and `status` (D6; effort 2)

- [x] **9.1 `operations/needs_you.py`, `needs_you_models.py`**: the kind `undelivered_message` after `session`, for each effectively undelivered message, `since` from `undelivered_since` (3.2), the command `amoeba view`. Every entry gains `message`, a `UserMessageView` or null. `needs_you_in` reads them in its one transaction
  - Decided: the entry's `text` is null, since the words are the user's own and stand in `message`; the entries are made in a module of their own, `operations/needs_you_messages.py`, which keeps `needs_you.py` at 300 lines
- [x] **9.2 `cli/render/needs_you.py`**: the entry's text, with 7.4's block; `status` prints it as it prints the others
- [x] **9.3 Tests**
  - [x] `tests/operations/test_needs_you.py`: the order; recorded, and only read as undelivered (the last heartbeat); an answered, an expired, a cancelled and an open message are not there (Test Cases); after sending again or dropping, the entry goes; after a late answer, it goes
  - [x] The row goes stale while nothing ticks: the entry is in the next read, and nothing is written (Test Case)
  - [x] `tests/test_json_unchanged_269.py`: `_expected` adds `message: null` to each entry; the captured files are not edited
  - [x] The page's fixtures and schema for `needs_you` and `status`; `docs/cli-contract.md`, both sections
  - [x] Success: checks pass
  - Decided: the tests are in `tests/operations/test_needs_you_messages.py`, beside the full `test_needs_you.py`, and the text's in `tests/cli/render/test_needs_you_message.py`

**Commit**: `feat: show undelivered messages under Needs you`

## 10. `session` (D8, API Contracts; effort 2)

- [x] **10.1 `operations/session_view.py`, `session_models.py`** (`session` is `needs_config` and its runner passes the config since 382's 7.1): `messages` (newest first, `SESSION_LIST_LIMIT`), `messages_more`, and `writing`: `behind` by `differs_from_hub`, else `told_at_once` when push is confirmed, else `when_it_checks`; null for a session that is not live
  - [x] A session that ended and never reported but has kept messages is `ended`, as Changed results gives it. With none it is still `no_such_session`
  - Decided: a message sets `said_notice`, and one with a question or an answer `notice` too, since both texts are there; an ended session that never reported has a null `last_reported_at`
- [x] **10.2 `cli/render/session.py`**: the messages with 7.4's block
- [x] **10.3 Tests** (`tests/operations/test_session_view.py`, `tests/cli/test_session_cli.py`): each `writing`; 51 messages; an ended session with reports, one with none; stale and past expiry read as in 3.2 with nothing written (Test Cases); the page's fixtures and schema; `docs/cli-contract.md`
  - [x] Success: checks pass
  - Decided: the operation's tests are in `tests/operations/test_session_messages.py`, on the user message rig

**Commit**: `feat: show a session's messages and how it is told`

## 11. `activity` (D7; effort 3)

- [x] **11.1 `store/sql_activity.py` and the vocabulary**: `ActivityKind.MESSAGE`; `message_sent` and `message_ended`, last in the `Source` tuple. `message_ended` takes 1.5's constant beside `kind = 'user'` and its index by name. Each has the member and machine it was sent to, so the program, member and machine filters find it
  - Decided: the two sources are in `store/sql_activity_messages.py`, and the column helpers in `store/sql_activity_columns.py`, since `sql_activity_sources.py` was at its length limit. Whether the session is live is one indexed lookup in the line's facts
- [x] **11.2 `operations/activity.py`, `activity_models.py`, `cli/render/activity.py`**
  - [x] The two lines as D7 gives them. An open message's state is the effective one, so `activity` is `needs_config` and its runner passes `session_stale_seconds`
- [x] **11.3 `operations/activity_record.py`**: the record `message:user:<n>` gives its `UserMessageView`. An id with a colon in its key is parsed whole. `machine_is_known` also looks at kept messages
- [x] **11.4 Tests**
  - [x] `seed_every_event` gains a message in every state: the order, both events, all filters, paging across the two; a page record is not listed as `said` as well; after a drop, the second line has moved to that time
  - [x] 384's index test covers both sources (Technical Requirement); a record of each state; a machine known only from a message
  - [x] The page's fixtures and schema, `docs/cli-contract.md` and `docs/mcp-server.md`, and the pins of the kinds and events
  - [x] Success: checks pass
  - Decided: the page's view of the record (`MessageRecord`) and its tests are done here, since the page does not compile with a kind that has no view

**Commit**: `feat: list the user's messages in activity`

## 12. The page: one message (UI Specifications; effort 2)

For sections 12 to 14, read first: `project-documents/ai-project-guide/project-guides/rules/react.md` and `typescript.md`; context7 for React and TanStack Query. Commands run in `page/`.

- [x] **12.1 Fixtures and data**: `page/fixtures/full.json` gains a message in every state, a session for each `writing`, and the replies of `write_to_session` and `cancel_message`, a rejection of each included. Their Zod schemas in `page/src/data/`. `tests/test_page_fixtures.py` validates each and asserts every `UserMessageState` and `writing` is in `full`
  - Decided: the two writes are chosen by session id and by message id in `dev/fixture-schema.ts` (`byId`, as `session`), and each is rejected for any other id. context7 was not connected, so the installed React and TanStack Query were the reference for 12 to 14
- [x] **12.2 `page/src/message/`: one message**: its number, times, state in words, his text, the question and the answer, as text, each with whose it is, and Cancel while it is open
- [x] **12.3 Tests of it** (Vitest): each state by its word; markup in the text, the question and the answer is shown as text (Test Case); Cancel, and its rejection
  - [x] Success: checks pass

**Commit**: `feat: add a message of the user's to the page`

## 13. The page: writing to a session (UI Specifications, D8; effort 3)

- [x] **13.1 The box**, one component for writing and for sending again
  - [x] The question line is the session's `waiting` line as it was when he began to type, with a button that clears it. The words for each `writing`, before he types. The limit, the count near it, and the keys, as the design has them
  - [x] Unsent text is kept in memory by session (by message for sending again). A read never clears it, replaces the question or moves the focus
  - [x] The `key`, a reply that does not come, and no call repeated by itself: as API Contracts gives them ("Pressing Send twice sends once")
  - Decided: the key is made with `crypto.getRandomValues` (`data/new-key.ts`), since `randomUUID` is missing on a page served over plain http. A session that ends or falls behind while there is unsent text keeps the box with Send off and a button that discards the text. When the browser is signed out the unsent messages are listed, as 383's answers are
- [x] **13.2 Tests of the box** (Vitest, `fetch` stubbed, fake timers)
  - [x] Off while blank, over the limit, or sending; Enter makes a line, Cmd or Ctrl with Enter sends
  - [x] The session ends while he types: the box says so and the text stays (Test Case). It reports again while he types: the "Answering" line stays, and that line is sent (Test Case). Cleared: null is sent
  - [x] The reply is lost and Send pressed again: the same key; the text changed first: another (Test Case). A rejection shows and the text stays
  - [x] No reply comes and nobody presses anything for well past 380's time: exactly one `fetch` of `write_to_session`; the same for `cancel_message` (Success Criterion: nothing is sent again by itself)
- [x] **13.3 The session's page**: "Write to it" and "Your messages" first under "This session"; an ended session has its messages and no box; `behind` has no box and its words
- [x] **13.4 Tests of it** (Vitest): no box when ended and when behind (Test Case); the messages of an ended session
  - [x] Success: checks pass

**Commit**: `feat: write to a session from its page`

## 14. The page: "Needs you" and Activity (UI Specifications, D6, D7; effort 2)

- [x] **14.1 "Needs you" and Activity**: `full.json` gains an undelivered entry with and one without another live session of its member. The entry with D4's sentence, "Send it again" and "Drop it", as D6 gives them; the form opens with the old text. Activity shows the two events and the record
  - Decided: the sessions are offered as a list to pick from, with none picked for him. After Send the entry's row keeps "Sent, as said n" until he closes it, and text whose entry goes while he types stays until he discards it, as 383's answers do.
  - Decided: the entry does not show its command on the page, since `amoeba view` only opens this page.
- [x] **14.2 Tests of them** (Vitest): an open message is not an entry; sending again carries `replaces` and no question; `not_undelivered` and `no_such_session` show; no other session: only Drop; the filter by kind `message`
  - [x] Success: checks pass

**Commit**: `feat: send an undelivered message again from the page`

## 15. The test client, the browser and the load (Component Structure, Technical Requirements; effort 4)

- [x] **15.1 `tests/browser/session_client.py`**, a script on the MCP SDK as the design describes it (`SERVER NAME MODE`), modeled on `tests/hub_mcp.py`. It ends cleanly on `SIGTERM` and closes the server's input, so `amoeba-mcp` makes its exit call. A usage error says what the arguments are
- [x] **15.2 `tests/browser/test_write_to_session.py`** (selected by `-k write_to_session`)
  - [x] No hub, two clients in one checkout: a message to one is printed by that one only, its answer shows under the message, and the other session's page has none (Success Criterion)
  - [x] `two_machine_hub`: from a browser, write to a session on the other machine; `hub rm` that machine; the entry is under "Needs you"; drop it (walkthrough, step 6)
  - [x] A client that ends without answering: sent again to the other one, which answers it (Success Criterion)
  - [x] At 390 pixels wide in Chromium and WebKit, the session's page and the entry are not wider than the viewport (walkthrough, step 1)
  - Found and fixed: "Send it again" offered a session that had just ended, from what the board read before. The form now uses only what was read since it opened (`message/ResendForm.tsx`).
- [x] **15.3 Load** (`tests/load/test_door_load.py`): 385's case, with each ticking session also holding an open message, and one page writing a message every second to one of them. Every tick within `MAX_TICK_SECONDS`, every gap within `MAX_GAP_SECONDS`, both unchanged; every page call answers (Technical Requirement). CI gates it through the `Tests` step of `.github/workflows/ci.yml`, which `tests/test_ci_gates_load.py` pins

  When a bound does not hold, time the statements of the tick and of the write on this store and lower the cost there. The two bounds do not change. When a bound still does not hold after that, only a change of behavior is left, which is not this task's to make: write the timings and a `BLOCKED:` line here, leave 15.3 unchecked and stop.
  - Decided: the page gives each session its message once that session has ticked, and each tick asks for what is new since the last one, as a real session's does.
  - Measured 20261227: slowest tick 0.45 to 1.09 s, longest gap 2.4 to 2.9 s (5.0 to 5.2 s of 7.0 in the reporting case). Three runs beside another repo's test suite, which used every core, failed: ticks took up to 2.4 s and page calls up to 5.2 s. The same code held every bound before that suite started and after it ended, so nothing in the tick or the write was changed.
- [x] Success: `uv run pytest tests/browser` and `uv run pytest tests/load` pass

**Commit**: `test: write to a session in browsers and under load`

## 16. The live channel test (Success Criteria; effort 2)

- [x] **16.1 `tests/live/channels/test_user_message_live.py`** (selected by `-k user_message`), on the world of that directory with `reply` added to the tools this test's session may use
  - [x] Wait until the session's push is confirmed, then write to it through a signed-in `amoeba view --no-open`, as the page does. The agent is told of it, reads it and answers; the message is `answered` with its text (Success Criterion)
  - [x] The prompt does not tell the agent the text or the id. The model and the number of calls are as the directory's other tests have them
  - [x] Pass or fail, it removes the session, the home, the Context Forge project and the Claude Code project directory of its own session, found by session id and never by a name pattern (381's rule)
  - [x] Success: `uv run pytest tests/live/channels -k user_message` passes, and nothing the run made is left
  - Decided: the session gets no prompt at all; it knows only what the channel event and `inbox` give it. Its push is confirmed with a note, which asks for no work. The home, the Context Forge data directory and the checkout are in the test's own temporary directory, as in the tier's other tests; `ClaudeSession.terminate` removes the Claude Code files by session id. Run with `AMOEBA_LIVE_CHANNEL_MODEL=sonnet`, as in 241

**Commit**: `test: answer a user message in a live session`

## 17. Walkthrough and final validation (effort 3)

- [x] **17.1 `docs/hub-setup.md`**: the hub is upgraded first, then each machine, then its sessions are restarted; an open message to a session not yet restarted comes to "Needs you"; no config key and no hook changes; what "Go back a version" loses
  - Decided: the runbook also says how to write to a session, after the paragraph on the session's page, so that its "Needs you" sentence has something to refer to
- [x] **17.2 The design's Verification Walkthrough**, steps 1 to 7
  - [x] Run in a throwaway `AMOEBA_HOME`, never the live hub. The pages of steps 1 to 5 are read and pressed with a short Playwright script (`amoeba view --no-open` in steps 2 and 5). Put the real outputs in the design; write `not observed` for a step that could not be done
  - [x] When a step fails, still run those that do not depend on it, fix the cause and run it again
  - [x] Step 7 runs whatever happened before it. Confirm `cf project list` has no `write-fixture`, and no process of the walkthrough is left (`ps`). The walkthrough starts no `sq` run
  - Result: steps 1 to 5 and 7 ran from a script that kept the PID of each process; step 6 ran as its two commands (1 passed, 5 passed); every step gave what the design says. Step 5's text now says that the waiting session `one` stays under "Needs you". A `hub serve` (PID 40950, started 2026-12-25 from this checkout) was running before the walkthrough and was left alone
- [x] **17.3 Final validation**
  - [x] `uv run ruff format --check`, `uv run ruff check`, `uv run pyright`, `uv run pytest` (which includes `tests/load`) and `uv run pytest tests/browser` pass; in `page/`, `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build` pass
  - [x] `tests/live/channels` and `tests/live/waking` pass, run once, and nothing they made is left
  - [x] `DOOR_VERSION` is 10 and `EXPECTED_SCHEMA_VERSION` 25. Confirm each Success Criterion and Test Case of the design has the test its section names, and that each passed
  - Result: every group of the suite passed (load 28); page 355 tests; `tests/browser` 44; `tests/live/channels` 10 and `tests/live/waking` 12, with the counts of Claude Code projects, Context Forge projects and Squadron runs the same before and after. Each Success Criterion and Test Case was matched to a test by name. At close-out `tests/store` (1095), `tests/operations` (2707), and `tests/mcp_server`, `tests/wire` and `tests/cli/render` (767) passed again

**Commit**: `docs: complete slice 386, writing to a session`
