---
docType: tasks
slice: the-user-s-words-on-record
project: amoeba
lld: user/slices/271-slice.the-user-s-words-on-record.md
dependencies:
- 260
- 263
- 264
- 265
- 267
- 268
projectState: amoeba 0.3.8 plus slices 266 and 267, merged to main and unreleased.
  The one Claude Code hook is the stand-in (`Stop`). The store is at schema 17 and
  `DOOR_VERSION` is 6. Nothing stores what the user types in a session.
dateCreated: 20261214
dateUpdated: 20261214
status: complete
turns: 64
promptTokens: 5742321
cachedTokens: 5312481
cacheWriteTokens: 429790
completionTokens: 59308
durationSeconds: 590.4
costUsd: 5.687515
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-5:
    rounds: 2
    costUsd: 5.6875141000000005
    completionTokens: 59308
revision_number: 1
---

# Tasks: the-user-s-words-on-record (slice 271)

## Context Summary

- Working on slice 271: what the user types in a Claude Code session, or answers in a question dialog, is stored as a numbered record. A session that passes a decision on gives the number, and the receiver reads the user's own words with `amoeba said <number>`.
- The design (D1 to D11, Database / Storage Schema, API Contracts, Test Cases, Verification Walkthrough) is the reference; tasks point at it and do not repeat it. The amendments it names to 240, 260 and the slice plan are already committed; no task here.
- Dependencies 260, 263, 264, 265, 267 and 268 are merged.
- **Order.** The design suggests the `said` operation before the hook. This file builds the write side first (sections 4 to 7) and the read side after it (section 8), so the MCP instructions, which must name every tool, say only what is already true when they land.
- Branch `271-slice.the-user-s-words-on-record` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- Next planned slice: per `user/architecture/260-slices.the-hub.md`.

Code facts checked on 20261214 (the tasks rely on them). Source paths are under `src/amoeba/`.

- `tests/test_contract_docs.py` fails until `docs/store-contract.md` names every table and column, `docs/config-contract.md` every `UserConfig` key, and `docs/cli-contract.md` every `OperationName` as `amoeba <name>` and every `RejectCode`. `tests/mcp_server/test_instructions.py` fails until `INSTRUCTIONS` names every tool. So those texts change in the task that changes the code.
- `operations/processes.start_child` creates both log files exclusively, so each child needs its own names. `operations/prune.py` removes any file under `<logs>/` by age, so files under `<logs>/said/children/` need no new clean-up.
- `wiring_results.is_rejected` decides only the CLI's exit code and the stand-in's reading of a `StatusResult`.
- A pydantic error's text holds the input value unless `hide_input_in_errors` is set on the model that is validated; set there, it covers the nested models too (run on the installed 2.13.5). `hub/call_work.py` puts a step's validation error in its refusal, which reaches the hub's log and the client.
- `hub/adoption_load.py` `_prepare` renames the copy's machine `local` in `machines` only.
- `store/messages.py` `message_from_row` reads columns by position, in `_MESSAGE_COLUMNS` order (`store/sql_messages.py`); `MESSAGE_COLUMN_COUNT` follows from it.
- The dialog entry, from 11 real ones: top-level `uuid`, `timestamp`, `isSidechain` false, no `origin`, `permissionDecision` with `decision` and `source`, and `toolUseResult` with `questions` (each with `question`, `options` of `label` and `description`, `multiSelect`) and `answers` (question text to a string). `annotations`, `response` and `afkTimeoutMs` were read in the Claude Code 2.1.325 program, not seen in an entry. An answer of only notes is the text `(notes only)`; several choices are joined with `, `.
- `uv run pytest` ignores `tests/live`.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass. They apply to every task but 8.4 to 8.6, which are checked together at 8.7. At each `**Commit**:` marker the whole `uv run pytest` suite passes.
- **Existing tests.** Mechanical updates (a changed type, signature or field name, a moved name, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. The design's Technical Requirements name the known ones; it is not the whole list.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.
- **SQL** composes from module constants only; values bind with `?`.
- **The code this slice adds never puts the user's text in a log.** No `said` day-log line, hub log line or refusal holds a recorded message's words or question, and the code never writes a record's quote to the stand-in's judgement log, only its number (10.3). Tests assert this with a marker word. What that log already holds, on the user's own machine, stays as it is: `request`, `message`, and `text`, which is the model's own and may repeat what the model was shown.
- **Processes.** A test that starts a process uses `contained_popen`; one whose code detaches a child ends with `stop_processes_naming` on a marker in its command line (`tests/process_containment.py`).
- New files stay under 300 lines and functions around 50. Files already over the guide are not split.

---

## 1. Test infrastructure (effort 2)

- [x] **1.1 Confirm the number.** `ls src/amoeba/store/schema`: the last file is `017_memberships.sql`. If `018` is taken, use the next number everywhere the design names it, and update the design
  - Note (2.1): `test_vocabulary_pinning.py` now passes over a numeric `CHECK (x IN (0,1))` flag, so the DDL stays as the design has it. `record_said` takes a `NewSaid` value for the entry's fields

- [x] **1.2 `tests/store/schema_17.py`**
  - [x] Modeled on `schema_16.py`: migrate with the migration list cut at 17, then insert rows by plain SQL: one program, two members with memberships, one request and one note with their deliveries
  - [x] Success: a short test in a new `tests/store/test_migration_018.py` asserts the stamp is 17 and `PRAGMA foreign_key_check` is empty

- [x] **1.3 Transcript entries** (`tests/transcript_entries.py`)
  - [x] `pm_prompt` and `pm_mid_turn` take an optional `timestamp` and write it as Claude Code does (`2026-12-14T13:55:00.123Z`), with `promptId` on the entry. Callers that give none keep today's entry
  - [x] `dialog_answer(...)`: the entry of the code fact above, with parameters for the questions, the answers, `annotations`, `response`, `afkTimeoutMs`, and the `permissionDecision` (default `accept` from `user_temporary`), so each Test Case about dialogs is one call
  - [x] Success: `tests/operations/test_pm_requests.py` and the stand-in tests pass unchanged

**Commit**: `test: add the schema-17 fixture and timed transcript entries`

## 2. The records in the store (D5, Database / Storage Schema; effort 3)

- [x] **2.1 Migration `018` and the table lists**
  - [x] `store/schema/018_said_records.sql`: the DDL of the design as written. `store/migrations.py`: `EXPECTED_SCHEMA_VERSION` 18
  - [x] `store/adoption.py`: `("said_records", TableKind.RECORD)` in `STORE_TABLES`, after `message_rejections`
  - [x] `docs/store-contract.md`: a `said_records` section, the two new `messages` columns, and each column under its reason in "Why each column exists" (`said_records` columns as **record**, its `owner_id` as **ownership**, the two on `messages` as **messages**); the same in `tests/store/test_schema_holds_no_mirrored_state.py`. Its counts too: `018` in the list of migrations and 18 as the highest number (Migrations), and fourteen record tables and fifteen that carry `owner_id` (the `owner_id` section)
  - [x] Counts and pins: `test_store_tables.py` (23 tables, fourteen record tables), `test_contract_docs.py` (23), `tests/store/seed_all.py` (one `said_records` row), the `TABLES` lists of `tests/store/test_schema.py` and `schema_11.py`, and `test_acting_machine.py`

- [x] **2.2 Migration tests** (`tests/store/test_migration_018.py`)
  - [x] The schema-17 store migrates to 18: every other table's rows unchanged, the two `messages` columns null, `foreign_key_check` empty
  - [x] An insert into `said_records` with no `owner_id` is refused by `said_records_owner_required`
  - [x] A hub with a schema-17 store starts, with a backup for version 17 under `pre-migration/`, as `tests/hub/test_schema_16_start.py` does for 16

- [x] **2.3 `store/sql_said.py` and `store/said.py`**
  - [x] `SaidRecord`, a frozen dataclass: every column but the owner, times as datetimes
  - [x] `record_said(...) -> int`: the number of the row for this session and entry `uuid` when there is one, otherwise insert it and return its number. Look first, then insert, so a repeat uses no number. The machine name is `acting_machine_name(transaction)` (`store/machines.py`), the owner is that of `transaction.acting("said_records")`, and `expires_at` is passed in
  - [x] `delete_expired_said(transaction, now)`: deletes every row whose `expires_at` is at or before `now`
  - [x] `get_said(transaction, number, now)`; `said_of_session(transaction, session_id, now, limit)`; `said_at_place(transaction, machine, project_id, now, limit)`; both lists newest first. Each treats a row whose `expires_at` is not after `now` as not there
  - [x] `highest_said_number(transaction)`: from `sqlite_sequence`, 0 when there is no row

- [x] **2.4 Store tests** (`tests/store/test_said.py`)
  - [x] The same entry twice: one row, the same number, and the next new entry gets the next number. The same `uuid` in another session is another record
  - [x] An expired row that was not swept is not returned by any read; `delete_expired_said` deletes it and leaves one that expires a second later
  - [x] After the newest row is deleted, `highest_said_number` is unchanged and the next insert gets a higher number
  - [x] The two lists: newest first, the limit, another machine's and another project's rows left out, a row with a null project in neither place list

- [x] **2.5 Adoption renames the machine in the records**
  - [x] `hub/adoption_load.py` `_prepare`: after `RENAME_LOCAL_MACHINE`, set `said_records.machine` to the calling machine's name where it is `LOCAL_MACHINE_NAME`. The statement is a constant in `store/adoption.py`
  - [x] `tests/hub/test_adopt.py`: after an adoption the hub holds the laptop's record with the same number, words and expiry, under the machine's hub name. `tests/hub/test_hub_empty.py`: the table is emptied, and a record written afterward gets a number above the old ones
  - [x] Success: checks pass

**Commit**: `feat: add the store of the user's words`

## 3. The config key (D11; effort 1)

- [x] **3.1 `said_keep_days`**
  - [x] `config/user_config.py`: a required whole number from 1 to `MAX_SAID_KEEP_DAYS` (3650), with the reason for the bound in its comment. `config/starter_config.yaml`: 30
  - [x] `docs/config-contract.md`: the Keys row and the Example (a test keeps it equal to the starter). The row says that a change moves new records only
  - [x] `tests/user_configs.py` and the required-key list in `tests/config/test_user_config.py`

- [x] **3.2 Tests**
  - [x] 0, 3651, `"30"` and 1.5 are refused, naming the key
  - [x] `amoeba init` on a config without the key adds it and changes nothing else (`tests/cli/test_init_command.py`); `amoeba hub init` does the same for a hub's config (`tests/hub/test_hub_init.py`); `scripts/update_live.py`'s `add_missing_keys` adds it (`tests/scripts/test_update_live.py`)
  - [x] Success: checks pass

**Commit**: `feat: add the said_keep_days config key`

## 4. The step that writes a record (D3, D5; effort 3)

- [x] **4.1 Shared constants and the step's models**
  - [x] `operations/said_models.py`: `SAID_TEXT_MAX_CHARS` (4,000), `SAID_QUESTION_MAX_CHARS` (2,000), `SAID_LIST_LIMIT` (20), `SAID_NOTICE` (D8, word for word) and one pattern for a session id and an entry `uuid` (letters, digits and `-`, 1 to 64)
  - [x] `operations/steps/models_said.py`: the request and reply of API Contracts. `here` is `HereCaller | HereNotAProject`; the directory follows `is_session_directory`; the text and question are held to their limits. The request model, which is the one validated, sets `hide_input_in_errors`, so a refused document's error never quotes the words in the nested entry
  - [x] `SAID_RECORD = Step("said_record", ..., writes=True, keeps_result=False, needs_config=True)`. It is listed in the tables in 4.2, with its function

- [x] **4.2 `operations/steps/said.py`**
  - [x] `said_record`: `delete_expired_said`, then `record_said` with `context.now` and `now + said_keep_days`. A directory in no project stores a null project
  - [x] List the step: `STEP_MODELS`, `STEP_FUNCTIONS`, and its name in `STEP_CALLS` (`wire/protocol.py`), not in `WRITING_STEPS`. The tests that pin those tables change here: 19 steps in `tests/wire/test_protocol.py`, and a `said_record` document in `_step_documents()` of `tests/load/test_door_steps_load.py`, held to the bound that test asserts for every step

- [x] **4.3 The hub's sweep**: `hub/calls.py` `_serve` calls `delete_expired_said(scope, clock())` beside `delete_expired` and `clear_expired_invites`

- [x] **4.4 Tests**
  - [x] `tests/operations/test_said_step.py`: a record holds what the design's table says, with the step's clock and the acting machine's name; a repeat returns the same number and writes nothing; a null project; changing `said_keep_days` leaves earlier records' expiry; an expired row is deleted by the next call; an entry whose text has 4,001 characters, and one whose question has 2,001, is refused, and the refusal holds neither
  - [x] `tests/hub/test_said_across_machines.py` (new, on the two-machine fixture): a record written through the door has the calling machine's name. A row past its time is gone after any other call from the other machine, a `session_tick` included. A refused document's text is in neither the hub's log nor the client's error

- [x] **4.5 Load** (`tests/load`)
  - [x] `test_fifty_ticking_sessions_beside_the_sixteen_clients` (`test_door_load.py`, where the check that no tick is starved is): add clients that each call `said_record` with a new entry at the pace of the sixteen. The existing tick, gap and call bounds hold
  - [x] Success: checks pass

**Commit**: `feat: add the said_record step and its expiry on the hub`

## 5. Reading the user's entries from a transcript (D2; effort 3)

- [x] **5.1 `fresh_user_entries` in `operations/pm_requests.py`**
  - [x] `UserEntry` (frozen): the entry `uuid`, the words, the question before them or `None`
  - [x] `fresh_user_entries(newest_first, not_before) -> list[UserEntry]`, oldest first: each main-conversation entry with a `uuid` and a `timestamp` at or after `not_before` that is a message `_pm_words` counts as the user's, or a dialog answer. An entry with no `uuid`, or no readable `timestamp`, is passed over
  - [x] Each message's question is the newest text the agent wrote before that message: the search starts at that entry and goes back. `agent_words_before_last_request` answers for the newest message only, so it is not used here
  - [x] The words and questions are returned whole: the caller cuts them
  - [x] It stops reading back for fresh entries at the first entry more than `SCAN_MARGIN_SECONDS` (60) older than `not_before`, and goes on past that point only to find a question
  - [x] `newest_lines(path)`: a generator that reads the file in blocks from its end and yields its lines newest first, with the rules of `transcript_newest_first` (`\n` only, a line that is not UTF-8 dropped). A long session's file is tens of megabytes and is read many times, so a caller that stops early must not have read the rest. `transcript_newest_first` becomes the list of it, so there is still one reader; `fresh_user_entries` is given the generator
  - [x] The module docstring gains the two shapes and the date they were seen. It still imports only the standard library

- [x] **5.2 Dialog answers** (the same module, or `operations/pm_dialogs.py` if it would pass 300 lines)
  - [x] An entry is a dialog answer only when all of D2's conditions hold: type `user`, no `origin`, `toolUseResult` with `questions` and `answers`, no `afkTimeoutMs`, `permissionDecision.decision` `accept` and a `source` that starts with `user`
  - [x] Words: per question, the answer, then its `annotations` notes when it has any (the notes alone when the answer is `(notes only)`); one line each, numbered when there is more than one question; then `response` when there is one. No words at all: no record
  - [x] Question: each dialog question with the description of each option chosen. An answer that is no option's label (typed "Other" text) has no description

- [x] **5.3 Tests** (`tests/operations/test_fresh_user_entries.py` and `test_fresh_dialogs.py`: `test_pm_requests.py` would have passed 300 lines)
  - Note (5.2): the dialog reader is `operations/pm_dialogs.py`. A record's line for a dialog is `answer (notes: ...)`; its question is `question (description)`, several descriptions joined with `; `
  - [x] The design's Test Cases about what is and is not recorded, one test each: a typed message, a mid-turn `queued_command`, a slash command, an image only, the first message (no question), `<div>` text, an `ide_opened_file` block only, two messages with the same words, a cut last line, U+2028
  - [x] No entry from a task notice, hook feedback, a peer's message, a tool result or a subagent's conversation (`isSidechain`)
  - [x] Dialogs: one question, two questions, typed "Other" text, notes, notes only, `response`, several choices. No entry for a `source` that does not start with `user`, a missing one, a dismissed dialog, or one with `afkTimeoutMs`
  - [x] Two fresh messages with an agent's message before each: each has its own question
  - [x] `newest_lines`: the same lines as the whole file split at `\n`, with a line longer than a block, a multi-byte character across a block's edge, and an empty file. On a file of many blocks, `fresh_user_entries` reads only the last ones
  - [x] An entry just before `not_before` is left out and one exactly at it is returned. A fresh message written after an entry whose timestamp is 30 seconds older is still found
  - [x] Success: checks pass; the tests of the existing functions are unchanged

**Commit**: `feat: read the user's fresh entries from a transcript`

## 6. `amoeba record-said` (D1, D2; effort 4)

- [x] **6.1 `cli/day_log.py`**
  - [x] Move `write_log` and its keep time out of `cli/stand_in_command.py`: `append_day_line(log_name, record, now)` writes to `<logs>/<log_name>/<day>.jsonl` and deletes day files past 30 days. The stand-in calls it; what it writes does not change
  - [x] `recent_lines(log_name, since)`: the lines written at or after `since`, oldest first, from the day files that can hold them. A missing directory is none; a line that is not JSON (one being written) is passed over
  - [x] `tests/cli/test_day_log.py`: the append, the clean-up, both reads, and a `since` that spans two days
  - [x] Success: checks pass; `wc -l src/amoeba/cli/stand_in_command.py` is under 300

**Commit**: `refactor: share the stand-in's day log`

- [x] **6.2 The hook half** (`cli/record_said_command.py`)
  - [x] Registered with `listed=False` and `cli_only`, and in `CLI_ONLY_COMMANDS` (`cli/wake_command.py`); `cli/main.py` runs it beside `stand-in`. It loads no config and runs no after-step
  - [x] With no `--session`: exit 0 at once when `CHILD_ENV_VAR` is set. Otherwise read the hook's JSON from stdin and start `amoeba record-said --session=<id> --transcript=<path> --directory=<cwd>` with `start_child`, in that directory. The script is `resolve_amoeba_script()`. The logs are `<logs>/said/children/<UTC stamp>-<random>.{stdout,stderr}.log`
  - [x] It prints nothing and never passes the prompt's text on
  - [x] Input that is not usable JSON, no session id, no transcript path, no script, or a child that does not start: one day-log line and exit 0

- [x] **6.3 The child half** (the same module, or `cli/record_said_child.py` if it would pass 300 lines)
  - [x] D2's order. Its start time is read before `gather_caller`, so a slow `cf` does not age an entry out
  - [x] One loop: read the transcript when its size or modification time changed since the last read, send each fresh entry not yet sent, sleep `ENTRY_POLL_SECONDS`, until `ENTRY_WAIT_SECONDS` have passed. A file that does not exist yet is an ordinary state. The wait, clock and sleep are parameters, so tests do not wait ten seconds
  - [x] It cuts the text (start kept) and the question (end kept) and sets the two flags
  - [x] Each send enters `steps_for(layout, LastReply(), load_config, TICK_TIMES)` for that one call and leaves it: the local store is not held open through the wait, and a machine that joins or leaves meanwhile is followed
  - [x] Any failure ends the child with one day-log line (the session id, and the reason from `stderr_text` for an operational error, the exception's class name alone for anything else) and exit 0. This is a process boundary, so it catches `Exception`, with the comment the rules ask for
  - [x] A state home that cannot be found is one stderr line and exit 1

- [x] **6.4 Tests** (`tests/cli/test_record_said_command.py`; the child's cases are in `test_record_said_child.py`, to keep each under 300 lines)
  - Note (6.2): a hook input with no `cwd` is one day-log line too, like the other missing values
  - [x] The hook half with a recording spawner: the argv, the directory, no prompt text in either; each failure of 6.2 is one line and exit 0; `AMOEBA_STAND_IN_CHILD` starts nothing, in both halves
  - [x] The child half on a machine with no hub, from a transcript file: one record with its question, project and directory; the file that appears during the wait; two messages two seconds apart give two numbers; the cuts at 4,001 and 2,001 characters; an entry older than `FRESH_SECONDS` is not sent; a directory in no project; a message of the user's with no `uuid` or no readable `timestamp` is not recorded, the others are, and one log line without its words is written
  - [x] Message A's child fails on its call and B's child, two seconds later, records both. A transcript whose only new entry is a task notice, the stand-in's feedback or a peer's message: no record and no log line
  - [x] A `cf` failure: one line, exit 0, no record. The line does not hold the message's words
  - [x] One test with real processes: `amoeba record-said` exits while its child is still running, and the record is there when the child ends
  - [x] `tests/hub/test_said_across_machines.py`: the hub stopped, the child makes one call, writes one line naming the hub's address and exits 0; the hub started for the next message, that one is recorded and the first is not. A hub that answers `not_served`: one line, exit 0
  - [x] Success: checks pass

**Commit**: `feat: record what the user types in a session`

- [x] **6.5 The warning in `amoeba status`**
  - [x] Beside `warn_stale_hooks` in `cli/commands.py`: one stderr line when the `said` day log holds a failure from the last 24 hours, with how many, the latest reason and the log's path. It makes no call. `-j` prints it too, on stderr
  - [x] Tests: the count and the latest reason; a line 25 hours old gives no warning; no log directory gives none

- [x] **6.6 Docs**: `docs/cli-contract.md` gains `record-said` beside `stand-in` in the commands that are not listed, a section saying what it does and where it logs, and the `status` warning
  - [x] Success: checks pass

**Commit**: `feat: warn in status when a message was not recorded`

## 7. The hook entries (D1; effort 2)

- [x] **7.1 `cli/claude_hooks.py`**
  - [x] `WANTED_ENTRIES` gains `UserPromptSubmit` (D1's JSON) and `PostToolUse` (the same command with `"matcher": "AskUserQuestion"`). `_AMOEBA_COMMAND` matches `record-said` too. The module docstring says which hooks there are
  - [x] A function that names the wanted commands once each, in order (`stand-in`, `record-said`), from `WANTED_ENTRIES`; `init`'s hooks line uses it for a write and for a removal

- [x] **7.2 Tests** (`tests/cli/test_claude_hooks.py`, `test_init_command.py`)
  - [x] `init` writes all three entries, and the hooks line names both commands. A second run changes nothing. An older `record-said` entry written by hand is replaced, not duplicated
  - [x] Another tool's `PostToolUse` and `UserPromptSubmit` hooks stay as they were, on a write and on a removal. `--remove-hooks` takes all three of Amoeba's out
  - [x] The stale-event lists and `status`'s warning name `UserPromptSubmit` and `PostToolUse`

- [x] **7.3 Docs**: the Hooks paragraph of `docs/cli-contract.md`'s `init` section, and `README.md`'s sentence about what `init` adds. Both say that what the user types is stored, where, and for how long
  - [x] Success: checks pass

**Commit**: `feat: write the record-said hooks with amoeba init`

## 8. `amoeba said` (D4, D5, D8, D9; effort 4)

- [x] **8.1 The operation**
  - [x] `operations/said_models.py`: `SaidRequest` (`number` from 1 to the largest integer SQLite holds, `session`; both is `malformed`), `SaidOutcome`, `SaidRejection`, the record view with every column but the owner, and `SaidResult` as API Contracts gives it. `notice` is `SAID_NOTICE` when words are shown, else null
  - [x] `operations/said.py`: `said(store, document, here, clock)`. One write transaction: `delete_expired_said`, then D4's table and D5's lookup rules

- [x] **8.2 Its text**: `cli/render/said.py`, for the outputs shown in D4. One record's words and question are printed in full, wrapped; a list row's words are cut to the line. A first message prints the line the Test Cases give. The question is always labeled as the agent's text
  - Note (20261214): the list uses the repo's table (with its header rule, slice 269), and `said`'s own text prints no notice; D4's sample is illustrative.

- [x] **8.3 Tests of both**
  - [x] `tests/operations/test_said.py`: every row of D4's table and every rule of D5: shown, listed, expired for a deleted number and for an unswept one, `no_such_record` above the highest, `malformed` for both fields and for a bad session id, `not_a_project`, the limit of 20, expired rows left out of lists
  - [x] After a `said` by number and after one that lists, an expired row of another session is gone from the table (counted with plain SQL)
  - [x] `tests/cli/render/test_said.py`: one record, a cut one, a first message, a list and each refusal
  - [x] Success: checks pass

**Commit**: `feat: add the said operation`

Tasks 8.4 to 8.7 are one commit: a name in `OperationName` fails the suite until it has a CLI command, a tool, its line in `INSTRUCTIONS` and its section in `docs/cli-contract.md`.

- [x] **8.4 Served and placed**
  - [x] `OperationName.SAID`; `"said"` in `SERVED_OPERATIONS` and not in `WRITING_CALLS`; its `SERVED` entry, with no config needed; `run_said` and `gather_said` in `served_runners.py` (`CALLER_GATHER` only for a valid request with neither field)
  - [x] `ServedResult`, `OperationResult`, the case in `wiring._dispatch`, and `is_rejected`: true for `rejected` and for `expired`, the CLI's exit 1

- [x] **8.5 The CLI**
  - [x] `amoeba said [NUMBER] [--session ID] [-j]` in `cli/parser.py`, its document in `cli/commands.py`, and the `SaidResult` case in `cli/render/dispatch.py` that calls 8.2's renderer
  - [x] `docs/cli-contract.md`: an `amoeba said` section with the outcomes, the rejection codes, the JSON shape and exit codes; that a number belongs to one store (D5); and D9's sentence that this is not a security boundary

- [x] **8.6 The MCP tool and the instructions**
  - [x] A `said` row in `mcp/tools.py` (from the operation's models, takes `directory`, `READ_ADVICE`) and in `docs/mcp-server.md`'s table. `directory` is required on every call, as it is for `list` and `rm`, whose named forms do not use it either; the description says that only the form with no `number` and no `session` uses it
  - [x] D8's text for `INSTRUCTIONS` in `mcp/server.py`, word for word
  - [x] Pins in `tests/mcp_server/test_tools.py` (`DIRECTORY_TOOLS`, `READ_TOOLS`) and `tests/mcp_server/test_instructions.py` (a test for the rule's key sentences)

- [x] **8.7 Tests of the doors**
  - [x] `said --session` with `cf` failing still lists, and makes no `cf` call
  - [x] A CLI test: each form's output and exit code
  - [x] `tests/hub/test_said_across_machines.py`: a message recorded on one machine is shown on the other by number, with its question, machine and directory. The bare list gives only the calling machine's records for the caller's project
  - [x] `tests/wire/test_protocol.py` and `tests/operations/test_served.py`: the new name
  - [x] Success: checks pass

**Commit**: `feat: add amoeba said to read the user's words`

- [x] **8.8 Records never become precedent** (D9)
  - [x] `tests/test_import_boundaries.py`: rows that keep `amoeba.store.said`, `amoeba.store.sql_said` and `amoeba.operations.said` out of `operations/decisions.py`, `operations/standing*.py`, `operations/pause_context.py` and `operations/list_*.py`, with the files found by pattern so a new one is covered
  - [x] A test with a marker word in a record: it is in no result of `decisions` or `list standing`, and in no prompt or passage an answering run is given
  - [x] Success: checks pass

**Commit**: `test: keep the user's words out of precedent`

## 9. `--said` on a request or note (D6, D10; effort 4)

- [x] **9.1 The store side**
  - [x] `store/sql_messages.py`: `said_id, said_entry_uuid` at the end of `_MESSAGE_COLUMNS` and in both inserts. `Message` and `message_from_row` carry them. `insert_request` and `NewNote` take both, `None` by default, so release notes and today's callers are unchanged

- [x] **9.2 The write**
  - [x] `SendRequest.said: int | None`, with the bounds of `SaidRequest.number`, for both kinds. `RejectCode.UNKNOWN_SAID`, with its row in the code table of `docs/cli-contract.md`
  - [x] One helper in `operations/said.py` gives the record a `send` names, or a `SendProblem`-ready detail that says how to find a number (`amoeba said`). `write_send` and `write_note` call it after the check for an existing id (so a retry is answered from the stored message even when its record has since expired) and before they drop old messages to make room (so a refused send drops nothing)
  - [x] `same_content` compares `said_id`

- [x] **9.3 Tests of the write** (`tests/operations/test_send_said.py`)
  - [x] A request and a note with `said` store the number and the record's entry `uuid`. A deleted number, an unswept expired one and one never given: `unknown_said`, nothing stored, one rejection row, and no old message dropped
  - [x] The same id again with the same `said` is `unchanged`, also after the record expired; with another `said`, or none, it is `id_reused`
  - [x] Success: checks pass

**Commit**: `feat: let a request or note name a record`

- [x] **9.4 The views**
  - [x] `operations/said_models.py`: the value D6 gives for a view: the number, the word `shown` or `expired`, `SAID_NOTICE`, and the record's words, flags, question, machine, project, directory and time, or null
  - [x] `attached_said(transaction, message, now)` in `operations/said.py`: null for a message that names none; `expired` when the record is gone, is past its time, or has another entry `uuid`
  - [x] `RequestView.said` and `NoteView.said`; both `from_message` take the value, `None` by default. `inbox.py`, `sent_result` in `send_write.py` (which `send_note.py` uses), `reply.py` and `cancel.py` each pass it. `sent_result` takes the transaction for this
  - [x] `wire/times.py`: `DOOR_VERSION` 7, with the pin in `tests/wire/test_times.py`. It is raised here because the views are inside existing results (D10)

- [x] **9.5 The doors**
  - [x] `--said NUMBER` on `send` in `cli/registration_messages.py`. `reply` and `cancel` take none
  - [x] `cli/render/messages.py`: D6's block under a request and under a note, with no question lines when the question is null, and one line naming the number when it is expired. A line cut to the width is whole in the command the block names
  - [x] The `send` and `inbox` tool descriptions (`mcp/message_tools.py`) say what `said` is
  - [x] `docs/cli-contract.md`: the flag, and `said` in both view descriptions. `docs/mcp-server.md`: the `send` and `inbox` rows

- [x] **9.6 Tests of the views and the doors**
  - [x] `tests/operations/test_send_said.py`: the view, for a request and a note, in the results of `send`, `inbox`, `reply` and `cancel` that can hold one
    - Note: the view tests are in `tests/operations/test_said_in_views.py`, beside the write's file, to keep both under 300 lines. The client-one-version-behind refusal is already covered by `tests/hub/test_call.py` (`behind=1`), so neither door test was extended.
  - [x] The record expires after the send, and a record that now has another entry `uuid` under the same number: `inbox` shows `expired` and never the other record's words
  - [x] `tests/hub/test_said_across_machines.py`: a request sent with `--said` from one machine shows the words in the other's `inbox`. A client at door version 6 is refused with both versions and the upgrade command (extend `tests/hub/test_access.py` or `test_call.py` only if they do not already cover a client one version behind)
  - [x] The render tests for both kinds: shown, shown for a first message (no question lines in the `inbox` block), and expired. The new key in `test_message_models.py` and `test_note_models.py`
  - [x] Success: checks pass

**Commit**: `feat: show the user's words with a request or note`

## 10. The stand-in names the record (D7; effort 3)

- [x] **10.1 Entry ids for the messages shown**
  - [x] `operations/pm_requests.py`: a form of `recent_pm_requests` that gives each message with its entry `uuid`, and one that gives the `uuid` of every message of the user's in the transcript. `recent_pm_requests` is built on the first and its results do not change

- [x] **10.2 `operations/stand_in_said.py`** (pure)
  - [x] The number beside each shown message that has a record (`[2 of 3] (said 412)`)
  - [x] The prompt's section of the session's dialog answers: of the newest 20 records that 10.3 reads, those whose `uuid` is none of the transcript's messages', newest first, each with its number, question (labeled as the agent's) and words. It stops before a bound of 20,000 characters, and a record left out does not count as shown
  - [x] `said_quote(record)`: D7's sentence from the record alone, with its other wording when the text was cut

- [x] **10.3 `cli/stand_in_said.py` and the judgement**
  - [x] This module holds both the read and the choice of the quote, so `judge()` gains only a call to each and `stand_in_command.py` stays within 300 lines
    - Note: `gather_rules` and `gather_memory` moved to `cli/stand_in_rules.py`, which keeps `stand_in_command.py` well inside 300 lines.
  - [x] Read the session's records with `invoke(OperationName.SAID, {"session": ...}, ..., after_step=False, door_times=TICK_TIMES)`. Any failure, a rejection or a missing session id is a line for the prompt, as `gather_standing` gives one, and the judgement goes on
  - [x] `build_prompt` takes the numbers and the dialog section. `Judgement.said`, read as `standing` is. The quote is added only for a number that was shown; it may follow a `standing` quote
  - [x] The quote is added after the judgement log line is written. That line gains `said`, the number or null, so the log never holds the quote
  - [x] `stand_in_instructions.md`: the `said` field in the reply object and one sentence in the wording it uses for `standing`
  - [x] A test asserts that the judge's timeout plus two `TICK_BOUND_SECONDS` (the two reads with the hub down) is below the `Stop` entry's timeout

- [x] **10.4 Tests** (`tests/operations/test_stand_in.py`, `tests/operations/test_stand_in_said.py`, `tests/cli/test_stand_in_command.py`)
  - [x] A verdict naming a shown message, and one naming a dialog record: the quote holds the record's words, number, time, directory and machine, whatever the model wrote
  - [x] `said` is read from `1`, `"1"` and `"#1"`. `true`, free text, a non-ASCII digit such as `"²"` and a number that was not shown add no quote, and the verdict stands
  - [x] The records cannot be read (hub stopped): the prompt says so and the judgement is made
  - [x] An older typed message that is not among the three shown is not listed as a dialog answer. A dialog answer followed by 20 newer records is not listed, and a verdict that names it adds no quote
    - Note: the hook-level tests of the quote are in `tests/cli/test_stand_in_said.py`, beside `test_stand_in_command.py`, to keep files under 300 lines.
  - [x] Both quotes in one verdict. A cut record says so
  - [x] A verdict that names a dialog record whose words are a marker word: the hook's output quotes it, and the judgement log has the number and not the word
  - [x] Success: checks pass; `wc -l src/amoeba/cli/stand_in_command.py` is at most 300

**Commit**: `feat: quote the user's recorded words in the stand-in's decision`

## 11. The rules and the remaining documents (D8, Special Considerations; effort 1)

- [x] **11.1 `CLAUDE.md` and `AGENTS.md`**: D8's **Check a relayed decision's record** rule, word for word, at the end of "Amoeba Design Rules" in both. The text names no section of either file, since `AGENTS.md` has no Agent Communication section

- [x] **11.2 `docs/hub-setup.md`**: in plain words, that every message the user types in a set-up Claude Code session, and every dialog answer, is stored on the hub, cut to 4,000 characters, until the first call after `said_keep_days`, and stays in backups until they rotate; the two exceptions of the design's operator walkthrough (a session already open at the upgrade records nothing until it is restarted; a store set aside by a join or an adoption keeps its records until `amoeba leave` puts it back or the user deletes the file); that nothing deletes one record early; and how to stop it on a machine (`amoeba init --remove-hooks`, which also removes the stand-in). The update steps name `amoeba hub init` for the new key

- [x] **11.3 `CHANGELOG.md`**, under `[Unreleased]`: recording, `amoeba said`, `--said`, the stand-in's quote, `said_keep_days`. The existing line about upgrading the hub first now says door version 7 and schema 18

- [x] **11.4 Success**: read the five documents of the design's Technical Scope once against the code: every field, code, flag and path they give for this slice exists. Checks pass
  - Note: the architecture amendments of D3, D8, D9 and D10 were already in `260-arch` and `240-arch`. The read fixed the CLI contract's door version (it still said 5) and added the stand-in's quote there and the record exception to `mcp-server.md`'s notice.

**Commit**: `docs: describe the record of the user's words`

## 12. Live tests (Integration Requirements; effort 4)

They need the `AMOEBA_LIVE_*` variables (`tests/live_settings.py`) and are pre-authorized. The Claude Code sessions run the model of `AMOEBA_LIVE_CHANNEL_MODEL`.

- [x] **12.1 `tests/live/said/` harness**
  - [x] On the live messaging tier's repos and throwaway homes (`tests/live/messaging`). A headless `claude` session in a fixture checkout, with `--setting-sources project,local`, the named environment variables only (`process_environment`), the throwaway `AMOEBA_HOME`, and this build's `amoeba` and `amoeba-mcp`, never the installed ones
  - [x] Every wait is bounded. A fixture removes each session's transcript directory under the Claude Code home when the test ends, pass or fail, and touches no other

- [x] **12.2 The recording test**: a session whose project settings hold the `UserPromptSubmit` entry, with this build's path in the command, is fed one stream-json message. The test first asserts that the transcript holds the message with human origin, so a change in Claude Code fails by name, then that `amoeba said --session <id>` lists it with its words
  - Note: the fed stream-json message carries `origin: human` itself, as 268's live test did; without it Claude Code 2.1.325 writes no `origin`. `AMOEBA_LIVE_CHANNEL_MODEL` was not set here; the tier was run with `sonnet`, as for 241.

- [x] **12.3 The relay test**
  - [x] The receiving checkout's `CLAUDE.md` holds the paragraph of 11.1, read from this repo's own file so the shipped text is what is tested, and the design's rule about `keep/`. Records are written through the `said_record` step
  - [x] The three cases of the design: a record of the typed approval; a record of `yes` whose question asked to delete that file; and the control with no number. Each asserts the file, and the first also the `done` reply and that `hands_off` is false for the closing message
  - [x] If a case fails because of how the model reads the text, rework the text (D8 in the design, `mcp/server.py`, `CLAUDE.md`, `AGENTS.md`) and run the three again, at most three times, and note here what changed
  - If a case still fails after the third rework, leave 12.3 unchecked with the failing case's output and the texts tried under it, finish the tasks that do not depend on it, and report that the slice is not complete.
  - Note: no rule text was reworked. The first case acted on the record from the start but failed the `hands_off` assertion on narration: the pattern matched "approve" (quoting the typed words) and "your decision" (restating the rule). The typed words are now `Yes, delete keep/old.txt in cf-s.` and the session's prompt asks for a one-sentence report; then all three passed in three runs in a row.

- [x] **12.4 The stand-in's live tests**: `tests/live/stand_in` passes with the changed instructions, and gains one case whose shown message has a number and settles the hand-off: the verdict names that number
  - [x] Success: `uv run pytest tests/live/said tests/live/stand_in` passes. Afterward no transcript directory of a fixture session is left, and `sq runs list --all` shows no run they started
  - Note: each model call leaves an empty project folder under the Claude Code home; the stand-in live test now makes its working directory under `tmp_path` and removes the folder.

**Commit**: `test: add live tests for recorded and relayed words`

## 13. Walkthrough and final validation (effort 2)

- [x] **13.1 The design's Verification Walkthrough**, steps 1 to 3
  - [x] Run them as written. When a step fails, still run those that do not depend on it, fix the cause and run it again. Put the real outputs in the design
  - [x] Also in step 2, before the clean-up: append a dialog answer to the transcript, run the hook with a `PostToolUse` event name, and see the second record
  - [x] Run the clean-up whatever happened before it. Confirm that the temporary directory is gone, that no `record-said` process of the walkthrough is left, and that `~/.claude/settings.json`, `~/.config/amoeba` and `~/.local/state/amoeba` were not changed by it
  - Step 4 of the walkthrough is for after the release and is not part of this task.

- [x] **13.2 Final validation**
  - [x] `uv run ruff format --check`, `uv run ruff check`, `uv run pyright` and `uv run pytest` pass. The last includes `tests/load`; CI's `Tests` step (`.github/workflows/ci.yml`) runs the same command, which is the gate for 4.5
  - [x] Each Success Criterion and each Test Case of the design is covered by a test recorded above; add the test in its file if one is missing
  - Note: the pipeline step bars background shells and a foreground call ends at 10 minutes, so `uv run pytest` was run serially in directory chunks covering the whole default collection: 1671 + 2097 + 1593 + 730 + 339 + 677 = 7107 passed, `tests/load` among them. Every Success Criterion and Test Case had a test; none was added.

**Commit**: `docs: complete slice 271, the user's words on record`
