---
docType: tasks
slice: needs-you
project: amoeba
lld: user/slices/383-slice.needs-you.md
dependencies:
- 380
- 381
- 382
projectState: Slices 260 to 271 merged to main. Slices 380 (browser door), 381 (session
  report) and 382 (agents board) are designed and broken into tasks but not built;
  this slice starts after all three are merged. On main today the store is at schema
  18 and `DOOR_VERSION` is 7; after 382 the store is at 21, the door version is 8,
  and `PAGE_CALLS`, `act_as_owner`, `session_reports`, the operation `session` and
  `page/` with its address list exist.
dateCreated: 20261220
dateUpdated: 20261225
status: complete
turns: 42
promptTokens: 4482555
cachedTokens: 4317372
cacheWriteTokens: 165103
completionTokens: 34226
durationSeconds: 333.3
costUsd: 2.943489
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 2.9434888
    completionTokens: 34226
---

# Tasks: needs-you (slice 383)

## Context Summary

- Working on slice 383: one list of everything that waits on the PM (questions, waiting sessions, refused resumes, paused runs nobody handled), shown by `amoeba needs-you`, the MCP tool `needs_you`, the page and `amoeba status`. The page gains its first writes (`answer` and `dismiss`, through a third door `page`), and each machine reports its runs by itself through claimed work (`amoeba report-machine`, the step `machine_report`). Migration `022`, config key `machine_report_seconds`, door version 9.
- **Precondition.** Slices 380, 381 and 382 are merged to `main`. Check with `git log main --oneline | grep -iE "complete slice 38(0|1|2)"` (three lines) and `ls src/amoeba/store/schema/021_*`. If any is missing, write `BLOCKED: slice 380, 381 or 382 is not merged` here and stop.
- The design (D1 to D9, API Contracts, Database / Storage Schema, UI Specifications, Test Cases, Verification Walkthrough, Operator walkthrough) is the reference; tasks point at it and do not repeat it.
- Branch `383-slice.needs-you` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- Next planned slices: 384 (activity; reads closures by a report and page answers), 385 (rules files in the machine report), 386 (writing to a session; the undelivered message as one more entry kind).

Code facts checked on 20261220 against `main` and the 380, 381 and 382 task files. Source paths are under `src/amoeba/`. Names those slices create are marked (380), (381) or (382); confirm each once they are merged, and where one differs, follow the code and note it under the task.

- `Door` (`store/vocabulary.py`) has `CLI` and `MCP`; `answers.via` is a `CHECK` on those values (`004_answer_via.sql`). `_parse_via` (`operations/served.py`) accepts any `Door`. `decisions_models.py` returns `via: Door | None`.
- `answers.seq` is `INTEGER PRIMARY KEY AUTOINCREMENT` (`001_baseline.sql`); `003`, `008` and `013` rebuilt or altered tables by SQLite's documented procedure (the header of `008_waiting_on_request.sql` states it). `sqlite_sequence` is already read for `deliveries` and `said_records`.
- `add_pm_answer` (`store/answers.py`) takes the owner from `transaction.acting("answers").owner_id`. `record_answer` (`operations/answer.py`) runs one `store.write()` and `_by_machine` compares the question's machine with `transaction.acting("answers").machine_id`. `dismiss` (`operations/dismiss.py`) runs one `store.write()` and inserts nothing. Inside `Store.call_scope()`, `write()` and `read()` are savepoints.
- (380) `ActingOwner`, `Store.act_as_owner`, `Transaction.caller` (never raises); `Transaction.acting` raises `NoActingMachineError` for an owner. `PAGE_CALLS` and `run_page_call` (`operations/page_calls.py`), `hub/view_calls.py`, `hub/view_routes.py`, `cli/view_local.py` (given `open_state_store` as its write opener), `create_app` given `open_hub_store` as the write opener. `tests/hub/test_view_routes.py` walks every name refused on `/view/call/`.
- `CALL_ORDER` (`hub/calls.py`) is the one lock every call takes before its `call_scope`.
- `work_waiting` (`operations/steps/work.py`) is called by `hub/call_work.py` and `operations/store_steps.py`; `claim_work` claims resumes, then pauses, then wakes, at most `MAX_WORK_PER_CLAIM` (5). `WorkItem` (`steps/models_work.py`) is `ResumeItem | HandlePauseItem | WakeItem`. `resume_work` gives `answer_seq`, `run_id`, `start_count`; `dead_claim_work` gives `QuestionRecord`s (`store/work.py`). `start_claimed` (`operations/work_start.py`) matches on each item kind; `run_after_step` is in `wiring_steps.py`.
- `machine_runs` holds one document per machine; `put_machine_runs`, `get_machine_runs`, `all_machine_runs` (`store/machine_runs.py`). `store_calling_runs` and `read_machines` (`operations/status_machines.py`); `remove_machine` (`store/machines.py`) deletes the machine's runs and row.
- `_pause_of` (`operations/status_runs.py`) gives `RunFileUnreadable.RUN_FILE_UNREADABLE` before `classify_pause` when the document says the run file could not be read, but only where `run_facts_needed` is true (an agent question with text and no row). `PauseClass` (`operations/pause_observed.py`): `not_paused`, `other_checkpoint`, `no_question_text`, `prompt_only`, `unhandled`, `claim_live`, `claim_stale`, `waiting_on_pm`, `answered_unresumed`, `settled`, `closed`, `waiting_on_request`. `place_runs` (`operations/status_placement.py`) takes members by checkout project id.
- `sweep_scope` (`operations/question_sweep_scope.py`) holds `_fate` and calls `apply_sweep`; `judge_in` (`operations/question_judge.py`) takes the caller's transaction. `sweep_candidates_on_machine` is in `store/question_closing.py`; `latest_rows_by_run` and `open_questions` in `store/questions.py`; `programs_of` in `store/memberships.py`.
- `gather_runs` (`operations/run_gather.py`) looks up the caller's project first and calls `open_runs` after it; `GATHER_WORKERS` 8, `RUNS_GATHER_SECONDS` 60 (`run_lookups.py`), `CF_GET_TIMEOUT_SECONDS` 30 (`upstream/context_forge/project_of.py`), `list_runs` with `RUN_POLL_TIMEOUT_SECONDS` 30 (`operations/resume_timing.py`, passed in `deps.py`). `OpenRun` and `RunCheckpoint` are in `operations/runs_document.py` (`RUNS_DOCUMENT_MAX_BYTES` 768 KiB); `ListedRun` and `ListedCheckpoint` in `upstream/squadron/run_list.py`; `read_run_facts` in `upstream/squadron/run_file.py`; `cut_to_bound` in `upstream/bounded_text.py`.
- `answer_command`, `dismiss_command`, `handle_pause_command` and `status_command` are in `cli/render/commands.py`. `render_waiting` (`cli/render/waiting.py`) holds the sections **Waiting on you** and **Paused, not handled** and `NOTHING_NEEDS_YOU`.
- `status_models.py` is 317 lines: new `status` models go in other modules. `StatusResult` ends with `hub_door_version` and `machines`; `MachineEntry` is in `status_machine_models.py`.
- `STEP_CALLS` and `WRITING_STEPS` are in `wire/protocol.py`, with `RefusalCode` and its HTTP status map; `DOOR_VERSION` in `wire/times.py` (8 after 381). Internal commands follow `cli/record_said_command.py` (`listed=False`, `cli_only=`, `CLI_ONLY_COMMANDS` in `cli/wake_command.py`, dispatched in `cli/main.py`).
- A served operation is registered as 382's `session` is: `OperationName` (`operations/names.py`), `SERVED_OPERATIONS`, `served.py`, `served_runners.py`, `served_types.py`, `wiring.py`, `wiring_results.py`, `mcp/tools.py`, `cli/parser.py`, `cli/commands.py` (`_document_for`), `cli/render/dispatch.py`. Pins: `tests/cli/test_parser_names.py`, `tests/mcp_server/test_tools.py`, `tests/operations/test_served.py`, `tests/wire/test_protocol.py`, and the stdio and live MCP tests that compare the tools with `OperationName`.
- `tests/live/pause/asks_unsettled_question.yaml` exists. `two_machine_hub` is in `tests/hub_fixture.py`; `tests/browser/` comes with 380.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass; for page tasks also `pnpm lint typecheck test build` in `page/`. At each `**Commit**:` marker the whole `uv run pytest` suite passes.
- **Existing tests.** Mechanical updates (a changed type, signature or field, a moved name, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins: D3 (the **Needs you** section replaces three sections of `status`'s text), D5 (`_parse_via` refuses a door it accepted), D6 (a report is due on a machine that never reported). Note each such test under its task. The tests named in the design's Technical Requirements are examples, not the whole list.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.
- **SQL** composes from module constants only; values bind with `?`.
- **Shown as text.** Every question, line, blocker text, directory and name from the store is rendered as text, in the CLI and on the page. Every command built from a run id or directory quotes it with `shlex.quote`.
- **Processes and ports.** A test that starts a process uses `contained_popen` (`tests/process_containment.py`) and ends it, pass or fail. A test that serves binds port 0. Live tests and walkthroughs prune the `sq` runs they start and remove their homes, checkouts and Context Forge projects.
- New files stay under 300 lines and functions around 50.

---

## 1. Migration `022` (Database / Storage Schema; effort 3)

- [x] **1.1 `tests/store/schema_21.py`**, modeled on 382's `schema_20.py`: migrate to 21 with the helper `schema_20.py` uses to stop at a version (`migrate` itself has no cut-off), then insert by plain SQL what `schema_20.py` inserts plus answers with `via` `cli`, `mcp` and null, an automatic answer, and one answer deleted afterwards so `sqlite_sequence` is above the highest kept `seq`
  - [x] Success: a short test asserts the stamp is 21 and `PRAGMA foreign_key_check` is empty
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)
  - Note: `schema_20.py`'s inserts became the function `insert_schema_20_rows`, so this fixture reuses them.

**Commit**: `test: add the schema-21 fixture`

- [x] **1.2 `store/schema/022_page_answers_and_reports.sql`**
  - [x] `ls src/amoeba/store/schema`: the last file is `021_*`. If `022` is taken, use the next number everywhere the design names it, and update the design
  - [x] `answers` rebuilt by the procedure in `008`'s header, with a justification header of its own: `via`'s `CHECK` gains `page`; every column, index and trigger carried over (`grep -n "answers" src/amoeba/store/schema/*.sql` finds them), the owner trigger made last; the new table keeps `AUTOINCREMENT`; every row copied with its `seq`. `sqlite_sequence`'s value for `answers` is kept in a temporary table before the `DROP` (which deletes that row). After the `RENAME` (which renames the new table's `sqlite_sequence` row to `answers`), the row named `answers` is set with `UPDATE` to the larger of the kept value and the highest copied `seq`, or inserted when no row was copied; `sqlite_sequence` has no unique key, so never `INSERT OR REPLACE`
  - [x] `machines` gains `report_claim_id`, `report_claimed_at` and `report_problem`, text or null. `EXPECTED_SCHEMA_VERSION` 22
  - [x] `Door.PAGE` (`page`) added to `store/vocabulary.py` here, since the `CHECK` and the enum are pinned together; nothing writes it until section 2
  - [x] Pins: column lists of `machines` and `answers` (`tests/store/test_schema_holds_no_mirrored_state.py`, `store/adoption.py` if it names them), any test pinning `Door`'s values against the `CHECK`
  - Note: `adoption.py` also clears the uploaded machine's report claim, since its runs are not loaded.
- [x] **1.3 Tests**
  - [x] `tests/store/test_migration_022.py`: the schema-21 store opens at 22 with every answer, its `seq` and its references unchanged (compare a dump of every table but `answers`' new `CHECK`), `foreign_key_check` empty; the next answer's `seq` is above the deleted one (Technical Requirement); an insert with `via` `page` succeeds and one with `via` `other` fails
  - [x] The schema-21 store emptied with `empty_records` (`store/adoption.py`, as `hub empty` does), then migrated: the next answer's `seq` is still above every one given before (Test Case). In both cases `sqlite_sequence` holds exactly one row named `answers`
  - [x] `tests/hub/test_schema_21_start.py`, modeled on 382's `test_schema_20_start.py`: a hub on a schema-21 store starts, with a backup for 21 under `pre-migration/`
  - [x] `docs/store-contract.md`: `page` in `answers.via`'s row, the three `machines` columns under "Why each column exists", `022` in the migration list and 22 as the highest; `tests/test_contract_docs.py` passes
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)
  - Note: the tests of migrations 018 to 021 migrate to the latest, so each now sets aside what 022 adds (`without_migration_022`).

**Commit**: `feat: add migration 022 for page answers and machine report claims`

## 2. The owner writes through the third door (D5; effort 2)

- [x] **2.1 `Transaction.owner_for(table) -> int`** (`store/store.py`): the owner of an `ActingMachine` or an `ActingOwner`; `NoActingMachineError` naming `table` for neither. `add_pm_answer` uses it. `Transaction.acting` is unchanged
- [x] **2.2 `record_answer`**: `_by_machine` asks `transaction.caller`. For an `ActingOwner` there is no machine to resume on, so the answer is `waiting_on_machine` (the run's machine and when it last called), or `not_delivered` when the machine was removed; it never claims. An `ActingMachine` is today's path
- [x] **2.3 Doors a machine may send**: `MACHINE_DOORS` (`frozenset({Door.CLI, Door.MCP})`) beside `Door`; `_parse_via` accepts only those and refuses any other, `page` included, as `malformed_call`. `decisions` returns `page` as any door
- [x] **2.4 Tests**
  - [x] `owner_for` for a machine, an owner and neither; `add_pm_answer` as the owner records the owner's id and `via` `page`
  - [x] `record_answer` as the owner for a run on another machine: `waiting_on_machine` with its name and last call, no claim; on a removed machine: `not_delivered` (Test Case: an answer for a machine that is asleep is recorded)
  - [x] A machine's call with `via: page`: `malformed_call`, nothing recorded (Test Case). `tests/operations/test_served.py` cases that sent a non-machine door change with D5; note them
  - [x] `decisions -j` of a `page` answer has `"via": "page"`
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)
  - Note: no case of `test_served.py` sent a non-machine door, so none changed with D5; `_waiting_row` of `test_answer.py` is public now, shared with `test_answer_as_owner.py`.

**Commit**: `feat: let the owner record an answer through the page door`

## 3. `machine_report_seconds` (D6; effort 2)

- [x] **3.1** `config/user_config.py`: a required whole number from `MACHINE_REPORT_SECONDS_MIN` (180) to `MACHINE_REPORT_SECONDS_MAX` (86400), named constants. `config/starter_config.yaml`: 180. `docs/config-contract.md`: the Keys row (a hub's and a no-hub machine's; a joined machine needs none) and the Example. `tests/user_configs.py` and `TOP_LEVEL_KEYS` in `tests/config/test_user_config.py`
- [x] **3.2 Tests**: 179, 86401, `"180"` and 180.5 are refused naming the key; `amoeba init`, `amoeba hub init` and `fill_missing_keys` (`config/starter.py`; `scripts/update_live.py`'s `add_missing_keys` wraps it) each add it to a config that lacks it and change nothing else, beside 380's `view_sign_in_hours` tests; a command that reads the config with the key missing names it (Test Case)
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)
  - Note: the tests of `session_silent_seconds` and of the missing key in `test_view_cli.py` now take the key as a parameter, instead of a copy for this key.

**Commit**: `feat: add machine_report_seconds`

## 4. Why a run stopped (D2; effort 3)

- [x] **4.1 Fixture** (`tests/fixtures/squadron/run_file_awaits_human.json`): one run file made for this test, never copied from an existing run of the PM's: a real `sq` run of a one-step pipeline in a throwaway checkout under a temporary directory, whose agent ends on a `BLOCKED:` line (`-p model=haiku`, as the walkthrough's step 2); copy its run file, then `sq runs prune <run> --yes`. Never write the file by hand
  - [x] Replace its paths with `/home/user/...`, the only edit, and check it holds no other path, project name or text from the PM's machine before committing. The folder's README, which says nothing there is edited, names this file as the one exception, with that edit and the Squadron version
  - [x] No other file is captured: the copy with the action's `error` removed is built in test code from this one, and `runs_list/list_mixed.json` already holds checkpoints with a `reason`, an `awaits_human` one with `checkpoint` included

  When the run does not end in an `awaits_human` pause, get `sq`'s own error or the run's state, fix the cause and run it again. If it still fails, leave this task and the cases that read the file unchecked, write the error here, and go on with the rest.
  - Note: Squadron pauses on `BLOCKED:` only in an `implement` step, which it refuses without a `branch: { op: enter }` before it, so the captured pipeline has two steps, not one.
  - Note: The run file also named this machine in `owner.hostname`; that is replaced by `fixture-host`, a second edit the README names.
- [x] **4.2 Reading it**
  - [x] `upstream/squadron/run_file.py`: `RunFacts` gains `stopped_because: str | None`: in `completed_steps`, the step `checkpoint.step` names, the `error` of the last entry in its `action_results` with `awaits_human` true, cut by `cut_to_bound`; `None` when any part is missing. The field is optional in the parse, so a file without it still gives today's facts
  - [x] `run_list.py`: `ListedCheckpoint` gains `reason`, read from the listing's checkpoint when present
  - [x] `runs_document.py`: `OpenRun` gains `stopped_because: str | None = None` (absent in stored documents from before this slice). `run_gather.py` fills it: for `awaits_human` the run file's value, never the listing's `checkpoint`; for any other kind the listing's `reason`
  - Note: The part of `run_gather.py` that builds the document is now `run_gather_document.py`, since the file passed 300 lines.
- [x] **4.3 Tests**: the captured file gives the action's error; the same file with it taken out in the test gives `None`; a listed `reason` is read from `list_mixed.json`; an unreadable file gives the problem and no `stopped_because`; a stored document from before this slice (no field) validates (Test Cases). `tests/test_json_unchanged_269.py` changes only where `OpenRun` now dumps the field; note it
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)
  - Note: `tests/test_json_unchanged_269.py` did not change: no result it pins dumps an `OpenRun`. The gather tests' rig is now `tests/operations/run_gather_rig.py`.

**Commit**: `feat: carry why a paused run stopped in the runs document`

## 5. The gather without a caller (D6; effort 2)

- [x] **5.1 `gather_report_runs(deps, open_runs) -> RunsDocument`** (`operations/run_gather.py`): no lookup of a caller's project; only the listing is submitted to the pool, and `open_runs` is called on the calling thread at once, while the listing runs (it holds the store connection, as in `gather_runs`); the rest is `gather_runs`' own code (split a shared helper, do not copy it)
- [x] **5.2 Tests**
  - [x] With fake edges: `open_runs` is called while the listing is still running; a listing problem gives the document holding only it
  - [x] `tests/operations/test_report_bound.py`: the longest a report can take, worked out from the constants the child waits on: the longer of the listing's timeout (`RUN_POLL_TIMEOUT_SECONDS`) and the `open_runs` call, which overlap (`CALL_BOUND_SECONDS`); then `RUNS_GATHER_SECONDS` plus `CF_GET_TIMEOUT_SECONDS`, for a lookup started just before the cutoff; then the `machine_report` call (`CALL_BOUND_SECONDS`). Today that is 43 + 90 + 43 = 176, and it must be below `MACHINE_REPORT_SECONDS_MIN`. If a constant has changed so the figure is not 176, write the real figure in D6. If it is not below the minimum, raise the minimum and the starter value just above it (small conflict) and note it here
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)

## 6. The report as claimed work (D6; effort 3)

- [x] **6.1 Store** (`store/machine_runs.py`, SQL in `sql_machine_runs.py`)
  - [x] `report_due(transaction, machine_id, now, seconds) -> bool`: one read by key; true when the newer of `machine_runs.reported_at` and `machines.report_claimed_at` is `seconds` old or older, or both are null
  - [x] `claim_report(transaction, machine_id, claim_id, now, seconds) -> bool`: sets both claim columns only while `report_due(..., seconds)` still holds (compare-and-set)
  - [x] `put_machine_runs` also clears `report_claim_id` and `report_problem` of the acting machine, so `status` storing runs supersedes a child (D6). `report_claim_of(transaction, machine_id)` and `record_report_problem(transaction, machine_id, text)` (clears the claim id, keeps the stored runs and their time)
- [x] **6.2 Work**: `work_waiting` ends with `report_due(..., config.machine_report_seconds)`. `ReportMachineItem` (`kind: "report_machine"`, `claim_id`) joins `WorkItem`; `claim_work` hands it out after every other kind, when there is room: it calls `claim_report` with a `uuid4().hex` claim id and `config.machine_report_seconds` in the step's one transaction, the one the other claims use, and adds the item only when that wrote
- [x] **6.3 Start** (`operations/work_start.py`): both matches over `WorkItem` gain `ReportMachineItem`, or the strict type check fails. `_start_one` spawns `amoeba report-machine <claim id>` detached (`REPORT_MACHINE_COMMAND`, defined here for section 8 to import) with one fixed pair of files under `<logs>/report-machine/` (`REPORT_MACHINE_LOG_DIRECTORY`), each removed before the start. `_record_failed_start` adds nothing to its log line for this kind; the claim runs out (D6)
- [x] **6.4 Rigs**: `tests/operations/work_support.py`, `tests/hub/test_session_calls.py` and any other rig whose machine calls and asserts the work flag or the claimed items store a fresh report for their machine and set `machine_report_seconds` to `MACHINE_REPORT_SECONDS_MAX`, so the present assertions hold while a test moves its clock. CLI tests on a machine with no hub that count spawns do the same through their home's config
  - Note: The rigs hold the report off with a claim in the far future (`tests/report_hold.py`) instead of a fresh report and the highest interval: it holds for any clock a test uses, and it also ends a claim an earlier command of the test took.
- [x] **6.5 Tests** (`tests/operations/test_work_waiting.py`, `test_claim_work.py`)
  - [x] Never reported: due at the first call (Test Case). Reported or claimed less than an interval ago: not due; an interval after the claim with no report: due again (Test Case: the child is killed)
  - [x] A due report sets the flag when every other kind is held off; with more than five items waiting the report is handed out by a later claim (Test Case)
  - [x] Five sessions of one machine each claiming: one gets the item (Success Criterion)
  - [x] `status` storing runs clears the claim
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)
  - Note: The cases are in a file of their own, `tests/operations/test_report_claim.py`.

Sections 5 to 8 commit together at section 8's marker: the item 6.3 starts needs the command of section 8.

## 7. The step `machine_report` and what it closes (D6, D7; effort 4)

- [x] **7.1 Fates for both callers** (`operations/question_sweep_scope.py`): `run_fates(rows, runs) -> list[tuple[QuestionRecord, RunFate]]`, the part of `sweep_scope` that gives each row its run's fate. `sweep_scope` calls it; its tests pass unchanged
- [x] **7.2 `operations/steps/models_report_machine.py`**: `MachineReportRequest` (`claim_id`, `runs: RunsDocument`), `MachineReportReply` (`outcome`: `stored` or `superseded`), `MACHINE_REPORT = Step("machine_report", ..., writes=True, keeps_result=False, needs_config=True)`
  - Note: `test_step_machinery.py` lets the runs document alone hold times: they are the calls log's, shown and never compared.
- [x] **7.3 `operations/steps/report_machine.py`**, in the step's transaction
  - [x] The claim id is not the acting machine's current one: `superseded`, nothing written
  - [x] A document holding only `listing_problem`: `record_report_problem`, `stored`
  - [x] Otherwise read `report_claimed_at`, then `put_machine_runs`; then that machine's open questions of every member (`sweep_candidates_on_machine`), only those whose `updated_at` is before the claim, through `run_fates` and `judge_in`. `stored`
  - Note: The machine's open questions come from `open_rows_of_machine`, which is every member's; `sweep_candidates_on_machine` needs a list of members.
- [x] **7.4 Registration**: `steps/models.py`, `steps/dispatch.py`, `STEP_CALLS` (not `WRITING_STEPS`). Pins: `tests/wire/test_protocol.py` (the step count), `tests/operations/test_step_machinery.py`, and `tests/load/test_door_steps_load.py`, which times the step with a document at `RUNS_DOCUMENT_MAX_BYTES`
- [x] **7.5 Tests** (`tests/operations/test_report_machine_step.py`, in-process hub where it calls through the door)
  - [x] A question recorded while the runs were being read (after the claim): not closed (Test Case). A question whose run was resumed by hand: closed by the report, with no `status` (Test Case). A run absent from the listing whose run file is present: not closed
  - [x] A stale claim id: `superseded` and the stored runs unchanged (Test Case: `status` stores while a child reads). A repeat of a stored report: `superseded`
  - [x] A problem document: the last good report and its time stay, `report_problem` is set; the next good report clears it (Test Case)
  - [x] A run resumed by hand while its answer waits for a machine that is off: the next report leaves the answer to that machine's first call, which records it `not_delivered` (Test Case, with the existing `resume_work` path)
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)

## 8. `amoeba report-machine` (D6; effort 3)

- [x] **8.1 `cli/report_machine_command.py`**: `REPORT_MACHINE_COMMAND` (`report-machine`, from 6.3), registered as `record-said` is (`listed=False`, `cli_only=`), in `CLI_ONLY_COMMANDS`, dispatched in `cli/main.py`. Takes the claim id; through `steps_for` (hub or local), `gather_report_runs`, then `MACHINE_REPORT`. Exit 0 for `stored` and `superseded`; operational errors as other internal commands
- [x] **8.2 Tests** (`tests/cli/test_report_machine.py`, fake `sq` and fake spawner)
  - [x] The after-step on a machine with no report spawns the command once, with the two fixed log paths, an existing pair removed first; a second call within the interval spawns nothing
  - [x] On the two-machine fixture: `report-machine` on `beta` stores `beta`'s runs on the hub; `sq` missing: the hub keeps the last report and records the problem (Test Case)
  - [x] `docs/cli-contract.md`: `report-machine` as internal, its exit codes and its log files
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)

**Commit**: `feat: report each machine's runs as claimed work, and close what a report shows is over`

## 9. The reads and the shown commands (D1, D2; effort 2)

- [x] **9.1 Store reads**: `waiting_questions(transaction)` (every `waiting_on_pm` question) and `refused_questions(transaction)` (every `answered` question whose latest answer is `refused`, with that answer) in `store/questions.py`; `waiting_live_sessions(transaction, now, stale_seconds)` in `store/session_reports.py` (live sessions whose newest report is `waiting`, by 381's live rule). `ResumeWork` (`store/work.py`) gains `paused_at`, `member_id` and `recorded_at` from the same query; callers change mechanically
  - Note: a waiting session comes with its report, as pairs, since its entry needs both. A removed member's session is left out in the store read itself.
- [x] **9.2 `operations/shown_commands.py`**: `answer_command`, `dismiss_command`, `handle_pause_command` and `status_command` move here from `cli/render/commands.py`, with the helper `_command`, made public as `amoeba_command`, and the constants they use (`ANSWER_PLACEHOLDER`, `REASON_PLACEHOLDER`, `JSON_FLAG`, `ALL_FLAG`); `commands.py` and its callers import them from here, so nothing in `operations/` imports `cli/`. New: `resume_run_command(directory, run_id)` (`cd <dir> && ` before `shlex.join(resume_argv(run_id, None))`, from `upstream/squadron/resume_argv.py`) and `prune_run_command(run_id)` (`sq runs prune <run>`), all quoted
  - [x] Checked 20261220 against Squadron 0.25.16: `sq runs prune [run_ids]...` previews and removes only with `--yes`, for any run but a live one, paused included; `sq run --resume <run>` resumes a paused run. Run both `--help`s again before writing the builders and note any change here
    - Verified 20261225: both `--help`s read on Squadron 0.26.2; `prune` previews without `--yes` and takes any run but a live one, `--resume` takes a paused run
  - Note: checked again on Squadron 0.26.2: `sq runs prune` and `sq run --resume` are as on 0.25.16.
- [x] **9.3 Tests**: each read with rows in and out of its condition; a removed member's waiting session is left out (Test Case); a directory with a space and a quote gives a command a shell splits back into the same words (Test Case)
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)

**Commit**: `refactor: move the shown commands to operations and add the needs-you reads`

## 10. The operation `needs_you`: models, questions, sessions, waiting work (D1; effort 3)

- [x] **10.1 `operations/needs_you_models.py`**: `NeedsYouKind` (`question`, `session`, `refused_resume`, `paused_run`, in that order), `NeedsYouEntry`, `NeedsYouRun`, `NeedsYouSession`, `WaitingWork`, `NeedsYouMachine`, `NeedsYouResult`, with every key of API Contracts in order
- [x] **10.2 `operations/needs_you.py`**: `needs_you_in(transaction, config, now) -> (entries, machines)`, the one definition `status` also calls; `needs_you(store, document, config, clock)` validates an empty document (anything else `rejected`, `malformed`) and runs it in one `store.read()`
  - [x] Questions and refused resumes, with member, programs, machine, text, commands and `run_on` as API Contracts says; sessions with `session` and the text naming the window; entries sorted by kind, then `since` oldest first, then run and pause or session
  - [x] `machines`: each machine that can call (as 380's owner view of `read_machines` lists them), with `last_called_at`, `runs_reported_at`, `runs_problem` (`report_problem`, or a stored document that does not validate) and `waiting_work` from `resume_work` and `dead_claim_work`, each with its `dismiss` command
  - [x] `notice` is `QUOTED_DATA_NOTICE` when there is an entry
  - Note: `answer it in that session: ...` is the renderers' line, made from `session` and `machine` (12.3, 16.2); `text` is the session's line, as the entry table of API Contracts says. `runs_problem` also shows a stored document's own `listing_problem`, which `status` stores when `sq` fails. The reads of many questions moved to `store/question_reads.py` to keep `questions.py` under its size.
- [x] **10.3 Tests** (`tests/operations/test_needs_you.py`, a temporary store seeded through store functions)
  - [x] One entry of each of the three kinds here, in order, with its machine and member; each goes when cleared as its commands say (Success Criterion, first half)
  - [x] An answer recorded for a machine that is off: no entry, in that machine's `waiting_work`; a stale claim there: the same (Test Case). A refused resume dismissed: the question closes and the answer is `not_delivered` (Test Case)
  - [x] An answer and a stale claim each handed out `MAX_AUTOMATIC_STARTS` times with no outcome: the next `claim_work` makes them a `refused_resume` entry and a `question` entry with the reason `starts_exhausted`, and neither is in `waiting_work` any more (D1)
  - [x] A session in no program is listed (Test Case); `hub rm` of a machine removes its questions' entries (Test Case)
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)

## 11. Placing the paused runs (D2; effort 2)

- [x] **11.1** `_pause_of` becomes public as `pause_of` in `status_runs.py`; `status` calls it unchanged
- [x] **11.2 Placing** (`operations/needs_you_runs.py`): each paused run of each machine's stored report goes to a member by that machine's own checkouts (`checkouts_on_machine` to members by project id, then `place_runs`). A run `place_runs` leaves unplaced becomes an entry with no member, by D2's second table: no directory or a directory that is gone with `prune_run_command`; a failed lookup with `status_command`. `run_on` is the machine, for these and for 11.4's
  - Note: an unplaced run's `problem` says why it has no member, with the lookup's error, so the list explains its command. A failed lookup of a run whose file could not be read shows both.
- [x] **11.3 Tests of 11.2** (`tests/operations/test_needs_you_placing.py`, stored reports written as documents, asserted on the module's own functions): one test per row of D2's second table, a directory that is gone listed with no member among them (Test Case); a run in a project that is no member's: not listed (Test Case); the same directory on two machines: each run placed by its own machine (Test Case)
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)

**Commit**: `feat: add the needs_you read and place each machine's paused runs`

## 11B. Judging the placed runs (D2; effort 3)

- [x] **11.4 Judging** (`needs_you_runs.py`): each placed run by `pause_of` against what is on record now (latest rows, held request states, the claim limit), then D2's first table, first row that fits:
  - [x] `other_checkpoint` and `no_question_text`: listed with `resume_run_command` and `prune_run_command`
  - [x] `run_file_unreadable`: listed with its problem and the same two commands
  - [x] `unhandled`: listed with `handle_pause_command`
  - [x] `prompt_only`, and every class with a question on record (`claim_live`, `claim_stale`, `waiting_on_pm`, `answered_unresumed`, `settled`, `closed`, `waiting_on_request`): not listed
  - Note: an unplaced run is judged by `pause_of` first too, so a question on record for it (open or dismissed) is not listed a second time; design D2 says so now.
- [x] **11.5 The fields** (same module): `text` is the checkpoint's question for an agent question (`unhandled`, and `run_file_unreadable` of one), and `stopped_because` for every other kind, or null. `problem` is the run's `run_file_problem` whenever it is set, whatever its kind, so a `BLOCKED` run with an unreadable file shows the problem; `pause_of` itself and `status`'s output do not change. `checkpoint_kind` is Squadron's raw word
  - Note: `problem` is `pause_of`'s detail when the run file was read but its execution mode is one this Amoeba does not know.
- [x] **11.6 Into the one read**: `needs_you_in` (10.2) calls the module for every machine's report and merges its `paused_run` entries into the order of D1, so `needs_you` and `status` list them
- [x] **11.7 Tests** (`tests/operations/test_needs_you_runs.py`, stored reports written as documents, each asserted on the result of `needs_you`)
  - [x] One test per row of D2's first table, with its commands; an unknown checkpoint kind listed with Squadron's word (Test Case); a prompt-only run not listed (Test Case); an unplaced run in the result with no member
  - [x] A pause whose question is recorded after the report: listed as a question only (Test Case). A dismissed question's run: not listed (Success Criterion)
  - [x] An unreadable run file beside other entries: listed with the problem, and the others too (Test Case). An unhandled agent question: its question as `text`. A `BLOCKED` run from the captured file: its text; with the error removed: null, which the renderers show as "stop reason not recorded"; unreadable: the problem (Test Cases)
  - [x] A stored report from before this slice: listed with no reason (Test Case). One that cannot be read: `runs_problem`, the other machines' entries still shown (Test Case)
  - [x] `amoeba hub rm` of a machine: its paused runs leave the list (Test Case)
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)

**Commit**: `feat: list the paused runs that need the PM`

## 12. Registration, the command and the text (D1, API Contracts; effort 3)

- [x] **12.1 Registration**: `OperationName.NEEDS_YOU` (`needs-you` on the command line) everywhere 382's `session` is (code facts), a `ServedOperation` that gathers nothing with `needs_config=True`; exit 1 for `rejected`, 0 otherwise. Pins in the tests the code facts name
- [x] **12.2 The tool**: a `ToolSpec` (`mcp/tool_spec.py`) in `mcp/tools.py` taking no arguments, `takes_directory=False`, `RunMode.IN_PROCESS`, `READ_ADVICE`, its description saying what is listed and that commands carry `run_on`. `INSTRUCTIONS` (`mcp/server.py`): what needs the PM is `needs_you`, whose entries give the key for `answer` and `dismiss` and the `run_id` and `directory` for `handle_pause`; `status` is the view of one scope. `tests/mcp_server/test_instructions.py` changes with it
- [x] **12.3 `cli/render/needs_you.py`**: `needs_you_lines(entries, machines, now)`, shared with `status` (section 13): each entry with kind, member, machine, age, text (or "stop reason not recorded") and commands, naming `run_on`; then a line for each `waiting_work` item (run, machine, last call, `dismiss` command); `Nothing needs you.` when empty, naming each machine that never reported or whose report cannot be read (Test Case). `render_result` for `needs-you` uses it
  - Note: the machines that never reported or whose report gave no runs are named by `render_needs_you`, with or without entries (the design's Test Case for a failing `sq`); `status` already shows both in **Runs on other machines**, so `needs_you_lines` leaves them out. It also takes what its heading covers and how many entries are elsewhere, for section 13.
- [x] **12.4 Tests** (`tests/cli/test_needs_you_cli.py`, two-machine fixture): `amoeba needs-you -j` from `beta` equals the in-process result; the text of each kind; a question, line and blocker holding markup printed as text (Test Case); `docs/cli-contract.md` (command, result keys, exit codes) and `docs/mcp-server.md` (the tool); a test in `tests/test_contract_docs.py` that every field of `NeedsYouResult` and `NeedsYouEntry` is named in the `needs-you` section
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)
  - Note: the two-machine test compares all but `last_called_at`, which every call moves.

**Commit**: `feat: add amoeba needs-you and its tool`

## 13. `status` on the same entries, and door 9 (D3, D9; effort 3)

- [x] **13.1 The result**: `StatusResult` gains `needs_you` and `needs_you_elsewhere` (models from section 10, so `status_models.py` does not grow past its size); `MachineEntry` gains `waiting_work`. After storing its runs and sweeping, `status` calls `needs_you_in` and keeps the entries of members in its scope and every entry with no member; with no `--program` and from outside any member, all of them. `notice` is also set when an entry is shown. `waiting_on_pm`, `runs` and `unplaced_runs` stay
  - Note: the entries and each machine's waiting work are read in `operations/status_needs_you.py`, because `status.py` is already over 300 lines.
- [x] **13.2 The text** (`cli/render/waiting.py` and `cli/render/runs.py`): one **Needs you** section from `needs_you_lines` replaces **Waiting on you**, **Paused, not handled** (with `is_unhandled` in `runs.py` if nothing else uses it) and **Unplaced runs** (`unplaced_section` in `runs.py`); `2 more in other programs: amoeba needs-you` when entries were left out. **Other runs** (`--all`, `other_runs_section` in `runs.py`) shows each run with no entry. Remove the replaced constants and helpers; the file stays under 300 lines. `tests/cli/render/test_waiting.py` and the other `status` text tests change with D3; note them
  - Note: `Nothing needs you.` now prints whenever `needs_you` is empty (D3), so **Problems** follows it instead of replacing it.
  - Note: a paused run with no member and no entry (its question is on record) is a row of **Other runs** too, with `—` for its member and its reason under `Pause`.
  - Note: the text no longer shows a missed hook's newest calls-log line; it is still `last_call` in `-j`.
  - Note: changed with D3: `test_waiting.py` (the tests of the three sections removed, `needs_you_lines` in their place), `test_machines.py`, `test_memberships.py`, `test_readable_walkthrough.py`, `test_read_side_cli.py`, `test_list_cli.py`, the live status walkthrough, and `requests_support.py`, which now lists no runs so that a `status` there holds only requests.
- [x] **13.3 Door version 9** (`wire/times.py`) and `RefusalCode.NOT_WAITING` (`not_waiting`, 409) in `wire/protocol.py`. Pins: `tests/wire/test_times.py`, `tests/wire/test_protocol.py`, any test pinning 8
- [x] **13.4 Tests**
  - [x] `tests/test_json_unchanged_269.py`: `_expected` adds the new keys, with the entries the baseline's paused and unplaced runs give written out in the test; the captured files are not edited (Technical Requirement)
  - [x] `status` from outside any member and `amoeba needs-you` give the same entries (Success Criterion; the page half is in 14.4)
  - [x] `status` in one program while another has entries: `Nothing needs you.` and the count (Test Case)
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)
  - Note: `readable_baseline.capture` writes `/captured` for its directory, which the entries' problems name. The scope tests are in `tests/operations/test_status_needs_you.py`.
- [x] **13.5 `docs/cli-contract.md`**, the `status` section: the paragraph on the text and its **Unplaced runs** item describe **Needs you**, the line for entries left out and the `waiting_work` lines in place of the three replaced sections; the keys gain `needs_you`, `needs_you_elsewhere` and each machine's `waiting_work`; what sets `notice` gains an entry. `grep -rn "Waiting on you\|Paused, not handled\|Unplaced runs" docs/` then finds no mention of them as sections of `status`

**Commit**: `feat: show the needs-you entries in status and serve door version 9`

## 14. Page calls: the read and the two writes (D4; effort 4)

- [x] **14.1 `operations/page_calls.py`**: each `PAGE_CALLS` entry becomes a small frozen record of its document test and `writes: bool`. `needs_you` (read, empty document); `answer` and `dismiss` (writes, a document holding `paused_at`; any other `malformed_call`)
  - Note: a write must name both `run_id` and `paused_at` as text; the refusal comes before the store is opened.
- [x] **14.2 `run_page_write(name, store, document, edges)`** in `page_calls.py`, shared by the hub and `amoeba view`: in one `store.call_scope()`, read the question named by `run_id` and `paused_at`; go on only for `waiting_on_pm`, or `answered` with a `refused` latest answer; otherwise refuse `not_waiting` with nothing written. Then `run_served` with `ClientValues(via=Door.PAGE)` for `answer`. Returns what the operation does: `AnswerRecorded`, its `claim` always null, or `DismissResult`
  - Note: a question that is not on record is `not_waiting` too: the page's list cannot have shown it. `run_page_call` sends a write to `run_page_write`, so the routes have one call to make.
- [x] **14.3 The routes**: `hub/view_calls.py` and `cli/view_local.py` take a write the same way after the same checks (origin, `PAGE_CALLS`, cookie): the write opener, `CALL_ORDER`, `act_as_owner`, `run_page_write`. Reads are unchanged. `not_waiting` is sent only from `/view/`
  - Note: `cli/view_local.py` already passed the write opener to `view_handlers`, so only the shared handler changed. The busy message says to try again, not to reload, which would lose unsent text.
- [x] **14.4 Tests** (`tests/hub/test_view_calls.py`, `tests/hub/test_view_routes.py`)
  - [x] 380's walk of refused names: `needs_you`, `answer` and `dismiss` leave the refused set (Technical Requirement). A write with another site's `Origin`, with none, or with no cookie: refused, the store unchanged (Technical Requirement)
  - [x] An answer: recorded with the owner and `via` `page`; the reply names the machine and its last call; that machine's next tick claims the resume (Success Criterion, through the door)
  - [x] No `paused_at`: `malformed_call` (Test Case). A dismissed, run-gone, held, claimed or resumed question: `not_waiting`, nothing written; the same `answer` from a terminal: as today (Test Case). Two answers to one question: the second `not_waiting` (Test Case)
  - [x] A refused resume answered on the page: the entry goes, and returns with the new reason when refused again (Test Case). The run paused again since the page read it: the answer goes to the pause the page named and is `not_delivered` once the old question is judged (Test Case)
  - [x] Signed-in `/view/call/needs_you` equals `amoeba needs-you -j` (Success Criterion)
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)
  - Note: the writes' tests are in `tests/hub/test_view_writes.py` and `test_view_writes_refused.py` on `page_rig.py`, for size; the resume at the run's machine and the run paused again in `tests/hub/test_across_machines.py`; the comparison with `amoeba needs-you -j` in `tests/hub/test_view_joined.py`.

**Commit**: `feat: serve needs_you and the page's answer and dismiss`

## 15. `amoeba view` does its machine's work (D8; effort 2)

- [x] **15.1 `cli/view_local.py`**: while serving, one thread runs `run_after_step` every `notify_poll_seconds`, one at a time, on its own store and `LocalSteps`, logging what it cannot finish as the session's runner does. Ctrl-C stops the thread and the server; a started child keeps running. On a hub nothing changes
  - Note: the thread is `LocalWork` in `cli/view_work.py`, on a store it opens for each pass, as a session's worker thread does. `FailureLog` moved to `amoeba/failure_log.py`, so both log a run of one failure as one line. Ctrl-C waits for a pass that is running, which may hold a claim it has not started yet.
- [x] **15.2 Tests** (`tests/cli/test_view_cli.py`): with a fake spawner, an answer on the page leads to `resume-run` being spawned within two polls, and a due report to `report-machine` (Test Case); after SIGINT the process exits 0, no thread is left, and the spawned `resume-run` child (a `contained_popen` sleeper standing in for it) is still running and was sent no signal (Test Case); the test then ends it
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright)
  - Note: the tests are in `tests/cli/test_view_work.py`. In the SIGINT test the product itself starts the sleeper, detached, in place of the `amoeba` script, and the signal goes to the whole process group, as a terminal sends it.

**Commit**: `feat: run the after-step while amoeba view serves a machine with no hub`

## 16. The page: the list (UI Specifications; effort 3)

Read first: `ai-project-guide/project-guides/rules/react.md` and `typescript.md`; context7 for React and TanStack Query. Commands run in `page/`.

- [x] **16.1 Data and fixtures**: Zod schemas for `NeedsYouResult`, `AnswerRecorded` (`result`, and a null `claim`) and `DismissResult` in `page/src/data/`. `page/fixtures/full.json` gains an entry of every kind, a machine with `waiting_work`, a machine that never reported, and both writes' replies (recorded, `waiting_on_machine`, `not_delivered`, `not_waiting`); the fixture server answers `/view/call/answer` and `/view/call/dismiss` from them. `tests/test_page_fixtures.py` validates each into its Python model
  - Note: Each set of the fixtures has the three new routes, so `fixtures/*.json` stay one shape. A write is answered by its run id, and any other id is `not_waiting`. The bodies were dumped from the hub's own models and command builders.
- [x] **16.2 `page/src/needs-you/`**: `#/needs-you` added to 382's `ADDRESSES`, a header link; the list in the result's order, each entry stacked at a phone's width, commands wrapping, with `run_on`; the machines' `waiting_work` and report ages; reads every five seconds as the board does
  - Note: context7 was not connected in this session: the page uses only what 380 and 382 already use of React and TanStack Query, checked against the installed types.
- [x] **16.3 Tests** (Vitest, `fetch` stubbed): each kind from the fixture in order; no entries, naming a machine that never reported (Test Case); text with markup shown as text
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (`pnpm lint typecheck test build`, 184 tests)

**Commit**: `feat: show what needs the PM on the page`

## 16B. The page: answer and dismiss (UI Specifications; effort 3)

- [x] **16.4 `page/src/answer/`**: one component for answer and dismiss. Dismiss opens a required reason (two presses). Unsent text is kept in memory by run and pause; a new read neither clears it nor moves focus. The outcome stays until closed: the answer's number and `amoeba retract <n>`, or for a removed machine that it cannot be handed over. No reply in 15 seconds: says it may have been recorded, keeps the text, sends nothing again. Refused or signed out: says why, keeps the text. The entry gone while typing: says it no longer waits, keeps the text until closed. Used by each question and refused resume of 16.2
  - Note: The drafts are held above everything the address shows, so a form also survives a move to another part of the page, and one whose sign-in ended stays on the page and can send again once another window has signed the browser in.
  - Note: When an entry goes, its form stays where it stood in the list. A question's commands are closed under "From a terminal", since its form does the same; the other kinds show theirs.
- [x] **16.5 Session page**: 382's command under a waiting question becomes the same component
  - Note: 382's `answer-command.ts`, its cases and their Python test are removed with the command. An ended session has no checkout, so its page says that unsent text is on Needs you.
- [x] **16.6 Tests** (Vitest, `fetch` stubbed): every remaining Test Case of the page (15 s timeout with fake timers, refused, signed out, entry gone while typing, outcome kept, removed machine); dismiss needs a reason; the posted body names `paused_at`; the session page shows the form
  - [x] Success: checks pass
    - Verified 20261225: the close-out runs under 19.2 passed (`pnpm lint typecheck test build`, 184 tests)

**Commit**: `feat: answer and dismiss on the page`

## 17. Browser, load and live tests (Success Criteria, Technical Requirements; effort 4)

- [x] **17.1 `tests/browser/test_needs_you_page.py`** on `two_machine_hub`: an answer on the page to a question whose run is on the other machine, and that machine's next call claims and starts its resume; a `BLOCKED` run from a recorded listing and the captured run file shown with its text and `sq run --resume`; a write with another site's `Origin` refused; a dismissal with a reason, and the run not listed again; at 390 pixels wide in Chromium and WebKit, `scrollWidth` not over the viewport
- [x] **17.2 Load** (`tests/load/test_door_load.py`): each of 380's page readers also reads `needs_you` every second; two machines report with documents at `RUNS_DOCUMENT_MAX_BYTES`. The run keeps its `SESSION_LOAD_SECONDS` (20) on the real clock, shorter than any interval, so the test makes each report due again: every `REPORT_PERIOD_SECONDS` (5, a constant beside it) it moves that machine's `reported_at` and `report_claimed_at` back by the interval in the hub's store file. Each machine then claims through `claim_work` and sends `machine_report`, as `report-machine` would, and the test asserts at least three `stored` replies from each. Every tick within `MAX_TICK_SECONDS`, every gap within `MAX_GAP_SECONDS`, unchanged (Technical Requirement). CI gates it through the `Tests` step of `.github/workflows/ci.yml`, a bare `uv run pytest` that collects `tests/load`; `tests/test_ci_gates_load.py` pins that step
  - Note: every seeded answer is recorded as resumed in this case: a claim hands out waiting resumes first, and 500 of them left no room for the report
  - Note: the page readers' `needs_you` reads run on a thread of their own beside the list and session reads, with a floor of their own on how many were made
- [x] **17.3 Live** (`tests/live/pause/test_needs_you_live.py`, marked as the other live pause tests): a throwaway home with no hub and `machine_report_seconds` 180, `asks_unsettled_question.yaml` run with `--no-pause-hook`. Once it has paused the test starts `amoeba view --no-open` (`contained_popen`), whose after-step (15.1) is the only thing that claims the report; no other `amoeba` command runs while it waits. It reads the store file's `machine_runs` until the run is in it, for at most the interval plus the bound of 5.2 (356 seconds), then `amoeba needs-you -j` lists the run with its `handle-pause` command (Success Criterion); `handle-pause` moves it to a question; it ends by pruning its runs (`sq runs prune <id> --yes`, then `sq runs list --all` does not show them), stopping `amoeba view`, and removing its Context Forge project and its home, pass or fail
  - Note: a first report is claimed by the `amoeba add` that sets the home up, so the one that names the run is a full interval later: 183 seconds after the page opened on 20261225
- [x] Success: `uv run pytest tests/browser`, `uv run pytest tests/load` and the live test pass
  - Verified 20261225: `tests/browser` 28 passed, `tests/load` 28 passed, the live test 1 passed (the run listed 183 s after the page opened)
  - Note: the live test first failed when run beside the whole suite, then passed on a second run. The first report, claimed by `amoeba add`, already named the run, so the test sent Ctrl-C right behind the printed link, and `amoeba view` did not stop. Cause: until uvicorn takes over the signal, a `KeyboardInterrupt` raised in an import callback is discarded by Python (reproduced once in 560 tries within 30 ms of the link). `serve_loopback` has printed the link before serving since slice 380, so this slice did not add it; no code was changed at close-out

**Commit**: `test: drive needs-you in browsers, under load and live`

## 18. The documents (D9, Operator walkthrough; effort 1)

- [x] **18.1** `docs/hub-setup.md`: the upgrade order (hub first with `amoeba hub init`, then each machine, then restart its sessions), what happens between, and in "Go back a version" deleting `machine_report_seconds` and that answers given since the backup are lost
- [x] **18.2** `docs/squadron-hook.md`: a pause the hook missed is now found by the machine's report within `machine_report_seconds`, without `status`
- [x] **18.3** Confirm `docs/cli-contract.md`, `docs/mcp-server.md`, `docs/store-contract.md` and `docs/config-contract.md` hold what sections 1 to 14 added; `tests/test_contract_docs.py` passes
  - Note: two gaps found and filled in `docs/store-contract.md`: who writes and closes through a machine's own report
- [x] Success: Python checks pass
  - Verified 20261225: the close-out runs under 19.2 passed (Python suite, ruff, pyright), `tests/test_contract_docs.py` included

**Commit**: `docs: describe needs-you, the machine report and the upgrade order`

## 19. Walkthrough and final validation (effort 3)

- [x] **19.1 The design's Verification Walkthrough**, steps 1 to 8
  - [x] Run as written in a throwaway `AMOEBA_HOME`, never the live hub. The page is driven with a short Playwright script (`pnpm dev:fixtures` for step 1; `amoeba view --no-open` for steps 2 to 6). Put the real outputs in the design; write `not observed` for a step that could not be done
    - Verified 20261225: read, not run again: the design holds the outputs of steps 1 to 8
  - [x] When a step fails, still run those that do not depend on it, fix the cause and run it again
    - Verified 20261225: read: the design records no failed or `not observed` step
  - [x] Step 8 runs whatever happened before it, and prunes every run the walkthrough started (step 6's included, if it has its own id). Confirm `sq runs list --all` shows no run of the walkthrough, `cf project list` has no `needs-fixture`, no process of it is left (`ps`), and `~/.config/amoeba` and `~/.local/state/amoeba` were not changed
    - Verified 20261225: no run of it in `sq runs list --all`, no `needs-fixture` in `cf project list`, no process of it in `ps`; that the live config and store were unchanged is the walkthrough's own record
  - Note: `cf project rm` needs `--yes` without a terminal, and the outcome of a write shows in the entry's place, not above the list; both steps corrected in the design
- [x] **19.2 Final validation**
  - [x] `uv run ruff format --check`, `uv run ruff check`, `uv run pyright`, `uv run pytest` and `uv run pytest tests/browser` pass; in `page/`, `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build` pass
    - Verified 20261225 at `4724767e`: ruff and pyright clean; the Python suite in ten parts 8,042 passed and `tests/load` 28 passed; `tests/browser` 28 passed; the page's lint, typecheck, 184 tests and build passed
  - [x] `DOOR_VERSION` is 9 and `EXPECTED_SCHEMA_VERSION` 22. Confirm each Success Criterion and Test Case of the design has the test its section names, and that each passed
    - Verified 20261225: both constants read in the code; `task-checker` found a named test for each Success Criterion and Test Case
  - Note: `uv run pytest` ran as 12 shards and `tests/load` (8,070 passed on 20261225); `tests/browser` 28 passed, the page's tests 184

**Commit**: `docs: complete slice 383, needs you`
