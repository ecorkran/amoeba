---
docType: tasks
slice: what-amoeba-knows
project: amoeba
lld: user/slices/385-slice.what-amoeba-knows.md
dependencies:
- 380
- 382
- 383
- 384
projectState: Slices 260 to 271 merged to main. Slices 380 (browser door), 381 (session
  report), 382 (agents board), 383 (needs you) and 384 (activity) are designed and
  broken into tasks but not built; this slice starts after all five are merged. On
  main today the store is at schema 18 and `DOOR_VERSION` is 7; after 384 the store
  is at 23, the door version is 9, and `PAGE_CALLS`, `act_as_owner`, the machine report
  with its claim, and `page/` with its address list exist.
dateCreated: 20261221
dateUpdated: 20261226
status: complete
turns: 49
promptTokens: 3062208
cachedTokens: 2745614
cacheWriteTokens: 316562
completionTokens: 36559
durationSeconds: 283.7
costUsd: 3.813262
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 3.8132617
    completionTokens: 36559
---

# Tasks: what-amoeba-knows (slice 385)

## Context Summary

- Working on slice 385: the page's part "What Amoeba knows" shows programs, members, checkouts by machine, dependencies, standing answers, machines, and for each checkout the rules files Amoeba reads there. Each machine reports those files (path, size, last change, never the text) through 383's `amoeba report-machine`, in two new steps. `amoeba list rules` gives the same rows. Migration `024`; the door version stays 9.
- **Precondition.** Slices 380 to 384 are merged to `main`. Check with `git log main --oneline | grep -iE "complete slice 38(0|1|2|3|4)"` (five lines) and `ls src/amoeba/store/schema/023_*`. If any is missing, write `BLOCKED: slice 380, 381, 382, 383 or 384 is not merged` here and stop.
- The design (D1 to D7, API Contracts, Database / Storage Schema, UI Specifications, Test Cases, Verification Walkthrough, Operator walkthrough) is the reference; tasks point at it and do not repeat it.
- Branch `385-slice.what-amoeba-knows` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- Next planned slice: 386 (writing to a session; its migration follows `024`).

Code facts checked on 20261221 against `main` and the 380 to 384 task files. Source paths are under `src/amoeba/`. Names those slices create are marked (380) to (384); confirm each once they are merged, and where one differs, follow the code and note it under the task.

- `_result` (`upstream/git_read.py`) fills `stderr_head` with `output_head`, which takes stdout when there is any. The only reader of `stderr_head` is `GitReads.read` (`answering/source_reads.py`). `output_head` stays as it is for `cf` and `sq`, which print errors on stdout.
- `read_target(checkout, cf_project_id, run, timeout_seconds)` (`upstream/context_forge/target_read.py`) gives a branch or a `ReadFailure`. `read_committed_sources(repo, target, slice_ref, rules, max_chars, run, timeout_seconds)` gives `CommittedSources` (`commit`, `files`) or a `SourcesProblem` with a `detail` and no commit. Each `SourceFile` has `path`, `kind`, `date` (a `datetime` with an offset) and `text`. An answering run calls both in `_read_committed` (`operations/pause_context.py`) with `READ_TIMEOUT_SECONDS` (30).
- `run_cf` (`upstream/context_forge/cli_call.py`) passes `timeout=` to `run` and turns `subprocess.TimeoutExpired` and `OSError` into a detail that names the command. Its text gives the timeout it was called with, not one a wrapper lowered.
- `rules_choice(member_settings, config)` (`operations/member_answering.py`) gives a `RulesChoice` (`entries`, `optional`). A member that reads no rules is `RulesFrom.NAMED` with empty `rules_paths`; its read gives no files and no problem.
- `checkouts_on_machine`, `checkout_listing` (each checkout with its machine's name, first added first) are in `store/checkouts.py`; `checkouts.checkout_id` is `AUTOINCREMENT`. `members_of` gives active members only, and removing a member deletes its checkouts.
- `STORE_TABLES` and `COPY_RUNTIME_TABLES` are in `store/adoption.py`. `remove_machine` (`store/machines.py`) deletes each table that refers to the machine before its row, with SQL from `sql_machines.py`.
- `run_step` validates the request before its transaction and raises `StepDocumentError`, which the hub turns into `malformed_call` (`hub/call_work.py`). `StepDocumentError` is not in `OPERATIONAL_ERRORS` (`wiring.py`), so a command that runs steps locally must catch it by name. A `CallRefused` raised in a step is caught on the hub only.
- `test_no_step_request_model_has_a_date_or_time_field` (`tests/operations/test_step_machinery.py`) walks every step's request. `tests/test_import_boundaries.py` lists `HUB_SIDE_MODULES`, `CLIENT_PART_MODULES` and what a step may import (`answering.settings` and `upstream.bounded_text` are allowed). `tests/test_cf_ids_never_member_ids.py` scans `PAUSE_PATH` for a member id given to a `cf` reader.
- A `list` subject is registered in `ListSubject`, `SUBJECT_ALIASES`, `ALL_NOT_ACCEPTED`, `ListOutcome` and the `match` of `list_view` (`operations/list_view.py`), `_LIST_VIEWS` (`served.py`), `ServedResult` (`served_types.py`), `OperationResult` (`wiring_results.py`) and `render_result` (`cli/render/dispatch.py`). The CLI's choices and its `--all` refusal are built from the first three. `list_registry.py` is 306 lines.
- (383) `store/machine_runs.py`: `report_due`, `claim_report` (compare-and-set on `report_due`), `put_machine_runs` clears `report_claim_id`. `operations/steps/work.py`: `work_waiting` ends with `report_due`; `claim_work` hands out `ReportMachineItem`. `cli/report_machine_command.py`: claim id, `steps_for`, `gather_report_runs`, `MACHINE_REPORT`. `tests/operations/test_report_bound.py` works out 176 seconds. Constants `MACHINE_REPORT_SECONDS_MIN` and `_MAX`.
- (380, 384) `PAGE_CALLS` takes `list` for `machines`, `sessions` and `programs`, each with no other key; 384's test refuses `list programs` with `all`. Page reads run on a connection that cannot write. `Transaction.caller` gives the machine, the owner or none, and never raises.
- (382) `ADDRESSES` and `useAddress` in `page/src/address/`; the board's Machines section; the fixture server picks a reply by the posted `document`. (380) `StateMarker`, `ListRow`, `Section`, `Age` in `page/src/look/`.
- Test helpers: `tests/git_repo.py` (repos, dated commits), `tests/answering/rules_reads_support.py` (`build_repo`), `CountingRun` in `tests/answering/sources_repo.py`, `tests/cf_stub.py`, `two_machine_hub` in `tests/hub_fixture.py`.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass; for page tasks also `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build`, each its own command, in `page/`. At each `**Commit**:` marker the whole `uv run pytest` suite passes.
- **Existing tests.** Mechanical updates (a changed type, signature or field, a moved name, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins: D3 (a report is due for the rules too) and the design's UI Specifications and Technical Requirements (`list programs` with `all`; the names a sign-in is refused). Note each such test under its task. The tests named in the design's Technical Requirements are examples, not the whole list.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.
- **SQL** composes from module constants only; values bind with `?`.
- **No rules text** in a document, a log line, an error or a test's printed output but the fixture's own.
- **Processes and ports.** A test that starts a process uses `contained_popen` (`tests/process_containment.py`) and ends it, pass or fail. A test that serves binds port 0. Walkthroughs remove their homes, checkouts and Context Forge projects.
- New files stay under 300 lines and functions around 50.

---

## 1. A failed `git` quotes stderr only (D4; effort 1)

- [x] **1.1 `upstream/git_read.py`**: `_result` takes `stderr_head` from `completed.stderr`, cut to `OUTPUT_HEAD_CHARS`; the unused import goes
- [x] **1.2 Tests** (`tests/upstream/test_git_read.py`): a `run` that prints file text on stdout, an error on stderr and exits 128: `stderr_head` holds the error and none of the text; with nothing on stderr it is empty. Through `read_committed_sources` with the same `run` for `show`, the problem's detail holds none of the text
  - [x] Success: checks pass
    - Close-out: `ruff format --check`, `ruff check` and `pyright` are clean and the whole Python suite passes at 5b11d1d5 (results under 13.3)

**Commit**: `fix: quote only stderr when a git read fails`

## 2. Migration `024` and the store (D3, D5, Database / Storage Schema; effort 3)

- [x] **2.1 `tests/store/schema_23.py`**, modeled on 384's `schema_22.py`: stop at 23 with the same helper, then insert by plain SQL what `schema_22.py` inserts, a machine with a `report_claim_id` and a stored `machine_runs` row included
  - [x] Success: a short test asserts the stamp is 23 and `PRAGMA foreign_key_check` is empty

**Commit**: `test: add the schema-23 fixture`

- [x] **2.2 `store/schema/024_machine_rules.sql`**
  - [x] `ls src/amoeba/store/schema`: the last file is `023_*`. If `024` is taken, use the next number everywhere the design names it, and update the design
  - [x] The column `machines.rules_claim_id` and the table `machine_rules` as the design gives them, with the trigger `machine_rules_owner_required` written as `machine_runs`' is. `EXPECTED_SCHEMA_VERSION` 24
- [x] **2.3 Tests of the migration**
  - [x] `tests/store/test_migration_024.py`: the schema-23 store opens at 24 with every row of every table unchanged, `rules_claim_id` null everywhere, `foreign_key_check` empty (Technical Requirement); an insert with no owner aborts
  - [x] `tests/hub/test_schema_23_start.py`, modeled on 384's `test_schema_22_start.py`: a hub on a schema-23 store starts, with a backup for 23 under `pre-migration/`
- [x] **2.4 `store/machine_rules.py` and `store/sql_machine_rules.py`**, on the pattern of `machine_runs.py`
  - [x] `MachineRules` (frozen: `machine_id`, `machine`, `reported_at`, `document`); `put_machine_rules(transaction, document, now)` upserts the acting machine's row and clears its `rules_claim_id`; `all_machine_rules(transaction)`; `rules_claim_of(transaction, machine_id) -> str | None`
  - [x] `claim_report` (383, `store/machine_runs.py`) sets `rules_claim_id` to the same claim id in the same statement
  - [x] `remove_machine` deletes the machine's `machine_rules` row too, before the machine (it is referenced)
- [x] **2.5 Tests of the store**
  - [x] `tests/store/test_machine_rules.py`: `claim_report` sets both claim ids; one row a machine, replaced by each put; the put clears only the acting machine's `rules_claim_id` and leaves `report_claim_id`; `put_machine_runs` leaves `rules_claim_id`
  - [x] `amoeba hub rm`: the machine's checkouts and its report are gone (Test Case; `tests/hub/test_rm_machine_work.py`)
    - The report is asserted there; the checkouts by the existing `test_rm_machine_deletes_its_checkouts_keeps_the_members_and_marks_one_with_none` (`tests/hub/test_admin.py`). Both pass
- [x] **2.6 Table lists** (`store/adoption.py`): `machine_rules` is `HUB_EMPTIED` in `STORE_TABLES` and is in `COPY_RUNTIME_TABLES` (D5). The module's comments that name the tables of each kind follow
- [x] **2.7 Tests of the table lists**: `hub empty` empties `machine_rules` and keeps `machine_runs` (`tests/hub/test_hub_empty.py`); an adoption does not carry the laptop's row (`tests/hub/test_adopt.py`)
- [x] **2.8 Pins**: the table and columns in the tests the design's Technical Requirements name, with the reasons given there (`presence`; `machines.rules_claim_id` is `ownership`), a row in `tests/store/seed_all.py`, and `COPY_RUNTIME_TABLES`' copies in `tests/laptop_home.py`, `tests/hub/test_adopt.py` and `tests/hub/test_adoption_load.py`
- [x] **2.9 The contracts**
  - [x] `docs/store-contract.md`: the table's section, the column, both under their reasons, `024` in the migration list and 24 as the highest, and the writers' table (`hub rm`, the adoption's load, `hub empty`)
  - [x] `docs/cli-contract.md`, `amoeba adopt`: `machine_rules` joins the laptop's tables that are not carried
  - [x] Success: checks pass
    - Close-out: `ruff format --check`, `ruff check` and `pyright` are clean and the whole Python suite passes at 5b11d1d5 (results under 13.3)

**Commit**: `feat: add migration 024 for each machine's rules report`

## 3. The document (D4, D5, API Contracts; effort 2)

Sections 3 to 5 commit together at section 5's marker.

- [x] **3.1 `operations/rules_document.py`**: plain data, importing nothing from `upstream` (add it to `HUB_SIDE_MODULES`)
  - [x] Closed, frozen models: `RulesFile` (`path`, `chars`, `changed_at`), `CheckoutRules` (`checkout_id`, `target`, `commit`, `files`, `problem`) and `RulesDocument` (`checkouts`); and `RulesCheckout`, one row of what a machine is asked to read (`checkout_id`, `path`, `cf_project_id`, `entries`, `optional`). `changed_at` is a `str` that a validator accepts only as an ISO time with an offset. A `problem` means no `commit` and no files; without one, `target` and `commit` are set
  - [x] `RULES_DOCUMENT_MAX_BYTES` (512 KiB). `RulesDocument` refuses to validate when its JSON is longer, so the step's request and the read of a stored one share the one check
  - [x] `build_rules_document(checkouts, max_bytes=RULES_DOCUMENT_MAX_BYTES)`: first keeps room for every checkout with the too-large reason, then in order gives each its files or reason while they fit. One that does not fit has no files and that reason, and a later, smaller one may still fit
  - [x] `parse_stored_rules(text) -> RulesDocument | str`: the document, or why it cannot be read, naming fields and never a value (as `parse_runs` does)
- [x] **3.2 Tests** (`tests/operations/test_rules_document.py`)
  - [x] A `changed_at` with no offset and one that is no time are refused; so are an unknown field, a `problem` with files, and a document one byte over the limit
  - [x] Three checkouts where the second is too large: the first and third have their files, the second the reason, and the result is under the limit
  - [x] A stored text that is not JSON, or not of the shape: the reason
  - [x] Success: checks pass
    - Close-out: `ruff format --check`, `ruff check` and `pyright` are clean and the whole Python suite passes at 5b11d1d5 (results under 13.3)

## 4. The gather (D2; effort 3)

- [x] **4.1 `operations/rules_gather.py`**: `gather_rules(checkouts, passages_max_chars, run, monotonic) -> RulesDocument`, where `checkouts` are `RulesCheckout` rows (3.1). Client part only: add it to `CLIENT_PART_MODULES`, and to `PAUSE_PATH` in `tests/test_cf_ids_never_member_ids.py`
  - [x] For each checkout in turn: `read_target`, then `read_committed_sources` with no slice, the row's `RulesChoice`, `passages_max_chars` and `READ_TIMEOUT_SECONDS` (from `pause_context.py`). Each `SourceFile` becomes its path, `len(text)` and `date.isoformat()`, in the order read
  - [x] `RULES_READ_SECONDS` (60), one named constant for all checkouts together. The `run` given to both functions wraps the real one: it lowers `timeout` to what is left, and raises `subprocess.TimeoutExpired` at once when nothing is. Neither function's signature changes
  - [x] When the time has run out, the checkout being read has the reason "the 60 seconds for all checkouts ran out" (from the constant) with the failing call's detail after it, and each later one "not read: ..." with no call made
  - [x] A reason is cut with `cut_to_bound`. The result is made by `build_rules_document` (3.1), never by `RulesDocument` directly, so it is always within the limit
- [x] **4.2 Tests against an answering run** (`tests/operations/test_rules_gather.py`): on one fixture repo with imports, a wildcard entry, a plan and a concept file, the gathered paths, branch and commit equal the rule files of `read_committed_sources` called as `_read_committed` calls it, with a slice, the plan and concept files left out (Success Criterion)
- [x] **4.3 Tests of the files** (same file; real `git`, `cf` faked through `run`)
  - [x] A file that imports a second, which imports a third: all three, in the order read. A file an entry names and another imports: once. A wildcard: each match. `AGENTS.md` repeating `CLAUDE.md`: both, each with the `chars` of its whole text (Test Cases)
  - [x] An edit not committed, and one on another branch: size and date do not change. An integration branch `dev/erik`: the files there, and its name (Test Cases)
- [x] **4.4 Tests of the reasons** (`tests/operations/test_rules_gather_problems.py`)
  - [x] A named file whose import is missing: the reason names the import and the file. Longer than `passages_max_chars`: an answering run's reason, with the limit. Neither default file there: the entries tried (Test Cases)
  - [x] A directory that is gone: its reason, and the other checkouts are listed. No commit, and no target branch: their reasons (Test Cases)
  - [x] A `cf` and a `git` that hang, with a fake clock: the reading ends at the 60 seconds, the one being read names the call, those after it say they were not read, and no call starts later (Test Case, first half)
  - [x] Success: checks pass
    - Close-out: `ruff format --check`, `ruff check` and `pyright` are clean and the whole Python suite passes at 5b11d1d5 (results under 13.3)

## 5. The two steps (D3, D7, API Contracts; effort 3)

- [x] **5.1 The step `rules_to_read`**, registered in `steps/models.py`, `steps/dispatch.py` and `STEP_CALLS`
  - [x] `operations/steps/models_rules.py`: `RulesToReadRequest` (empty), its reply (`passages_max_chars`, `checkouts` of `RulesCheckout`), and `RULES_TO_READ` (`writes=False`, `keeps_result=False`, `needs_config=True`)
  - [x] `operations/steps/rules.py`: the acting machine's checkouts, each with `rules_choice` of its member, and the config's `passages_max_chars`
- [x] **5.2 Tests of it** (`tests/operations/test_rules_steps.py`): a member on the default entries follows a changed `default_rules_paths` (Test Case); one with its own entries has those, not optional; one that reads none has no entries. A removed member's checkouts and another machine's are not in the reply (Test Case)
- [x] **5.3 The step `machine_rules`**, in the same modules and registered the same way, but not in `WRITING_STEPS`
  - [x] `MachineRulesRequest` (`claim_id`, `checkouts`), which validates through `RulesDocument`; `MachineRulesReply` (`stored` or `superseded`); `MACHINE_RULES` (`writes=True`, `keeps_result=False`, `needs_config=False`)
  - [x] When the claim id is not `rules_claim_of` the acting machine, `superseded` and nothing written; otherwise `put_machine_rules` with the document's JSON, `stored`
- [x] **5.4 Tests of it** (`tests/operations/test_rules_steps.py`)
  - [x] With claims made by `claim_report`, an interval apart. The current claim id: stored, the claim cleared. A repeat, and an older claim id after a newer claim or a newer report: `superseded`, the stored row unchanged (Test Case)
  - [x] Through the in-process hub: a document over the limit, and one with a `changed_at` that has no offset, are `malformed_call` and the last report stays (Test Case, hub half). A document with no checkouts is stored (Test Case)
  - [x] `gather_rules` over two checkouts, the first with more files than fit (a faked `run` lists them, with long names), sent through the step: `stored`, the first with the too-large reason and the second with its files
- [x] **5.5 Pins**: the step count in `tests/wire/test_protocol.py`; `tests/load/test_door_steps_load.py` times both steps, `machine_rules` with a document at the size limit
  - [x] Success: checks pass
    - Close-out: `ruff format --check`, `ruff check` and `pyright` are clean and the whole Python suite passes at 5b11d1d5 (results under 13.3)

**Commit**: `feat: add the rules report's document, gather and steps`

## 6. Due, claimed and sent (D3; effort 3)

- [x] **6.1 Store and work**: `report_due` (383, `store/machine_runs.py`) is also true when the newer of `machine_rules.reported_at` and `machines.report_claimed_at` is `seconds` old, or both are null; still one read by key. `claim_report`, `claim_work`, `ReportMachineItem` and `work_start.py` do not change
- [x] **6.2 Rigs**: every rig that stores fresh runs so that no report is due (`tests/operations/work_support.py`, `tests/hub/test_session_calls.py`, and any CLI rig 383 changed for it) stores fresh rules too, through one shared helper
  - Note: 383's rigs hold the report off with a claim in the year 9999, which holds off both parts, so they did not change. The helper is `store_whole_report` in `tests/report_hold.py`. In `test_report_claim.py` three tests that stored runs only now store both parts (D3): `test_a_stored_report_is_due_again_one_interval_later`, `test_the_newer_of_the_report_and_the_claim_counts` and `test_another_machines_report_does_not_count`. `tests/load/machine_reports.py` moves the rules' time back with the runs'
- [x] **6.3 Tests of the due time** (`tests/operations/test_work_waiting.py`, `test_claim_work.py`)
  - [x] Runs stored within the interval and rules an interval old: due. Both fresh, or claimed within the interval: not due
  - [x] `status` stores the runs every half interval: the report is due again once an interval, for the rules (Success Criterion). Runs stored after the claim leave `rules_claim_id`, so the rules sent under it are stored (Test Case)
  - [x] An interval after a claim whose child sent nothing: due again
- [x] **6.4 `cli/report_machine_command.py`**
  - [x] The runs stay as 383 has them. Beside them a second thread opens its own `steps_for` with its own `LastReply`, runs `RULES_TO_READ`, `gather_rules`, then `MACHINE_RULES`. The command waits for both
  - [x] Each part's failure (`OPERATIONAL_ERRORS`, and `StepDocumentError`, the local form of `malformed_call`) is caught in that part and is one line on stderr naming it. Neither stops the other. Exit 0 when both parts ended `stored` or `superseded`, and `EXIT_ERROR` (3) when either failed this way
  - [x] Nothing else is caught, so there is no `except Exception`. The rules thread's result is taken in a `finally` after the runs, so an unexpected exception of either part leaves the command only when both have ended, and one from each is chained. Python then prints the traceback to stderr and exits 1, which no other outcome of this command gives
- [x] **6.5 Tests** (`tests/cli/test_report_machine.py`, on the two-machine fixture and on a machine with no hub)
  - Note: they are in `tests/cli/test_report_machine_rules.py`, with the machine in `report_rules_support.py`, to keep both files short. A hub that is down now gives one line for each part. A refused `changed_at` was quoted in the refusal; the document's error no longer quotes it
  - [x] Both parts stored, on each. The runs `superseded`, and `sq` missing: the rules are still sent. A `cf` that hangs past the limit (shortened in the test): the report is still sent (Test Cases)
  - [x] The hub stops answering before `machine_rules`: the last report stays, the failure is on stderr, and a report is due one interval after the claim. A hub that refuses `rules_to_read` as `not_served`: the runs are stored and the refusal is on stderr (Test Cases)
  - [x] A document the step refuses, sent by a stubbed gather: the refusal is on stderr with a hub and without one, and the last report stays (Test Case, command half)
  - [x] A gather of the rules that raises an unexpected error: the runs are stored, the traceback is on stderr and the exit code is 1; an operational failure exits 3
  - [x] `tests/operations/test_report_bound.py`: the rules part is `CALL_BOUND_SECONDS`, `RULES_READ_SECONDS` and `CALL_BOUND_SECONDS`, 146 seconds, below 383's figure for the runs and below `MACHINE_REPORT_SECONDS_MIN`
- [x] **6.6 No text leaves** (`tests/cli/test_report_machine_no_text.py`; Technical Requirement): a marker string in a rules file, in an imported one, in one whose `git show` fails after printing part of it, and in the line around a missing import. After a report through the door, the marker is in no request body (recorded at the client), no row of any table of the hub's store, and no file the command wrote; the missing import's own word is the only part of a file in the document
- [x] **6.7** `docs/cli-contract.md`, `report-machine`: the second part, what it sends, the 60 seconds, the size limit, when it is due, and its exit codes
  - [x] Success: checks pass
    - Close-out: `ruff format --check`, `ruff check` and `pyright` are clean and the whole Python suite passes at 5b11d1d5 (results under 13.3)

**Commit**: `feat: report the rules files each machine reads`

## 7. `amoeba list rules` (D1, API Contracts; effort 3)

- [x] **7.1 Shared order**: the loop in `members_view` (`operations/list_registry.py`) that gives each active member once, in program then id order, becomes one public function on a transaction, which `members_view` and 7.2 call. The tests of `list members` pass unchanged
- [x] **7.2 `operations/list_rules.py`**: `RulesState` (the five states, in the design's order), `RulesRow` with every key of API Contracts, `RulesView`, and `rules_view(store, *, program)`, in one `store.read()`
  - [x] Rows follow `checkout_listing`; a member with no checkout has one row. Each checkout is looked up by its id in its own machine's report only
  - [x] The state is the first that fits, in one function. An entry with neither files nor a reason, for a member that reads rules now, is `not_reported`. A stored report that cannot be read is the `problem` of each checkout on that machine, with its `reported_at`
- [x] **7.3 Tests of the rows** (`tests/operations/test_list_rules.py`, reports stored as documents, asserted on `rules_view`)
  - [x] One test for each state. `no_rules` before the first report; the same member given rules after a report: `not_reported` (Test Case)
  - [x] A checkout added after the report: `not_reported`; one removed: its row goes. A report naming another machine's checkout: that row never shows it. A stored report that cannot be read: its reason on each checkout there, the other machine's rows whole. A removed member: no rows (Test Cases)
  - [x] A member in two programs: once, and once when `program` is given
  - [x] A member's rules changed with `add`: `list members` has the new entries at once, `list rules` the old files until the next report (Test Case)
- [x] **7.4 `cli/render/rules.py`**: one table, one line for each file, the member and machine on the first only, the file last and never cut; the design's words in place of the files for every other state. Under it, that these are the committed files on the branch work merges into, and how old each machine's report is, or that it has sent none. `No members.` when there are no rows
- [x] **7.5 Tests of the text** (`tests/cli/render/test_rules.py`): a line for every state (Success Criterion); a path holding control characters is printed as the other tables print one
- [x] **7.6 Registration**
  - [x] `operations/list_view.py`: `ListSubject.RULES`, the alias `rule` in `SUBJECT_ALIASES`, `ALL_NOT_ACCEPTED` (not `PROGRAM_NOT_ACCEPTED`), `RulesView` in `ListOutcome`, and an arm in the `match` of `list_view`
  - [x] `_LIST_VIEWS` (`operations/served.py`), without which `list rules` on a joined machine is a `KeyError`; `ServedResult` (`operations/served_types.py`); `OperationResult` (`wiring_results.py`); an arm in `render_result` (`cli/render/dispatch.py`)
  - [x] The `list` tool's description in `mcp/tools.py` if it names the subjects
  - Note: an older hub's refusal of `list rules` gets the line that names the hub, as 380 gave `list sessions` (`_list_rejection`)
- [x] **7.7 Tests of the subject** (`tests/cli/test_list_rules_cli.py`): `amoeba list rules -j` from `beta` equals the in-process result; `list rule` is the same; `--all` exits 2, and `all` in a document is `malformed`; an unknown program is `unknown_program` (Test Cases)
  - [x] Pins: `tests/operations/test_list_view.py` (the alias), and any test that walks the subjects. 380's walk still refuses `rules` on the page
- [x] **7.8 The contracts**
  - [x] `docs/cli-contract.md`, `list`: the subject, its keys, its states in order, its text, and `rules` among those `--all` is refused for; `docs/mcp-server.md`, the `list` row. `tests/test_contract_docs.py`: every `RulesState` and every field of `RulesRow` is named there
  - [x] Success: checks pass
    - Close-out: `ruff format --check`, `ruff check` and `pyright` are clean and the whole Python suite passes at 5b11d1d5 (results under 13.3)

**Commit**: `feat: add amoeba list rules`

## 8. `list members` for the owner (D6; effort 1)

- [x] **8.1 `_member_row`** (`operations/list_registry.py`) asks `transaction.caller`: for an `ActingOwner`, `path` null, `in_context_forge` false, `wake_command` null and every `checkouts[].wake_command` null, with `wake_command_of` and `first_checkout_on` not called. A machine's row is today's; with no caller it still raises
- [x] **8.2 Tests** (`tests/operations/test_list_members.py`): the owner, for a member with a wake command on two machines: null in every place, and neither command anywhere in the document (Test Case); a machine: as before; no caller: `NoActingMachineError`
  - [x] `docs/cli-contract.md`, `members`: what those fields are for a browser sign-in
  - [x] Success: checks pass
    - Close-out: `ruff format --check`, `ruff check` and `pyright` are clean and the whole Python suite passes at 5b11d1d5 (results under 13.3)

**Commit**: `feat: list the members for the owner without wake commands`

## 9. The page calls (UI Specifications; effort 1)

- [x] **9.1 `operations/page_calls.py`**: `list` also for `members`, `standing` and `rules` and their aliases, with no other key; for `programs`, `all` true is now also accepted (the page shows programs with no members). Every other key stays refused
- [x] **9.2 Tests** (`tests/hub/test_view_calls.py`, `tests/hub/test_view_routes.py`)
  - [x] 380's walk: the three subjects leave the refused set; `dependencies` stays in it. 384's case of `list programs` with `all` as refused is reversed (UI Specifications; note it); with `program` it is still refused, as is `standing` with `all`
    - Done in `tests/hub/test_view_activity.py`, where 384's case is. The new reads beside the CLI are in `tests/hub/test_view_known.py`, and what it shares with 380's joined-machine tests moved to `tests/hub/view_joined_support.py`
  - [x] Signed in, `/view/call/list` for `rules` gives the document of `amoeba list rules -j` (Success Criterion), and all five reads run on the connection that cannot write (Technical Requirement)
  - [x] A standing answer given, then withdrawn, in the CLI: in the next read, then out of it (Success Criterion)
  - [x] `list members` through the page holds neither wake command of 8.2
  - [x] Success: checks pass
    - Close-out: `ruff format --check`, `ruff check` and `pyright` are clean and the whole Python suite passes at 5b11d1d5 (results under 13.3)

**Commit**: `feat: serve the registered lists and the rules to the page`

## 10. The page: data and grouping (UI Specifications; effort 2)

Read first: `project-documents/ai-project-guide/project-guides/rules/react.md` and `typescript.md`; context7 for React and TanStack Query. Commands run in `page/`.

- [x] **10.1 Data and fixtures**: Zod schemas for `MembersView`, `StandingView` and `RulesView` in `page/src/data/` (`ProgramsView` and `MachinesView` are there). `page/fixtures/full.json` gains the replies of `list` for `programs` with `all`, `members`, `standing` and `rules`: a program with no members, a member in two programs with a dependency in one, a row of every `state`, checkouts on two machines, and a machine that is behind. `empty.json` gains the same reads with nothing registered. `tests/test_page_fixtures.py` validates each into its Python model and asserts that `full` has every `RulesState`
  - Every fixture set has the four new keys, because one schema reads them all; `programs` with `all` is `allPrograms`, beside the `programs` of 384's menus. `list rules` is a union by `state`, so each state has only what it can have
- [x] **10.2 `page/src/known/group.ts`**: a pure function from the five replies to programs, their members, and under each member its dependencies in that program and its rows of `list rules`, by member id. A member in a program that a later read no longer has, or the reverse, is left out until the next read
  - It takes four of the five replies: the standing answers belong to no member here and need no grouping. The same holds for a member `list rules` has no row of yet
- [x] **10.3 Tests** (Vitest): a member in two programs is under both, each with only that program's dependencies; a program with no members is kept; replies that do not agree
  - [x] Success: checks pass
    - Close-out: `ruff format --check`, `ruff check` and `pyright` are clean and the whole Python suite passes at 5b11d1d5 (results under 13.3); in `page/`, lint, typecheck, 295 tests and build pass

**Commit**: `feat: add the setup reads and their fixtures to the page`

## 11. The page: the part (UI Specifications; effort 3)

- [x] **11.1 `page/src/known/`**: `#/known` in `ADDRESSES` and a header link "What Amoeba knows"
  - [x] As the design's sketch: each program with its concept; each member with its dependencies and checkouts; each checkout with its machine, path, branch, short commit, the report's age and its files, folded with their number on the closed line; the standing answers whole; the board's Machines section, used again, not copied
  - [x] Every state but `listed` is a word beside a sign, and so is `behind`. A reason is never folded away. The words beside `no_checkout`, `not_reported`, `unreadable` and an empty registry are the design's
  - [x] It says that the files are the committed ones on the branch named. It asks for the five reads every five seconds while it is on screen, as the other parts do, and stacks at a phone's width
- [x] **11.2 Tests** (Vitest, `fetch` stubbed, fake timers)
  - [x] Each `state` and `behind` from the fixture by its word (Success Criterion); a reason shows while the files are folded; nothing registered names `amoeba add`
  - [x] No read of this part while another is on screen. One of the five refused: the part shows the hub's error as the other parts do
  - [x] A path, a reason and a standing answer holding markup: shown as text (Test Case). No wake command or wake word is on the part
  - [x] Success: checks pass
    - Close-out: `ruff format --check`, `ruff check` and `pyright` are clean and the whole Python suite passes at 5b11d1d5 (results under 13.3); in `page/`, lint, typecheck, 295 tests and build pass

**Commit**: `feat: show what Amoeba knows on the page`

## 12. Browser test and the load case (Success Criteria, Technical Requirements; effort 3)

- [x] **12.1 `tests/browser/test_known_page.py`** on `two_machine_hub`, the rules reported by running `report-machine` on each machine after `claim_work`: two programs that share a member, with checkouts on both machines (Success Criterion): the shared member under both, each checkout under its machine, each dependency under its own program; a member with no checkout, one whose named rules file is missing, and a machine that is behind, each marked with its word; at 390 pixels wide in Chromium and WebKit, `scrollWidth` not over the viewport
- [x] **12.2 Load** (`tests/load/test_door_load.py`): 384's case, with two page readers on this part, each making its five reads as often as a page does (a page reads only the part on screen; more overran CI's machines, #59), and two machines' rules reports stored at `RULES_DOCUMENT_MAX_BYTES`. Every tick within `MAX_TICK_SECONDS`, every gap within `MAX_GAP_SECONDS`, both unchanged; every page read answers (Technical Requirement). CI gates it through the `Tests` step of `.github/workflows/ci.yml`, which `tests/test_ci_gates_load.py` pins

  When a bound does not hold, time the parts of `list rules` on this store (the read, the parse, the rows) and lower the cost there. The size limit and the two bounds do not change. When a bound still does not hold after that, only a change of behavior is left, which is not this task's to make: write the timings and a `BLOCKED:` line here, leave 12.2 unchecked and stop.

  Every bound held: slowest tick 0.50 s, longest gap 2.49 s, slowest of the five reads 0.13 s. `list rules` was not changed.
- [x] Success: `uv run pytest tests/browser` and `uv run pytest tests/load` pass
  - Close-out: `tests/browser` 39 passed; `tests/load`, run alone, 28 passed, with 12.2's case at slowest tick 0.49 s, longest gap 2.48 s, slowest of the five reads 0.15 s

**Commit**: `test: drive what Amoeba knows in browsers and under load`

## 13. Walkthrough and final validation (effort 3)

- [x] **13.1 `docs/hub-setup.md`**: the hub is upgraded first; a machine upgraded before it reports its runs but no rules, with the refusal in `<logs>/report-machine/`; no config key and no hook changes
- [x] **13.2 The design's Verification Walkthrough**, steps 1 to 7
  - [x] Run in a throwaway `AMOEBA_HOME`, never the live hub. The pages of steps 1 to 4 are read with a short Playwright script (`amoeba view --no-open` in step 2, kept running through step 5). Put the real outputs in the design; write `not observed` for a step that could not be done
  - [x] When a step fails, still run those that do not depend on it, fix the cause and run it again
  - [x] Step 7 runs whatever happened before it. Confirm `cf project list` has no `known-lib` or `known-app`, and no process of the walkthrough is left (`ps`). The walkthrough starts no `sq` run
  - Every step was observed; the outputs are in the design. The first run ended early on a fault of the reading script, was cleaned up, and steps 2 to 5 and 7 were run again from the start
  - Close-out: read the outputs in the design, all seven steps have one and none says `not observed`; `cf project list` has no `known-lib` or `known-app`, and `ps` shows no process of the walkthrough. The walkthrough was not run again
- [x] **13.3 Final validation**
  - [x] `uv run ruff format --check`, `uv run ruff check`, `uv run pyright`, `uv run pytest` (which includes `tests/load`) and `uv run pytest tests/browser` pass; in `page/`, `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build` pass
  - [x] `DOOR_VERSION` is 9 and `EXPECTED_SCHEMA_VERSION` 24, and the documents of `list`'s other subjects are unchanged for a machine (Technical Requirement). Confirm each Success Criterion and Test Case of the design has the test its section names, and that each passed
  - `uv run pytest` was run as its parts, twelve processes side by side and then `tests/load`: all passed
  - Close-out at 5b11d1d5: 8714 tests in twelve groups, 39 in `tests/browser`, 28 in `tests/load`, all passed; the four `pnpm` commands exit 0; `DOOR_VERSION` 9, `EXPECTED_SCHEMA_VERSION` 24. Ten tests of `test_tick_member.py` first had setup errors (`fixture 'store_path' not found`) in a group that interleaved directories; the same group in directory order gave 706 passed

**Commit**: `docs: complete slice 385, what Amoeba knows`
