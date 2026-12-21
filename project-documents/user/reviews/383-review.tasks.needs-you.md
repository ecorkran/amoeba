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
reviewedSha: 103f3cf3e1bbce7a37d9861e0f13c243aa3f247f
reviewedBlob: 4b136b5c63a03e71848579824623d74038a6c847
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 110
injected:
  - key: input
    path: "project-documents/user/tasks/383-tasks.needs-you.md"
    chars: 45225
    sha256: 80c2cea69c0540f7bb83d2f4f214bf964ca62b3b238fb8e549a62c2b22210fd1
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
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/operations/steps/model_base.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/store/schema/008_waiting_on_request.sql"
  - "src/amoeba/store/schema/001_baseline.sql"
  - "src/amoeba/store/schema/011_hub_and_door.sql"
  - "src/amoeba/operations/dismiss.py"
  - "src/amoeba/operations/answer.py"
  - "src/amoeba/store/answers.py"
  - "src/amoeba/store/question_closing.py"
  - "src/amoeba/store/store.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/operations/run_gather.py"
  - "src/amoeba/operations/steps/work.py"
  - "src/amoeba/operations/steps/models_work.py"
  - "src/amoeba/operations/work_start.py"
  - "src/amoeba/store/machine_runs.py"
  - "src/amoeba/config/user_config.py"
  - "src/amoeba/config/starter.py"
  - "tests/test_ci_gates_load.py"
  - "src/amoeba/operations/resume_timing.py"
  - "src/amoeba/cli/render/commands.py"
  - "src/amoeba/operations/pause_observed.py"
  - "src/amoeba/operations/status_runs.py"
  - "src/amoeba/operations/question_sweep_scope.py"
  - "src/amoeba/upstream/squadron/run_list.py"
  - "tests/fixtures/squadron/README.md"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "tests/test_after_step.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/wiring_steps.py"
  - "tests/scripts/test_update_live.py"
  - "src/amoeba/upstream/bounded_text.py"
  - "src/amoeba/upstream/squadron/resume_argv.py"
searches:
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "list_files src/amoeba/operations/{steps/work.py,steps/models_work.py,steps/models.py,steps/dispatch.py,work_start.py,status_runs.py,pause_observed.py,status_placement.py,status_machines.py,status_machine_models.py,status_models.py,run_gather.py,runs_document.py,run_lookups.py,resume_timing.py,question_sweep_sc\u2026 in ."
  - "list_files src/amoeba/{store/store.py,store/answers.py,store/work.py,store/machine_runs.py,store/sql_machine_runs.py,store/questions.py,store/session_reports.py,store/question_closing.py,store/memberships.py,store/vocabulary.py,store/migrations.py,store/adoption.py,store/machines.py,wire/protocol.py,wire/times\u2026 in ."
  - "list_files {tests/store/schema_20.py,tests/store/test_schema_holds_no_mirrored_state.py,tests/test_contract_docs.py,tests/user_configs.py,tests/config/test_user_config.py,tests/operations/work_support.py,tests/hub/test_session_calls.py,tests/operations/test_step_machinery.py,tests/load/*.py,tests/test_json_unc\u2026 in ."
  - "list_files {.github/workflows/ci.yml,docs/hub-setup.md,docs/squadron-hook.md,docs/cli-contract.md,docs/mcp-server.md,docs/store-contract.md,docs/config-contract.md,scripts/update_live.py,pyproject.toml,page/package.json,page/fixtures/full.json,page/src/data/*.ts,page/src/needs-you/**} in ."
  - "grep _parse_via|def served_|ClientValues|via= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep STEP_CALLS|WRITING_STEPS|class RefusalCode|NOT_WAITING|MALFORMED|malformed_call|DOOR_VERSION\\s*=|EXPECTED_SCHEMA_VERSION\\s*= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class Step\\b|writes:|keeps_result|needs_config|WRITING_STEPS|STEP_CALLS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep answers|sqlite_sequence|AUTOINCREMENT|foreign_keys|legacy_alter|TRIGGER in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep REFERENCES answers|ON answers|INDEX.*answers|answers\\s*\\(|CREATE TABLE answers|CREATE INDEX|CREATE UNIQUE INDEX in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep class Door|CLI = |MCP = |PAGE|def add_pm_answer|acting\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep def dismiss_question|def mark_not_delivered|NOT_DELIVERED|def find_question|def latest_answer in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep CALL_BOUND_SECONDS\\s*[:=]|RUN_POLL_TIMEOUT_SECONDS\\s*[:=]|RUNS_GATHER_SECONDS\\s*[:=]|CF_GET_TIMEOUT_SECONDS\\s*[:=]|GATHER_WORKERS\\s*[:=]|MAX_WORK_PER_CLAIM\\s*[:=]|RUNS_DOCUMENT_MAX_BYTES\\s*[:=]|DOOR_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION\\s*[:=]|CALL_ORDER\\s*[:=]|starts_exhausted|STARTS_EXHAUSTED|MAX\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep starts_exhausted|STARTS|start_count|three tries|MAX_START|max_starts|exhaust in /Users/manta/source/repos/manta/amoeba"
  - "grep def run_after_step|def steps_for|def start_claimed|claim_work|CLAIM_WORK|class LocalSteps|class HubSteps|WakeItem|HandlePauseItem in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep machine_runs|reported_at|CREATE TABLE machines|report_ in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep view_sign_in_hours|config|machines|DOOR_VERSION|door_version|TOP_LEVEL|starter|CONFIG in /Users/manta/source/repos/manta/amoeba/tests/mcp_server/presence_rig.py"
  - "grep TOP_LEVEL_KEYS|def minimal|def write_config|REQUIRED|hub_key|answering_wait_seconds in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def fill_missing_keys|def add_missing_keys|def restore|view_sign_in_hours|Go back a version|def fill_missing_hub_keys in /Users/manta/source/repos/manta/amoeba"
  - "grep fill_missing_keys|add_missing_keys|fill_missing_hub_keys|write_starter\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep ^## |^### |restore|delete|machine_report|Go back in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep config\\.yaml|user_config|config_path|starter|init_command|def init|write_starter|load_user_config|read_config_text in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/init.py"
  - "grep restore|add_parser|subparsers|def main|config_path\\(\\)|def config_path in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep uv run|pytest|name:|tests/load|run:  in /Users/manta/source/repos/manta/amoeba/.github/workflows/ci.yml"
  - "grep \\[tool\\.pytest|addopts|testpaths|norecursedirs|ignore|markers|-m |marker in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep sleep|monotonic|time\\.time|clock|advance|DURATION|seconds|MAX_TICK|MAX_GAP|def test_|range\\(|while  in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep SESSION_LOAD_SECONDS\\s*[:=]|LOAD_STALE_SECONDS\\s*[:=]|TICK_PERIOD_SECONDS\\s*[:=]|ROUNDS\\s*[:=]|START_SPREAD_SECONDS\\s*[:=]|MAX_CALL_SECONDS\\s*[:=] in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep ^def (answer_command|dismiss_command|handle_pause_command|status_command)|^(ANSWER_PLACEHOLDER|REASON_PLACEHOLDER|JSON_FLAG|ALL_FLAG)\\b|^def (is_unhandled|unplaced_section|other_runs_section)|^(NOTHING_NEEDS_YOU|WAITING|PAUSED|UNPLACED)|Waiting on you|Paused, not handled|Unplaced runs|Other runs|NOT\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep class ToolSpec|class RunMode|IN_PROCESS|READ_ADVICE|^INSTRUCTIONS|^def |takes_directory in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep class ResumeWork|def resume_work|def dead_claim_work|class QuestionRecord|def count_resume_start in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep ^class |hub_door_version|machines:|waiting_on_pm|unplaced_runs|needs_you|^    [a-z_]+:  in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status_models.py"
  - "grep ^class |^    [a-z_]+:  in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status_machine_models.py"
  - "list_files src/amoeba/operations/status*.py in ."
  - "grep def _pause_of|def classify_pause|class PauseClass|class RunFileUnreadable|RUN_FILE_UNREADABLE|NOT_PAUSED|OTHER_CHECKPOINT|NO_QUESTION_TEXT|PROMPT_ONLY|UNHANDLED|= \"[a-z_]+\"$ in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep def checkouts_on_machine|def place_runs|def sweep_scope|def _fate|def apply_sweep|def judge_in|def sweep_candidates_on_machine|def latest_rows_by_run|def open_questions|def programs_of|def run_facts_needed|def read_run_facts|def cut_to_bound|class RunFacts|class RunFacts|stopped|def run_file_exists|\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def read_run_facts|class RunFacts|def cut_to_bound|def run_file_exists|class ListedCheckpoint|class ListedRun|class RunFileProblem|class RunListProblem|reason|kind: |paused_at|question: |stopped in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream"
  - "grep \"reason\"|checkpoint|\"kind\" in /Users/manta/source/repos/manta/amoeba/tests/fixtures/squadron/runs_list/list_mixed.json"
  - "grep awaits_human|action_results|\"error\"|completed_steps|\"checkpoint\" in /Users/manta/source/repos/manta/amoeba/tests/fixtures/squadron"
  - "grep sq|squadron in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "list_files {.venv/bin/sq,/usr/local/bin/sq,/opt/homebrew/bin/sq,~/.local/bin/sq} in ."
  - "grep sq runs prune|runs prune|--resume in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files project-documents/user/tasks/38[0-2]-tasks.*.md in ."
  - "grep schema_20\\.py|schema_21|test_schema_20_start|page_calls\\.py|PAGE_CALLS|view_calls\\.py|view_local\\.py|test_door_load|tests/browser|act_as_owner|ActingOwner|caller\\(|def caller|NoActingMachineError|view_sign_in_hours|ADDRESSES|two_machine_hub|OperationName\\.SESSION|session_reports|DOOR_VERSION|021_|01\u2026 in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep schema_20\\.py|test_schema_20_start|PAGE_CALLS|page_calls\\.py|view_calls\\.py|view_local\\.py|tests/load/test_door_load|tests/browser|act_as_owner|ActingOwner|def caller|two_machine_hub|session_reports\\.py|ADDRESSES|021_|020_|019_|DOOR_VERSION.*8|OperationName\\.SESSION|view_sign_in_hours in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep schema_20\\.py|test_schema_20_start|page_calls\\.py|view_calls\\.py|view_local\\.py|ActingOwner|def caller|act_as_owner|NoActingMachineError|test_door_load in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/380-tasks.browser-door.md"
  - "grep schema_20|019_|020_|021_|DOOR_VERSION|door version|OperationName|served list|session_reports|ADDRESSES|FIRST_SEEN|cli_only|listed=False in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks"
  - "grep sqlite_sequence|def empty_records|DELETE FROM|def _empty|reset in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep CREATE VIEW|CREATE TEMP|legacy_alter_table|PRAGMA foreign_keys|foreign_key_check|PRAGMA in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep EMPTIED_TABLES|COPY_RUNTIME_TABLES|STORE_TABLES|HUB_EMPTIED|TableKind in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep hub_door_version|Waiting on you|Paused, not handled|Unplaced runs|Nothing needs you|waiting_on_pm|machines|needs-you|needs_you in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep Waiting on you|Paused, not handled|Unplaced runs|Nothing needs you|waiting_on_pm|hub_door_version|status in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep run_after_step|CLAIM_WORK|claim_work|work_waiting|work=|work_flag|\\.work\\b|\"work\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep assert .*(CLAIM|claim|spawn|calls ==|== \\[\\]|not .*claim|work) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep dev:fixtures|test_page_fixtures|test_view_cli|test_view_routes\\.py|test_view_calls|tests/browser/|--no-open|retract|ADDRESSES|pnpm lint typecheck test build|Zod|fixtures/full\\.json in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/380-tasks.browser-door.md"
  - "grep def two_machine_hub|two_machine_hub in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep WorkItem|ResumeItem|WakeItem|HandlePauseItem|kind|parametrize|def test_|STEP|STEP_CALLS|WRITING|DOOR_VERSION|machine_runs|report in /Users/manta/source/repos/manta/amoeba/tests/operations/test_every_state_exits.py"
  - "grep def call_scope|def write\\(|def read\\(|def open_for_reading|def open_hub_store|def open_state_store|class ClientValues|class ServedEdges|def run_served|def registered|OperationName\\.NEEDS|class OperationName in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def remove_machine|def store_calling_runs|def read_machines|def checkouts_on_machine|def acting_machine_id|def acting_machine_name|def question_machine|def get_question|def mark_not_delivered|def claim_resume|def claim_payload|def resume_claim_seconds|def pause_claim_seconds in /Users/manta/source/repos/manta/amoeba/src"
  - "grep NULL|machine_id = \\?|REMOVE|SET machine_id|UPDATE questions in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_machines.py"
  - "grep def open_for_reading|def close_machine_work|class ActingMachine|def question_machine|machine_id: int \\| None|def mark_not_delivered in /Users/manta/source/repos/manta/amoeba/src"
  - "grep open_for_reading in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep reportMatchNotExhaustive|\\[tool\\.pyright\\]|typeCheckingMode|strict|no-pause-hook|CLI_ONLY_COMMANDS\\s*[:=] in /Users/manta/source/repos/manta/amoeba"
  - "grep case (ResumeItem|HandlePauseItem|WakeItem)\\(|isinstance\\(\\w+, (ResumeItem|HandlePauseItem|WakeItem)|\\.kind ==|WorkItem in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep UNKNOWN_ADVICE|_OPERATION_ADVICE\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\.writes|writes\\b|WRITING_STEPS|keeps_result in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep writes|keeps_result|WRITING_STEPS|STEP_CALLS in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep RUNS_DOCUMENT_MAX_BYTES|def build_runs_document|def _fit|def cut|too large|too big|paused first|paused_first in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep MAX_CALL_BYTES\\s*[:=]|HEADER_VALUE_MAX_LENGTH\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def live|starter|write_text|config_path\\(\\)\\.write|def _drop_key|yaml\\.safe_dump|starter_values|starter_text in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep STDERR_TAIL_LIMIT_BYTES\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron/launch.py"
  - "grep work_waiting\\(|def render_waiting|RUN_POLL_TIMEOUT_SECONDS|list_runs=|^class ListRuns|^ListRuns in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/{wiring_results.py,wiring.py,wiring_steps.py,cli/decisions_models.py,operations/decisions_models.py,operations/decisions.py,operations/deps.py,cli/render/dispatch.py} in ."
  - "grep _new|DROP TABLE|RENAME TO in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
sectionsInDocument: 22
sectionsCovered: 2
sectionsNotCovered:
  - "1. Migration `022` (Database / Storage Schema; effort 3)"
  - "2. The owner writes through the third door (D5; effort 2)"
  - "3. `machine_report_seconds` (D6; effort 2)"
  - "4. Why a run stopped (D2; effort 3)"
  - "5. The gather without a caller (D6; effort 2)"
  - "6. The report as claimed work (D6; effort 3)"
  - "7. The step `machine_report` and what it closes (D6, D7; effort 4)"
  - "8. `amoeba report-machine` (D6; effort 3)"
  - "9. The reads and the shown commands (D1, D2; effort 2)"
  - "10. The operation `needs_you`: models, questions, sessions, waiting work (D1; effort 3)"
  - "11. Paused runs (D2; effort 4)"
  - "12. Registration, the command and the text (D1, API Contracts; effort 3)"
  - "13. `status` on the same entries, and door 9 (D3, D9; effort 3)"
  - "14. Page calls: the read and the two writes (D4; effort 4)"
  - "15. `amoeba view` does its machine's work (D8; effort 2)"
  - "16. The page: the list (UI Specifications; effort 3)"
  - "16B. The page: answer and dismiss (UI Specifications; effort 3)"
  - "17. Browser, load and live tests (Success Criteria, Technical Requirements; effort 4)"
  - "18. The documents (D9, Operator walkthrough; effort 1)"
  - "19. Walkthrough and final validation (effort 3)"
effort: xhigh
turns: 111
promptTokens: 15493885
cachedTokens: 15153207
cacheWriteTokens: 340546
completionTokens: 198320
durationSeconds: 812.5
costUsd: 1.474774
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "Section 6 fails the strict type check, and 8.2 names only one of the two matches that need the new kind"
    location: "src/amoeba/operations/work_start.py:67"
  - id: F002
    severity: concern
    category: test-design
    summary: "The load test cannot show a report due again on the real clock"
    location: "tests/load/door_load_support.py:240"
  - id: F003
    severity: concern
    category: spec-conflict
    summary: "The claim is \"its own transaction\" in the task and \"the same transaction\" in the design"
    location: "src/amoeba/operations/steps/work.py:81"
  - id: F004
    severity: concern
    category: test-coverage
    summary: "D1's three-start escalation has no test"
    location: "src/amoeba/operations/steps/work.py:166"
  - id: F005
    severity: concern
    category: contract
    summary: "Page writes: the design says the reply is `AnswerRecorded`, the tasks say `AnswerResult`"
    location: "src/amoeba/operations/answer.py:99"
  - id: F006
    severity: concern
    category: dry
    summary: "The shared `_command` helper is not in the move list, so the moved builders would copy it or import `cli`"
    location: "src/amoeba/cli/render/commands.py:26"
  - id: F007
    severity: concern
    category: dry
    summary: "`resume_run_command` duplicates the existing `resume_argv` builder"
    location: "src/amoeba/upstream/squadron/resume_argv.py:22"
  - id: F008
    severity: concern
    category: docs
    summary: "No task updates `docs/cli-contract.md`'s `status` text that section 13 removes"
    location: "docs/cli-contract.md:871"
  - id: F009
    severity: concern
    category: fixtures
    summary: "Task 4.1 edits captured fixtures, against the folder's own rule"
    location: "tests/fixtures/squadron/README.md:10"
  - id: F010
    severity: concern
    category: task-rules
    summary: "Task 4.1's fallback stops the whole task file when the capture fails"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:123"
  - id: F011
    severity: concern
    category: design-gap
    summary: "Idle joined machines never report, so their paused runs and answers never reach the list (a dead end in the design)"
    location: "project-documents/user/slices/383-slice.needs-you.md:247"
  - id: F012
    severity: concern
    category: test-design
    summary: "The live test does not say what drives the report it waits for"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:297"
  - id: F013
    severity: concern
    category: sizing
    summary: "Section 11 is too large to finish as one task"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:213"
  - id: F014
    severity: note
    category: spec-conflict
    summary: "The D2 table in the design still has the old rows"
    location: "project-documents/user/slices/383-slice.needs-you.md:170"
  - id: F015
    severity: note
    category: commit
    summary: "Section 5 has no commit marker and is committed inside 6–8 without being named"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:133"
  - id: F016
    severity: note
    category: test-coverage
    summary: "The rig rule does not name tests that count spawns outside the CLI"
    location: "tests/test_after_step.py:205"
  - id: F017
    severity: note
    category: test-coverage
    summary: "`presence_rig.py` is in the design's pinned list and not in the tasks"
    location: "tests/mcp_server/presence_rig.py:27"
  - id: F018
    severity: note
    category: edge-case
    summary: "`needs-you` drops paused runs that do not fit the document, with no count"
    location: "src/amoeba/operations/runs_document.py:215"
  - id: F019
    severity: note
    category: naming
    summary: "`stopped_because` is cut with a constant named for stderr"
    location: "src/amoeba/upstream/squadron/launch.py:53"
  - id: F020
    severity: note
    category: existing-code
    summary: "The preamble overstates when `_pause_of` reports an unreadable run file"
    location: "src/amoeba/operations/status_runs.py:172"
  - id: F021
    severity: note
    category: dry
    summary: "Two machine models carry overlapping fields"
    location: "src/amoeba/operations/status_machine_models.py:32"
  - id: F022
    severity: note
    category: test-coverage
    summary: "The CLI's \"Nothing needs you.\" naming of unreported machines has no test"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:231"
  - id: F023
    severity: note
    category: behavior
    summary: "13.1 changes which unplaced runs `status` shows"
    location: "src/amoeba/cli/render/runs.py:28"
  - id: F024
    severity: note
    category: spec-gap
    summary: "Section 15.1 does not say what `prunes` value to pass"
    location: "src/amoeba/wiring_steps.py:219"
  - id: F025
    severity: note
    category: edge-case
    summary: "2.2 does not say what `_by_machine` does when there is no caller"
    location: "src/amoeba/operations/answer.py:194"
  - id: F026
    severity: note
    category: test-coverage
    summary: "The integration requirements have no task that checks them"
    location: "project-documents/user/slices/383-slice.needs-you.md:373"
  - id: F027
    severity: note
    category: verification
    summary: "The Squadron CLI facts in 9.2 could not be re-run here"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:191"
  - id: F028
    severity: note
    category: proportionality
    summary: "Proportion: one file with 19 numbered sections, 16B and about 70 tasks"
    location: "project-documents/user/tasks/383-tasks.needs-you.md"
  - id: F029
    severity: pass
    category: coverage
    summary: "Every Success Criterion, Test Case and Technical Requirement has a task"
    location: "project-documents/user/slices/383-slice.needs-you.md:344"
  - id: F030
    severity: pass
    category: ci
    summary: "The load tier is gated in CI by the existing Tests step"
    location: ".github/workflows/ci.yml:39"
  - id: F031
    severity: pass
    category: schema
    summary: "The answers rebuild follows the procedure the runner enforces"
    location: "src/amoeba/store/migrations.py:138"
  - id: F032
    severity: pass
    category: existing-code
    summary: "Code facts in the preamble hold on `main`, and the 380–382 names are planned"
    location: "project-documents/user/tasks/383-tasks.needs-you.md:45"
---

# Review: tasks — slice 383

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Section 6 fails the strict type check, and 8.2 names only one of the two matches that need the new kind

6.2 (task line 147) adds `ReportMachineItem` to the `WorkItem` union. Two matches over `WorkItem` have no default: `_start_one` (67–75) and `_record_failed_start` (116–134). Pyright runs in strict mode (pyproject.toml:62), which reports non-exhaustive matches. I could not run pyright here to confirm. So section 6's "checks pass" (rule, task line 65) cannot hold until 8.2 lands. 8.2 (line 178) names only `_start_one`, so fixing that alone still fails at `_record_failed_start`. Name both matches in 8.2 and say a failed report start is a log line only, or move the union change into 8.2.

### [CONCERN] The load test cannot show a report due again on the real clock

17.2 (task line 296) runs on the real clock, advances no time, and uses a 180-second interval, yet says each machine "sends machine_report every time it is due again". The session load here lasts `SESSION_LOAD_SECONDS = 20.0`, so no second report is due in one run. The design requires "a report arriving from each every interval" (design line 360). Say how long the test runs (more than two intervals, so minutes in CI on every push) or how time is injected.

### [CONCERN] The claim is "its own transaction" in the task and "the same transaction" in the design

6.2 (line 147) has `claim_report` run "in its own transaction". The design (line 237) sets the claim "in the same transaction" as the hand-out, and `claim_work` runs in one `context.transaction` (work.py:84–90). Reword 6.2: the claim is made inside the step's transaction, and the item is added only when it writes.

### [CONCERN] D1's three-start escalation has no test

D1 (design line 157) says an answer that has used three starts becomes a `refused_resume` entry, and its question waits as `starts_exhausted`. The code already does this (`_refuse_resume` at 119, `_exhaust_start` at 166), and 9.1's reads would show it. But the move from `waiting_work` to an entry is new visible behavior, and no test in 10.3 (line 204–208) or 11.6 covers it. Add a test that drives a claim or answer to its third start and checks the entry and the removal from `waiting_work`.

### [CONCERN] Page writes: the design says the reply is `AnswerRecorded`, the tasks say `AnswerResult`

Design line 298: the page's writes return "`AnswerRecorded`, whose `claim` is always null here, and `DismissResult`". Task 14.2 (line 253) returns "`AnswerResult` (no claim)", and 16.1 (line 277) writes a Zod schema for `AnswerResult`. `run_served` gives `AnswerRecorded`, which wraps `AnswerResult` (answer.py:99–105). The page's schema and the Python reply must name the same type. Pick one and fix 14.2, 16.1 and the design.

### [CONCERN] The shared `_command` helper is not in the move list, so the moved builders would copy it or import `cli`

9.2 (line 190) moves four builders and their constants. Each calls `_command` (commands.py:26–27), which stays behind, and so does the rest of `commands.py`. Move `_command` with them and have `commands.py` import it. Otherwise the implementer copies it into `operations/shown_commands.py`, which the rule against duplicated logic forbids.

### [CONCERN] `resume_run_command` duplicates the existing `resume_argv` builder

9.2 (line 190) adds `resume_run_command(directory, run_id)` for `cd <dir> && sq run --resume <run>`. `resume_argv(run_id, None)` already returns `[SQ_EXECUTABLE, SQ_RUN_COMMAND, "--resume", run_id]` (lines 22–30). Build the display string from that list with `shlex.join`, plus the `cd`, so the command is defined once.

### [CONCERN] No task updates `docs/cli-contract.md`'s `status` text that section 13 removes

Lines 871–885 describe **Waiting on you**, **Paused, not handled** and **Unplaced runs**. Lines 920–963 describe `status`'s keys and its text. Section 13 changes both, and adds `needs_you`, `needs_you_elsewhere` and `waiting_work` (13.1, 13.2). Section 13 has no docs step. 18.3 (line 306) asks only to "confirm the docs hold what sections 1 to 14 added", which does not remove the replaced text. Add a docs step to section 13, or name these lines in 18.3 as to be replaced.

### [CONCERN] Task 4.1 edits captured fixtures, against the folder's own rule

The README says every file is "byte-real `sq` output … Nothing is hand-written or edited" (lines 10–11). 4.1 (line 121) replaces the paths in the captured run file, and makes a second copy with the action's `error` removed. Both would sit in that folder. Build the variants in test code from the one real capture, as the README already does for `list_mixed.json` (lines 85–88), or state the edits in the README. The path replacement is needed for privacy, so the README must say so.

### [CONCERN] Task 4.1's fallback stops the whole task file when the capture fails

Line 123 says to "stop and write under this task why; do not go on". A failed capture is a failure you can diagnose, not a BLOCKED reason (AGENTS.md, BLOCKED). Sections 5–19 do not depend on it, so stopping leaves them undone. Rewrite it: get the actual `sq` error and fix its cause. If the capture still fails, leave 4.2–4.3 unchecked, note why, and continue with the rest.

### [CONCERN] Idle joined machines never report, so their paused runs and answers never reach the list (a dead end in the design)

A report is offered only on a reply to a call from that machine (design line 120). The only calls are from open sessions and from commands run on the machine (line 247). On a joined machine with no open session and no command run there, no report is ever due. Its paused runs and answers never appear in the list or clear from it. The only exit is a person going to that machine. The Value (line 45) and the Success Criterion (line 351) say the PM should not need that. The operator table's "Wait for the next one" (line 528) has no next one on an idle machine. Either state this limit in the design's walkthrough and Value, or name a trigger and make the tasks follow it. Task 17.3 hides the gap by saying "nobody running status".

### [CONCERN] The live test does not say what drives the report it waits for

17.3 needs the report to arrive "within one interval and one report" with "nobody running status", but names no command or call. On a no-hub machine the after-step runs on any command (D6, design line 247). The test must name the command it runs after the pause, and how long it waits (at least 180 s, spend pre-authorized). Without that, the test cannot be written as specified.

### [CONCERN] Section 11 is too large to finish as one task

11.2 (line 213) carries all of D2's table: six classes, the new prune commands, each class's commands and `run_on`, placement by checkout, and the stale-claim and answer exclusions. 11.4 and 11.5 add field rules and the merge. Split 11.2 into (a) placing each run to a member, unplaced ones included, and (b) judging each paused run against the table, with one test per row.

### [NOTE] The D2 table in the design still has the old rows

11.2 (line 213) lists `other_checkpoint` and `no_question_text` with `prune_run_command` as well as resume, and says "update D2's table to match". The design's rows (170–171) give resume only. The change is recorded only in the task file. Update the design before implementation so the two agree.

### [NOTE] Section 5 has no commit marker and is committed inside 6–8 without being named

Section 5 has no `**Commit**:` line, and line 156 says "Sections 6 to 8 commit together". Name section 5 in that line, or give it its own marker (5.2 tests it alone).

### [NOTE] The rig rule does not name tests that count spawns outside the CLI

6.3 (line 148) covers rigs that assert the work flag or claimed items, and CLI tests that count spawns. `tests/test_after_step.py` counts spawns through the wiring: `(started,) = spawned.calls` at 205 and 294, and `spawned.calls == []` at 196, 245, 272 and 290. A due report on a machine that has never reported adds a spawn to each. The rule probably covers them, but naming the file avoids a judgment call.

### [NOTE] `presence_rig.py` is in the design's pinned list and not in the tasks

Design line 364 lists it. It takes its config from `tests/user_configs.py` (line 27), which 3.1 updates, so it probably needs nothing. Say so in 3.1 to close the item.

### [NOTE] `needs-you` drops paused runs that do not fit the document, with no count

`build_runs_document` keeps paused runs first and counts the ones that do not fit in 768 KiB. The design says the operation "cuts nothing" (line 159), and no task shows a "not shown" count in `needs_you`. `stopped_because` (up to 4 KiB each) makes this more likely. Unlikely in normal use, but the PM should see the count in `notice` or `runs_problem`.

### [NOTE] `stopped_because` is cut with a constant named for stderr

`cut_to_bound` cuts to `STDERR_TAIL_LIMIT_BYTES` (4 KiB, which matches the design). Reusing it for stop reasons couples them through a stderr name. A named constant for stop reasons with the same value would keep the bound in one place.

### [NOTE] The preamble overstates when `_pause_of` reports an unreadable run file

Preamble line 54 says `_pause_of` gives `RUN_FILE_UNREADABLE` before `classify_pause` whenever the document says the file could not be read. The code reads the facts only when `run_facts_needed` is true (lines 172–178). A `BLOCKED` run with an unreadable file is therefore classified `other_checkpoint`. 11.4 still shows the problem, so the outcome is right. Correct the preamble and name the gate.

### [NOTE] Two machine models carry overlapping fields

`NeedsYouMachine` (10.1, line 199) and the existing `MachineEntry` both carry `runs_problem`, `runs_reported_at` and `last_called_at`. Both gain a `waiting_work` item (13.1, line 239). Define the waiting item once in `needs_you_models` and use it in both.

### [NOTE] The CLI's "Nothing needs you." naming of unreported machines has no test

12.3 (line 231) says `Nothing needs you.` names each machine that never reported or whose report cannot be read. 12.4 (line 232) tests no such case, and 16.3 covers it for the page only. Add the case to 12.4.

### [NOTE] 13.1 changes which unplaced runs `status` shows

The comment at runs.py:28 says unplaced runs are "the calling machine's, whatever programs are asked for". 13.1 (line 239) keeps every entry with no member, so `status` would also show other machines' unplaced runs. D3 (design line 195) implies this, but it is a visible change. State it in 13.1, and name the existing test that pins the old behavior under 13.2.

### [NOTE] Section 15.1 does not say what `prunes` value to pass

`run_after_step(steps, deps, last, *, prunes)` runs the clean-up only when `prunes` is true. 15.1 (line 267) runs the step every poll and names no value. Say which value the view thread passes.

### [NOTE] 2.2 does not say what `_by_machine` does when there is no caller

Today `transaction.acting` raises `NoActingMachineError` for a store with neither a machine nor an owner. 2.2 (line 100) switches to `transaction.caller`, which never raises. State that a `None` caller still raises as it does today, so a missing identity is never recorded as `waiting_on_machine`.

### [NOTE] The integration requirements have no task that checks them

Lines 373–374 (384 and 386 add page writes without changing the checks; 385 adds a second step and a second reason for a report to be due) are structural. Probably 14.2's shared `run_page_write` and 6.2's claim kinds satisfy them. Say so in 19.2 so they are checked.

### [NOTE] The Squadron CLI facts in 9.2 could not be re-run here

I have no shell tool here, and no `sq` at the usual paths, so I could not run `sq runs prune --help` or `sq run --help` to confirm the 0.25.16 claims. The task says the check was done on 20261220. Re-run it before the builders are written, as the task asks.

### [NOTE] Proportion: one file with 19 numbered sections, 16B and about 70 tasks

The size fits a slice that adds a page, a browser suite, a load case and a live test. One cut would help: fold section 5 into 6, since its only caller is 8.1. No split into several task files is needed.

### [PASS] Every Success Criterion, Test Case and Technical Requirement has a task

I mapped all 40 Test Cases (design lines 446–486), each Success Criterion (348–353) and each Technical Requirement (357–369) to a task. The gaps are the three-start test and the CLI naming test noted above.

### [PASS] The load tier is gated in CI by the existing Tests step

`Tests` runs a bare `uv run pytest`, and `addopts` ignores only `tests/live` (pyproject.toml:72). `tests/test_ci_gates_load.py` pins this. The statement in 17.2 is accurate and needs no new wiring.

### [PASS] The answers rebuild follows the procedure the runner enforces

The runner turns foreign keys off, runs the migration, and checks `foreign_key_check` before commit (138–155). Nothing references `answers`, and its only trigger is `answers_owner_required` (011:105), so putting the owner trigger last is the only ordering rule. Task 1.2 matches this.

### [PASS] Code facts in the preamble hold on `main`, and the 380–382 names are planned

Checked: `Door` CLI/MCP (vocabulary.py:70–71); `answers.seq` AUTOINCREMENT (001:71); `add_pm_answer` owner (answers.py:154); `dismiss` inserts nothing; `CALL_ORDER` (calls.py:375); `work_waiting` callers (call_work.py:105, store_steps.py:71); `MAX_WORK_PER_CLAIM` 5 (limits.py:25); the 176 bound (`CALL_BOUND_SECONDS` 43, `RUNS_GATHER_SECONDS` 60, `CF_GET_TIMEOUT_SECONDS` 30, `RUN_POLL_TIMEOUT_SECONDS` 30); `DOOR_VERSION` 7 (times.py:13); `EXPECTED_SCHEMA_VERSION` 18 (migrations.py:25); the `StatusResult` tail. 380 plans `ActingOwner`, `caller`, `page_calls`, `view_calls`, `view_local`, `open_for_reading` and `test_door_load`; 382 plans `schema_20.py` and `ADDRESSES`. The `_pause_of` gate is noted above.

### Run Digest

- Response length: 39854 chars
- Response is newline-free: no
- Tool calls made: 110
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 111
- Tokens — prompt / cached / cache write / completion / reasoning: 15493885 / 15153207 / 340546 / 198320 / not computed
- Duration: 812.5 s
- Cost: $1.47 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 32
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 32
- Finding-shaped matches — surviving validation: 32

## Resolution

"Design" is `383-slice.needs-you.md`; section numbers are the task file's, after these changes.

- Finding 1 (concern): fixed. The start moves from section 8 to 6.3, beside the union change, and names both matches over `WorkItem`; `_record_failed_start` writes only its log line for this kind.
- Finding 2 (concern): fixed. 17.2 keeps the 20-second run and makes each report due again every five seconds by moving the machine's two times back in the hub's store, asserting at least three stored reports from each. The design's load criterion says the same.
- Finding 3 (concern): fixed. 6.2 says the claim is made in the step's one transaction.
- Finding 4 (concern): fixed. 10.3 tests an answer and a stale claim after `MAX_AUTOMATIC_STARTS` starts: each becomes an entry and leaves `waiting_work`.
- Finding 5 (concern): fixed in the tasks. 14.2 and 16.1 name `AnswerRecorded` with a null `claim`, as the design and `run_served` do; the design was right.
- Finding 6 (concern): fixed. 9.2 moves `_command` with the builders, public as `amoeba_command`.
- Finding 7 (concern): fixed. 9.2 builds the resume command from `resume_argv(run_id, None)`.
- Finding 8 (concern): fixed. New 13.5 rewrites the `status` text in `docs/cli-contract.md`, adds its keys, and searches `docs/` for the replaced section names.
- Finding 9 (concern): fixed. 4.1 captures one file, whose only edit is its paths, stated in the README as the one exception. The variant is built in test code, and the listing's `reason` comes from the existing `list_mixed.json`.
- Finding 10 (concern): fixed. 4.1 now says to find and fix the cause, and if the capture still fails to leave it and the cases that read the file unchecked and go on.
- Finding 11 (concern): fixed by stating the limit. The design's Value, D6, Success Criterion and operator table say a joined machine reports only while a session is open or a command runs there. No new trigger: it would need a resident process on every machine, which the design does not have.
- Finding 12 (concern): fixed. 17.3 names `amoeba view --no-open` as the only thing that claims the report, and waits at most 356 seconds.
- Finding 13 (concern): fixed. Section 11 is split into 11 (placing, unplaced runs included) and 11B (judging, fields and the merge), each with its tests, one per table row, and its own commit.
- Finding 14 (note): fixed. The design's D2 rows gain the prune command, and the task no longer asks for that update.
- Finding 15 (note): fixed. The line now says sections 5 to 8 commit together.
- Finding 16 (note): no change. 6.4's "any other rig" and the existing-tests rule cover `tests/test_after_step.py`.
- Finding 17 (note): no change. `presence_rig.py` takes its config from `tests/user_configs.py`, which 3.1 updates.
- Finding 18 (note): rejected. It needs more than 768 KiB of paused runs, and paused runs are kept first.
- Finding 19 (note): rejected. The bound is the one the design names, and the value is the same.
- Finding 20 (note): fixed. The code fact names the `run_facts_needed` gate.
- Finding 21 (note): no change. `WaitingWork` is already defined once in 10.1, and 13.1 uses section 10's models.
- Finding 22 (note): no change. The design's Test Case is the page's, which 16.3 covers.
- Finding 23 (note): no change. D3 decides it, and 13.1 and 13.2 already say it and cover the changed tests.
- Finding 24 (note): no change. D8 says the thread does what a session does, which settles the value.
- Finding 25 (note): no change. `add_pm_answer` runs before `_by_machine`, and its `owner_for` raises when there is no caller.
- Finding 26 (note): no change. They are properties of 14.1, 14.2 and 6.2 that 384 to 386 use, with nothing to run in this slice.
- Finding 27 (note): no change. Both `--help`s were run on 20261220 against 0.25.16, and 9.2 has them run again.
- Finding 28 (note): no change. Section 5 is tested by itself and is easier to follow apart.
- Finding 29 (pass): no change needed.
- Finding 30 (pass): no change needed.
- Finding 31 (pass): no change needed.
- Finding 32 (pass): no change needed; the `_pause_of` fact is corrected under finding 20.
