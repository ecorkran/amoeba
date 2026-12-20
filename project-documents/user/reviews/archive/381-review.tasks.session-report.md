---
docType: review
layer: project
reviewType: tasks
slice: session-report
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/381-tasks.session-report.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261220
dateUpdated: 20261220
reviewedSha: d4324d3d52569cf5007fdde4ac37f460a8c88b52
reviewedBlob: 2fada9d89959659b4f58b02eb856331a7e74a377
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 58
injected:
  - key: input
    path: "project-documents/user/tasks/381-tasks.session-report.md"
    chars: 35702
    sha256: 125b9d3a86eaff88085aab68ba32a9a25399eeb78b9b1cc421cd6a324b29908e
    whole: true
  - key: against
    path: "project-documents/user/slices/381-slice.session-report.md"
    chars: 38432
    sha256: 5a63196af463dc5e6fc69a85054965a8a15ea3d2b2e6d22643601bb7eb24e9da
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/mcp/presence.py"
  - "src/amoeba/operations/processes.py"
  - "src/amoeba/cli/record_said_command.py"
  - "src/amoeba/cli/claude_hooks.py"
  - "src/amoeba/cli/day_log.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/operations/steps/session.py"
  - "src/amoeba/store/sql_sessions.py"
  - "src/amoeba/operations/status_sessions.py"
  - "src/amoeba/operations/status.py"
  - "docs/hub-setup.md"
  - "src/amoeba/mcp/server.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/operations/steps/model_base.py"
  - "src/amoeba/operations/steps/models.py"
  - "src/amoeba/hub/call_sessions.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/wire/times.py"
  - "tests/test_json_unchanged_269.py"
  - "src/amoeba/cli/render/sessions.py"
searches:
  - "grep def steps_for|^TICK_TIMES|def hands_off|def closing_message|def judge|def run_stand_in|^CHILD_ENV_VAR|def start_child|^WRITING_STEPS|last_error|class PresenceState|class ToolPresence|class PresenceDeps|^DOOR_VERSION|def register_record_said|def run_record_said|def _reason|def gather_caller|class Her\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION|EXPECTED_SCHEMA_VERSION in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep PresenceDeps\\(|ToolPresence\\(|SessionTickRequest\\(|SaidRecordRequest\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep WRITING_STEPS|class Step\\b|keeps_result|needs_config in /Users/manta/source/repos/manta/amoeba"
  - "grep def warn_stale_hooks|def warn_unrecorded_said|warn_unrecorded_said\\(|warn_stale_hooks\\(|SAID_LOG_NAME|hours=|timedelta in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/commands.py"
  - "grep HANDOFF_PATTERN|QUOTED_DATA_NOTICE|def _shows_others_text|def read_member_sessions|def _entry|def session_entry|def list_sessions|_SESSION_COLUMNS|UPSERT_SESSION|def _session\\b|def _due|def write_behind_session|SESSION_CALLS|LIVE_SESSION\\s*=|def sweep|def sweep_due|class Session\\b|prune_after_days|S\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files tests/{store/schema_*.py,store/seed_all.py,store/test_store_tables.py,store/test_schema.py,store/test_schema_holds_no_mirrored_state.py,hub/test_hub_empty.py,hub/test_adopt.py,hub/session_door_support.py,test_contract_docs.py,test_json_unchanged_269.py,user_configs.py,config/test_user_config.py,proc\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/{live/said/*.py,live/channels/*.py,live/mcp/*.py,load/*.py,mcp_server/presence_rig.py,mcp_server/test_stdio_smoke.py,mcp_server/test_presence_serving.py,mcp_server/test_server_main.py,browser/*.py,test_page_fixtures.py} in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/cli/render/test_status_sessions.py,tests/cli/test_claude_hooks.py,tests/cli/test_stand_in_command.py,tests/cli/test_stand_in_said.py,tests/cli/test_record_said_warning.py,tests/wire/test_protocol.py,tests/wire/test_times.py,tests/cli/render/sessions*.py,src/amoeba/cli/render/sessions.py,scrip\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep add_missing_keys|said_keep_days|view_sign_in_hours in /Users/manta/source/repos/manta/amoeba"
  - "grep pytest|load|tests/ in /Users/manta/source/repos/manta/amoeba/.github"
  - "grep _step_documents|len\\(|== 19|== 7\\b|DOOR_VERSION|== 26|26\\b|tables in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep addopts|markers|testpaths|norecursedirs|ignore|-m |not live|not load|load in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep Go back a version|remove-hooks|view_sign|by hand|delete .*config|config\\.yaml in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep view_sign_in_hours in /Users/manta/source/repos/manta/amoeba"
  - "grep def build_server|def call_tool|def _spec_named|^INSTRUCTIONS|def serve|PresenceDeps\\(|ToolPresence\\(|find_|TOOLS\\b|CLI_ONLY_COMMANDS|register_record_said|record_said|RECORD_SAID_COMMAND|STAND_IN_COMMAND|register_stand_in|def steps_for|STEP_MODELS\\b.*=|STEP_FUNCTIONS\\b.*=|class Step\\(|keeps_result|ne\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class Step\\b|class Step\\(|hide_input_in_errors|STEP_MODELS: |STEP_FUNCTIONS|def _step_documents|session_tick|SESSION_TICK\\s*=|SESSION_END\\s*=|SessionTickRequest|def run_stand_in|run_stand_in\\(|CHILD_ENV_VAR|AMOEBA_REPORT|REPORT_ENV in /Users/manta/source/repos/manta/amoeba"
  - "grep sessions|tests/live|pytest|projects|session_id|glob in /Users/manta/source/repos/manta/amoeba/tests/live/said/harness.py"
  - "grep is_session_call|SESSION_CALLS|session_call|write_behind_session|HEADER_SESSION|SESSION_HEADERS|session_headers in /Users/manta/source/repos/manta/amoeba"
  - "grep def session_step_source|session_source|SESSION_TICK|SESSION_END|one attempt|TICK_TIMES|session_headers\\(|def steps_for in /Users/manta/source/repos/manta/amoeba/src"
  - "grep children|pty\\.|openpty|pexpect|contained_popen|def contained_popen in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep session_stale_seconds|session_heartbeat_seconds|notify_poll_seconds|MAX_TICK_SECONDS|MAX_GAP_SECONDS|sixteen|SIXTEEN in /Users/manta/source/repos/manta/amoeba/tests/load/test_door_load.py"
  - "grep def acting|said_records_owner_required|session_reports|class Session\\b|^    door_version|^    client_version in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {src/amoeba/store/vocabulary.py,src/amoeba/operations/quoted_data.py,tests/fixtures/hooks/**,tests/fixtures/ps/**,tests/fixtures/**/*.json,src/amoeba/operations/session_report_view.py,src/amoeba/mcp/session_tools.py,src/amoeba/operations/client_process.py,src/amoeba/cli/report_turn_command.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep OperationName|published|tools in /Users/manta/source/repos/manta/amoeba/tests/mcp_server/test_stdio_smoke.py"
  - "grep def claude_settings_path|settings\\.json|AMOEBA_HOME|def state_layout|def logs_dir|def config_dir|environ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def two_machines|two_machine|TwoMachine|class Rig|def rig\\b|def two_ in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep sweep\\(|sweep_due\\(|prune_stale|sweep_messages in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep type StepSource|StepSource =|class StepSource|identity: SessionIdentity|def steps_for|    times: DoorTimes|    identity:|    clock: in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep complete slice (2[0-9][0-9]|3[0-9][0-9]) in /Users/manta/source/repos/manta/amoeba/.git/logs/HEAD"
  - "grep RETIRED|PreToolUse|start-gate|start_gate|stale_events|WANTED_ENTRIES in /Users/manta/source/repos/manta/amoeba/tests/cli/test_claude_hooks.py"
  - "grep resolved\\.(wait|set)|move_on_after|fail_after|autojump|anyio_backend|clock\\(\\)|FakeClock in /Users/manta/source/repos/manta/amoeba"
  - "grep ^TABLES|TABLES: |TABLES = in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema.py"
sectionsInDocument: 15
sectionsCovered: 13
sectionsNotCovered:
  - "Context Summary"
  - "Rules for every task"
effort: xhigh
turns: 59
promptTokens: 4791201
cachedTokens: 4523773
cacheWriteTokens: 267370
completionTokens: 171377
durationSeconds: 722.7
costUsd: 0.786407
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: pass
    category: coverage
    summary: "Code facts in the task file hold on main"
    location: "project-documents/user/tasks/381-tasks.session-report.md:43"
  - id: F002
    severity: pass
    category: coverage
    summary: "Every success criterion and test case traces to a task"
    location: "project-documents/user/slices/381-slice.session-report.md:452"
  - id: F003
    severity: pass
    category: sequencing
    summary: "Sequencing is acyclic, and tests follow their code"
    location: "project-documents/user/tasks/381-tasks.session-report.md"
  - id: F004
    severity: concern
    category: correctness
    summary: "The walkthrough runs a glob over `~/.claude/projects` that the file forbids"
    location: "project-documents/user/tasks/381-tasks.session-report.md:272"
  - id: F005
    severity: concern
    category: correctness
    summary: "Task 3.3 says `PresenceDeps` already carries a ps runner"
    location: "src/amoeba/mcp/presence.py:34"
  - id: F006
    severity: concern
    category: correctness
    summary: "The tool's one attempt depends on an identity the task never mentions"
    location: "src/amoeba/wiring.py:237"
  - id: F007
    severity: concern
    category: testing
    summary: "The 10-second \"no tick\" test cannot use a fake clock"
    location: "tests/mcp_server/presence_rig.py:63"
  - id: F008
    severity: concern
    category: correctness
    summary: "The hook does not clean the stand-in's line before the environment variable"
    location: "project-documents/user/tasks/381-tasks.session-report.md:191"
  - id: F009
    severity: concern
    category: coverage
    summary: "A missing or non-text dialog question has no rule and no test"
    location: "project-documents/user/tasks/381-tasks.session-report.md:189"
  - id: F010
    severity: concern
    category: correctness
    summary: "Existing flat record-said child logs are never pruned"
    location: "src/amoeba/cli/record_said_command.py:178"
  - id: F011
    severity: concern
    category: scope
    summary: "Changing record-said's child logs is outside this slice's design"
    location: "project-documents/user/tasks/381-tasks.session-report.md:193"
  - id: F012
    severity: concern
    category: sizing
    summary: "Section 7 is too large for one task"
    location: "project-documents/user/tasks/381-tasks.session-report.md:185"
  - id: F013
    severity: concern
    category: process
    summary: "The load test has no explicit CI gate"
    location: ".github/workflows/ci.yml:40"
  - id: F014
    severity: concern
    category: process
    summary: "Thirteen commit markers, several at non-feature points"
    location: "project-documents/user/tasks/381-tasks.session-report.md:83"
  - id: F015
    severity: concern
    category: process
    summary: "A live-test cleanup obligation is a plain bullet, not a checkbox"
    location: "project-documents/user/tasks/381-tasks.session-report.md:258"
  - id: F016
    severity: note
    category: docs
    summary: "Go-back for a machine with no hub is not in 12.1"
    location: "project-documents/user/tasks/381-tasks.session-report.md:265"
  - id: F017
    severity: note
    category: docs
    summary: "`test_migration_020.py` is created twice"
    location: "project-documents/user/tasks/381-tasks.session-report.md:100"
  - id: F018
    severity: note
    category: scope
    summary: "`update_live.py` is not in the design"
    location: "scripts/update_live.py:223"
  - id: F019
    severity: note
    category: correctness
    summary: "`_shows_others_text` needs the session line check"
    location: "src/amoeba/operations/status.py:266"
  - id: F020
    severity: note
    category: sequencing
    summary: "The door version moves to 8 only in section 5"
    location: "project-documents/user/tasks/381-tasks.session-report.md:160"
  - id: F021
    severity: note
    category: sizing
    summary: "Two one-line tasks could be folded into neighbours"
    location: "project-documents/user/tasks/381-tasks.session-report.md:87"
  - id: F022
    severity: note
    category: testing
    summary: "Some tests go beyond the criteria"
    location: "project-documents/user/tasks/381-tasks.session-report.md:91"
  - id: F023
    severity: note
    category: correctness
    summary: "The SQL placeholders and the DO UPDATE need naming"
    location: "src/amoeba/store/sql_sessions.py:33"
  - id: F024
    severity: note
    category: correctness
    summary: "The `_AMOEBA_COMMAND` pattern must keep the start gate"
    location: "src/amoeba/cli/claude_hooks.py:62"
  - id: F025
    severity: note
    category: testing
    summary: "No fixture captures the `amoeba-mcp` process chain"
    location: "project-documents/user/tasks/381-tasks.session-report.md:76"
---

# Review: tasks — slice 381

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [PASS] Code facts in the task file hold on main

I checked the Context Summary's code facts (lines 43–54) against `main`. `steps_for`, `TICK_TIMES`, `hands_off`, `append_day_line`/`recent_lines`, `PresenceState` (`session_id`, `member_id`, `off_reason`, `last_error`, `resolved`), `ToolPresence` (`state`, `clock` only), `run_stand_in()` taking no parameters, `DOOR_VERSION` 7, schema 18, the 19-entry `STEP_CALLS` pin, the 23-table pins, the six `SessionTickRequest` builders and the four `ToolPresence(` builders all match. The one wrong claim is about `PresenceDeps` (below).

### [PASS] Every success criterion and test case traces to a task

All 31 Test Case lines (design 454–484) map to a test bullet. The Functional and Technical Requirements (design 344–371) map to sections 1–13. The exceptions are the findings below.

### [PASS] Sequencing is acyclic, and tests follow their code

Sections run 1 to 13 in the order of the design's Implementation Notes. Each test bullet follows the code it covers (3.2 after 3.1, 4.3 after 4.2, 9.3 after 9.2). The file has no deferral language and no wait for real usage. BLOCKED appears only as the 380 precondition (line 36), which the Amoeba rules allow.

### [CONCERN] The walkthrough runs a glob over `~/.claude/projects` that the file forbids

13.1 says to run the design's walkthrough "as written". Design line 449 ends with `rm -r … ~/.claude/projects/*-report-fixture`, a glob over that folder. Lines 75 and 258 say never glob `~/.claude/projects`. Line 75 also says to find the captured session "as `tests/live/said/harness.py` finds it", but `harness.py:151` and `:177` use `TRANSCRIPTS_ROOT.glob(f"*/{session_id}.jsonl")`, which is also a glob over that folder, keyed by id. The file contradicts itself, and the walkthrough runs on the PM's machine. Fix: state one exact lookup (the walkthrough records the session id and the folder it creates), amend design line 449 to match, and only then run 13.1.

### [CONCERN] Task 3.3 says `PresenceDeps` already carries a ps runner

`PresenceDeps` holds `open_steps`, `cf_run`, `clock` and `after_deps` (lines 37–42). It has no ps runner, so "its ps runner taken from PresenceDeps" (task line 120) describes a field the task never adds. Adding it changes eight constructions: production at `src/amoeba/mcp/server.py:259`, and tests at `tests/mcp_server/presence_rig.py:200`, `tests/hub/session_door_support.py:108`, `tests/hub/test_joined_entry_points.py:83`, `tests/hub/test_sessions_work.py:89`, `tests/test_after_step.py:186`, and the two positional calls `tests/mcp_server/test_after_runner.py:275` and `tests/mcp_server/test_tick.py:154`, which break if the field goes before the others. The mechanical-update rule covers the test edits. 3.3 should name the field, say it is appended last, and say production passes `subprocess.run`.

### [CONCERN] The tool's one attempt depends on an identity the task never mentions

6.1 says the worker "opens its own steps with TICK_TIMES". The server's step source takes `(last, identity)` (`wiring_presence.py:86`). It uses `DoorTimes()` when identity is None (`wiring.py:237`), and `DoorTimes()` retries for 30 seconds (`wire/times.py:41`). TICK_TIMES, one attempt, comes only from passing an identity. `DoorSteps.run` sends the identity only for `SESSION_STEP_NAMES` (`wiring_steps.py:97`, `:134`), so passing `state.identity` (`presence.py:63`) gives one attempt without headers, which is what D7 wants. 6.1 should say so. Otherwise a report_state call can retry for up to 30 seconds, past the design's single attempt.

### [CONCERN] The 10-second "no tick" test cannot use a fake clock

6.3 (line 178) asks for `no_session` after 10 seconds of no tick, "(fake clock)". `FakeClock` drives datetimes only. The wait is an anyio wait on `state.resolved` with a timeout, on loop time (`inbox_resource.py:55`, `presence_task.py:72`), which a datetime fake does not move. Either the test waits the real 10 seconds, as `tests/mcp_server/test_inbox_resource.py:61` does with `anyio.fail_after`, or the wait length becomes a parameter the test sets. The task should say which.

### [CONCERN] The hook does not clean the stand-in's line before the environment variable

D3 (design 162) says the hook cleans and cuts the line before it goes into the environment variable, "with the step's own function". 7.1 applies `clean_line` only to the dialog question (line 189). `start_report_child` (line 191) is the one function both the hook and the stand-in use (9.2, line 231), but the task names no cleaning there. No test sends a long stand-in line; the 5 MB test (line 200) covers the question only. A closing message's last line can exceed the environment limit, so the spawn would fail and the report would be lost, logged as `failed`. Name `clean_line` inside `start_report_child` and add a stand-in test with a long line.

### [CONCERN] A missing or non-text dialog question has no rule and no test

Design 196 says that when `tool_input.questions[0].question` is missing or not text, "the state is still reported, with no line." 7.1 states only the normal path, and no bullet in 7.4 (line 200) covers the case. As written, a missing key raises in the hook and the `waiting` report is lost. Add the rule to 7.1 and a case to 7.4.

### [CONCERN] Existing flat record-said child logs are never pruned

Today's `_start` writes each child's logs as flat files directly under `logs_dir()/said/children/` (lines 178–192). 7.1 (line 192) prunes only day directories under `children/`, which these files are not. Every record-said child log written since 271 would stay forever, so 7.1's line 193 claim that they become "bounded too" is false for them. Prune the flat files by their stamp, or move them as part of the change. `tests/cli/test_record_said_command.py:78` pins the flat path, so that test changes too.

### [CONCERN] Changing record-said's child logs is outside this slice's design

The design's Technical Scope (45–54), Success Criteria (344–371) and Test Cases do not mention record-said's child logs. D3 (157–168) covers the report child only. 7.1 line 193 and the `said` half of 7.4 line 206 change 271's code without a design reason. If the reason is the design rule that every write has a named cleanup, that reason belongs in the design. Otherwise drop it or give it its own task.

### [CONCERN] Section 7 is too large for one task

Section 7 holds four subtasks: the hook and child; the record-said layout and pruning; the warning refactor in `cli/commands.py`; and ten test bullets. Split it. 7a is the hook, the child and their tests. 7b is the report log bounds and the shared warning function, with their tests. If the record-said change stays (see the scope finding), it goes in 7b.

### [CONCERN] The load test has no explicit CI gate

11.1 (line 255) adds a load case, and the design restates its bounds as a Technical Requirement (design 369). The file has no CI task. CI does gate it, but only through `uv run pytest` at line 40, which includes `tests/load` because `pyproject.toml:72` ignores only `tests/live`. The Amoeba rule says gating is not left implicit. 11.1 should say that line 40 gates `test_fifty_ticking_sessions_beside_the_sixteen_clients`, or add an explicit job if the PM wants one.

### [CONCERN] Thirteen commit markers, several at non-feature points

Every top-level section ends in a marker (lines 83, 108, 126, 149, 168, 183, 210, 224, 240, 251, 261, 267, 279), one per task. Section 1 commits only captured fixtures and one stamp test. Section 12 is docs only. Section 13 adds walkthrough results. Merge section 1 into 2, since 2.6 uses the schema-19 fixture, and section 12 into 13. Keep markers at feature points.

### [CONCERN] A live-test cleanup obligation is a plain bullet, not a checkbox

The cleanup rule (line 258) is a plain bullet, so it cannot be checked off, and every box can be ticked with cleanup skipped. Make it a checkbox under 11.2 and 11.3.

### [NOTE] Go-back for a machine with no hub is not in 12.1

12.1 covers only `docs/hub-setup.md`. The design's operator row (design 528) gives a no-hub machine's go-back as `scripts/update_live.py restore`, "as 380 says". If 380 documents it, a pointer is enough.

### [NOTE] `test_migration_020.py` is created twice

1.3 (line 81) creates `tests/store/test_migration_020.py`, and 2.6 (line 100) lists it as new. 2.6 should say it extends that file.

### [NOTE] `update_live.py` is not in the design

5.5 (line 164) adds `session_silent_seconds` to `add_missing_keys`. The design names no such script, and its Test Case (design 482) names only the commands, so the "(Test Case)" label is wrong. Keep it only if the PM wants the live config script to get the key.

### [NOTE] `_shows_others_text` needs the session line check

5.3 (line 157) requires `notice` when a session shows a line. `_shows_others_text` takes messages, runs and waiting only, and the task does not say its signature changes.

### [NOTE] The door version moves to 8 only in section 5

The tick's request changes in 3.3 (line 122) and the new step arrives in 4.2 (line 138), but `DOOR_VERSION` (`src/amoeba/wire/times.py:13`) stays 7 until 5.4. Harmless on a branch. Bumping it in section 3 would keep each commit consistent with its door.

### [NOTE] Two one-line tasks could be folded into neighbours

2.1 (vocabulary) and 9.1 (`handoff_line`) are one-line items. Fold 2.1 into 2.2 and 9.1 into 9.2.

### [NOTE] Some tests go beyond the criteria

The CHECK-drift test (line 91) and the fixture stamp test (line 81) are cheap guards the criteria do not require. Keep them or drop them, as the PM prefers.

### [NOTE] The SQL placeholders and the DO UPDATE need naming

`UPSERT_SESSION` binds 11 literal `?` for nine columns plus owner and machine. Adding `client_process` needs 12 placeholders and a `DO UPDATE SET` entry, or a later tick's value is never stored. 3.4 would catch it, but 3.3 should name it.

### [NOTE] The `_AMOEBA_COMMAND` pattern must keep the start gate

8.1 (line 216) adds `report-turn` to the pattern. The start gate is still removed, so the pattern must keep `amoeba-start-gate\b` beside it.

### [NOTE] No fixture captures the `amoeba-mcp` process chain

1.2 captures only the Bash tool's chain. The server's own tie, which D2's VS Code case depends on, is not captured. Live tests 11.2 and 11.3 use the terminal client only. Design line 151 says VS Code was checked on 20261217, and the plan does not re-check it.

### Run Digest

- Response length: 26000 chars
- Response is newline-free: no
- Tool calls made: 58
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 59
- Tokens — prompt / cached / cache write / completion / reasoning: 4791201 / 4523773 / 267370 / 171377 / not computed
- Duration: 722.7 s
- Cost: $0.79 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 25
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 25
- Finding-shaped matches — surviving validation: 25
