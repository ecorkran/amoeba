---
docType: review
layer: project
reviewType: tasks
slice: needs-you
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/383-tasks.needs-you.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261220
dateUpdated: 20261220
reviewedSha: e5de712c885bfe060956e03fca6964bd666849e1
reviewedBlob: 9e368b76ea6c2ac6d813151fdd14aed343e5f98a
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 77
injected:
  - key: input
    path: "project-documents/user/tasks/383-tasks.needs-you.md"
    chars: 40720
    sha256: 3767ed5b72ed881cb824e7e2c833f4d8a30588fb2b85c93cfe2d56ca4fbdcc71
    whole: true
  - key: against
    path: "project-documents/user/slices/383-slice.needs-you.md"
    chars: 40425
    sha256: 87adb9d3f386d18de24479d1f72e1ba5a5bee16670445120c21abe4019db6b7e
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/operations/steps/work.py"
  - "src/amoeba/operations/work_start.py"
  - "src/amoeba/store/machine_runs.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/operations/pause_observed.py"
  - "src/amoeba/operations/status_runs.py"
  - "src/amoeba/operations/runs_document.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/cli/render/waiting.py"
  - "src/amoeba/operations/run_gather.py"
  - "src/amoeba/operations/run_lookups.py"
  - "src/amoeba/upstream/squadron/run_list.py"
  - "src/amoeba/upstream/squadron/run_file.py"
  - "src/amoeba/upstream/bounded_text.py"
  - "src/amoeba/operations/resume_timing.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/store/work.py"
  - "src/amoeba/operations/steps/models.py"
  - "src/amoeba/operations/steps/model_base.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/hub/call_work.py"
  - "src/amoeba/store/schema/008_waiting_on_request.sql"
  - "src/amoeba/store/schema/004_answer_via.sql"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/store/adoption.py"
  - "tests/store/schema_17.py"
  - "src/amoeba/operations/answer.py"
  - "src/amoeba/store/machine_removal.py"
  - "src/amoeba/cli/hub_init_command.py"
  - "src/amoeba/cli/init_command.py"
  - "src/amoeba/cli/render/commands.py"
  - "src/amoeba/operations/dismiss.py"
  - "src/amoeba/store/question_closing.py"
searches:
  - "grep DOOR_VERSION\\s*=|EXPECTED_SCHEMA_VERSION\\s*= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class Door|class RefusalCode|STEP_CALLS|WRITING_STEPS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def _parse_via|def work_waiting|class ResumeWork|def _pause_of|class PauseClass|def remove_machine|def put_machine_runs|def claim_work|def start_claimed|def _start_one in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def close_machine_work|def delete_checkouts_on_machine|QUESTION|RUN_FILE_UNREADABLE in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def run_facts_needed|def classify_pause in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep NOT_WAITING|not_waiting|class Step\\b|needs_config|keeps_result|class RefusalCode|RefusalCode\\.\\w+:\\s*\\d{3} in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def answer_command|def dismiss_command|def handle_pause_command|def status_command|def render_result|def render_status in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep GATHER_WORKERS|RUNS_GATHER_SECONDS|CF_GET_TIMEOUT_SECONDS|RUN_POLL_TIMEOUT_SECONDS|def gather_runs|def open_runs|def list_runs|def cut_to_bound|def read_run_facts|class ListedCheckpoint|class ListedRun\\b|class RunFacts|def sweep_scope|def judge_in|def sweep_candidates_on_machine|def latest_rows_by_r\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep STDERR_TAIL_LIMIT_BYTES\\s*[:=]|_SECONDS\\s*[:=]\\s*[0-9.]+|TIMEOUT\\w*\\s*[:=]\\s*[0-9.]+ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {tests/store/test_schema_holds_no_mirrored_state.py,tests/operations/work_support.py,tests/hub/test_session_calls.py,tests/operations/test_work_waiting.py,tests/operations/test_claim_work.py,tests/test_json_unchanged_269.py,tests/operations/test_served.py,tests/cli/test_parser_names.py,tests/mcp_ser\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep class StatusResult|class MachineEntry|CLI_ONLY_COMMANDS|cli_only|listed=False|MAX_WORK_PER_CLAIM\\s*[:=]|^CALL_ORDER|def record_answer|def _by_machine|def add_pm_answer|^def dismiss|def place_runs|def judge_in|def sweep_scope|def apply_sweep|def _pause_of|def classify_runs|hub_door_version:|machines:\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status_models.py"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/waiting.py"
  - "list_files {page/fixtures/full.json,page/src/data/*.ts,page/package.json,src/amoeba/cli/view_local.py,src/amoeba/hub/view_calls.py,src/amoeba/operations/page_calls.py,src/amoeba/store/session_reports.py,src/amoeba/operations/shown_commands.py,src/amoeba/cli/report_machine_command.py,tests/browser/*.py,tests/lo\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep PAGE_CALLS|ActingOwner|act_as_owner|two_machine_hub|schema_20|ADDRESSES|session_reports|notify_poll_seconds|view_sign_in_hours|open_hub_store|test_view_routes|DOOR_VERSION.{0,20}8|022|021_ in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep notify_poll_seconds|open_state_store|run_after_step|LocalSteps|NoActingMachineError|class Transaction|def caller|def acting in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def owner_for|def acting|def caller|class ActingMachine|class ActingOwner|def write\\(|def read\\(|def call_scope|def open_for_reading|def act_as in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION` |door version|schema_20|schema_21|019_|020_|021_|PAGE_CALLS|ActingOwner|act_as_owner|two_machine_hub|test_view_routes|session_reports\\.py|store/session_reports|ADDRESSES in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep sqlite_sequence|def empty_records|DELETE FROM answers|DELETE FROM in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files tests/store/schema_*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep waiting_on_machine|WAITING_ON_MACHINE|def add_pm_answer|via: Door|class DeclineReason|STARTS_EXHAUSTED|class AnswerRecorded|class DismissResult|class AnswerResult in /Users/manta/source/repos/manta/amoeba/src"
  - "grep RELEASE_QUESTIONS_OF_MACHINE\\s*[:=]|def add_missing_keys|TOP_LEVEL_KEYS\\s*[:=]|def load_config|class ToolSpec|READ_ADVICE\\s*[:=]|takes_directory|IN_PROCESS|MAX_WORK_PER_CLAIM\\s*[:=]|def question_machine|def mark_not_delivered|def sweep_candidates_on_machine|def claim_resume|def count_resume_start in /Users/manta/source/repos/manta/amoeba"
  - "grep missing_keys|add_missing|def register_hub_init|def run_init\\b|def _init_config|starter_config in /Users/manta/source/repos/manta/amoeba"
  - "grep amoeba retract|def retract|runs prune|run --resume|no-pause-hook|--resume in /Users/manta/source/repos/manta/amoeba"
  - "grep starter|fill_missing|config\\.yaml|def plan_hub_init|def write_hub_init|starter_written in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/init.py"
  - "grep def unplaced_section|def is_unhandled|def other_runs_section|^from|^import in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/runs.py"
  - "grep def dismiss_question|def find_question|def latest_answer in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep Go back a version|no-pause-hook|\\\"--yes\\\"|--yes|EMPTY_ACTION|\\\"empty\\\"|def restore|restore in /Users/manta/source/repos/manta/amoeba"
  - "grep Go back a version|no-pause-hook|prune in /Users/manta/source/repos/manta/amoeba"
  - "list_files {src/amoeba/operations/names.py,src/amoeba/operations/served_runners.py,src/amoeba/operations/served_types.py,src/amoeba/operations/wiring_results.py,src/amoeba/wiring_results.py,src/amoeba/cli/commands.py,src/amoeba/cli/parser.py,src/amoeba/cli/render/dispatch.py,src/amoeba/operations/steps/limits.\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep AUTOINCREMENT|REFERENCES answers|answers_owner|CREATE TRIGGER.*answers|CREATE INDEX.*answers in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep hub_door_version|machines:|needs_you|waiting_on_pm:|unplaced_runs in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status_models.py"
  - "grep webkit|WebKit|firefox|chromium in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/380-tasks.browser-door.md"
  - "grep apply_sweep|judge_in|def sweep_scope in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/question_sweep_scope.py"
  - "grep complete slice 2[0-9]{2} in /Users/manta/source/repos/manta/amoeba/.git"
  - "grep two_machine|two-machine in /Users/manta/source/repos/manta/amoeba"
  - "grep QUOTED_DATA_NOTICE\\s*[:=]|def checkouts_on_machine|def place_runs in /Users/manta/source/repos/manta/amoeba/src/amoeba"
sectionsInDocument: 21
sectionsCovered: 21
effort: xhigh
turns: 80
promptTokens: 7261983
cachedTokens: 6608209
cacheWriteTokens: 653704
completionTokens: 168814
durationSeconds: 957.2
costUsd: 1.307954
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: contract
    summary: "Unhandled paused questions lose their question text"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:211"
  - id: F002
    severity: concern
    category: existing-code
    summary: "`_pause_of` does not report an unreadable run file for a BLOCKED run"
    location: "src/amoeba/operations/status_runs.py:173-178"
  - id: F003
    severity: concern
    category: existing-code
    summary: "Section 5.1 starts `open_runs` in the thread pool"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:133"
  - id: F004
    severity: concern
    category: coverage
    summary: "The 5.2 timing sum leaves out two terms and gives 133, not 176"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:136"
  - id: F005
    severity: concern
    category: sequencing
    summary: "The `answers` rebuild loses the sequence when the store was emptied"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:84"
  - id: F006
    severity: concern
    category: sequencing
    summary: "Section 6 hands out report work that `_start_one` ignores until section 8"
    location: "src/amoeba/operations/work_start.py:67"
  - id: F007
    severity: concern
    category: coverage
    summary: "Section 6.2 does not say that `claim_work` writes the claim"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:145"
  - id: F008
    severity: concern
    category: sequencing
    summary: "A section 13 test needs section 14"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:238"
  - id: F009
    severity: concern
    category: scope
    summary: "Section 13.2 leaves out `cli/render/runs.py`"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:234"
  - id: F010
    severity: concern
    category: coverage
    summary: "One design Test Case is only partly covered"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:205"
  - id: F011
    severity: concern
    category: error-handling
    summary: "Section 4.1 has no fallback when no real `awaits_human` run file exists"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:121"
  - id: F012
    severity: note
    category: existing-code
    summary: "Section 9.2 calls `status_command` \"new\""
    location: "project-documents/user/tasks/383-tasks.needs-you.md:189"
  - id: F013
    severity: note
    category: scope
    summary: "Section 8.1 does not say whether `report-machine` runs an after-step"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:176"
  - id: F014
    severity: note
    category: scope
    summary: "`run_gather.py` is near the 300-line limit"
    location: "src/amoeba/operations/run_gather.py"
  - id: F015
    severity: note
    category: existing-code
    summary: "New fields should have defaults"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:233"
  - id: F016
    severity: pass
    category: contract
    summary: "The precondition matches the repo's merge messages"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:40"
  - id: F017
    severity: pass
    category: contract
    summary: "Names and numbers from 380–382 agree"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:10"
  - id: F018
    severity: pass
    category: coverage
    summary: "Tests follow their implementation, and existing tests are covered"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:146"
---

# Review: tasks — slice 383

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Unhandled paused questions lose their question text

Section 11.2 says `text` is `stopped_because`, or null. The API Contracts define an entry's `text` as "the question, the session's line, or why the run stopped" (design line 290). For an `unhandled` question, `stopped_because` is null, so the PM sees a listed question with no question text. The data is already there: `RunCheckpoint.question` is in `src/amoeba/operations/runs_document.py:63-68`, and `_checkpoint_entry` carries it in `status_runs.py:145-152`. Fix: `text` is the checkpoint's question for an agent question, and `stopped_because` for the other kinds.

### [CONCERN] `_pause_of` does not report an unreadable run file for a BLOCKED run

Section 11.1 says `pause_of` is `_pause_of` unchanged, and the design says it "gives `RUN_FILE_UNREADABLE` before `classify_pause` when the document says the run file could not be read" (design line 166). The code only reads the run file when `run_facts_needed` is true (`pause_class.py:40-45`), which is an agent question with text and no row. For an `awaits_human` run, `classify_run_only` returns `OTHER_CHECKPOINT` first, so no problem is reported. The BLOCKED-with-unreadable-file test (design line 469; task 11.3 line 215) would then show "stop reason not recorded". Fix: 11.1 should say `pause_of` checks `run_file_problem` for every paused run. That also changes `status`'s output for unreadable `awaits_human` runs.

### [CONCERN] Section 5.1 starts `open_runs` in the thread pool

Task 5.1 says the listing and `open_runs` "start together in the pool". `src/amoeba/operations/run_gather.py:13-14` documents that `open_runs` runs on the calling thread "because it holds the store connection", and `gather_runs` calls it there at line 104. Fix: submit only `list_runs` to the pool, and call `open_runs` on the calling thread, as `gather_runs` does.

### [CONCERN] The 5.2 timing sum leaves out two terms and gives 133, not 176

The three named terms are the listing (30 s), `RUNS_GATHER_SECONDS` (60 s) and the step call (43 s), which sum to 133. The design's 176 also needs the `open_runs` call bound, which overlaps the listing (43 s, `src/amoeba/wire/times.py:23`), and a `cf` lookup started just before the 60 s cutoff, which can run its 30 s `CF_GET_TIMEOUT_SECONDS` longer (`run_lookups.py:52-55` checks only before a start). 43 + 90 + 43 = 176. The instruction "if the sum is not 176, write the real figure in D6" would replace the correct figure with 133, and the test would then pass without checking anything. Fix: name all four terms.

### [CONCERN] The `answers` rebuild loses the sequence when the store was emptied

Dropping `answers` removes its `sqlite_sequence` row, so the old value must be read before the `DROP`. Setting it afterwards with an UPDATE does nothing when no rows were copied. That is the emptied-store case in 1.3 (line 90; design line 482), because `empty_records` uses plain `DELETE FROM` (`src/amoeba/store/adoption.py:79, 177-188`), which leaves the sequence in place. Fix: capture the old value before the `DROP`, write it with an INSERT or REPLACE on the new table, and keep `AUTOINCREMENT` on the new table's definition.

### [CONCERN] Section 6 hands out report work that `_start_one` ignores until section 8

`_start_one` has no default case. A `ReportMachineItem` falls through without a log or an error. The section 6 commit (task line 154) therefore ships claims that nothing runs, and no section 6 test checks the start. Fix: add the `_start_one` case in section 6, or merge the section 6 and 8 commits.

### [CONCERN] Section 6.2 does not say that `claim_work` writes the claim

Design D6 says `claim_work` sets `report_claim_id` and `report_claimed_at` in the same transaction (design line 237). Task 6.1 defines `claim_report` with the compare-and-set, but 6.2 never calls it. Without that write, every call hands out the report again, and one claimant per interval fails. Fix: 6.2 must call `claim_report` inside `claim_work` (`src/amoeba/operations/steps/work.py:81-90`).

### [CONCERN] A section 13 test needs section 14

The 13.4 bullet tests `/view/call/needs_you`, which does not exist until section 14. Section 13's commit must pass the whole suite. Fix: remove that half from 13.4; 14.4 already covers it.

### [CONCERN] Section 13.2 leaves out `cli/render/runs.py`

The **Unplaced runs** section (`unplaced_section`, `src/amoeba/cli/render/runs.py:46`), `is_unhandled` (line 116, used by the paused section of `waiting.py`) and **Other runs** (`other_runs_section`, line 96) all live in `runs.py`, not `waiting.py`. "Other runs shows every run that has no entry" can only be done in `runs.py`. Fix: name `runs.py` in 13.2.

### [CONCERN] One design Test Case is only partly covered

The design's Test Case "`amoeba hub rm` on a machine: its paused runs and questions leave the list" (design line 484) is covered in 10.3 for questions only. Nothing asserts that paused runs leave; `remove_machine` deletes them (`src/amoeba/store/machines.py:297`). Fix: add that assertion to 11.3 or 10.3.

### [CONCERN] Section 4.1 has no fallback when no real `awaits_human` run file exists

The step says to copy a run file from `~/.local/state/squadron` "or wherever sq keeps run files", with no instruction for the case where none exists. An agent could write the JSON by hand, which defeats the fixture, since it must match the format Squadron writes. Fix: produce one with a real `sq` run (the design's walkthrough step 2 pattern, with the cheap model call already authorized), or stop with an error. Never write it by hand.

### [NOTE] Section 9.2 calls `status_command` "new"

`status_command(*, as_json, show_all)` already exists at `src/amoeba/cli/render/commands.py:81`. The entry should say to reuse it rather than add a second function with that name.

### [NOTE] Section 8.1 does not say whether `report-machine` runs an after-step

`resume-run` runs none (`src/amoeba/cli/main.py:116`), and `record-said` runs none. The child should run none as well. The plan should say so.

### [NOTE] `run_gather.py` is near the 300-line limit

The file is about 276 lines. Sections 4.2 and 5.1 add to it. Task 5.1 should name the module for `gather_report_runs`, or say where the shared helper goes.

### [NOTE] New fields should have defaults

`StatusResult`'s existing fields have defaults (`src/amoeba/operations/status_models.py:316-317`). Giving `needs_you`, `needs_you_elsewhere` and `waiting_work` defaults avoids changing every test constructor. The same applies to `RunFacts.stopped_because` and `ListedCheckpoint.reason`.

### [PASS] The precondition matches the repo's merge messages

Merge commits are written as "docs: complete slice NNN ...", so the `grep -iE "complete slice 38(0|1|2)"` check works. The `021_*` file check is also correct.

### [PASS] Names and numbers from 380–382 agree

The plan's schema numbers (019–021, then 022), door version 8 after 381, `PAGE_CALLS`, `ActingOwner`, `two_machine_hub` and `schema_20.py` match the 380–382 task files. The pre-existing names it cites also exist: `owner_for` is new; `NoActingMachineError`, `run_after_step`, `notify_poll_seconds`, `QUOTED_DATA_NOTICE`, `checkouts_on_machine` and `place_runs` are in `src`. `dismiss` on an unresumed answer closes it (`store/question_closing.py:100-117`), so the `waiting_work` exit holds.

### [PASS] Tests follow their implementation, and existing tests are covered

Every test task follows its implementation. The rigs that the new `work` flag would break (`test_claim_work.py:65-67`, `test_after_step_starts.py`, `test_session_calls.py`) are named in 6.3, and the rule for mechanical updates covers the rest. The proportionality is fine: 308 lines against a 535-line design, one file, and test lists that mirror the design's Test Cases.

### Run Digest

- Response length: 24371 chars
- Response is newline-free: no
- Tool calls made: 77
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 80
- Tokens — prompt / cached / cache write / completion / reasoning: 7261983 / 6608209 / 653704 / 168814 / not computed
- Duration: 957.2 s
- Cost: $1.31 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 18
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 18
- Finding-shaped matches — surviving validation: 18
