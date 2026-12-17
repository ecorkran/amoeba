---
docType: review
layer: project
reviewType: slice
slice: needs-you
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/383-slice.needs-you.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261217
dateUpdated: 20261217
reviewedSha: e9bc578bee4611f68edf6fbdc91fe3ebd60d46d5
reviewedBlob: aae6c036b949d202523b2431270f6262e37398d3
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 74
injected:
  - key: input
    path: "project-documents/user/slices/383-slice.needs-you.md"
    chars: 38240
    sha256: 927be79de26e9d912f77d9d78900f81ac0906082bb8f093127a132773bf81121
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 33329
    sha256: f97db319fd52e678b8a10ca22cec23f1ba75cee1e0f696eb9da805ae1ddfdeeb
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/upstream/bounded_text.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/store/store.py"
  - "src/amoeba/operations/pause_class.py"
  - "src/amoeba/operations/status_runs.py"
  - "src/amoeba/operations/runs_document.py"
  - "src/amoeba/upstream/squadron/run_file.py"
  - "src/amoeba/operations/run_gather.py"
  - "src/amoeba/cli/render/runs.py"
  - "src/amoeba/operations/answer.py"
  - "src/amoeba/store/question_closing.py"
  - "src/amoeba/operations/dismiss.py"
  - "src/amoeba/operations/steps/work.py"
  - "tests/test_json_unchanged_269.py"
  - "tests/store/test_migrations.py"
  - "tests/operations/test_work_waiting.py"
  - "tests/operations/test_claim_work.py"
  - "tests/hub/test_session_calls.py"
  - "src/amoeba/operations/question_judge.py"
  - "src/amoeba/operations/question_sweep_scope.py"
  - "tests/live/pause/test_hook_live.py"
  - "src/amoeba/store/questions.py"
  - "src/amoeba/store/answers.py"
  - "tests/fixtures/squadron/run_file_schema5.json"
  - "src/amoeba/cli/render/waiting.py"
searches:
  - "list_files **/store/schema/*.sql in ."
  - "grep classify_pause|def judge_in|def _pause_of|def place_runs|class OpenRun|def cut_to_bound|starts_exhausted|class ActingOwner|PAGE_CALLS|def open_for_reading|def call_scope|CALL_ORDER|def _parse_via|def owner_for|notify_poll_seconds|machine_report|report_claim in ."
  - "grep EXPECTED_SCHEMA_VERSION|^def classify_pause|def classify_pause|def judge_in|JUDGE|def _pause_of|def place_runs|class OpenRun|def cut_to_bound|starts_exhausted|class ActingOwner|^PAGE_CALLS|def open_for_reading|def call_scope|CALL_ORDER|def _parse_via|def owner_for|notify_poll_seconds|machine_report_\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/**/{run_file,run_list,store/machine_runs,store/questions,store/session_reports,page_calls,view_calls,view_local,commands,shown_commands,waiting,names,served_runners,served_types,protocol,times,tools,parser,wake_command,dispatch,work_start,report_machine,run_gather,needs_you,needs_you_runs\u2026 in ."
  - "grep CREATE TABLE|AUTOINCREMENT|via|sqlite_sequence|TRIGGER in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep STDERR_TAIL_LIMIT_BYTES\\s*[:=]|REFERENCES answers|REFERENCES \\w+\\(seq\\)|class Door|PAGE\\b|CLI = |MCP = |class ActingMachine|class ActingOwner|def acting|def owner_for|def open_for_reading in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files {tests/test_json_unchanged_269.py,tests/store/test_migrations.py,tests/test_contract_docs.py,tests/user_configs.py,tests/mcp_server/presence_rig.py,tests/cli/render/test_waiting.py,tests/cli/test_parser_names.py,tests/operations/test_served.py,tests/mcp_server/test_tools.py,tests/wire/test_protocol.\u2026 in ."
  - "grep DOOR_VERSION|door_version\\s*[:=]|DOOR_VERSION\\s*[:=]|def classify_run_only|CLAIM_STALE|PROMPT_ONLY|awaits_human|AWAITS_HUMAN in /Users/manta/source/repos/manta/amoeba/src"
  - "grep DOOR_VERSION: Final|Waiting on you|Paused, not handled|Unplaced runs|waiting_on_pm|unplaced_runs|notice|\"runs\"|schema_version|SCHEMA_VERSION|actions|error in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/times.py /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/waiting.py /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron/run_file.py /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status_models.py"
  - "grep read_run_facts|run_file_problem|Waiting on you|Paused, not handled|Unplaced runs|DOOR_VERSION: Final|\"waiting_on_pm\"|\"unplaced_runs\" in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def dismiss|def record_answer|def add_pm_answer|\\.acting\\(|act_as\\(|def claim_work|def work_waiting|class ResumeOutcome|REFUSED|NOT_DELIVERED|WAITING_ON_MACHINE|LIMIT|_ITEMS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep MAX_WORK_PER_CLAIM: Final|MAX_AUTOMATIC_STARTS: Final|EXPECTED_SCHEMA_VERSION|DOOR_VERSION ==|== 7|== 18|DOOR_VERSION\\)|== 17|schema_version.*18|\"0*18\"|len\\(.*schema|migration_files|test_json_unchanged in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/**/readable_baseline*.py in ."
  - "grep notify_poll_seconds:|session_heartbeat_seconds:|answering_wait_seconds:|work_waiting|ClaimWorkReply\\(|items == \\(\\)|\\\"work\\\": (False|True)|assert .*\\.work is|work=False|work is False|work_flag in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep notice|on_pause_command|no-pause-hook|--run-id|\"-p\"|init --lite in /Users/manta/source/repos/manta/amoeba/src /Users/manta/source/repos/manta/amoeba/tests/readable_baseline.py"
  - "grep notice|on_pause_command|no-pause-hook in /Users/manta/source/repos/manta/amoeba/src"
  - "grep machine_runs|report|def open_rig|def claim|def waiting|BASELINE_DIR\\s*=|notice in /Users/manta/source/repos/manta/amoeba/tests/operations/work_support.py"
  - "grep BASELINE_DIR\\s*=|BASELINE_CALLS|notice in /Users/manta/source/repos/manta/amoeba/tests/readable_baseline.py"
  - "grep \\b01[9]_|\\b02[01]_|schema 2[01]|schema_version|DOOR_VERSION|door version|hub init.*adds|adds the key|as it does other|add_missing|missing key|Go back a version|def restore|\"restore\"|sign-out-all|runs prune|\"prune\" in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep \\b01[89]_|\\b02[01]_|schema 2[01]|door version|DOOR_VERSION|hub init|adds the key|adds it|Go back a version|migration in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "grep Go back a version|def restore|\\\"restore\\\"|prune|sqlite_sequence|machine_report|notice|stop reason in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep 021|migration|DOOR_VERSION|door version|schema/|config\\.yaml|required key|joined machine in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/382-slice.agents-board.md"
  - "grep schema|migration|EXPECTED_SCHEMA|version in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "grep timeout|TIMEOUT|_SECONDS\\s*[:=]|seconds= in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron/run_list.py"
  - "grep timeout|TIMEOUT|_SECONDS\\s*[:=]|notice in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/run_gather.py"
  - "grep class RunFate|RunFate\\(|def .*fate|left_out|LeftOut\\(|MAX_RUNS|_LIMIT\\b|MAX_REPORT|limit.*paused|paused.*limit in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep squadron\\.toml|no-pause-hook|--lite|-p model|on_pause|\\\"add\\\"|notice in /Users/manta/source/repos/manta/amoeba/tests/live"
  - "grep notice|class StatusResult|BASELINE_DIR in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status_models.py"
  - "grep BASELINE_DIR\\s*(=|:)|BASELINE_DIR\\b.*import|readable_baseline/ in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep on_pause_command|squadron\\.toml|no-pause-hook|--run-id in /Users/manta/source/repos/manta/amoeba/tests/live/pause"
  - "grep \"notice\"|\"paused_runs\"|\"unplaced_runs\": \\[\\]|\"pause\": \"|\"unplaced_runs\": \\[$|Paused in /Users/manta/source/repos/manta/amoeba/tests/fixtures/before_269"
  - "grep \"notice\"|\"unplaced_runs\"|\"waiting_on_pm\"|\"runs\"|Paused|\"paused in /Users/manta/source/repos/manta/amoeba/tests/fixtures/before_269/status.json"
  - "grep Go back a version|def restore|\\\"restore\\\"|\\\"retract\\\"|\\\"decisions\\\"|\\\"empty\\\"|\\\"handle-pause\\\"|\\\"said\\\"|\\\"view\\\"|\\\"view\\\"|\\\"rm\\\"|\\\"prune\\\"|sign-out-all in /Users/manta/source/repos/manta/amoeba"
  - "grep list_runs\\(|timeout_seconds=|LOOKUP_TIMEOUT|LISTING_TIMEOUT|_TIMEOUT_SECONDS\\s*[:=]|def find_question in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep FIND_QUESTION|SELECT_QUESTION_AT_PAUSE|LATEST_QUESTION in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep joined|hub\\.yaml|required|missing|def load_user_config|extra=|model_config in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "grep load_user_config\\(|def require_config|USER_CONFIG_KIND\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep config_text|write_config|config\\.yaml|starter_config in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep awaits_human in /Users/manta/source/repos/manta/amoeba"
  - "grep tests/browser|tests/.*browser in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep awaits_human|reason|checkpoint in /Users/manta/source/repos/manta/amoeba/tests/fixtures/sq_outcomes/paused_awaits_human.json"
  - "grep HANDLED_BY_HANDLE_PAUSE\\s*(:|=)|ANSWERED_UNRESUMED|class PauseClass in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep waits on him|handed back|could not be handed|reopen|answer.*state|state.*answer|closed question in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
sectionsInDocument: 39
sectionsCovered: 39
effort: xhigh
turns: 75
promptTokens: 7023850
cachedTokens: 6746008
cacheWriteTokens: 277764
completionTokens: 165409
durationSeconds: 700.0
costUsd: 0.895391
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: fail
    category: architecture-boundary
    summary: "Page answers can reopen any question, not only those that wait on him"
    location: "project-documents/user/slices/383-slice.needs-you.md:213"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F002
    severity: concern
    category: test-impact
    summary: "Existing work-flag and claim tests break under D6 and are not in the test list"
    location: "tests/operations/test_work_waiting.py:39-40"
  - id: F003
    severity: concern
    category: state-exit
    summary: "A stale claim on a machine that does not call is listed nowhere"
    location: "project-documents/user/slices/383-slice.needs-you.md:174"
  - id: F004
    severity: concern
    category: state-exit
    summary: "Answers waiting for an absent machine are listed nowhere, and `status` loses a line it shows today"
    location: "project-documents/user/slices/383-slice.needs-you.md:152"
  - id: F005
    severity: concern
    category: success-criteria
    summary: "The listing bound and the walkthrough's \"three minutes\" are shorter than the mechanism allows"
    location: "project-documents/user/slices/383-slice.needs-you.md:388"
  - id: F006
    severity: concern
    category: wrong-claim
    summary: "The 176-second floor rests on timeouts the code does not have"
    location: "project-documents/user/slices/383-slice.needs-you.md:235"
  - id: F007
    severity: concern
    category: under-specification
    summary: "The config key's scope for joined machines is not stated"
    location: "project-documents/user/slices/383-slice.needs-you.md:235"
  - id: F008
    severity: concern
    category: under-specification
    summary: "The stop-reason source is unnamed, and an unreadable file would look like \"not recorded\""
    location: "project-documents/user/slices/383-slice.needs-you.md:183"
  - id: F009
    severity: concern
    category: proportionality
    summary: "The UI section fixes layout and copy the page owns, and a count the slice does not need"
    location: "project-documents/user/slices/383-slice.needs-you.md:315"
  - id: F010
    severity: note
    category: dependency
    summary: "The migration number and door version assume 380–382 land first, which the design does not say"
    location: "project-documents/user/slices/383-slice.needs-you.md:69-75"
  - id: F011
    severity: note
    category: clarity
    summary: "\"`dismiss` inserts nothing and does not change\" is inaccurate"
    location: "project-documents/user/slices/383-slice.needs-you.md:222"
  - id: F012
    severity: note
    category: clarity
    summary: "Entries sort on two clocks"
    location: "project-documents/user/slices/383-slice.needs-you.md:150"
  - id: F013
    severity: note
    category: clarity
    summary: "The \"Threads\" row in D4's table is unclear"
    location: "project-documents/user/slices/383-slice.needs-you.md:208"
  - id: F014
    severity: note
    category: nfr
    summary: "The load-case bounds are named but not stated"
    location: "project-documents/user/slices/383-slice.needs-you.md:397"
  - id: F015
    severity: note
    category: test-coverage
    summary: "Two plausible edge cases are missing from Test Cases"
    location: "project-documents/user/slices/383-slice.needs-you.md:479-513"
---

# Review: slice — slice 383

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Page answers can reopen any question, not only those that wait on him

380-arch line 110 limits a sign-in to answering "a question that waits on him or whose answer could not be handed back". Line 213 makes the page's `answer` a `PAGE_CALLS` entry that only requires `paused_at`, and line 525 states "`answer` reopens a closed question". The code allows it: `find_question` returns the question in any state (`src/amoeba/store/questions.py:94-100`), `record_answer` checks no state (`src/amoeba/operations/answer.py:153-172`), and `add_pm_answer` sets the question answered "from any state" (`src/amoeba/store/answers.py:137`, `:157-160`). So a page answer can target a dismissed or run-gone question, or a question already resumed, and the answer enters precedent (line 519). Line 215's "may have been recorded" retry would send the same answer again. The 380 slice does not narrow this either. Fix: have the page's `answer` refuse unless the question is `waiting_on_pm`, `waiting_on_request`, or `answered` with a refused or undelivered latest answer, and add a test line for a resumed question and a closed one.

### [CONCERN] Existing work-flag and claim tests break under D6 and are not in the test list

D6 (line 229) makes a machine that never reported due at its first call, and `work_waiting` gains that check. The rig seeds no report rows (`tests/operations/work_support.py`), so its machine is always due. These assertions then fail: `test_work_waiting.py:39-40` (no work on an empty store), `:158-161` and `:164-170`. `tests/operations/test_claim_work.py` asserts `items == ()` at lines 67, 98, 116, 131 and others, and the kinds list `["resume", "handle_pause", "handle_pause", "wake"]` at line 81; a `report_machine` item breaks each. `tests/hub/test_session_calls.py:258-273` asserts the flag is False for held-off rows, and under D6 it is True whenever the report is due. The design does not say whether the hold-off covers the report. The list at lines 398–403 names none of these, though line 404 requires the tests to pass. Fix: name them, decide whether a due report counts under the hold-off, and add the changes to the list.

### [CONCERN] A stale claim on a machine that does not call is listed nowhere

Line 174 drops stale claims because "Amoeba starts `handle-pause` for it by itself". That happens only when the owning machine claims work (`dead_claim_work` in `src/amoeba/operations/steps/work.py:139-163` is per machine). If the machine is asleep or off, the run stays paused, the question stays `claimed`, `_pause_of` returns `CLAIM_STALE` (`status_runs.py:179-180`, `pause_class.py:85-86`), and the list drops it. The state table (lines 126–132) has no row for a claimed question. The walkthrough row at line 557 says runs "stay", but they leave the list once the claim goes stale. Fix: list a stale claim with its machine's last call, as the other unhandled pauses are shown, and add the state to the table.

### [CONCERN] Answers waiting for an absent machine are listed nowhere, and `status` loses a line it shows today

Line 37 says the list holds "answers that could not be handed back to their run". Line 152 excludes any answer not yet handed over, which "becomes `refused` after three tries". That only happens when the machine calls. For a machine that is off, the answer is recorded and invisible. Its only exit is `amoeba hub rm` (lines 553, 561), which the PM has to know to run. The state table has no row for this state. Line 174 says only the stale claim changes in `status`. But `HANDLED_BY_HANDLE_PAUSE` is `{UNHANDLED, CLAIM_STALE, ANSWERED_UNRESUMED}` (`src/amoeba/operations/status_runs.py:44-50`), and `ANSWERED_UNRESUMED` covers an undelivered answer (`pause_class.py:23-24`, `:92-94`, shown as "an answer was recorded but not delivered" in `cli/render/waiting.py:70`). Today's `status` shows these under "Paused, not handled". The new design shows them nowhere and does not say so. Fix: list an undelivered answer with its machine's last call, or state the change and its exit, and correct line 37 or line 152.

### [CONCERN] The listing bound and the walkthrough's "three minutes" are shorter than the mechanism allows

Line 388 requires a run paused where nobody runs `status` to be "listed within `machine_report_seconds`". Line 229 makes a report due 180 s after the last report or claim. A run that pauses just after a report waits about 180 s for the next claim. The child then reads the runs and stores the report only after the lookups (`run_gather` builds the document after them), and line 235 allows up to about 176 s for that. So the wait is about 180 s plus one report's time, and up to about 356 s if the lookups are slow. The walkthrough's "Within three minutes" (line 440) is tighter still. The slice plan entry (`project-documents/user/architecture/380-slices.hub-view.md:107`) uses the same phrase. Fix: state the bound as the interval plus one report's time, and reword line 440.

### [CONCERN] The 176-second floor rests on timeouts the code does not have

Line 235 derives the lowest `machine_report_seconds` from "two calls at 43 each, then 60 for starting the lookups and 30 for the last of them", and says that is what a report takes. The code's run-list and read timeouts are 30 s: `RUN_POLL_TIMEOUT_SECONDS = 30.0` (`src/amoeba/operations/resume_timing.py:16`), passed to `list_runs` (`src/amoeba/operations/deps.py:88`), and `READ_TIMEOUT_SECONDS = 30.0` (`src/amoeba/operations/pause_context.py:61`). I found no 43 s or 60 s value on the gather's path. Name the constants the child will use with their values, and restate the bound from them. The 180-second floor may still hold, but its justification does not.

### [CONCERN] The config key's scope for joined machines is not stated

Line 235 calls `machine_report_seconds` "a required key in `config.yaml`" without naming its role. The loader treats every key as required and has no defaults (`src/amoeba/config/user_config.py:4`, `:65` with `extra="forbid"`), and `src/amoeba/wiring.py:127` loads `config.yaml` for local commands. Lines 262 and 549–551 add the key only on the hub (`hub init`) and on a machine with no hub (`amoeba init`). If a joined machine loads its `config.yaml`, an upgraded joined machine fails its commands with no step to fix it. The sibling 381 says its equivalent key is required and "A joined machine needs none" (`project-documents/user/slices/381-slice.session-report.md:250`). Also, D6 has the hub decide when a report is due (line 229), so a joined machine may not need the key. Fix: state which config carries it, and add the joined-machine step or confirm joined configs never load it.

### [CONCERN] The stop-reason source is unnamed, and an unreadable file would look like "not recorded"

Line 183 says the reason is "the error of the paused step's last action marked `awaits_human`" with no field path. The repo's schema-5 fixture has a per-action `awaits_human` and `error` (`tests/fixtures/squadron/run_file_schema5.json:30-31`) and a top-level `checkpoint.reason` (line 90) carrying the same text there. The design should name the field it reads. The fixture is Squadron 0.24.25 (line 36), not the 0.25.15 that line 183 cites, and I could not check 0.25.15 here. The reader's model (`src/amoeba/upstream/squadron/run_file.py:62-69`) ignores extra fields, so a new field would not break the existing facts, but the design should say the new read is optional. Otherwise a file that fails to parse yields `stopped_because` null, shown as "stop reason not recorded" (lines 183 and 379), the same text as a file with no error. Fix: name the field, say the read is optional, and add a test line for an unreadable file.

### [CONCERN] The UI section fixes layout and copy the page owns, and a count the slice does not need

The architecture gives presentation to the page: "How it looks is the PM's, and changes often" (380-arch line 87). This design fixes an ASCII layout (lines 317–342), a table of nine outcome strings (lines 351–361), and a count on every part (line 315). Neither the slice plan entry (`380-slices.hub-view.md:98-115`) nor 380-arch asks for the count. The states are behavior and belong in Test Cases as one line each, and the copy belongs to the page. Cut: the mockup, the copy table (keep its states as test lines), and the count on every part, unless the PM asks for it. The "Threads" row (line 208) can go with them.

### [NOTE] The migration number and door version assume 380–382 land first, which the design does not say

Migration 022 and "schema 21" (lines 89, 306, 396) assume migrations 019 (380), 020 (381) and 021 (382). The repo is at 018 with `EXPECTED_SCHEMA_VERSION = 18` (`src/amoeba/store/migrations.py:25`). `migration_files()` refuses a gap (`migrations.py:54-57`), so this slice cannot run before those three. Door 9 likewise assumes 381 takes door 8 (`381-slice.session-report.md:265-268`), and the code is at 7 (`src/amoeba/wire/times.py:13`). Name the three migrations and the door step in Prerequisites.

### [NOTE] "`dismiss` inserts nothing and does not change" is inaccurate

`dismiss` closes the question and sets the answer to `not_delivered` (`src/amoeba/store/question_closing.py:66-120`, `src/amoeba/operations/dismiss.py:92`). It writes two rows and takes no acting machine, so the owner can dismiss without `owner_for`. Say that.

### [NOTE] Entries sort on two clocks

`paused_run` uses Squadron's time "on that machine's clock" (line 150), while the list sorts "oldest first" across machines (line 143). A skewed machine clock reorders its entries. Activity uses the hub's clock (380-arch line 155). State which clock the list sorts on, or mark the age as reported.

### [NOTE] The "Threads" row in D4's table is unclear

"The page's four | Those machine calls use" does not say what the page's reads share. Say it, or cut the row.

### [NOTE] The load-case bounds are named but not stated

The load case keeps ticks within `MAX_TICK_SECONDS` and gaps within `MAX_GAP_SECONDS`. Those are 2.0 s and 3.0 s (`tests/load/door_load_support.py:242-243`). Restate the numbers in the slice.

### [NOTE] Two plausible edge cases are missing from Test Cases

There is no line for a `machine_report_seconds` outside 180–86400, which should be rejected with the key named. There is none for a page write naming a `paused_at` with no question, which `record_answer` refuses as `NO_SUCH_QUESTION` (`src/amoeba/operations/answer.py:154-165`). Add one line each. Neither is a CONCERN, since neither is common or loses data.

### Run Digest

- Response length: 27455 chars
- Response is newline-free: no
- Tool calls made: 74
- Tool calls failed: 3
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 75
- Tokens — prompt / cached / cache write / completion / reasoning: 7023850 / 6746008 / 277764 / 165409 / not computed
- Duration: 700.0 s
- Cost: $0.90 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 15
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 15
- Finding-shaped matches — surviving validation: 15
