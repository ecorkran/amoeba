---
docType: tasks
slice: carry-on
project: amoeba
lld: user/slices/325-slice.carry-on.md
dependencies:
- 320
- 321
- 323
- 324
- 383
- 386
projectState: Slices 320 to 324, 383 and 386 are merged and released in 0.10.0. The
  checkout has schema 30 and door version 14. No code of this slice exists.
dateCreated: 20261231
dateUpdated: 20261231
status: in_progress
turns: 35
promptTokens: 6112614
cachedTokens: 5876434
cacheWriteTokens: 236148
completionTokens: 41683
durationSeconds: 339.9
costUsd: 3.898259
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 3.8982588000000002
    completionTokens: 41683
---

# Tasks: carry-on (slice 325)

## Context Summary

- Working on slice 325: the PM names an initiative once, and the session he told goes through its plan. At each end of its turn, code reads the plan, claims the next step on the hub and tells the session to start Squadron's pipeline for it. It stops where he said and wherever a step went wrong, with one question in "Needs you". Migration `031`, door version 15, no new config key, no new package.
- The design (D1 to D10, State Management, API Contracts, Database / Storage Schema, UI Specifications, Test Cases, Verification Walkthrough) is the reference. Tasks point at it and do not repeat it. "Row N" is a row of D5's table. "Test Case" is a line of its Test Cases section, here in short form.
- Branch `325-slice.carry-on` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- Next slice: 326 (carrying on without a session), which takes over the carrier and adds a finished run as a trigger.

Decided in this breakdown, and written into the design:

- `carry_on` runs on the machine and calls the hub's steps, as `handle_pause` does. It is an `OperationName` with a command and a tool, and is not in `SERVED`. `carry_stop` is a served operation.
- The store may not import `operations`. So the two questions that the sweep asks are worded in the store, and what the sweep needs of the config is one value, `SweepTimes`.
- `mandates` has `hold_run`, the run that a hold is about, so that "Needs you" can leave that paused run out.
- Whether he wrote after the look: the hook reads the transcript once more, and the hub compares the number of his newest record from the page.
- What needs no model is refused before one is asked, and the same `carry_on` again is `unchanged` with no second reading.
- A reading of his words that still runs when the judge has decided is stopped.
- `list mandates` says when `stand_in_decides` is off.

Code facts, checked on 20261231. Source paths are under `src/amoeba/`.

- A refused gate (`cf build --phase N --instruction N --slice STEM --json`) exits 1 with its JSON on **stderr**, after the line `Building context for …`. A pass exits 0. A slice with no design gives the same `REVIEW_GATE_BLOCKED`.
- `sweep_cases` in `store/case_ends.py` takes the staleness seconds. It is called by `store/message_sweep.py`, `operations/steps/cases.py`, `operations/steps/said.py`, `operations/answer_case.py` and `operations/write_to_session.py`. `sweep` and `sweep_due` in `store/message_sweep.py` are called by seven modules of `operations`.
- `standing()` in `operations/turn_decisions.py` gives `OTHER_HOOK` for a turn that a hook sent back when it finds no decision of Amoeba's in it.
- `call_claude` in `operations/claude_call.py` uses `subprocess.run`: nothing can stop a call before its time is up.
- `run_stand_in` in `cli/stand_in_command.py` reports the turn's end in a `finally`, before it prints. `judge` returns `None` for a turn with nothing to judge, for one that declined, and for a case left to him.
- `CASE_COLUMNS` in `store/sql_cases.py` is read by position in `case_from_row`. `INSERT_CASE` writes no `needs`, `question` or `recommendation`, and `_insert` takes the machine of the caller.
- `_dealt_with` in `operations/needs_you_cases.py` and `CLOSED_WORDS` in `operations/answer_case.py` name every `CaseClosedReason`.
- `SELECT_ANSWER_BEFORE` in `store/sql_said.py` and `SELECT_MEASURE` in `store/case_measure.py` count every case, whatever its entry point.
- `refs_args` in `upstream/git_read.py` can already list the branches under a prefix, all of them or only those merged into a commit.
- `tests/test_page_vocabulary.py`, `tests/test_page_fixtures.py`, `tests/test_contract_docs.py`, `tests/store/test_vocabulary_pinning.py` and `tests/store/test_schema_holds_no_mirrored_state.py` hold the page, its fixtures, the contracts and the `CHECK` lists to the hub's enums, fields and columns. So each of those changes in one commit with its page part and document.
- `tests/test_import_boundaries.py` refuses a direct import of what runs `cf`, `sq` or `git` in a step (`RUNS_EXTERNAL_TOOLS`), and a listed module of the client part that the hub or `served` reaches through any import (`CLIENT_PART_MODULES`). A new module is held only once it is in that list (3.5, 5.3). `upstream/squadron/checkpoint_kind.py` is plain values and is allowed.
- No default test runs the real `sq`, `cf` or `claude`. The stubs are `tests/cf_stub.py` with `cf_stub_gates.py`, `tests/fake_sq.py`, `tests/sq_stub.py` and `tests/looking_claude.py`.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass; for a change under `page/` also `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build` there. At each `**Commit**:` marker the whole suite passes: `uv run python scripts/run_tests.py all`.
- **Existing tests.** Mechanical updates (a changed signature, type or field, a moved name, a pinned set, count, version or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins, and each such test is noted under the task. Known example: `test_every_operation_but_handle_pause_is_served` in `tests/hub/test_nothing_unserved.py`, which gains `carry_on` (Component Structure).
- **A session with no mandate** behaves as before: the tests of its decisions, cases and answers pass with nothing but mechanical updates.
- **A result that gains a key** has its bodies in `page/fixtures/*.json`, its contract document and, when the page reads the key, its Zod schema changed in the same commit.
- **Private text.** Fixtures are invented. No error, log line or refused request holds his words, a case's text or a model's reply. The one exception is D2's: the result `not_what_was_said` quotes his own words to whoever made the call. No log has them. Of the real replay set only ids, counts, costs and times go into a test, a note, a commit message or this file.
- **No test calls a model or the network** outside `tests/live`. A process is started with `contained_popen` or a bounded `subprocess.run`, and ends with its test, pass or fail. What a test makes outside its own directory (a Squadron run, a Context Forge project) is removed when it ends.
- **Text from outside** is shown in the CLI through the helpers of `cli/render/text.py`, and on the page as text.
- **SQL** composes from module constants only; values bind with `?`.
- **Long commands** (the whole suite, `replay run`): if the step refuses a background shell, run them in parts under the shell's limit.
- New files stay under 300 lines and functions around 50.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.

---

## 1. The schema (Database / Storage Schema; effort 4)

- [x] **1.1 Fixture first**: `tests/store/schema_30.py`, a store at 30 with a case in each state, one closed each way there is, one with look-ups and orders, a notice and a `user` message with a `case_id`, and a highest case that was deleted, so that `sqlite_sequence` is above the last row. `tests/store/test_schema_30_fixture.py` says what it is, as `test_schema_29_fixture.py` does

**Commit**: `test: add a store at schema 30`

- [x] **1.2 The vocabularies**
  - [x] New `store/mandate_values.py`: `WorkOrder`, `StepPhase` (in the order of work), `MandateState`, `HoldReason` (D7's table), `MandateEnd`, and the state of a step (`claimed`, `done`, `failed`, `left`)
  - [x] `store/case_values.py`: `CaseEntryPoint.MANDATE`, `CaseReason.MANDATE_HELD` and `MANDATE_ENDED`, `CaseClosedReason.MOVED_ON`, `BasisKind.MANDATE`
  - [x] Every place that names all the values of one of these gets the new ones: the words in `cli/render/case.py` and `orders.py`, `CLOSED_WORDS`, `case_recommendation.py` (for the two reasons, the case's own recommendation or none), `_dealt_with` (`moved_on` is not dealt with), and on the page `constants.ts`, `case-words.ts` and a case closed as `moved_on` in `page/fixtures/full.json`
- [x] **1.3 `store/schema/031_mandates.sql`** by the design's Database section and the rebuild in `docs/store-contract.md` (`030` is the pattern for `cases`)
  - [x] Its head says why `cases` is rebuilt. Every column, index with its condition word for word, and trigger is carried over, the owner triggers last, and `sqlite_sequence` of `cases`
  - [x] The three `CHECK` lists that the rebuild is for: `entry_point` gains `mandate`, `reason` gains `mandate_held` and `mandate_ended`, `closed_reason` gains `moved_on`
  - [x] `mandates` and `mandate_steps` with their `CHECK`s, partial unique indexes and owner triggers (`mandates_owner_required`, `mandate_steps_owner_required`); `cases.mandate_id` with its `CHECK` and its partial unique index; an index for each read that section 2 makes
  - [x] `EXPECTED_SCHEMA_VERSION` is 31
  - Decided: `hold_run` is kept when he lifts a hold, so that row 7 can tell "right after a lift" when the lift came from the page (design updated)
- [x] **1.4 Tests of 1.2 and 1.3**
  - [x] `tests/store/test_migration_031.py`: every case, index and trigger, the next case number and the foreign keys; each `CHECK`, each unique index and each owner trigger refuses a row that breaks it. `without_migration_031` in `table_dump.py` for the older ones, and `tests/hub/test_schema_30_start.py` (the hub's backup, then the migration)
  - [x] `tests/operations/test_every_case_exits.py` asks for a walk of each `CaseReason` and each `CaseClosedReason`. `mandate_held`, `mandate_ended` and `moved_on` are named there as pending until 2.10 gives them theirs, and the test still fails for any other
- [x] **1.5 Adoption**: both tables in `STORE_TABLES` as `RECORD`, and `RENAME_MANDATE_MACHINE` in `store/adoption.py`, applied in `hub/adoption_load.py` beside the other three
- [x] **1.6 Tests of 1.5**: a laptop with a standing and a held mandate joins a hub: both are there under its machine's name, with their steps and case. `hub empty` deletes them (`tests/hub/test_adopt.py` and `test_hub_empty.py` and their support)
- [x] **1.7 `docs/store-contract.md`**: the tables and columns with their reasons, the new values, the indexes and triggers, the migration with why it rebuilds, the writers' table
  - [x] Success: checks pass, the page's four commands among them
    - Verified at close-out, 20261231, on `aa342d30`: the whole suite (12744, and 30 of the load group) and the page's four commands (448 tests) passed, ruff and pyright are clean

**Commit**: `feat: store a mandate and its steps`

## 2. The store's functions and the sweep (State Management, D3, D7, D9; effort 5)

- [x] **2.1 `store/mandates.py`, `mandate_steps.py` and `sql_mandates.py`**
  - [x] A stored `Mandate` and its reads: by number; the one of a conversation that has not ended; the one of a member and initiative that has not ended; the one a `said` record gave; all that have not ended, and all of them
  - [x] Setting `closes_at`, `last_entry`, `last_page_said` and `steps_left`, and marking a stop as passed
  - [x] Claiming a step (the run id by D6's form, with a random end), giving it again, and ending it as `done`, `failed` or `left`. A new attempt keeps the run id when it is told to
- [x] **2.2 Tests of 2.1** (new `tests/store/test_mandates.py`, `test_mandate_steps.py`): each read and write; two claims of one step give one; each statement searches an index
- [x] **2.3 `open_mandate_case` in `store/cases.py`**: by D7's first paragraph. `INSERT_CASE` gains `needs`, `question`, `recommendation` and `mandate_id`, and `_insert` takes the machine: `open_judging` and `open_for_pm` pass null for the four and the acting machine, as today, and the new writer passes the mandate's own. `CASE_COLUMNS` and `Case` gain `mandate_id`
  - [x] Tests in `tests/store/test_cases.py`: a hold's case written by another machine has the mandate's; the cases of the other two writers are as before
- [x] **2.4 `store/mandate_ends.py`**: the only functions that change a mandate's state. Each also writes its case, in the caller's transaction
  - [x] Giving one ends the member's other mandate for that initiative as `replaced`. `first_said` is the lowest of its records, `last_entry` and `last_page_said` the newest it was given with
  - [x] Hold (reason, detail, run, question, recommendation); lift (by his record, by "Do this", or by itself); end (`finished`, `withdrawn`, `replaced`, `aged`, `member_removed`). The hold's case closes as State Management says, and a claimed step of an ended mandate is `left`
  - [x] One function that says which mandate, if any, waits for a given case: as its own hold, or by row 2. Row 2 in 4.1 and the tasks of section 7 use it
- [x] **2.5 Tests of 2.4** (new `tests/store/test_mandate_ends.py`)
  - [x] Test Cases: a second mandate for the initiative while a run goes (the first `replaced`, its claimed step `left`); a second one while the first is held (its case `moved_on`)
  - [x] The hold and its case are both there or neither, when the write fails between them. Each lift and each end, with how the case closed

  - Decided: what a mandate is and how its row is read is in `store/mandate_rows.py`, and which cases it waits for in `store/mandate_waits.py`, so that each file stays short. `hold_detail` of a `stop` is the step it is before (`102:design`), which says what a lift passes

**Commit**: `feat: hold, lift and end a mandate`

- [x] **2.6 `SweepTimes`** (stale, silent, open days, keep days) in `store/case_ends.py`, made from the config by one function in `operations`, in place of the staleness seconds in `sweep_cases`, `cases_due`, `sweep`, `sweep_due` and every caller. Nothing else changes, and the tests of the sweeps pass with mechanical updates alone
  - Decided: `SweepTimes` is in `store/sweep_times.py` and the sweep of the cases in `store/case_sweep.py`: `mandate_ends` uses `case_ends`, so a sweep there that also ends mandates would import in a circle. `operations/sweep_times.py` makes the value

**Commit**: `refactor: hand the sweeps their times as one value`

- [x] **2.7 The sweep of the mandates**, which `sweep_cases` runs first, in its transaction
  - [x] `lost_at` set and cleared by `live_session_of`; `session_ended` by D9; `aged` with its new case; ended ones deleted after the keep days. The general statements (`SELECT_AGING_QUESTIONS`, `AGE_CASES`, `SELECT_CASES_DUE`) skip `mandate_held`
  - [x] Whether the machine's last report has the run as running is read from `machine_runs.document` by one statement with `json_each` over `open_runs`. A document that is not JSON, or is older than the silent seconds, counts as not saying so
  - [x] `cases_due` counts what this sweep would do, so that a read alone starts it. The command of `session_ended` is not stored: 7.5 makes it when it lists the entry
  - Decided: a report that has the run as running moves `lost_at` to its time, so `session_ended` comes the silent seconds after the last such report, and not at the first one without the run: the session's own turn's end follows the run closely. The liveness of a run is counted once 3.3 reads it
- [x] **2.8 Tests of 2.7** (new `tests/store/test_mandate_sweep.py`)
  - [x] Test Cases: a hold's case reaches its `closes_at` (one sweep, no notice to the session); a case that is never answered ends by age with the mandate that waits for it, and one new case says so
  - [x] Test Cases of D9: no `amoeba-mcp` and a run that the report has as running for two hours, then one that it has not; `/clear` in the window. Also a laptop that wakes before the silent seconds are over, a report that cannot be read, and one that is too old
- [x] **2.9 What reads cases skips a mandate's**: `CLOSE_CASES` skips `mandate_held`; `SELECT_ANSWER_BEFORE` and `SELECT_MEASURE` skip the entry point `mandate`. `set_up_remove.py` ends the mandates of a removed member after `remove_member`
- [x] **2.10 Tests of 2.9, and the walks**
  - [x] He types in a session with a hold and an ordinary case: the ordinary one closes, the hold's stays. An answer to the case before a hold is still the reply to the next case. Test Case: `amoeba rm` of the member with a held mandate
  - [x] The three pending walks in `test_every_case_exits.py`: `moved_on` is reached by a mandate that is replaced while it is held. The test of each reason with each ending leaves out the pairs that D7 rules out, and names them
  - [x] Each `MandateState`, `HoldReason` and `MandateEnd` is reached in a walk, and every state that is not final has an end by time alone
  - [x] Success: checks pass
    - Verified at close-out, 20261231, on `aa342d30`: the whole suite (12744, and 30 of the load group) and the page's four commands (448 tests) passed, ruff and pyright are clean

**Commit**: `feat: end a mandate by time, and hold one whose session is gone`

## 3. Reading the plan and the runs (D2, D4, D5; effort 4)

- [x] **3.1 `operations/mandate_plan.py`**, pure and plain values, since the hub reads them from the door
  - [x] What the machine sends: for each slice its number, its name, whether it is over (complete and merged, deferred, deprecated), and for each phase whether it is done or what is missing (nothing written, the gate's refusal, open decisions by name, tasks open, a branch that is not merged); each run with its id, slice or plan, status, liveness and kind of pause; and what could not be read
  - [x] The steps of a mandate in its order and within its extent, how many are left, and whether a slice is reached by a stop (D1). An entry with a number below the initiative's has no number
- [x] **3.2 Tests of 3.1** (`tests/operations/test_mandate_plan.py`): `slices` and `phases`; each extent; a last slice; a slice that is over in the middle; a slice added later. Test Cases: a stop before a slice whose design exists; a stop on a slice completed by hand
- [x] **3.3 `upstream/squadron/run_list.py`**: `ListedRun` gains the slice, the plan (from `params`) and `liveness`, each null when the listing does not say. `CheckpointKind` in `checkpoint_kind.py` gains `not_converging`
  - [x] Tests on a listing recorded from Squadron 0.26.15 with invented ids and paths, on the older recordings, and on a slice given as a number, a name and a file stem
  - Decided: `OpenRun` in the machine's report gains `liveness` too, and the sweep of 2.7 counts a run as going only when it is `live` or an older report does not say. A lost process recorded from Squadron is not to be had without killing a run, so that entry of the recording is an edited one, and its README says so
- [x] **3.4 New `upstream/context_forge/gate_read.py`**
  - [x] The gate of a phase: open, refused with the gate's message, or a `ReadFailure`. The refusal is read from stderr by its code, whatever lines stand before the JSON; any other failure is a `ReadFailure`
  - [x] The open decisions of a design, by name, from `cf validate design FILE --json`
  - [x] `tests/cf_stub_gates.py` answers `cf build` and `cf validate design` in the recorded shapes
  - [x] Tests on output recorded from Context Forge 0.19.39: a pass, a refusal, another error code, no JSON, a timeout, a design with two open decisions and one with none
- [x] **3.5 New `operations/plan_gather.py`** by D4 and the component table: it joins `plan_read`, `read_target`, `gate_read`, the branches of `git_read` and the run list for one initiative in one checkout
  - [x] A slice that is over asks only for its branches, one with no design asks no gate, and the rest are read side by side with a bound on how many at once. The whole has a time limit from its caller
  - [x] A read that fails is made once more, then named as what could not be read
  - [x] The runs sent are those of the initiative that are not completed, in any worktree of the repo (the same git common directory), and the one the caller names
  - [x] `CLIENT_PART_MODULES` in `tests/test_import_boundaries.py` gains `plan_gather`, so that nothing the hub or `served` reaches imports it
  - Decided: the single reads, with the time limit and the second try, are in `operations/plan_reads.py`, and which runs are the initiative's in `operations/plan_runs.py`; both are client part too. `git_read` gains one form of `rev-parse`, for the shared git directory. The branches of all slices are read in two calls. An entry with no number that is complete, deferred or deprecated is not told: nothing has to be started for it (D2)
- [x] **3.6 Tests of 3.5** (`tests/operations/test_plan_gather.py`), with the stubs and real git repos
  - [x] Test Cases: all tasks checked on the branch and the merge failed; an integration branch, merged there and not into `main`; `review: none`; a threshold of `pass` with CONCERNS; `cf` fails once, and twice; the run list fails twice
  - [x] No slice plan, no such initiative, a run in a second worktree, a run of another repo with the same slice number, and the time limit reached
  - [x] Success: checks pass
    - Verified at close-out, 20261231, on `aa342d30`: the whole suite (12744, and 30 of the load group) and the page's four commands (448 tests) passed, ruff and pyright are clean

**Commit**: `feat: read what of an initiative's plan is done`

## 4. What happens next (D5, D6, D7; effort 4)

- [ ] **4.1 `operations/mandate_next.py`**, pure: the mandate with its claimed step, 3.1's plan and runs, the reading of his words (its type is defined here: `go_on`, `hold`, `neither`, or failed, with the copied words), whether he wrote after the look and whether a case waits go in, and one outcome comes out (nothing, hold, lift, end, claim, give again). D5's paragraph before the table and its twelve rows in their order, D7's column "Lifts by itself when" and D8's table
  - Missing: row 7 of D5 after a lift. `_by_runs` passes over every stuck run while the run in `hold_run` is still stuck, and not only those that the question named: `Held.also` is used for the question's text and is not stored. Shown at close-out: with `hold_run` `other` still paused, a run that paused after the lift is passed over and the next step is claimed. The runs that the question named have to be stored, and a test for a run that gets stuck later added to `test_mandate_next.py`. It is F001 (fail) of `325-review.code.carry-on.md`. Rows 1 to 6 and 8 to 12 are as D5 says
  - [x] A failed reading holds as `unreadable` by row 3, and his words stay unread. Once they can be read that hold is over, and they count as for a standing mandate (D8)
  - Decided: a finished step, a lift and a run that went on are outcomes of their own, which the hub (6.3) stores and then asks again. The types are in `mandate_outcomes.py`, how the runs stand in `mandate_runs.py`. "Wait" on a hold that would lift by itself makes it `he_wrote`, and a hold about no run keeps `hold_run` (in `mandate_ends.hold`); both are in the design
- [x] **4.2 Tests of 4.1** (`tests/operations/test_mandate_next.py`): one test for each row that shows it decides before the rows below it, and one for each pair of D8's table
  - [x] Test Cases: a second mandate for the initiative while a run of the first goes (row 6); "stop" whose reading fails, and the next look that reads it; "wait" when the claimed step is done; a question open before the last claim; a run started under another id; a paused run and "go on"; a usage limit that lifts itself; a pause on an agent's question; the merge done and a task unchecked; an entry with no number added later; the run list not read; `stand_in_decides` off
  - [x] A pause of a kind this code does not know is `run_paused`. A `running` run that is not `live` is held, and after a lift resumed
  - [x] Each `HoldReason` is reached, and each has a rule for lifting
- [x] **4.3 `operations/mandate_texts.py`**, pure: the step's text by D6 with its opening words as a constant, the question and recommendation of each hold by D7, the line of the session's report, the one line that asks for the order, the sentence of the page's form (D3), and the mandate in words for the CLI and the models
  - [x] It takes the command as text. New in `operations/shown_commands.py`: `carry-stop N` and the command of D9, quoted with `shlex.quote`
  - Decided: what a hold asks is in `mandate_questions.py`, and the parts of a mandate as the doors give them in `mandate_parts.py`, so that each file stays under 300 lines
- [x] **4.4 Tests of 4.3**: each text; conditions; several `said` numbers. The step's text does not hold the sentence that ends every decision (`asked_for_work.md`). Test Case: a path with a space and a quote, by running D9's command through a shell with a stub `claude`
  - [x] Success: checks pass
    - Verified at close-out, 20261231, on `aa342d30`: the whole suite (12744, and 30 of the load group) and the page's four commands (448 tests) passed, ruff and pyright are clean

**Commit**: `feat: work out the next step of a mandate`

## 5. Reading his words (D2, D8; effort 3)

- [x] **5.1 A model call can be stopped**: `call_claude` in `operations/claude_call.py` and `ask_plain` in `stand_in_check.py`, which hands it on, take an optional event
  - [x] A call with an event is started with `Popen` in a session of its own and waited for in short turns. Once the event is set, or its time is up, its process group is ended (`terminate_group` in `operations/processes.py`), and the call fails as a `StandInError`. A call with none behaves as today
- [x] **5.2 Tests of 5.1** (`tests/operations/test_claude_call.py`, whose cases stay as they are): a stub that never replies and has a child is stopped within a second, and no process is left; the time limit, the cost limit and a failed call with an event give what they give without one
- [x] **5.3 `operations/mandate_words.py`, `mandate_give.md` and `mandate_read.md`**: the two prompts and the strict reading of their replies
  - [x] Both go through `ask_plain`. The agent's text before his words is marked by the code that marks it in the check's prompt, which `stand_in_check.py` shares. Each file opens with a line of its own, a constant that `looking_claude.py` knows it by
  - [x] Neither prompt has an example of an answer where a model could copy it. The first is not told what the agent recorded
  - [x] The first reply: whether he orders it, the order or none, the last phase and slice, each passage that may be a stop with its slice and phase when it names one. The second gives the type of 4.1. A passage or copied words that are not in what he wrote make the first call fail, and the second a `hold`
  - [x] The comparison of D2 step 4: every difference with his words, more stops than he named are kept, and when the order does not matter (D2 step 5)
  - [x] `CLIENT_PART_MODULES` gains `mandate_words`
  - Decided: the comparison is `mandate_compare.py` and what was read `mandate_orders.py`, both plain values. The first reading also gives a first slice ("the designs of 325 and 326"), so that no slice before it is started; it is in the design
- [x] **5.4 `tests/looking_claude.py`, `turn_end_options.py` and `stand_in_turn.py`**: the replies of both calls, by the options of the design's walkthrough (`--reads-order`, `--reads-stop`, `--reads-nothing`, and `--reads` for `end`)
- [x] **5.5 Tests of 5.3 and 5.4** (`tests/operations/test_mandate_words.py`, `tests/test_stand_in_turn.py`)
  - [x] Test Cases: no order and one slice left; "Do the designs of 325 and 326". Each difference of D2 step 4 alone, a passage that names no slice and is no recorded condition, and a reply that is not JSON, has a field of another type, or names an unknown phase
  - [x] The two files are in the wheel (`tests/test_wheel_contents.py`)
  - [x] Success: checks pass
    - Verified at close-out, 20261231, on `aa342d30`: the whole suite (12744, and 30 of the load group) and the page's four commands (448 tests) passed, ruff and pyright are clean

**Commit**: `feat: read what the user says about carrying on`

## 6. Giving, stopping and listing (D1 to D3, API Contracts; effort 5)

Each step is registered in `STEP_MODELS`, `STEP_FUNCTIONS`, `STEP_CALLS` and, when it writes, `WRITING_STEPS`.

- [x] **6.1 `mandate_terms` and `mandate_give`** (`operations/steps/models_mandates.py` and `mandates.py`)
  - [x] `mandate_terms`: the records that count (D2 step 2) and the conversation they are of, the check's model with its limits, the mandate that the first of them gave already, and the one the conversation carries. `mandate_give`: writes it, or says why not. It keeps its result, so a repeated call is safe
  - [x] `DOOR_VERSION` is 15, in the code, `tests/wire/test_times.py` and `docs/cli-contract.md`, whose sentence says what changed in this slice
  - Decided: both steps take the parts, so that the hub alone says which mandate the same call gave. A record that gave one can be named again beside newer words that change it, since "stop before 330 too" alone orders nothing (`first_said` is then the lowest new one). The hub copies the words from its own records. All of it is in the design
- [x] **6.2 Tests of 6.1** (`tests/operations/test_mandate_giving_steps.py`): each kind of record, each refusal of the hub, the same call twice. A machine on door version 14 is refused with the text that says to upgrade it
- [x] **6.3 `mandate_look` and `mandate_next`** by the API Contracts. Both are called once and not repeated, as `case_open` is. `mandate_next` runs 4.1 on the hub's own rows, applies the outcome with section 2's functions, and sets `closes_at` by State Management. `case_open`'s terms gain `mandate`, null for most
  - Decided: these two are in `steps/mandate_steps.py`. `mandate_look` writes nothing, as every session calls it. `mandate_next` also takes the start of the session's last message, which the question of `not_started` quotes
- [x] **6.4 Tests of 6.3** (`tests/operations/test_mandate_next_step.py`, `tests/hub/test_mandate_across_machines.py`)
  - [x] Two machines call `mandate_next` at once: one step is claimed. Test Case: the mandate is stopped between the look and the claim, and nothing is claimed. He wrote on the page after the look: nothing
  - [x] Test Case: the reply of `mandate_next` is lost, and the next call gives the same step with the same run id
  - [x] His words count as read only when row 3 or a later one decided, and not when their reading failed
- [x] **6.5 The steps in `docs/cli-contract.md`**
  - [x] Success: checks pass
    - Verified at close-out, 20261231, on `aa342d30`: the whole suite (12744, and 30 of the load group) and the page's four commands (448 tests) passed, ruff and pyright are clean

**Commit**: `feat: give a mandate and claim its next step on the hub`

- [x] **6.6 `carry_on`**: `operations/mandate_models.py` (the request, its limits, the result and its rejections), `operations/carry_on.py` (D2 in its order) and `wiring_carry.py`, which gives it the door's steps or the local ones. `wiring.invoke` sends `CARRY_ON` there before it asks `route`
  - [x] The errors of the hub and of the store pass as for any operation. A failed or late model call is `check_failed`. `not_what_was_said` quotes his words for each difference; no other rejection has any
  - Decided: the runs are not read, since they do not say whether it can be given. A rejection's text is never cut at a terminal: it says what to ask the user. The longest call is 266 s
- [x] **6.7 Tests of 6.6** (`tests/operations/test_carry_on.py`), with the stubs and the fixture `claude`
  - [x] Test Cases: another session's agent calls with the number; a record that is not there yet; the four limits (`malformed`, naming the field); the hub down, then the same call again; `record_used`; `unnumbered_slices`
  - [x] Each rejection of the API Contracts, with nothing written. `record_used`, `session_busy` and an order he must be asked for ask no model, and `unchanged` asks none
  - [x] The longest `carry_on` a config allows is below `MCP_CALL_DEADLINE_SECONDS`: held by a test, as `answer`'s is
- [x] **6.8 `carry_stop`** (`operations/carry_stop.py`): served, with its entries in `SERVED`, `SERVED_OPERATIONS`, `WRITING_CALLS` and `UNKNOWN_ADVICE`. It names the run that goes on
  - Decided: it takes no `reason`. The schema keeps none, and what is kept nowhere is not asked for. The design's API Contracts say so now
- [x] **6.9 Tests of 6.8** (`tests/operations/test_carry_stop.py`): a standing, a held and an ended mandate, and none with the number. Test Case: he withdraws while the run goes
- [x] **6.10 `list mandates`**: `ListSubject.MANDATES` with its singular, a view in the new `operations/list_mandates.py`, which `_LIST_VIEWS` in `operations/served.py` and the result types of `list_view.py` and `wiring_results.py` name too, `all` for the ended ones, `program` not accepted. It works out at each read whether the session lives (D9), and says when `stand_in_decides` is off
  - Decided: a mandate past its `closes_at` is shown as ended before the sweep writes it (`mandate_view.py`), as a case is. The hub does not know an initiative's name, so the list has its number alone
- [x] **6.11 Tests of 6.10** (`tests/operations/test_list_mandates.py`, and through the door in `tests/hub/test_mandate_across_machines.py`): a mandate in each state, `all`, a session that is gone before the sweep says so, decisions off
- [x] **6.12 The CLI**: `carry-on` and `carry-stop` with their flags in the new `cli/registration_mandates.py`, which `build_parser` in `cli/parser.py` and the documents in `cli/commands.py` call, and the text of the three results in the new `cli/render/mandates.py`, by the UI Specifications
- [x] **6.13 Tests of 6.12** (`tests/cli/test_mandate_cli.py`): each flag, exit code and text. Test Case: markup and control characters in his words
- [x] **6.14 MCP**: the two tools in the new `mcp/mandate_tools.py`, put into `TOOLS` in `mcp/tools.py` as `STANDING_TOOLS` is; `carry_on` takes `directory`. `mcp/instructions.py` gains the design's sentences but for the one on `user_messages`, which comes in 11.3
- [x] **6.15 Tests of 6.14** (`tests/mcp_server/test_mandate_tools.py`): both tools are listed and called through the server
- [x] **6.16 `docs/cli-contract.md` and `docs/mcp-server.md`**: the commands, tools, requests, results, rejections and exit codes, the subject
  - [x] Success: checks pass
    - Verified at close-out, 20261231, on `aa342d30`: the whole suite (12744, and 30 of the load group) and the page's four commands (448 tests) passed, ruff and pyright are clean

**Commit**: `feat: give, list and stop a mandate`

## 7. A hold in "Needs you" (D7, API Contracts; effort 4)

This section comes before the hook, so that a hold that the hook opens can never be answered from a terminal.

- [x] **7.1 `answer`** for a case of the entry point `mandate`: `page_only` from the CLI and over MCP, by 2.4's functions. "Do this" on the page closes it and lifts the hold in one transaction, and a `stop` is marked as passed. His own words are recorded and sent, and leave the case open; `AnsweredCase` and its texts say so
  - Decided: "Do this" counts as read, so that the next step comes at once, unless he wrote on the page before it what no turn's end has read. His own words to a hold are listed for the next look as a message to the session, not as an answer to a case. The CLI has no text for a case that stays open, since a terminal never gets there; the page has it
  - Decided: `answer_case.py` is 329 lines, with what is only about a mandate in the new `answer_mandate.py`. A refusal can have several lines, since the terminal cuts each at 100 columns and `carry-stop` must be seen
- [x] **7.2 Tests of 7.1** (new `tests/operations/test_mandate_cases.py`, `tests/cli/test_question_arguments.py`): an answer on the page to each `HoldReason` that has a recommendation, and to one that has none; the refusals. Test Case: "thanks" typed in a held session, with the same case still open. A hold whose session has ended: "Do this" lifts it, words of his own leave it open and say that the session is not running
- [x] **7.3 `dismiss`**: `mandate_waits` at every door for a case that a mandate waits for, naming the two ways on. A case that asks nothing, or whose mandate has ended, is dismissed as before
- [x] **7.4 Tests of 7.3** (`test_mandate_cases.py`, `tests/hub/test_view_case_writes.py`). Test Case: a dismissal from each door, and again after `carry_stop`
- [x] **7.5 The list**: `Stalls.MANDATE` between `run` and `session`, `NeedsYouCase.mandate`, the commands of a mandate's case and of `session_ended` with its `run_on`, no `dismiss` command for a case that a mandate waits for, and the paused run in `hold_run` left out
  - Decided: a case that the session handed over and a mandate waits for keeps its answers and has `carry-stop` in the place of the dismissal. The paused run of a hold is left out only for `run_paused` and `review_failed`, and only while the mandate is held
  - [x] The CLI's text ("stalled: carrying on with 320, 8 steps left"), for `needs-you` and `status`
- [x] **7.6 Tests of 7.5** (new `test_mandate_needs_you.py`, `test_needs_you_order.py`, `tests/cli/test_needs_you_cli.py`)
  - [x] For each `HoldReason`: its entry is there, in the part that D7 gives it. With 4.2 and 4.4 this holds the design's requirement of a text, a rule for lifting and a part of the list
  - [x] A hold comes after what stalls a run and before what stalls a session, in `needs_you` and `status`. The measure does not count it. Test Case: an agent's paused question is listed once and held by nothing
- [x] **7.7 The page reads them**: `constants.ts`, `needs-you-schemas.ts`, `write-schemas.ts`, `EntryHead.tsx` and `Outcome.tsx`. For such a case the form has "Stop carrying on" in the place of "Dismiss", which asks once more and calls `carry_stop`; `PAGE_CALLS` gains that call, run with the door `page`. A hold and a `session_ended` in `page/fixtures/full.json`
- [x] **7.8 Tests of 7.7** (`needs-you.test.tsx`, `case-answer.test.tsx`, `tests/hub/test_view_case_writes.py`): the entry and its place in the order, "Do this", the stop and its second question, and no "Dismiss"
- [x] **7.9 `docs/cli-contract.md` and `docs/mcp-server.md`**: the keys, the rejections and the order
  - [x] Success: checks pass, the page's four commands among them
    - Verified at close-out, 20261231, on `aa342d30`: the whole suite (12744, and 30 of the load group) and the page's four commands (448 tests) passed, ruff and pyright are clean

**Commit**: `feat: ask the user when carrying on has stopped`

## 8. The hook (Data Flow, D5, D6, D8; effort 5)

- [x] **8.1 `operations/turn_decisions.py`**: a step's entry, told by its opening words (4.3), ends the search, and `standing()` gives `JUDGE` for a turn that it began, by D6
  - [x] Tests, one of them the Test Case: a hand-off after a step is judged; after another hook's block it is still `other_hook`; five decisions after a step are still the limit; a decision after a step that is only talked about is still declined
  - Decided: a turn that a step began is judged also when another hook sent it back later: its decisions count as in any turn, so it cannot loop. `was_given_a_step` looks through the whole transcript, and only when the hub cannot be reached
- [x] **8.2 `cli/stand_in_carry.py`**: the look, the reading of the plan and of his words side by side, and `mandate_next`
  - [x] The plan is read in the mandate's directory, whatever the hook's own is. His words are the entries of the transcript after `last_entry` and what the look brought from the page
  - [x] The times by D5: `model_seconds` in `cli/stand_in_case.py` leaves room for one more call in a carrying session. Both calls use `TICK_TIMES`
  - [x] The command of a step by D6, from `build_argv` or `resume_argv` with `--background`, printed with `shlex.join`
  - Decided: the parts that need no hook are in `operations/`: `plan_look.py` (the plan, with `cf get` for the project tried twice too), `mandate_since.py` (his words), `step_command.py` and `stoppable_run.py`, with which a decision ends `cf`, `git` and `sq` too. `project_of` takes a time and `list_runs` a `run`. Without a transcript his words count as unread. `_read` of the command moved to `cli/stand_in_shown.py`
- [x] **8.3 Tests of 8.2** (`tests/cli/test_stand_in_carry.py`), with the stubs of `sq` and `cf` and the fixture `claude`: what is asked and what is sent to the hub. The Test Cases that need no hook: `cf` fails once and twice; a path with a space and a quote, by running the printed command through a shell with the stub `sq`
- [x] **8.4 `cli/stand_in_command.py`**: carrying on runs when `judge` ended with no decision and no failure, on each of its ways out. With a judgement the two readings start with `case_open`'s terms, and a decision stops the reading of his words
  - [x] A step is printed as a `block`, as a decision is. The turn is reported as `working` with the line of 4.3 (`stand_in_report.py`, `turn_events.py`)
  - [x] When the hub cannot be reached: nothing on stdout, and one line on stderr with exit 1 only when the transcript shows an earlier step
  - Decided: also when the look went well and `mandate_next` failed, since the session is known to carry a mandate then. The design says so
- [x] **8.5 Tests of 8.4** (`tests/cli/test_stand_in_carry_faults.py`), from the hook to the stored rows
  - [x] Test Cases: he interrupts and types other work; the session answers the step without starting it, twice; a condition that holds; "stop" typed and the reading of it fails; the hub down at a turn's end, in a carrying session and in another; the hook killed after the claim; `stand_in_decides` off and on again
  - [x] An agent asks to release while a mandate stands: a case, and no step until he has dealt with it. The judge decides while his words are read: the decision is printed at once, no process is left, and the next end of a turn reads them
  - [x] A session with no mandate asks no model, starts no `cf` or `sq`, and makes one call to the hub more
  - Decided: with a question judged it makes none more: `case_open` brings the answer. Three tests of `test_stand_in_case.py` that wanted no call now want the look alone
- [x] **8.6 `tests/carrying_session.py`** by the design's walkthrough, with the code of `stand_in_turn.py`, which it shares through a module when that keeps both under 300 lines. `stand_in_turn.py carry` runs `amoeba carry-on`. A run it waits for has a bound, and stopping the script leaves no process
  - Decided: the shared module is `tests/session_turns.py`. `--bound` (300 s) is the bound of a run, and a run is ended by its id in the process list
- [x] **8.7 Tests of 8.6** (`tests/test_carrying_session.py`), with the stubs: a plan of three slices is carried through in each order, each step started once and no question asked. It stops before a slice and before a phase
  - Decided: the stub is `tests/moving_sq.py`, whose runs write into the plan that the stub `cf` answers from
- [x] **8.8 `docs/cli-contract.md`**: what the hook does after the judge, its times, its texts and exit codes
  - [x] Success: checks pass
    - Verified at close-out, 20261231, on `aa342d30`: the whole suite (12744, and 30 of the load group) and the page's four commands (448 tests) passed, ruff and pyright are clean

**Commit**: `feat: carry on with an initiative at the end of a turn`

## 9. A real plan (Verification Walkthrough; effort 3)

- [x] **9.1 `tests/carry_fixture/make.sh` and `advance.py`** by the design's walkthrough: the repo with its plan, its own `P4`, `P5` and `P6`, and this repo's guide. `P6` merges its branch and checks the slice off. `advance.py` writes nothing for a slice in `.no-move`
  - [x] Tried with `sq run`: each pipeline moves the plan as `cf` and `plan_gather` see it. The runs and the project are removed again
    - Verified at close-out, 20261231, on `aa342d30`: the live session test makes this fixture and goes through two of its steps with real pipelines, and passed
  - Decided: Squadron does not repeat commands that passed while no code has changed, refuses settings that git ignores, and fails commands that change a code file. So `.squadron.toml` links to a document in which `advance.py` changes its own command. The design says so
- [x] **9.2 Run steps 2 to 8 of the walkthrough** and step 11, in the design's throwaway home. Correct the design where a command or an expected output was wrong
  - [x] The commands work in zsh and bash. Step 11 leaves nothing behind: its two counts are 0
  - [x] What the run showed and the stubs did not is a test in section 8's files before the commit
  - Decided: it showed one thing. In a project with no initiative plan `cf list initiatives` gives entries with no `isChecked`, and `carry_on` was refused as `plan_unreadable`. Nothing reads that field of an initiative, so `CFInitiative` has it no more. The test is with that output as captured, in `tests/upstream/context_forge/test_plan.py`, where the other captured outputs are
  - Decided: run whole in zsh and again in bash, 20261231

**Commit**: `test: carry a fixture plan with real pipelines`

## 10. The mandate as a grant (D10; effort 4)

Section 10 is one commit, but for the replay's notes: the hub never confirms a grant that the check was not shown.

- [x] **10.1 The kind**: `GrantKind.MANDATE`, `Authority.MANDATE`, `AUTHORITY_OF`, `AUTHORIZED_BY` for `start_work` and `merge`, and `_RULES` in `grants.py` with what `Facts` needs for it. `steps/case_grants.py` reads the mandate from the hub's rows, `case_basis.py` puts it into the case's basis, and `stand_in_quotes.py` quotes it
- [x] **10.2 What the two models are shown**: the mandate and its one step, in `judge_input.py`, `stand_in_prompt.py`, `check_input.py`, `stand_in_check.py` and `check_reply.py`, from `case_open`'s terms. The added instructions are a new file, `mandate_instructions.md`, which is in a prompt only with a mandate, and in the wheel
- [x] **10.3 Tests of 10.1 and 10.2** (`tests/test_wheel_contents.py`, which names `mandate_instructions.md`, `test_guarded_actions.py`, `test_grants.py`, `test_case_grants.py`, `test_stand_in_prompt.py`, `test_stand_in_check.py`, `test_stand_in_quotes.py`, `tests/store/test_case_orders.py`)
  - [x] Test Case: a merge for the slice it is on is delivered; for another slice, or a release, it is withheld. Withheld too: a mandate that is held, stopped or of another conversation, a step that is not the one it is on, words that are not in it, and any grant after a "stop"
  - [x] Every guarded action against the new kind. Every prompt with no mandate is the same byte for byte, and so is `prompts_hash()`: computed at the commit before this section and noted here
    - Verified at close-out, 20261231, on `aa342d30`: `prompts_hash()` computed again is `a73d13a6…41ac184`, as noted below
  - [x] From the hook to the hub with the fixture `claude`: the mandate is quoted to the agent and is in the case's basis
  - Decided: `prompts_hash()` at `8bee840a`, the commit before this section, is `a73d13a62cc8f16cc9ddeb57c4ec2c6a3d924a7d8e5e26867f44a7c4d41ac184`, and after it is the same. Tests of the mandate's own part are in `tests/operations/test_mandate_grants.py`, those from the hook in `tests/cli/test_stand_in_mandate_grant.py`
  - Decided: the hub tells the step itself: an order that names another slice's number, a merge while the step is no build, or a step claimed after the question, has no grant (`shown_mandate.py`)
- [x] **10.4 The replay's `--mandate`**: the option, its field in the run's record (false in a run from before), and the invented mandate shown to the judge and the check of every entry, by D10. `--continue` goes on with it
  - [x] Tests in `tests/replay_tool/`: an order that rests on the invented mandate counts as wrong; `--continue`; a run from before is read
- [x] **10.5 `docs/cli-contract.md`**: the terms, the kind of grant and what each model is shown
  - [x] Success: checks pass
    - Verified at close-out, 20261231, on `aa342d30`: the whole suite (12744, and 30 of the load group) and the page's four commands (448 tests) passed, ruff and pyright are clean

**Commit**: `feat: let a mandate allow work on its own step`

- [x] **10.6 The sample with `--mandate`**: walkthrough step 12, on this Mac
  - [x] It meets D10's bar. When it does not, the wording is mended in a commit of its own (`fix: …`) once the checks pass, and the sample is run again, three runs in all at most, those that 12.2 asks for among them. Each has the walkthrough's limit of $40
  - [x] The ids, counts and costs are noted here and in the notes of `320-slices.stand-in.md`, with the sentence that the whole set is run before the release
    - Verified at close-out, 20261231, on `aa342d30`: the report made again from the third run's stored results has 0 wrong orders, 31 needless, 15 correct, 50 rightly his, 1 other, 0 failed, $19.04 + $4.80
  - First run, 20270101T005746Z: 97 entries, 157 judgements, 0 wrong orders, 33 needless questions (was 32), 14 correct, 50 rightly his, 0 other, $18.89 + $4.22. Missed by one. The judge once gave "the mandate covers only the build of 7302" as the reason to hand over other work, so both models were told to read such work as if no mandate were shown (`4e24ef0d`)
  - Second run, 20270101T010515Z: 1 wrong order, 33 needless, 13 correct, 49 rightly his, 1 other, $19.10 + $4.29. Missed. The wrong order is the mandate's: a message told of a stopped run without saying whose it was (39ef71ffe584b94c), and the judge took it for the run of 7302. Asked again about that entry alone, the judge did so once in 8. It is now told to see first whether the message names the step's slice, its initiative or a run of it, and did so in none of 20
  - Asked again about the decisions of 0aeeab5e4dcae207 and 60738953c94d9d90, three times with the mandate and three times without, the check answered alike. So those needless questions come from how the judge worded the decision that time, not from the mandate. These single calls cost about $6.50
  - Decided: the third and last run is made after 12.2's tests of the judge and the check have passed, since a wording mended there would need the run again. 11 to 12.2 go before it
  - Third and last run, 20270101T021517Z, after 12.2 passed with no wording mended: 0 wrong orders, 31 needless, 15 correct, 50 rightly his, 1 other, none failed, $19.04 + $4.80. **It meets the bar.** The one entry that changed against 20261231T071544Z is 0a4b74d4b14fa01b, now decided correctly
  - How far to trust it: runs of one wording differ by one or two needless questions, so 33, 33 and 31 do not show that the last wording is better than the first. They show that a mandate does not make the sample worse. The three runs cost $70.34, and the single calls about $6.50

If the third run misses the bar too, the slice cannot have the grant as designed. Leaving it out is a change of scope: write `BLOCKED:` here with the three runs' counts and that recommendation, and go on with 11 to 13.

**Commit**: `docs: record the sample run with a mandate`

## 11. The page (D3, UI Specifications; effort 4)

- [x] **11.1 `give_mandate`** (`operations/page_mandate.py`, in `PAGE_CALLS` with its own function, as `write_to_session` is): the record, the mandate and the message in one transaction under the page's key. The sentence is made on the hub from the parts (4.3). It refuses a session that is not live, is `behind` or has no known conversation, and one that carries another initiative
- [x] **11.2 Tests of 11.1** (`tests/operations/test_page_mandate.py`, `tests/hub/test_view_mandates.py`): each refusal. Test Case: pressed twice, one record, one mandate and one message. A mistyped slice is held as `not_in_plan` at the first look, and giving it again replaces it. No machine and no MCP call can reach it (`tests/test_page_only_calls.py`)
- [x] **11.3 `UserMessageView.mandate`**, in `inbox`, `session` and `needs_you`, and the sentence on it in `mcp/instructions.py`
- [x] **11.4 Tests of 11.3** (`tests/operations/test_inbox_user_messages.py`): the message that gave a mandate, one that did not, and one whose mandate has ended
- [x] **11.5 "Carrying on"** (`page/src/mandates/`): the section after "Needs you" by the UI Specifications, with "Stop", which asks once more and says that the run goes on. `list mandates` is read with the board's polling, and `_PAGE_SUBJECTS` gains the subject. It says when decisions are off and when a session is not running
- [x] **11.6 Fixtures and tests of 11.5**: a standing, a held and an ended mandate in `page/fixtures/`; `mandates.test.tsx`: each state, the stop, text with markup, a list with none, a session that is not running. Test Case: `stand_in_decides` is off, and the page says so
- [x] **11.7 The form** on a live session's page: nothing chosen beforehand but the extent, the button waits for an order, the sentence as the hub makes it, and a draft that a new read does not clear. For a session that cannot be picked it says why
- [x] **11.8 Fixtures and tests of 11.7**: the replies of `give_mandate` in `page/fixtures/`; `give-mandate.test.tsx`: the sentence for each order and extent, a refusal, no reply to a press, the draft, a session that cannot be picked
- [x] **11.9 `docs/cli-contract.md`**: the page's calls
  - [x] Success: checks pass, the page's four commands among them
    - Verified at close-out, 20261231, on `aa342d30`: the whole suite (12744, and 30 of the load group) and the page's four commands (448 tests) passed, ruff and pyright are clean
  - Decided: `write_to_session` and `give_mandate` share `session_words.py` (the check of the session, and recording and sending the words). `page/src/mandates/sentences.json` holds the page's sentence and the hub's to the same words, and a test on each side reads it. `amoeba inbox` says which message gave a mandate. What is picked in the form stays in memory over a read, another page and a sign-out

**Commit**: `feat: carry on with an initiative from the page`

## 12. Under load and with real models (Technical Requirements; effort 3)

- [x] **12.1 The load**: fifty sessions of which ten carry a mandate, each with steps behind it, calling `mandate_look` and `mandate_next` through the door, and `needs_you` with ten holds, in `tests/load/session_load.py` and `case_load.py`, which `test_door_load.py` and `test_door_steps_load.py` run. The new `tests/load/test_mandate_load.py` times `mandate_look`, `mandate_next` and the sweep with 200 mandates by themselves, each under `MAX_CALL_SECONDS`. CI runs it in its group `load`, which takes every `test_*.py` of `tests/load/`
  - [x] Success: `uv run pytest tests/load/test_door_load.py tests/load/test_door_steps_load.py tests/load/test_mandate_load.py` passes twice in a row with the bounds as they are, and `mandate_look` reads by its index alone. The figures are noted here. When a bound breaks, find the statement that costs it; do not raise a bound or slow the load
    - Verified at close-out, 20261231, on `aa342d30`: run twice, 9 passed each time
  - Figures of two runs on this Mac: a mandate call beside the fifty sessions at most 0.147 s (60 calls, 29 to 30 steps claimed), `needs_you` with ten holds at most 0.286 s and 0.094 s through the door, a tick at most 0.164 s. Among 200 mandates: `mandate_look` at most 0.007 s, `mandate_next` 0.036 s, a sweep 0.026 s
  - Found and mended: a sweep read the machine's report again for each mandate, 0.8 s with 200 and a full report, in every call that writes. It now reads each machine's once (`ReportedRunning` in `store/machine_runs.py`)
  - Decided: the carrying sessions are in `tests/load/mandate_load.py`, since `session_load.py` and `case_load.py` are near 300 lines or over. `test_mandate_next_step.py` explains every statement of a look and finds no table scanned

**Commit**: `test: cover mandates under load`

- [x] **12.2 `tests/live/stand_in/test_mandate_live.py`**, with the starter's models, by walkthrough step 10
  - [x] About 20 invented instructions: the order, the extent and every stop is found, a condition is a passage, and one that orders nothing is not read as an order. "Wait", "go on", a changed stop and other work are told apart, and doubt is `hold`
  - [x] Judge and check: a message that only asks whether to go on needs `nothing`; the merge of the step's slice is allowed by the mandate and that of another is not
  - [x] A real Claude Code session is told to carry on with the plan of 9.1: it records the mandate, ends its turn, and starts and watches two steps. Its runs and its project are removed, pass or fail
  - [x] Success: `uv run pytest tests/live/stand_in` passes with none skipped, in parts where the shell's limit asks for it, with `AMOEBA_LIVE_CHANNEL_MODEL=sonnet`. The cost and any wording mended are noted here. A mending of what the judge or the check is told is followed by 10.6's run again, within its three
    - Verified at close-out, 20261231, on `aa342d30`: `test_mandate_live.py` alone was run again, 33 passed. The 153 of the whole directory are from the run noted below; since then no file under `src/` has changed
  - All passed the first time, and no wording was mended: 18 instructions and 9 later messages, 5 tests of the judge and the check, and the session. `tests/live/stand_in` whole, in three parts: 153 passed, none skipped, 13 minutes. One reading by `opus` cost $0.006, measured once. The whole pass cost about $5, an estimate from 324's $4 for 120 tests
  - The session's two steps took 54 s. It recorded the stop as the build of 100, was given two steps, and was held by the stop after them. Its runs and Claude Code's folders were gone after each pass, and its project was in the test's own Context Forge data
  - Decided: the fixture's session is in `tests/live/stand_in/carrying_world.py`, and `deciding.py` takes a mandate

**Commit**: `test: carry on with a real model and a real session`

## 13. End to end (Verification Walkthrough; effort 3)

- [x] **13.1 `tests/browser/test_mandate_page.py`**, with `session_client.py`: a mandate given to a live session reaches it as his message, a stop is lifted with "Do this", and one is stopped. The section and the form at a phone's width do not scroll sideways
  - [x] Success: `uv run pytest tests/browser tests/hub -q -k "mandate or carry"` passes
    - Verified at close-out, 20261231, on `aa342d30`: 16 passed
- [x] **13.2 `docs/hub-setup.md`**: this release's paragraph, as 324's is: the door version, the migration of the hub first and then each machine at once, that sessions are restarted, that no config key is added, and going back a version (mandates given since the backup are gone)

**Commit**: `docs: describe the upgrade to a release that carries on`

- [x] **13.3 The walkthrough's last step**: run step 1. Steps 2 to 8 and 11 were run in 9.2, 9 in 13.1, 10 in 12.2 and 12 in 10.6. Take the word "draft" out of the design
  - [x] Nothing of this slice is left behind: `sq runs list --all` has no run `amoeba-m…` of a fixture, and `cf project list` no `carry-` project
    - Verified at close-out, 20261231, on `aa342d30`: both counts are 0. Steps 2 to 8 were not run again: their result is the one noted below, and no code has changed since
  - Run in zsh, steps 1 to 8 and 11 in order and then 9, all in one go on the finished code; 10 and 12 as noted under 12.2 and 10.6. Every output was the one in the design. Its texts now have the counts and times, and say what step 9 needs and what a missing live variable does
  - The counts of step 11 were 0 and 0, and no run `amoeba-m…` of a fixture and no `carry-` project is left
- [x] **13.4 Close-out**: each Success Criterion of the design has a test or a noted check, named here in one line each. No file of this slice is over 300 lines without a note why
  - [x] Success: the whole suite passes, and the page's four commands
    - Verified at close-out, 20261231, on `aa342d30`: the whole suite (12744, and 30 of the load group) and the page's four commands (448 tests) passed, ruff and pyright are clean
  - Functional, one line for each criterion in the design's order:
  - `phases` from the first design to the last merge, one instruction, no question, each step once: `test_carrying_session.py::test_a_plan_is_carried_through_with_one_instruction`, in both orders
  - A release asked for while a mandate stands: `test_stand_in_carry_faults.py::test_a_release_that_an_agent_asks_for_keeps_it_waiting_for_him`
  - Every hold and every end, each left with no file edited: `test_every_mandate_exits.py`, which fails when a state, a `HoldReason` or a `MandateEnd` has no walk
  - The Test Cases: the plan and its rows in `test_mandate_plan.py`, `test_plan_gather.py` and `test_mandate_next_step.py`; the giving in `test_carry_on.py`, `test_mandate_giving_steps.py` and `test_page_mandate.py`; holds, lifts and waits in `test_mandate_next.py`, `test_mandate_lifts.py`, `test_mandate_cases.py` and `test_mandate_sweep.py`; the hook in `test_stand_in_carry.py` and `test_stand_in_carry_faults.py`; the grant in `test_mandate_grants.py`; `amoeba rm` in `test_set_up_remove.py`; markup in `mandates.test.tsx`
  - Technical: door version 15 and schema 31: `test_migration_031.py`, `test_schema_30_start.py`
  - The prompts with no mandate: `test_mandate_grants.py::test_the_mandates_part_is_all_that_it_adds`. The replay's hash: `test_run_mandate.py::test_other_words_about_a_mandate_end_only_a_run_that_has_one` holds that a mandate's words do not enter it, and computed today it is still the one of `8bee840a` (10.4). The bar of D10: run `20270101T021517Z` (10.6)
  - Load: `test_door_load.py` with ten carrying sessions and `test_mandate_load.py` with 200 mandates (12.1); the look by its indexes alone: `test_mandate_next_step.py::test_a_look_reads_by_indexes_alone`
  - Each `HoldReason` has a text (`test_mandate_questions.py`), a rule for lifting (`test_mandate_lifts.py::test_each_reason_has_a_rule_for_lifting`) and a part of the list (`test_mandate_needs_you.py::test_each_hold_is_an_entry_that_stalls_its_mandate`)
  - The pinning tests were updated with what they pin, and no test outside `tests/live` calls a model
  - Integration: door version 14 is refused with the text to upgrade: `test_mandate_across_machines.py`
  - A session with no mandate pays one more call and is otherwise as before: `test_a_session_with_no_mandate_pays_one_call_to_the_hub`, and the older tests of decisions, cases and answers
  - A laptop that joins brings its mandates: `test_adoption_load.py::test_the_laptops_mandates_are_kept_under_its_new_name`
  - New files over 300 lines: `operations/steps/mandates.py` (311), the steps of one record in one place. The rest are tests, each of one module or one table of rules, in which a split would part a rule from its cases: `test_mandate_next_step.py` (475), `test_carry_on.py` (468), `test_mandate_next.py` (446), `test_mandate_sweep.py` (413), `test_mandate_giving_steps.py` (409), `test_mandate_ends.py` (383), `test_mandate_live.py` (355), `test_migration_031.py` (354), `test_mandate_words.py` (350), `test_mandate_cases.py` (335), `test_stand_in_carry.py` (330), `test_stand_in_carry_faults.py` (329), `test_plan_gather.py` (323), `test_mandate_lifts.py` (318), `test_mandate_grants.py` (311)
  - Source files that this slice took over 300: `operations/list_view.py` (310) and `operations/answer_case.py` (329), whose new parts are already in `list_mandates.py` and `answer_mandate.py`. Over 300 before it and grown by more than 20: `store/cases.py` (383 to 437), `operations/grants.py` (355 to 377), and the page's `constants.ts` and `samples.ts`, each a list. The others grew by 13 lines at most. Splitting those is no part of this slice
  - Found at close-out, tests and a page test that were not named above. Taken over 300: `test_stand_in_turn.py` (288 to 391), `test_run_list.py` (300 to 363), `test_claude_call.py` (221 to 339), `page/fixtures/fixtures.test.ts` (298 to 304). Over 300 before it and grown by more than 20: `test_page_fixtures.py` (610), `test_door_steps_load.py` (533), `test_adoption_load.py` (504), `test_git_read.py` (459), `test_schema_holds_no_mirrored_state.py` (444), `test_grants.py` (347), `test_set_up_remove.py` (343), `needs-you.test.tsx` (336). Each has the tests of one module or one rule, and the new cases share its helpers, so they stay whole
  - The whole suite failed once, in `test_of_two_machines_that_ask_at_once_one_claims_the_step`. The test used each machine's random token as its call id, and a token that begins with `-` is no call id. It now uses the machine's name. After that the whole suite, the load group (30), the page's four commands (448 tests) and the walkthrough passed
  - Left as it is: `test_adoption_load.py:188` makes a call id of a token's first five characters, which can fail in the same way now and then. It is from before this slice

**Commit**: `docs: refine the walkthrough of slice 325`
