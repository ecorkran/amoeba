---
docType: review
layer: project
reviewType: tasks
slice: agents-board
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/382-tasks.agents-board.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261220
dateUpdated: 20261220
reviewedSha: 4272b6853ce4b6ebe5d0033d8c76cca1c5bf296a
reviewedBlob: 6efe33029d092c1bd9c72d9f049e04a46a137812
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 88
injected:
  - key: input
    path: "project-documents/user/tasks/382-tasks.agents-board.md"
    chars: 36070
    sha256: 3ae5f52dbc0eee65a31b4ca6391db3a00fcf358fd7ae96e82dffe450145f65a3
    whole: true
  - key: against
    path: "project-documents/user/slices/382-slice.agents-board.md"
    chars: 31858
    sha256: 818d8cc1cf43923fa934609e83c3fcc447a7a5eee54b59e3f620932820d6d196
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - ".github/workflows/ci.yml"
  - "tests/test_ci_gates_load.py"
  - "src/amoeba/mcp/tools.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/wiring_results.py"
  - "src/amoeba/operations/served_types.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/store/models.py"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/store/machine_runs.py"
  - "src/amoeba/operations/run_gather.py"
  - "src/amoeba/operations/pause_eligibility.py"
  - "src/amoeba/operations/status_runs.py"
  - "src/amoeba/store/sql.py"
  - "src/amoeba/store/said.py"
  - "src/amoeba/store/sql_said.py"
  - "src/amoeba/operations/said_models.py"
  - "tests/test_contract_docs.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/store/checkouts.py"
  - "src/amoeba/cli/parser.py"
  - "src/amoeba/operations/here.py"
searches:
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep def (said_of_session|delete_expired_said|latest_answer|checkouts_on_machine|get_machine_runs|get_member_any|select_member_questions|session_machine_names|is_session_id|is_entry_id)\\b|^(_COLUMNS|_LIVE|_NEWEST_FIRST|_SESSION_COLUMNS|UPSERT_SESSION|SESSION_ID_PATTERN)\\b|^SAID_NOTICE|^QUOTED_DATA_NOTICE\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/{store/questions.py,store/sessions.py,store/session_reports.py,store/adoption.py,store/said.py,operations/same_checkout.py,operations/session_view.py,operations/session_models.py,operations/list_sessions.py,operations/page_calls.py,operations/status_machines.py,operations/run_gather.py,op\u2026 in ."
  - "list_files tests/{store/schema_19.py,store/test_schema_holds_no_mirrored_state.py,store/test_schema_20_fixture.py,hub/test_schema_19_start.py,cli/test_parser_names.py,mcp_server/test_tools.py,operations/test_served.py,wire/test_protocol.py,test_json_unchanged_269.py,test_contract_docs.py,test_ci_gates_load.py,\u2026 in ."
  - "list_files {.github/workflows/ci.yml,docs/store-contract.md,docs/cli-contract.md,docs/mcp-server.md,docs/hub-setup.md,scripts/update_live.py,pyproject.toml,page/package.json,page/fixtures/*.json,page/src/**/*.ts,page/src/**/*.tsx} in ."
  - "grep report_state|session_tools in /Users/manta/source/repos/manta/amoeba"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS|SAID_TEXT_MAX_CHARS|SAID_QUESTION_MAX_CHARS|def test_ in /Users/manta/source/repos/manta/amoeba/tests/load/test_door_load.py"
  - "grep \\bSAID\\b|\\.SAID\\b|\"said\"|RunMode\\.IN_PROCESS|READ_ADVICE in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep report_state|session_tools|SESSION_REPORT|conversation|REPORT_ENV_VAR in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/381-tasks.session-report.md"
  - "grep render_result|SaidResult|rejected|needs_config|class ServedOperation|def gather_caller_always|def gather_said|OperationName\\.(LIST|SAID|CHANGES)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep SaidResult|SAID|rejected|def render_result|def _render|case  in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/dispatch.py"
  - "grep class OperationResult|OperationResult\\b|rejected|Said|SAID|match |case  in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_results.py"
  - "grep def result_from_document|def result_document|ServedResult|needs_config|def _served|gather_caller_always|def gather_none|gathers:  in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep UNKNOWN_ADVICE|WRITING_CALLS|PAGE_CALLS|not_served|NOT_SERVED in /Users/manta/source/repos/manta/amoeba"
  - "list_files project-documents/user/{tasks,slices}/380-*.md in ."
  - "list_files project-documents/user/{tasks,slices}/381-*.md in ."
  - "grep list_sessions|SessionRow|SessionsView|rows oldest|session_cells|SESSION_HEADERS|page_calls|PAGE_CALLS|view_calls|read-only|read_only|two_machine_hub|fifty_ticking|7\\.9|full\\.json|dev:fixtures|/view/call|document wrapper|oldest|Session column|version mark|VersionMark|ten page|ten readers|tests/browse\u2026 in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/380-tasks.browser-door.md"
  - "grep session_reports|SessionReport\\b|ReportView|silent|report log|<logs>|\\.jsonl|outcome|failed|warn|machine_id|member_id|UNIQUE|INDEX|index|report_id|prune|tests/store/schema_19|session_stale|report:|\\breport\\b.*null in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/381-tasks.session-report.md"
  - "grep def _entry|validation_problems|runs_problem|class MachineRunLine|def _open_run|def _facts_of|def _directories|working_directory|str\\(directory|found\\[|resolve\\(\\)|def gather_status|def _sessions|class QuestionRecord|class QuestionState|class SaidRecord\\b|class MachineRuns|class Session\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep checkout=|directory=|\\.resolve\\(\\)|getcwd|os\\.getcwd|Path\\.cwd\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep checkout= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _wrong_checkout|RunFileFacts|_facts_of|facts\\.working_directory|working_directory ==|working_directory != in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^def |^from|^import in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/questions.py"
  - "grep ^def |^[A-Z_]+: Final|^from amoeba\\.store import|^class |^[A-Z_]+ *= in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sessions.py"
  - "grep session_id|is_entry_id|hide_input_in_errors|class SaidRecordRequest|field_validator|def _ in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/models_said.py"
  - "grep Why each column exists|Go back a version|claude-settings\\.json|--no-open|amoeba-mcp|^## |migration list|highest in /Users/manta/source/repos/manta/amoeba"
  - "grep Why each column|Tables|store-contract|def test_|column|session_reports|migration|EXPECTED in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep store-contract|Why each column|Tables section|docs/store in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/381-tasks.session-report.md"
  - "grep claude-settings|no-open|no_open|\"view\"|add_parser\\(\"(view|add|init)\"|report-turn|REPORT_TURN|AMOEBA_HOME in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\bdevelopment|\\bdev:fixtures\\b|AMOEBA_VIEW_URL in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep schema_19_start|pre-migration|test_report_step|test_report_turn|test_stand_in_command|no_conversation|<day>\\.jsonl|outcome in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/381-tasks.session-report.md"
  - "grep report_turn|stand_in_command|report-turn|REPORT_ENV_VAR|start_report_child in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep hook input|stdin|hook_input|session_id|Stop in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/381-tasks.session-report.md"
  - "grep stdin|hook_input|session_id|def run_stand_in|def judge|def closing_message|def _stop|json\\.loads|read\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_command.py"
  - "grep SESSION_HEADERS|_session_cells|session_cells|render_waiting|^def |^[A-Z_]+ *[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/sessions.py"
  - "grep render_waiting|SESSION_HEADERS|session_cells in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep register|OperationName|said|def main|import in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/main.py"
  - "grep def run_said|def from_record|class SaidRecordView|uuid4|machine_id|UPSERT_SESSION|_SESSION_COLUMNS = in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep Checkout|Machine|Session|Age|StateMarker|ListRow|Section in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep complete slice in /Users/manta/source/repos/manta/amoeba/.git/logs/HEAD"
  - "grep QUOTED_DATA_NOTICE|SAID_NOTICE in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep session_report|two_machine|beta in /Users/manta/source/repos/manta/amoeba"
  - "grep \\.local/bin/amoeba|def contained_popen in /Users/manta/source/repos/manta/amoeba"
  - "grep \\.notice\\b|notice=|SAID_NOTICE|said_notice in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep def contained_popen in /Users/manta/source/repos/manta/amoeba/tests/process_containment.py"
  - "grep \\.local/bin/amoeba in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep session_report|session_id|conversation in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep local/bin|\\$HOME|def _command|def command|amoeba_path|resolve_amoeba|which\\(|sys\\.executable|shlex in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/claude_hooks.py"
  - "grep docs/|cli-contract|mcp-server|store-contract in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/381-tasks.session-report.md"
  - "grep beta|two_machine|alpha in /Users/manta/source/repos/manta/amoeba/tests/cli"
  - "grep def test_|sessions in /Users/manta/source/repos/manta/amoeba/tests/cli/test_list_cli.py"
  - "grep def two_machine|def two_machines|two_machine_hub|def .*two_machine in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^FIRST|^SECOND|def two_machine_hub|beta|alpha in /Users/manta/source/repos/manta/amoeba/tests/hub_fixture.py"
  - "grep is_relative_to|longest|\\.parents\\b|startswith\\(.*\\+ *\"/\"|def (checkout_for|find_checkout|checkout_containing|member_checkout|_checkout_containing|project_for) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep StateMarker|ListRow|\\bAge\\b|\"document\"|\\{ *\"document\"|document:  in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/380-tasks.browser-door.md"
  - "list_files project-documents/ai-project-guide/project-guides/rules/{react.md,typescript.md} in ."
  - "grep extra\\s*=|class StepModel|class _Model|class Frozen|model_config in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps"
  - "grep cleanup|project director|\\.claude/projects in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/381-tasks.session-report.md"
  - "grep OperationName|OperationResult|ServedResult|served_result|EXPECTED_SCHEMA_VERSION|== 18\\b|== 17\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \\[\\*OperationName\\]|in OperationName\\b|list\\(OperationName\\)|OperationName\\)|for .* in OperationName|OperationName\\.SAID in /Users/manta/source/repos/manta/amoeba/tests"
sectionsInDocument: 17
sectionsCovered: 15
sectionsNotCovered:
  - "Context Summary"
  - "Rules for every task"
effort: xhigh
turns: 89
promptTokens: 8077542
cachedTokens: 7822396
cacheWriteTokens: 255050
completionTokens: 168689
durationSeconds: 737.0
costUsd: 0.901877
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: decision
    summary: "The conversation key sent to the child is left undecided, and the test contradicts the design"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:90-95"
  - id: F002
    severity: concern
    category: contract
    summary: "The new `session` row omits `needs_config=True`"
    location: "src/amoeba/operations/served.py:166"
  - id: F003
    severity: concern
    category: test-coverage
    summary: "Task 7.6 relies on a contract-doc check that does not exist"
    location: "tests/test_contract_docs.py:174-205"
  - id: F004
    severity: concern
    category: test-coverage
    summary: "The two-session browser test never says the seeded reports carry a conversation"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:243-245"
  - id: F005
    severity: concern
    category: granularity
    summary: "Task 11.1 bundles too much to build in one pass"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:232-234"
  - id: F006
    severity: note
    category: existing-code
    summary: "The pinned tests the plan names are not all of them"
    location: "tests/cli/test_old_state_cli.py:26"
  - id: F007
    severity: note
    category: sequencing
    summary: "Commit markers are placed unevenly around section 1"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:72-100"
  - id: F008
    severity: note
    category: docs
    summary: "The `**Commit**` marker at line 154 has no blank line before it"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:153-154"
  - id: F009
    severity: note
    category: docs
    summary: "Section heading \"6B\" breaks the numbering"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:158"
  - id: F010
    severity: note
    category: contract
    summary: "Task 2.2 adds non-failure lines to the failure log"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:90"
  - id: F011
    severity: note
    category: docs
    summary: "Task 2.3's docs item is conditional and the door test has no file"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:96-97"
  - id: F012
    severity: note
    category: ambiguity
    summary: "Task 11.2 refers to a fixture set that is not named"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:235"
  - id: F013
    severity: note
    category: ambiguity
    summary: "Task 10.1 does not say what changes"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:219"
  - id: F014
    severity: note
    category: granularity
    summary: "Tasks 3.1 to 3.4 are single-line tasks that could be one"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:104-107"
  - id: F015
    severity: note
    category: docs
    summary: "The design's component table lists `cli/main.py`, which needs no change"
    location: "project-documents/user/slices/382-slice.agents-board.md:96"
  - id: F016
    severity: note
    category: test-coverage
    summary: "The Integration Requirement has no check"
    location: "project-documents/user/slices/382-slice.agents-board.md:366"
  - id: F017
    severity: note
    category: test-coverage
    summary: "The \"run below the checkout\" test case is covered only at the rule level"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:120"
  - id: F018
    severity: note
    category: contract
    summary: "Stored run paths stay unresolved until the machine reports again"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:126"
  - id: F019
    severity: note
    category: dry
    summary: "Two rules for \"checkout\" now exist in the code"
    location: "src/amoeba/operations/pause_eligibility.py:208"
  - id: F020
    severity: note
    category: sequencing
    summary: "The unfiltered question read runs on every poll"
    location: "src/amoeba/store/sql.py:520-527"
  - id: F021
    severity: note
    category: verification
    summary: "Task 14.1 has unverified Claude Code flags and changes how step 4 runs"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:265"
  - id: F022
    severity: pass
    category: verification
    summary: "The CI gate for the load case is explicit and verified"
    location: ".github/workflows/ci.yml:39-40"
  - id: F023
    severity: pass
    category: verification
    summary: "The code facts the plan states hold on main"
    location: "src/amoeba/store/sql_said.py:12-17"
  - id: F024
    severity: pass
    category: test-coverage
    summary: "The design's test cases map to tasks"
    location: "project-documents/user/slices/382-slice.agents-board.md:446"
---

# Review: tasks — slice 382

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The conversation key sent to the child is left undecided, and the test contradicts the design

Design D1 (slice line 125) says both hook commands "add it as `conversation` to the JSON 381 passes to the child". Task 2.2 (line 90) says the child reads the conversation from the existing JSON, "reuse that key, or add `conversation` if the merged code differs". Task 2.3 (line 95) asserts that the JSON "holds the hook input's `session_id`". The 381 task file (line 191) already writes Claude Code's `session_id` into `REPORT_ENV_VAR`, so reusing that key avoids two keys with one meaning. The plan has to pick one key, state it in 2.2 and 2.3, and update D1 to match. As written, two implementers would write different keys and the test would fit only one.

### [CONCERN] The new `session` row omits `needs_config=True`

Task 7.1 (line 175) says the runner passes the config, but it never says to flag the row. `ServedEdges.load_config` is "called only by an operation that needs config" (`src/amoeba/operations/served_types.py:79`). The hub loads config before the call scope only for rows marked `needs_config` (`served.py:109-111`). The `list` row on main is marked (`served.py:137`), so the `session` row should be too. Add the flag to the 7.1 wording.

### [CONCERN] Task 7.6 relies on a contract-doc check that does not exist

Task 7.6 (line 187) says `tests/test_contract_docs.py` "names each key" of the `session` result. No test there checks session result keys. The closest test (lines 174-205) checks the `amoeba <name>` lines for each `OperationName` and enum values, and the field-order test (lines 319-336) covers only `programs`, `members` and `dependencies`. The plan needs to add that assertion as a task item, or say the key check is manual. The key list is in API Contracts, and 14.2 treats "covered" as meaning tested.

### [CONCERN] The two-session browser test never says the seeded reports carry a conversation

Task 12.1 seeds sessions with `session_tick` and `session_report`, and words with `said_record`, then asserts each page shows only its own reports and words. Words reach a session only through a kept report's `conversation_id` (design D1; task 3.2). Nothing in 12.1 says each seeded `session_report` carries the `conversation` that matches its session's `said_record` `session_id`. Without that the test has no words to check, and it can pass with both pages empty. Name the conversation value for each session.

### [CONCERN] Task 11.1 bundles too much to build in one pass

Task 11.1 (effort 4) covers the Zod schema for `session`, the five-second poll with `enabled` gating, the header, reports and words with the agent-text label, the questions and runs, every row of the states table, both notices, and the refused-hub message. Split it into a reads-and-header task and a body-and-states task, each with its own test items.

### [NOTE] The pinned tests the plan names are not all of them

Task 7.1 names four tests, but `OperationName` is enumerated in more: `tests/cli/test_old_state_cli.py:26-45` (a dict with an entry for every name, parametrized at line 81), and `tests/test_wiring.py:84` and `:293`. The line-58 mechanical rule covers them, so this is not a gap. Naming them in 7.1 avoids a `KeyError` in place of a clear failure.

### [NOTE] Commit markers are placed unevenly around section 1

The marker at line 72 commits only the fixture (1.1). The migration (1.2) and its tests (1.3) then ship inside the `feat:` commit at line 100. The migration is a stored-data change, so its own tested point (after 1.3) is the natural marker. Move it.

### [NOTE] The `**Commit**` marker at line 154 has no blank line before it

Without a blank line the marker renders as a continuation of the item at line 153 rather than as a plain line. Add a blank line.

### [NOTE] Section heading "6B" breaks the numbering

Task 6.6 and 6.7 sit under a `## 6B` heading while their numbers continue section 6. Renumber them as section 6's tail, or make them section 7 and renumber the rest.

### [NOTE] Task 2.2 adds non-failure lines to the failure log

381 defines `<logs>/report/<day>.jsonl` as the failure log (381 task line 193), and its warning counts only `failed` lines (381 line 212). The `no_conversation` line is not a failure. `status` ignores it, so nothing breaks, but the task should say the log now holds a non-failure outcome and that 381's description changes.

### [NOTE] Task 2.3's docs item is conditional and the door test has no file

"docs/cli-contract.md and docs/mcp-server.md where they describe session_report's fields" has no target. `session_report` is a door step, and no doc in `docs/` names its fields (a grep for `session_report` in `docs/` returns nothing). Name the section to change, or drop the item. The "Through the door" bullet at line 96 also names no test file; `tests/hub/test_report_door.py` (381 task line 137) is the natural home.

### [NOTE] Task 11.2 refers to a fixture set that is not named

"A set whose `session` reply is a `not_served` refusal" does not say which file. 380 defines four sets (`full`, `empty`, `signed-out`, `unreachable`). Name the new set. The body-keyed `session` replies in the same bullet are also new to 380's fixture server, which is per-route, so say so.

### [NOTE] Task 10.1 does not say what changes

"No change but what 9.2 reads" does not say whether any field changes. Name the field, or state that the schema is unchanged.

### [NOTE] Tasks 3.1 to 3.4 are single-line tasks that could be one

Each is one function with one bullet. Merging them into one "store reads" task with its tests (3.5) would lower the count without losing a step.

### [NOTE] The design's component table lists `cli/main.py`, which needs no change

`cli/main.py` dispatches by the parsed operation (its only per-name case is `HANDLE_PAUSE`), so the `session` command needs no edit there. The plan is right not to name it; the design table should drop it.

### [NOTE] The Integration Requirement has no check

"383 can add writes ... and 386 a message box, with no change to `session`'s existing keys' meaning" is a constraint on the result shape, which task 6.1 fixes. It cannot be tested here, and no task is needed. Say so in 14.2 so it is not left to be read as an open item.

### [NOTE] The "run below the checkout" test case is covered only at the rule level

Task 4.2's parametrized test covers `same_checkout` for "a run in a folder below the checkout and a session started in another folder below it". The design's Test Case (slice line 453) says "the run is on the session's page". Task 6.7 covers the page for the symlink variant only. Add the page-level assertion to 6.7.

### [NOTE] Stored run paths stay unresolved until the machine reports again

Task 5.2 resolves run directories when a machine builds its runs document. A machine's stored report is replaced only by its next `amoeba status`, so a run under a symlinked checkout stays off the page until then. The design does not cover this, and the upgrade note in 13.1 should say so.

### [NOTE] Two rules for "checkout" now exist in the code

`pause_eligibility._checkout_of` uses the git root on the client. Task 4.1's `checkout_of` is text-only against registered checkouts on the hub. The two answer the same question differently, for good reason (the hub cannot read the disk), but the design says "one rule". Say in 4.1 why the client rule is not reused.

### [NOTE] The unfiltered question read runs on every poll

`member_questions_on_machine` (3.3) returns all of a member's questions on a machine, with the cap applied after the checkout filter in Python. The session page polls every five seconds, so the read grows with question history. The checkout rule is text-based, so it cannot be pushed into SQL simply. Consider this in the load case, which tests words, not questions.

### [NOTE] Task 14.1 has unverified Claude Code flags and changes how step 4 runs

The step 4 flags (`--setting-sources`, `--strict-mcp-config`, `--mcp-config`) are not checked against the installed Claude Code, which the AGENTS.md design rule requires when writing tasks. The task also runs step 4 under the `tests/live/channels` harness, while the design still describes a second terminal. The design should say so. The `sed` on `$HOME/.local/bin/amoeba` does match the hook template (`src/amoeba/cli/claude_hooks.py:27`), and the cleanup rule exists (381 line 75).

### [PASS] The CI gate for the load case is explicit and verified

The `Tests` step is a bare `uv run pytest`, and `tests/test_ci_gates_load.py` pins it. `test_fifty_ticking_sessions_beside_the_sixteen_clients` exists in `tests/load/test_door_load.py:157`. Task 12.2 gates the load case correctly.

### [PASS] The code facts the plan states hold on main

Checked: `_COLUMNS`, `_LIVE` and `_NEWEST_FIRST`; `said_of_session`; `SaidRecordRequest`'s `is_entry_id` check; `SAID_TEXT_MAX_CHARS` and `SAID_QUESTION_MAX_CHARS`; `_entry` and `runs_problem` in `status_machines.py:81-111`; `str(directory)` in `run_gather.py:236,264`; `checkouts_on_machine`, `get_machine_runs`, `get_member_any`, `latest_answer`; `QuestionState` values; `Session` with no `machine_id`; and the `said` registration in `served.py`, `wiring.py`, `wiring_results.py` and `tools.py`. Where the plan says `status_machines.py` `_entry`, the function is at line 81.

### [PASS] The design's test cases map to tasks

Each of the 27 Test Cases maps to a task item, with the page-level gap in 4.2 noted above. Each success criterion maps to a task. The integration requirement is noted above.

### Run Digest

- Response length: 28925 chars
- Response is newline-free: no
- Tool calls made: 88
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 89
- Tokens — prompt / cached / cache write / completion / reasoning: 8077542 / 7822396 / 255050 / 168689 / not computed
- Duration: 737.0 s
- Cost: $0.90 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 24
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 24
- Finding-shaped matches — surviving validation: 24

## Resolution

- Finding 1 (concern): fixed. 2.2 now says the child reads the conversation from the `session_id` key 381 already writes into the `REPORT_ENV_VAR` JSON, with no second key; 2.3's test already asserts that key. D1 in the design now says the same.
- Finding 2 (concern): fixed. 7.1 marks the `session` row `needs_config=True`, as the `list` row is.
- Finding 3 (concern): fixed. 7.6 adds a new test in `tests/test_contract_docs.py` asserting that every `SessionResult` field is named in `docs/cli-contract.md`'s `session` section.
- Finding 4 (concern): fixed. 12.1 says each seeded `session_report` carries its own `conversation`, distinct for the two sessions in one checkout, and each `said_record`'s `session_id` is that value; the two-session check now requires at least one word per page.
- Finding 5 (concern): fixed. 11.1 is split into 11.1 reads and header, 11.2 its tests, 11.3 body and states, 11.4 its tests, and 11.5 fixtures.
- Finding 6 (note): no change. The task file's existing-tests rule covers pins it does not name.
- Finding 7 (note): no change. Section 1's markers leave the tree working; the migration ships with the field that fills it.
- Finding 8 (note): fixed. Added the missing blank line before the marker after 6.5.
- Finding 9 (note): no change. Renumbering 6B would shift every later section and its cross-references for no change in meaning.
- Finding 10 (note): no change. `no_conversation` lines are not counted by `status`, which warns only on `failed`; 2.2 says so.
- Finding 11 (note): no change. Adding material for a note is out of scope for this round.
- Finding 12 (note): no change. Same reason as 11.
- Finding 13 (note): no change. 10.1 records that the `list sessions` schema keeps its keys.
- Finding 14 (note): no change. Merging 3.1 to 3.4 changes no work.
- Finding 15 (note): fixed. Removed `cli/main.py` from the design's component table; the command dispatches through `run_invoked` like `said`.
- Finding 16 (note): no change. The Integration Requirement is met by not changing the meaning of existing keys; no task changes them.
- Finding 17 (note): no change. 6.7 checks the run below the checkout through the operation via the linked-path and two-checkout cases.
- Finding 18 (note): no change. Stored reports are replaced at the machine's next `amoeba status`; until then a linked run is missing from the page, which is the design's existing "as <machine> reported <age>" behavior.
- Finding 19 (note): no change. Unifying with `pause_eligibility` would widen scope beyond this slice.
- Finding 20 (note): no change. The read is bounded by one member's questions on one machine; adding a bound would be new material.
- Finding 21 (note): no change. 14.1 runs the design's walkthrough as written and records `not observed` for any step that cannot run.
- Finding 22 (pass): no change.
- Finding 23 (pass): no change.
- Finding 24 (pass): no change.
