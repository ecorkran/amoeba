---
docType: tasks
slice: agents-board
project: amoeba
lld: user/slices/382-slice.agents-board.md
dependencies:
- 380
- 381
projectState: Slices 260 to 271 merged to main. Slices 380 (browser door) and 381
  (session report) are designed and broken into tasks but not built; this slice starts
  after both are merged. On main today the store is at schema 18 and `DOOR_VERSION`
  is 7; after 381 the store is at 20, the door version is 8, and `list sessions`,
  `session_reports`, `report-turn` and `page/` exist.
dateCreated: 20261220
dateUpdated: 20261225
status: complete
turns: 25
promptTokens: 2266740
cachedTokens: 2138057
cacheWriteTokens: 128633
completionTokens: 27414
durationSeconds: 237.8
costUsd: 2.005486
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 2.0054857999999998
    completionTokens: 27414
---

# Tasks: agents-board (slice 382)

## Context Summary

- Working on slice 382: the page opens on a board with one card per live session, grouped by program and machine or by state ("Waiting on you" first). Opening a card shows the session's page: its reports, the PM's recorded words from its conversations, and the questions and runs of its checkout. It adds the operation `session`, the column `session_reports.conversation_id` (migration `021`), the board's order of `list sessions` and its `Session` column.
- **Precondition.** Slices 380 and 381 are merged to `main`. Check with `git log main --oneline | grep -iE "complete slice 38(0|1)"` (two lines) and `ls src/amoeba/store/schema/020_*`. If either is missing, write `BLOCKED: slice 380 or 381 is not merged` here and stop.
- The design (D1 to D8, API Contracts, Database / Storage Schema, UI Specifications, Test Cases, Verification Walkthrough, Operator walkthrough) is the reference; tasks point at it and do not repeat it.
- Branch `382-slice.agents-board` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- Next planned slices: 383 (what needs the PM; writes on the questions shown), 384 (the activity list), 386 (writing to a session; its box under "This session").

Code facts checked on 20261220 against `main` and the 380 and 381 task files. Source paths are under `src/amoeba/`. Names that 380 or 381 create are marked (380) or (381); confirm each once those slices are merged, and where one differs, follow the code and note it under the task.

- `store/said.py` has `said_of_session` and `delete_expired_said`; `store/sql_said.py` holds `_COLUMNS`, `_LIVE` (`expires_at > ?`) and `_NEWEST_FIRST` (`ORDER BY id DESC LIMIT ?`) as module constants, so the new words query composes from them. `said_records.session_id` holds Claude Code's session id (271).
- `SaidRecordRequest` (`operations/steps/models_said.py`) checks `session_id` with `is_entry_id` (`operations/said_models.py`). `SaidRecordView.from_record` and `SAID_NOTICE` are in `operations/said_models.py`; `QUOTED_DATA_NOTICE` in `operations/quoted_data.py`.
- `Session` (`store/models.py`) has no `machine_id` field; the column is in `sessions` and in `UPSERT_SESSION`, not in `_SESSION_COLUMNS` (`store/sql_sessions.py`). `session_machine_names` reads machine names by session. A session id is `uuid4().hex` (`mcp/presence.py`), checked by `is_session_id` (`SESSION_ID_PATTERN`, `wire/protocol.py`).
- `QuestionRecord` has `member_id`, `checkout` (the directory the run paused in), `state`, `machine_id` (`None` after `hub rm`), `slice_label`, `claimed_at`, `updated_at`. `QuestionState`: `claimed`, `answered`, `waiting_on_pm`, `closed`, `waiting_on_request`. `latest_answer(transaction, key)` (`store/answers.py`) gives `answered_by`, `answer`, `recorded_at`.
- `checkouts_on_machine(transaction, machine_id)` (`store/checkouts.py`); `get_machine_runs(transaction, machine_id)` (`store/machine_runs.py`); `get_member_any` reads a removed member too (`store/programs.py`).
- `operations/status_machines.py` `_entry` parses a stored `RunsDocument` into `MachineRunLine`s, or a `runs_problem` from `validation_problems`. `operations/run_gather.py` sends `working_directory` as `str(directory)` unresolved (`_open_run`, `_facts_of`).
- A served operation is registered as `said` is: `OperationName` (`operations/names.py`), `SERVED_OPERATIONS` (`wire/protocol.py`), `served.py` (a `ServedOperation` row, with its gather), `served_runners.py`, `served_types.py` (`ServedResult`), `wiring.py` (the `place_served` match), `wiring_results.py` (`OperationResult` and its rejected match), `mcp/tools.py`, `cli/parser.py`, `cli/commands.py` (`_document_for`), `cli/render/dispatch.py`. Tests that pin the list: `tests/cli/test_parser_names.py`, `tests/mcp_server/test_tools.py`, `tests/operations/test_served.py` (the gather table), `tests/wire/test_protocol.py`.
- (380) `operations/list_sessions.py` (`SessionRow`, `SessionsView`, rows oldest first), `operations/page_calls.py` (`PAGE_CALLS`, `run_page_call`), `hub/view_calls.py`, `cli/render/sessions.py` (`session_cells`, made public from `_session_cells`; `SESSION_HEADERS` is already on `main`), `page/src/look/` (`Card`, `StateMarker`, `ListRow`, `Section`, `Age`), `page/src/data/`, `page/fixtures/*.json`, `tests/test_page_fixtures.py`, `tests/browser/`, the ten page readers in `test_fifty_ticking_sessions_beside_the_sixteen_clients`, and 7.9's walk of every name refused on `/view/call/`.
- (381) `session_reports` with `add_report`, `newest_reports`, `prune_reports` (`store/session_reports.py`, `store/sql_session_reports.py`), `SessionReport` (`store/models.py`), `SESSION_REPORT` and `SessionReportRequest` (`operations/steps/models_report.py`, `hide_input_in_errors=True`), `operations/steps/report.py`, `ReportView` and `report_view` (`operations/session_report_view.py`), `start_report_child` and `REPORT_ENV_VAR` (`cli/report_turn_command.py`; its JSON already carries Claude Code's `session_id`, for the failure log), `report_turn_end` (`cli/stand_in_command.py`), `tests/store/schema_19.py`.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass; for page tasks also `pnpm lint typecheck test build` in `page/`. At each `**Commit**:` marker the whole `uv run pytest` suite passes.
- **Existing tests.** Mechanical updates (a changed type, signature or field, a moved name, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins (D6 reverses `list sessions`' oldest-first order); note each such test under the task. The tests named in the design's Technical Requirements are examples, not the whole list.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.
- **SQL** composes from module constants only; values bind with `?`. A short session id is never put in a `LIKE` pattern: it is compared in Python against the live rows.
- **Shown as text.** Every line, word, question, directory and name from the store is rendered as text, in the CLI and on the page.
- **Processes and ports.** A test that starts a process uses `contained_popen` (`tests/process_containment.py`) and ends it, pass or fail. A test that serves binds port 0. Live tests and walkthroughs remove the sessions, homes, checkouts, Context Forge projects and Claude Code project directories they made, as 381's cleanup rule says.
- New files stay under 300 lines and functions around 50.

---

## 1. The column and the schema-20 fixture (D1, Database / Storage Schema; effort 2)

- [x] **1.1 `tests/store/schema_20.py`**, modeled on 381's `schema_19.py`: migrate with the list cut at 20, then insert by plain SQL what `schema_19.py` inserts plus two `session_reports` rows (one live session's, one of a session with no `sessions` row)
  - [x] Success: a short test in `tests/store/test_schema_20_fixture.py` asserts the stamp is 20 and `PRAGMA foreign_key_check` is empty

**Commit**: `test: add the schema-20 fixture`

- [x] **1.2 Migration `021_report_conversation.sql`** (`store/schema/`)
  - [x] `ls src/amoeba/store/schema`: the last file is `020_*`. If `021` is taken, use the next number everywhere the design names it, and update the design
    - Verified: `ls` ends in `020_session_reports.sql`, `021_report_conversation.sql`; the number was free
  - [x] `ALTER TABLE session_reports ADD COLUMN conversation_id TEXT`, and nothing else. `EXPECTED_SCHEMA_VERSION` 21 (`store/migrations.py`)
  - [x] Pins: any column list of `session_reports` (`tests/store/test_schema_holds_no_mirrored_state.py`, `store/adoption.py` if it names columns) gains it
- [x] **1.3 Tests**
  - [x] `tests/store/test_migration_021.py`: the schema-20 store opens at 21, every row of every table unchanged (compare a dump of each table), `conversation_id` null on both reports, `foreign_key_check` empty (Technical Requirement)
  - [x] `tests/hub/test_schema_20_start.py`, modeled on 381's `test_schema_19_start.py`: a hub on a schema-20 store starts, with a backup for 20 under `pre-migration/`
  - [x] `docs/store-contract.md`: the column under "Why each column exists" (which Claude Code conversation a hook's report came from, D1), `021` in the migration list and 21 as the highest; `tests/test_contract_docs.py` passes
  - [x] Success: checks pass
    - Verified: ruff, pyright (0 errors) and the schema, migration and contract-doc test files, 43 passed

## 2. The report names its conversation (D1, D8; effort 3)

- [x] **2.1 The step**
  - [x] `SessionReportRequest` gains `conversation: str | None = None`, checked with `is_entry_id` as `SaidRecordRequest`'s `session_id` is; the model's `hide_input_in_errors` keeps the value out of the refusal
  - [x] `add_report` (`store/session_reports.py`, `store/sql_session_reports.py`) takes `conversation_id: str | None` and stores it; `SessionReport` gains the field last, defaulting to `None`. `operations/steps/report.py` passes the request's value. Existing callers change mechanically
- [x] **2.2 The hook commands**
  - [x] `cli/report_turn_command.py`: the child reads the conversation from the `session_id` key of the `REPORT_ENV_VAR` JSON, which 381 already writes from the hook input (no second key), and sends it as the request's `conversation`. A hook input with no `session_id`, or one not of `is_entry_id`'s shape, still sends the report with `conversation` `None`, and the child writes one line to 381's report log (`<logs>/report/<day>.jsonl`) with the outcome `no_conversation` and whether the id was missing or malformed, never the value. `status` does not warn on it (it warns only on `failed`)
    - Decided: 381's JSON names the key `session`, not `session_id`; the code is followed. The line is written after the send, so an unwritable log cannot cost the report; a malformed id is left out of a `failed` line too
  - [x] `cli/stand_in_command.py`: `report_turn_end` passes the `Stop` hook input's `session_id` to `start_report_child` the same way
    - Decided: 381 put it in `cli/stand_in_report.py` and it already passes the id, so no code changed; `tests/cli/test_stand_in_report_door.py` now asserts the stored conversation
  - [x] `mcp/session_tools.py` (`report_state`) sends no `conversation`; nothing changes there
    - Verified: the file is not in the branch's diff
- [x] **2.3 Tests**
  - [x] `tests/operations/test_report_step.py`: a report with a `conversation` stores it; one without is recorded as before, with none (Test Case); a `conversation` not of its shape is refused and the refusal's text does not hold the value (Test Case)
  - [x] `tests/cli/test_report_turn.py` and `tests/cli/test_stand_in_command.py`: the JSON the fake spawner is given holds the hook input's `session_id`, and the child's request carries it as `conversation` (Technical Requirement: 381's tests of the two hook commands); hook input with no `session_id`, and with one of the wrong shape: the report is sent with `conversation` `None` and the report log has one `no_conversation` line that does not hold the value
    - Verified: the stand-in half is in `tests/cli/test_stand_in_report_door.py`, which runs the child from the JSON the spawner was given and finds the hook input's id stored
  - [x] Through the door (in-process hub): a hook report with a conversation is stored with it
  - [x] `docs/cli-contract.md` and `docs/mcp-server.md` where they describe `session_report`'s fields: `conversation`, optional
  - [x] Success: checks pass
    - Verified: ruff, pyright (0 errors) and the report step, hook command and door test files, 90 passed

**Commit**: `feat: record which conversation a hook's report came from`

## 3. The store reads (D1, D2, D3, D4; effort 3)

- [x] **3.1 `store/session_reports.py`**: `reports_of_session(transaction, session_id, limit) -> tuple[SessionReport, ...]`, newest first by the (`session_id`, `report_id`) index. Callers ask for one more than the cap to set `more`
- [x] **3.2 `store/said.py`**: `said_of_reported_conversations(transaction, session_id, now, limit) -> tuple[SaidRecord, ...]`. SQL in `sql_said.py` from `_COLUMNS`, `_LIVE` and `_NEWEST_FIRST`: records whose `session_id` is in a subquery of the non-null `conversation_id`s of every kept report of that session (not only those shown, D1), live at `now`, newest first. Nothing is deleted
- [x] **3.3 `store/questions.py`**: `member_questions_on_machine(transaction, member_id, machine_id) -> tuple[QuestionRecord, ...]`, SQL beside `select_member_questions` in `store/sql.py`: those not `answered` or `closed` first, then `updated_at` newest first (D4). The checkout filter and the cap are the operation's (section 6), because the cap counts only questions of the checkout
- [x] **3.4 `store/sessions.py`**: `session_machine_id(transaction, session_id) -> int | None`, from a new constant in `sql_sessions.py`
- [x] **3.5 Tests** (`tests/store/test_session_reports.py`, `tests/store/test_said.py`, `tests/store/test_questions.py`, `tests/store/test_sessions.py`, or new files beside them)
  - Decided: all of them are in the new `tests/store/test_session_page_reads.py`
  - [x] Reports newest first and cut at the limit
  - [x] Words: two conversations named by one session's reports both come back; a conversation named only by a report beyond any cap still comes back; a record of a conversation no report names does not; an expired record is left out and the row is still in the table afterwards; a report with no conversation adds nothing
  - [x] Questions: an older `waiting_on_pm` comes before newer `answered` and `closed` ones; another member's and another machine's are left out
  - [x] `session_machine_id` of a known and an unknown session
  - [x] Success: checks pass
    - Verified: ruff, pyright (0 errors) and `test_session_page_reads.py` and `test_session_reports.py`, 15 passed

## 4. One checkout rule (D3; effort 2)

- [x] **4.1 `operations/same_checkout.py`**
  - [x] `checkout_of(path, registered) -> str`: the longest registered checkout path that equals `path` or is above it, by whole path parts (`/repos/amoeba` is not above `/repos/amoeba-two`); with none, `path` itself. Text only: no filesystem call
  - [x] `same_checkout(a, b, registered) -> bool`: `checkout_of` gives the same answer for both. The module docstring says 383 and 384 use it
- [x] **4.2 Tests** (`tests/operations/test_same_checkout.py`, parametrized): a run in a folder below the checkout and a session started in another folder below it (Test Case); two registered checkouts one inside the other, each path belonging to the inner one when in it (Test Case); `/repos/amoeba` and `/repos/amoeba-two` (Test Case); no registered checkout: only the same directory matches (Test Case); a trailing slash and the root `/`
  - [x] Success: checks pass
    - Verified: ruff, pyright (0 errors) and `test_same_checkout.py`, 20 passed

## 5. Reported runs, resolved (D3; effort 2)

- [x] **5.1 `operations/status_machines.py`**: the part of `_entry` that turns a `MachineRuns` into run lines becomes `reported_run_lines(report) -> tuple[tuple[MachineRunLine, ...], str | None]` (lines, or the problem text). `_entry` calls it; the `status` and `list machines` documents do not change (`tests/test_json_unchanged_269.py` passes unchanged)
- [x] **5.2 `operations/run_gather.py`**: `_open_run` and `_facts_of` write `working_directory` as `str(directory.resolve())`, so a run started through a symbolic link holds the real path, as checkouts and sessions do. Only the written value is resolved: `_open_run`'s `found[directory]` lookup, whose keys come from `_directories`, keeps the unresolved path
  - Decided: a relative directory is sent as Squadron gave it, because nothing says what it is relative to; `tests/test_json_unchanged_269.py` has one and stays unchanged
- [x] **5.3 Tests**: a run whose directory is a symbolic link to a checkout is sent with the target's path (`tests/operations/test_run_gather.py` or its neighbor); `reported_run_lines` on a good document and on one that does not parse; the existing `status` machine tests pass unchanged
  - [x] Success: checks pass
    - Verified: ruff, pyright (0 errors) and the run-line, run-gather, `status` session and `test_json_unchanged_269.py` files, 32 passed; the last is not in the diff

**Commit**: `feat: add the reads and the checkout rule for a session's page`

## 6. The operation `session`: its row, reports and words (D2, D4, API Contracts; effort 3)

- [x] **6.1 `operations/session_models.py`**
  - [x] `SESSION_LIST_LIMIT` (50, D4) and `SHORT_SESSION_ID_CHARS` (8) as named constants; the renderer of section 8 uses the second for the `Session` column
  - [x] `SessionRequest` (`session: str`, extra forbidden): a whole session id (`is_session_id`), or 8 or more characters of the same alphabet. Anything else, seven characters included, is `malformed`
  - [x] `SessionOutcome` (`shown`, `ended`, `rejected`), `SessionRejection` (`no_such_session`, `ambiguous_session`, `malformed`), `EndedSession` (id, member id, member name, machine, last report time), `SessionQuestion` (API Contracts' fields), `SessionResult` with every key of API Contracts' result table, in that order. `reports` items are `ReportView` without `silent` (a model of their own, built from it); `words` items `SaidRecordView`; `runs` items `MachineRunLine`
- [x] **6.2 Finding the session** (`operations/session_view.py`): `session(store, document, config, clock, hub_door_version) -> SessionResult`, one `store.read()` for everything
  - [x] 380's row builder in `list_sessions.py` is split so the rows are built from a transaction (`session_rows(transaction, ...)`) and both operations call it; `list_sessions` keeps its one read and its tests pass unchanged
  - [x] Find the row among those rows: a whole id matches equal; a short one matches by prefix in Python; two or more short matches are `ambiguous_session`
  - [x] Not listed: when the whole id has kept reports, `ended`, with `EndedSession` from the newest report (member name by `get_member_any`, so a removed member's too); otherwise `no_such_session`. A short id never matches an ended session
- [x] **6.3 Tests of 6.2** (`tests/operations/test_session_view.py`, on a temporary store seeded through the store functions)
  - [x] `shown` gives the same `session` row as `list sessions` for that id; `ended`; `no_such_session`; a short id that fits two running sessions: `ambiguous_session`; seven characters: `malformed` (Test Cases)
  - [x] A session whose heartbeat goes stale: `ended`; after another tick: `shown` (Test Case: a laptop sleeps). A removed member's live session: `ended` while its reports are kept; the board half of this Test Case is 380's "a member removed while its session runs is not listed" in `tests/operations/test_list_sessions.py`
- [x] **6.4 Reports, words and notices** (`session_view.py`)
  - [x] `reports_of_session` and `said_of_reported_conversations` with `SESSION_LIST_LIMIT + 1`, cut to the cap, `*_more` true when the extra row came back
  - [x] `notice` is `QUOTED_DATA_NOTICE` when any report line, question or run is shown; `said_notice` is `SAID_NOTICE` when any word is
- [x] **6.5 Tests of 6.4** (same file)
  - [x] `/clear`: reports naming two conversations, words of both shown (Test Case). More reports than the cap since a `/clear`: the earlier conversation's words still shown (Test Case). A word recorded before the session's row exists, then the first tick, then a hook report of its conversation: shown (Test Case). A conversation named by an ended session's report and then by a new session's: its earlier words on the new session's page (Test Case)
  - [x] Only tool reports: reports, `words: []` (Test Case). An expired word: not shown and not counted in `words_more` (Test Case)
  - [x] Two sessions of one member in one checkout, each with its own conversation: each result holds only its own reports and words (Success Criterion)
  - [x] Exactly 50 reports and words: each `more` false; 51: true (Test Case)
  - [x] `notice` and `said_notice` set and unset as 6.4 says

**Commit**: `feat: add the session operation's row, reports and words`

Until 6.6, a `shown` result has empty `questions` and `runs` and a null `runs_reported_at`; nothing calls the operation before section 7.

## 6B. The questions and runs of its checkout (D3, D4; effort 3)

- [x] **6.6 Questions and runs** (`session_view.py`, a helper module if the file nears 300 lines), for `shown` only
  - [x] `session_machine_id`, the paths of `checkouts_on_machine`; questions from `member_questions_on_machine` filtered by `same_checkout` against the session's directory, then cut as in 6.4, each with its `latest_answer` or nulls
  - [x] Runs from `get_machine_runs` through `reported_run_lines`, keeping those whose `directory` is set and in the same checkout, with `runs_reported_at`, or `runs_problem` when the document cannot be read. For `ended` both lists are empty and `runs_reported_at` null
- [x] **6.7 Tests of 6.6** (same file)
  - Decided: `tests/operations/test_session_work.py`, beside the helper module `session_work.py`; one file would pass 300 lines.
  - [x] Two sessions of one member in one checkout: the same questions and runs
  - [x] Two checkouts of one member on one machine: each session has only its own checkout's questions and runs (Test Case). The same checkout path on two machines: each has its own machine's (Test Case)
  - [x] A run reported with no directory: on no page, the others still shown (Test Case). A run and a session started by a checkout's linked path (both resolved before they reach the hub, as 5.2 and the tick do): the run is shown (Test Case)
  - [x] 51 answered and closed questions, all newer than one open question: the open one is first in the list and `questions_more` is true (Test Case). Exactly 50 questions: `more` false; 51: true (Test Case)
  - [x] The stored runs report cannot be parsed: `runs_problem` set, the rest shown (Test Case)
  - [x] Success: checks pass
    - Verified: ruff, pyright (0 errors) and `test_session_view.py` and `test_session_work.py`, 37 passed

**Commit**: `feat: show a checkout's questions and runs in the session operation`

## 7. Registration, the command and the page call (D2, D8, API Contracts; effort 3)

- [x] **7.1 Registration**: `OperationName.SESSION` (`session`) and every place `said` is registered (code facts): `SERVED_OPERATIONS`, a `ServedOperation` row in `served.py` that gathers nothing and is marked `needs_config=True`, as the `list` row is, a runner in `served_runners.py` that passes the config, the clock and the hub's door version as 380's `list sessions` runner gets them, `ServedResult`, the `place_served` match in `wiring.py`, `OperationResult` and its rejected match in `wiring_results.py` (exit 1 for `rejected`, 0 otherwise). Pins in the four tests the code facts name gain it
- [x] **7.2 The tool**: a `mcp/tools.py` `ToolSpec` with `request_model=SessionRequest`, `takes_directory=False`, `mode=RunMode.IN_PROCESS` and `timeout_advice=READ_ADVICE`, as `said`'s row; its description saying what the page shows and that a short id of 8 or more characters works for a running session
- [x] **7.3 The command**: `amoeba session ID [-j]` in `cli/parser.py`; `_document_for` (`cli/commands.py`) builds `{"session": ID}`
- [x] **7.4 `cli/render/session.py`**, called from `render_result` (`cli/render/dispatch.py`)
  - [x] `shown`: the header line (member, state, age, line whole), client · machine · directory · up time · programs; "This session": reports (time, state, line, source) and words (`said` number, time, text); "From this checkout": questions with, for `waiting_on_pm`, the `amoeba answer <run_id> --text "..."` line built from `OperationName.ANSWER.cli_name`; runs headed "as <machine> reported <age>"
  - [x] `ended`: "This session is not running", its last report's time, its reports and words. `no_such_session`, `ambiguous_session` and `malformed` as other rejections are printed
  - [x] "No words of yours are on record from this session.", and when no report has source `hook`, the line that the client has no Amoeba hooks or they have not run. "<machine> has not reported its runs. `amoeba status` there reports them" when `runs_reported_at` is null on a `shown` result. "Older ones are not shown." under a list whose `more` is true. Both notices as `said` and `status` print them
  - [x] The renderer stays under 300 lines; split the sections into a second module if it does not
  - Decided: the words are cut to the line, as `said`'s list cuts them, with the command that shows one whole; the answer line is `answer_command`'s, so it carries `--paused-at` too.
- [x] **7.5 The page call** (`operations/page_calls.py`): `PAGE_CALLS` gains `session` for any document, so its request model refuses a bad one (D2)
- [x] **7.6 Tests**
  - [x] `tests/cli/test_session_cli.py` on the two-machine fixture: `amoeba session <id> -j` from `beta` equals the in-process result for that id (Success Criterion); text of `shown`, `ended` and each rejection with its exit code; a line, word and question holding markup printed as text (Test Case); a session with only tool reports prints its reports, the no-words line and the no-hooks line (Test Case); a machine with no stored runs report prints the "has not reported its runs" line; `amoeba session` on the session's own machine shows the same runs the stored report holds (Test Case)
  - [x] `tests/hub/test_view_routes.py`: 380's walk of refused names refuses every name not in `PAGE_CALLS`, so `session` leaves its refused set and is no longer expected to be `not_served` (Technical Requirement); a signed-in `/view/call/session` answers with the same document as `amoeba session -j`; with an expired word in the store the row is still there afterwards (Technical Requirement); a malformed document is `rejected`, `malformed`
  - [x] `docs/cli-contract.md` (the command, outcomes, exit codes, the result's keys) and `docs/mcp-server.md` (the tool); a new test in `tests/test_contract_docs.py` asserts that every field of `SessionResult` is named in `docs/cli-contract.md`'s `session` section
  - [x] Success: checks pass
    - Verified: ruff, pyright (0 errors) and the CLI, view-route, parser, tool, served and protocol test files, 266 passed. `tests/wire/test_protocol.py` checks a subset, so it needed no edit
  - Decided: the comparison of the page's reply with `amoeba session -j` is in `tests/hub/test_view_joined.py`, which already has a signed-in page beside the CLI; `test_view_routes.py` compares it with a machine's own call.

**Commit**: `feat: add amoeba session, its tool and its page call`

## 8. The order and the `Session` column of `list sessions` (D6; effort 2)

- [x] **8.1 `operations/list_sessions.py`**: `BOARD_STATE_ORDER`, one tuple of the five board states (waiting, working, silent, idle, no report), and a sort key: the state's place; waiting rows by their newest report's time, oldest first; every other state by member name, then `started_at`, then session id. Silent is `report.silent`, no report is `report` null
- [x] **8.2 `cli/render/sessions.py`**: the `list sessions` renderer's own header set (380's, beside the Programs column) gains a `Session` column first, the id's first `SHORT_SESSION_ID_CHARS` characters. `SESSION_HEADERS` and `session_cells`, which `status` and `render_waiting` use, are not edited
- [x] **8.3 Tests**
  - [x] `tests/operations/test_list_sessions.py`: one session in each state in the board's order; two waiting sessions, the one whose newest report is older first, whichever started first (Test Case); two working sessions by member name, then start, whatever their reports' times (Test Case). 380's oldest-first assertions change here (D6); note each under this task
    - Changed for D6: `test_rows_are_oldest_first_with_every_field` is now `test_rows_hold_every_field` (its two rows come by member name), and the headers test of `tests/cli/render/test_list_sessions_text.py` holds the `Session` column.
  - [x] `tests/cli/test_list_cli.py`: the `Session` column; `tests/test_json_unchanged_269.py` and the `status` render tests pass unchanged (Technical Requirement)
  - [x] `docs/cli-contract.md`: the order of `list sessions` and its `Session` column
  - [x] Success: checks pass
    - Verified: ruff, pyright (0 errors) and the `list sessions`, CLI render and `test_json_unchanged_269.py` files, 268 passed

**Commit**: `feat: order list sessions as the board and show each short id`

## 9. The address and the layout (D5, D6; effort 3)

Read first: `ai-project-guide/project-guides/rules/react.md` and `typescript.md`; context7 for React and TanStack Query. Commands run in `page/`.

- [x] **9.1 `page/src/address/`**
  - [x] `ADDRESSES`: one list of the parts after `#` and what each shows (D5's table), so a later slice adds one line. `parseAddress(hash)`: `#/` and empty are the board by program, `#/states` the board by state, `#/session/<id>` one session; anything else the board. `#code=...` stays 380's sign-in, which then replaces the address with `#/`
  - [x] `useAddress()`: reads `location.hash` and listens for `hashchange`; links are plain `href="#/..."`, so back and reload keep what is open. Nothing in `localStorage`
- [x] **9.2 `page/src/board/layout.ts`**: `byProgram(rows)` (each program by name, each machine by name, rows in the order given; a member in two programs under both; sessions in no program last, under their machine) and `byState(rows)` (one column per state in the board's order, each with its count, empty columns kept; each session once). The page's list of states is one constant in this module, in the order of `BOARD_STATE_ORDER`; a test in `tests/test_page_fixtures.py` reads the constant from `layout.ts` and fails when it differs from `BOARD_STATE_ORDER`
- [x] **9.3 Tests** (Vitest, no browser): each address of D5 and an unknown one (Test Case); `byProgram` and `byState` on rows of five states, two machines and two programs, with a member in two programs under both by program and once by state, and "Waiting on you: 0" kept when none waits
  - Decided: the "Board" link of a session's page leads to the arrangement last shown (`useLastBoard`), held in memory; after a reload of a session's page it leads to the board by program.
  - Decided: at a page-only commit the hub and root tests, which read `page/`, and `tests/browser` are run; the whole suite is run again at sections 12 and 14.
  - [x] Success: checks pass
    - Verified: in `page/`, lint and typecheck clean, 148 tests passed, build done

**Commit**: `feat: add the page's address and the board's layout`

## 10. The board (D6, D7, UI Specifications; effort 4)

- [x] **10.1 `page/src/data/`**: the `list sessions` schema keeps its keys; no change but what 9.2 reads
- [x] **10.2 `page/src/board/`**: replaces 380's Sessions section; Machines stays below. The "By program" / "By state" switch is two links to the two addresses
  - [x] A card is one link to `#/session/<id>`, its accessible name the state, member and line. It shows `StateMarker` (word and mark), the member, the line cut to two lines, client · machine, the report's `Age`, and how long the session has been up. By state, it names its programs
  - [x] Behind (D7): 380's version mark beside the state and one line: upgrade that machine and restart the session, or, when the session's door version is above the hub's, upgrade the hub (as 380's version mark decides it)
  - [x] "No session is running" with the machines when the list is empty. At a phone's width the state columns stack in the same order
- [x] **10.3 Fixtures**: `page/fixtures/full.json` gains sessions in all five states across two machines and two programs, one behind, a member in two programs, and a member with two sessions in one checkout
  - Decided: the session behind is `atlas`, with no report, as D7 says such a session usually is; `core` and `notes` are now on the hub's version.
- [x] **10.4 Tests** (Vitest, `fetch` stubbed): both arrangements from the fixture; a session that turns `waiting` moves to the first column at the next read with no reload, and by program ahead of every card in its group that is not waiting (Success Criterion); working, silent, no report and behind each differ by a word and a mark (Success Criterion); a line and a member name holding markup shown as text
  - Verified: the move of a session that turns `waiting` is in `page/src/App.test.tsx`; the rest is in `page/src/board/`
  - Changed: 381's `SessionReport` became `board/SessionState` (state words and marks only; the card and the session's page place the line and the age); "No sessions." became the design's "No session is running." in the App and loopback browser tests.
  - [x] Success: checks pass; `tests/test_page_fixtures.py` validates the new bodies
    - Verified: the page checks of section 9, and `tests/test_page_fixtures.py`, 14 passed

**Commit**: `feat: show the board of sessions`

## 11. The session's page (D4, D5, UI Specifications; effort 4)

- [x] **11.1 Reads and header** (`page/src/session/`, `page/src/data/`)
  - [x] A Zod schema for the `session` reply in `page/src/data/`, from `SessionResult`
  - [x] At `#/session/<id>` the page posts `{"document": {"session": "<id>"}}` to `/view/call/session`, the `document` wrapper 380 uses for every page call, every five seconds while it is on screen; the board's reads stop meanwhile (`enabled` false) and start again at once on the way back
  - [x] "‹ Board" link; header (member, state, age, the line whole, client · machine · directory as the hub holds it · up · programs); for `ended`, "This session is not running" and its last report's time; for `no_such_session`, the sentence and a link to the board. A hub that refuses `session` (an older one): its message, and the "Board" link still works
- [x] **11.2 Tests of 11.1** (Vitest, `fetch` stubbed): reads of `list` stop while the session's page is open and resume on the way back; a page that is open when its session ends shows "not running", and "running" again after it ticks (Test Case); `no_such_session` and a refused `session` each show their message and a working "Board" link; a line holding markup in the header shown as text
- [x] **11.3 Body and states** (`page/src/session/`)
  - [x] "This session" with reports and "Your words" (number, time, text; a long word with the agent's text before it opens in place, the agent's text labelled as the agent's); "From this checkout" with questions (the `amoeba answer` command under a waiting one) and "Runs, as <machine> reported <age>"
  - [x] The remaining rows of the UI Specifications' states table (no words, with and without hook reports; the machine never reported runs), with their words; "Older ones are not shown" under a list whose `more` is true; both notices
- [x] **11.4 Tests of 11.3** (Vitest): each of those rows of the states table; a word, a report line and a question holding markup shown as text (Test Case); the agent's text labelled; "Older ones are not shown" when `more` is true and absent when false
- [x] **11.5 Fixtures**: `full.json` gains one `session` reply per card and one for an ended session, keyed by `document.session` in the posted body (`{"document": {"session": "<id>"}}`); the fixture server answers `/view/call/session` from them, and an id it does not hold as `no_such_session`. A set whose `session` reply is a `not_served` refusal. `tests/test_page_fixtures.py` validates each into `SessionResult`
  - Decided: each set has `session: {byId, other}`, `other` being the reply for any id not in `byId`; the `not_served` set is `older-hub`.
  - Decided: a session's page shows its age from the hub's time as the board does; a report or word of another day has its date. A run's directory is not repeated, since the section is the checkout's.
  - [x] Success: checks pass
    - Verified: the page checks of section 9, and `tests/test_page_fixtures.py`, 14 passed

**Commit**: `feat: show a session's own page`

## 12. Browser tests and the load case (Success Criteria, Technical Requirements; effort 4)

- [x] **12.1 `tests/browser/test_board_page.py`** on `two_machine_hub`, sessions seeded with `session_tick` and `session_report` through the door, words with `said_record`. Each seeded session's `session_report` carries its own `conversation` (for the two in one checkout, two distinct values), and each `said_record`'s `session_id` is that value
  - [x] Every state on the right card in the right place in both arrangements (Success Criterion); a `session_report` of `waiting` moves its card first at the next read (Success Criterion)
  - [x] Two sessions in one checkout: each one's page shows its own reports and its own words, and none of the other's (Success Criterion); each page shows at least one word, so an empty page fails
  - [x] A card opens its page, "Board" and the browser's back return to the same arrangement, a reload keeps both
  - [x] A session's address in a context not signed in: 380's notice, the address kept; an unknown address: the board (Test Case)
  - [x] At 390 pixels wide in Chromium and WebKit: `scrollWidth` not over the viewport on the board and on a session's page (Success Criterion)
- [x] **12.2 Load** (`tests/load/test_door_load.py`): each of 380's ten page readers also reads `session` every five seconds, as the page does, for one session with 50 words at `SAID_TEXT_MAX_CHARS` and `SAID_QUESTION_MAX_CHARS`, tied through a report's conversation. Every tick within `MAX_TICK_SECONDS`, every gap within `MAX_GAP_SECONDS`, unchanged (Technical Requirement). CI gates it through the `Tests` step of `.github/workflows/ci.yml`, a bare `uv run pytest` that collects `tests/load`; `tests/test_ci_gates_load.py` pins that step
  - Decided: every five seconds, not every second as first written. The page reads every five, and 380's readers were moved to that in 0.5.3 because reading every second measured the CI runner and not the hub. The design's Technical Requirement says the same
- [x] Success: `uv run pytest tests/browser` and `uv run pytest tests/load` pass
  - Verified: `tests/browser` 21 passed; `tests/load` with `tests/test_ci_gates_load.py` 33 passed

**Commit**: `test: drive the board in browsers and hold the tick bounds with session reads`

## 13. The documents (D8, Operator walkthrough; effort 1)

- [x] **13.1** `docs/hub-setup.md`: the upgrade order says the hub first because an older hub refuses `conversation`, and that a machine upgraded before it shows `failed` report warnings in `status` until the hub is upgraded (D8). "Go back a version" needs no new step: no config key was added
- [x] **13.2** Confirm `docs/cli-contract.md`, `docs/mcp-server.md` and `docs/store-contract.md` hold what sections 1, 2, 7 and 8 added; `tests/test_contract_docs.py` passes
- [x] Success: Python checks pass
  - Verified: ruff and pyright clean; `tests/test_contract_docs.py` passed

**Commit**: `docs: describe the board and the upgrade order for 382`

## 14. Walkthrough and final validation (effort 3)

- [x] **14.1 The design's Verification Walkthrough**, steps 1 to 6
  - [x] Run them as written in a throwaway `AMOEBA_HOME`, never the live hub. Step 1's page is read with a short Playwright script against `pnpm dev:fixtures`; steps 2 to 5 read the page with Playwright after `amoeba view --no-open`. Step 4's Claude Code session runs under the pseudo-terminal harness of `tests/live/channels`. Write `not observed` for any step that could not be done. Put the real outputs in the design
    - Verified: steps 1 to 6 were run on 20261225 and every step did what it says; the outputs are in the design
  - [x] When a step fails, still run those that do not depend on it, fix the cause and run it again
    - Verified: no step failed; step 4 was run again with a longer prompt, as the line below says
  - [x] Step 6 runs whatever happened before it. Confirm that `cf project list` has no `board-fixture`, no process of the walkthrough is left (`ps`), the one Claude Code project directory of the step-4 session was removed as 381's cleanup rule finds it (by its session id; update step 6 in the design, which removes `~/.claude/projects/*-board-fixture` by a name pattern, to match), and `~/.config/amoeba`, `~/.local/state/amoeba` and `~/.claude/settings.json` were not changed. The walkthrough starts no `sq` run
    - Verified: after the last run no `board-fixture` in `cf project list`, `~/.claude/projects` or `~/.claude.json`, no process left, and no file of the two Amoeba homes or `~/.claude/settings.json` changed
  - Decided: step 4's prompt is "run sleep 10, then list the files here", because the page's five-second read missed the working state of a shorter turn. Step 6 removes what Claude Code kept with `claude purge` on the fixture's exact path, after the transcript named by the session's id was seen to be in that one directory, and the empty `session-env` folder by the id
- [x] **14.2 Final validation**
  - [x] `uv run ruff format --check`, `uv run ruff check`, `uv run pyright`, `uv run pytest` (which includes `tests/load`) and `uv run pytest tests/browser` pass; in `page/`, `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build` pass
    - Verified: all clean; the whole `pytest` in three parts, 2,630 + 2,179 + 2,990 = 7,799 passed (28 of them `tests/load`), run at the code of `d6f750a8`, after which only a review document was added; `tests/browser` 21 and the page's 148 passed
  - [x] `DOOR_VERSION` is 8 and the `status` document unchanged. Each Success Criterion and Test Case of the design is covered by a test recorded above; add the test in its file if one is missing
    - Verified: `wire/times.py` holds 8 and is not in the diff; `tests/test_json_unchanged_269.py` passes unedited; each Test Case was matched to a test by name

**Commit**: `docs: complete slice 382, the agents board`
