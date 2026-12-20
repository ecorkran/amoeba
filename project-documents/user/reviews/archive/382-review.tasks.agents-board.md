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
reviewedSha: 387ecf221dc0b5c43d32e81a0553b8b2616e8229
reviewedBlob: dbf9157a7f139cb89b71aa3ae1a1239857309b3a
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 90
injected:
  - key: input
    path: "project-documents/user/tasks/382-tasks.agents-board.md"
    chars: 34857
    sha256: 0e49ed768e6d1a84e26383461e82456ec7b2283424188c771a5a8b5f12c06b17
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
  - "src/amoeba/operations/steps/models_said.py"
  - "src/amoeba/store/sql_sessions.py"
  - "src/amoeba/wire/times.py"
  - "project-documents/user/reviews/262-review.slice.local-work-through-the-hub.md"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/store/models.py"
  - "src/amoeba/operations/run_gather.py"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/wiring_results.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/config/home.py"
  - "tests/test_contract_docs.py"
  - "src/amoeba/operations/served_runners.py"
  - "tests/cli/test_old_state_cli.py"
  - "tests/mcp_server/test_in_process.py"
  - "tests/operations/test_served.py"
  - "tests/mcp_server/test_tools.py"
  - "src/amoeba/operations/here.py"
searches:
  - "list_files project-documents/user/tasks/38*.md in ."
  - "list_files project-documents/user/slices/38*.md in ."
  - "list_files src/amoeba/store/schema/* in ."
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION\\s*= in /Users/manta/source/repos/manta/amoeba/src"
  - "grep complete slice 38[01] in /Users/manta/source/repos/manta/amoeba/.git/logs"
  - "grep DOOR_VERSION in /Users/manta/source/repos/manta/amoeba"
  - "grep def is_entry_id|def is_session_id|SESSION_ID_PATTERN|ENTRY_ID_PATTERN|_ENTRY_ID|_SESSION_ID in /Users/manta/source/repos/manta/amoeba/src"
  - "grep class SaidRecordRequest|is_entry_id|hide_input_in_errors|class SessionReportRequest in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def said_of_session|def delete_expired_said|^_COLUMNS|^_LIVE|^_NEWEST_FIRST|session_id in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep DOOR_VERSION[:=]|DOOR_VERSION\\b.*\\d|door_version.*=|^DOOR_VERSION in /Users/manta/source/repos/manta/amoeba/src"
  - "grep session_reports|schema_19|schema_20|019_|020_|prune_after|keeps a live|cleanup|claude-settings|REPORT_ENV_VAR|session_id in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "grep session_reports|schema_19|schema_20|019_|020_|migration|REPORT_ENV_VAR|cleanup|claude-settings|test_schema_19_start|report_turn|stand_in|report_state|session_id in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/381-tasks.session-report.md"
  - "grep list_sessions|SessionRow|SessionsView|page_calls|PAGE_CALLS|run_page_call|view_calls|session_cells|SESSION_HEADERS|look/|StateMarker|ListRow|Section|Age\\b|fixtures/|test_page_fixtures|tests/browser|two_machine_hub|test_fifty_ticking|MAX_TICK_SECONDS|MAX_GAP_SECONDS|test_door_load|test_ci_gates_load|\u2026 in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/380-tasks.browser-door.md"
  - "grep door version|DOOR_VERSION|door_version in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/381-tasks.session-report.md"
  - "grep [Dd]oor version (bumps|must|changes|is bumped|goes|becomes)|bump the door|DOOR_VERSION becomes|add(ing)? a served operation|new served operation|new operation.*door in /Users/manta/source/repos/manta/amoeba/project-documents"
  - "grep class StepModel|extra|ConfigDict\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/model_base.py"
  - "grep session_tools|report_state|hook input|hook's input|session_id.*(missing|absent|not|malformed)|logs? it|report log|claude-settings|test_report_step|test_session_report|cleanup rule|removes .*Claude Code project|project director in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep claude-settings|amoeba-mcp|^\\[project\\.scripts\\]|addopts|testpaths|--ignore|tests/load|playwright in /Users/manta/source/repos/manta/amoeba"
  - "grep render_waiting|session_cells|SESSION_HEADERS|_session_cells|def render_result|def render_said|SAID in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^from|^import|def render_waiting|sessions_section|status_sessions|session_entry in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/waiting.py"
  - "grep def select_member_questions|SELECT_MEMBER_QUESTIONS|def member_questions|def checkouts_on_machine|def get_machine_runs|def get_member_any|def latest_answer|def read\\(|def session_machine_names|def get_machine_runs in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class ServedOperation|gathers|^class |^def |^    [a-z_]+: |OperationName.SAID in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/served.py"
  - "grep class QuestionRecord|class QuestionState|class Session\\b|class Session\\(|class SessionReport|class MachineRuns|class Member\\b|class Member\\(|paused_at|checkout:|machine_id:|slice_label|claimed_at|updated_at|waiting_on_pm|answered =|closed =|waiting_on_request|claimed =|member_id:|session_id:|started\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/models.py"
  - "grep def checkouts_on_machine|def get_machine_runs|def member_questions|def get_member_any|def select_member_questions|def latest_answer in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep class Checkout\\b|class Checkout\\(|class MachineRuns|class RunsDocument|class MachineRunLine|runs_problem|validation_problems|def _entry|def _open_run|def _facts_of|working_directory|str\\(directory\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep working_directory|_wrong_checkout|def _wrong_checkout|resolve\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/pause_eligibility.py"
  - "grep working_directory in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files tests/{test_json_unchanged_269.py,test_contract_docs.py,test_page_fixtures.py,test_ci_gates_load.py,process_containment.py,store/test_schema_holds_no_mirrored_state.py,store/adoption.py,cli/test_parser_names.py,mcp_server/test_tools.py,operations/test_served.py,wire/test_protocol.py,operations/test_\u2026 in ."
  - "list_files {tests/load,tests/browser,tests/live/channels,tests/store/schema_17.py,tests/hub/test_schema_17_start.py,page,docs,.github/workflows}/** in ."
  - "list_files docs/*.md in ."
  - "grep SERVED_OPERATIONS|def place_served|case OperationName|def _document_for|OperationResult|rejected|exit|def register_said|register_said|SAID\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep name: Tests|- name: Tests|run: uv run pytest|tests/load|pytest in /Users/manta/source/repos/manta/amoeba/.github/workflows/ci.yml"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS|def test_fifty_ticking_sessions_beside_the_sixteen_clients|SAID_TEXT|sixteen|ten in /Users/manta/source/repos/manta/amoeba/tests/load/test_door_load.py"
  - "grep SESSION|\"session|session\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/names.py"
  - "grep class QuestionState|WAITING_ON_PM|WAITING_ON_REQUEST|CLAIMED = |ANSWERED = |CLOSED =  in /Users/manta/source/repos/manta/amoeba/src"
  - "grep Why each column exists|highest|migration|Go back a version|list sessions|## |def test_|KEYS|keys in /Users/manta/source/repos/manta/amoeba"
  - "grep COPY_RUNTIME_TABLES|STORE_TABLES|TableKind|SELECT \\*|columns|def copy|INSERT INTO|PRAGMA table_info|table_info in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep table_info|SELECT \\* FROM|INSERT INTO .* SELECT|mirrored|column in /Users/manta/source/repos/manta/amoeba/tests/store/test_schema_holds_no_mirrored_state.py"
  - "grep ATTACH|SELECT \\*|INSERT INTO \\{|copy|backup\\(|shutil|sqlite3\\.connect|\\.backup in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep needs_config in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep OperationName\\.SAID|\"said\"|SERVED_OPERATIONS|OperationName\\)|for name in OperationName|list\\(OperationName|len\\(OperationName|served_names|SERVED\\b|\\bSERVED\\.|place_served|OperationResult in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DOOR_VERSION|door_version.*== 7|== 7\\b|\\b7\\b.*door|DOOR_VERSION_NAME in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep OperationName\\.SAID|\"said\"|SAID\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep OperationName|set\\(|for .* in |assert .*==|def test_|SAID|_ARGV|_CASES in /Users/manta/source/repos/manta/amoeba/tests/mcp_server/test_in_process.py"
  - "grep OperationName|set\\(|for .* in |def test_|_CASES|assert .*keys|assert .*== set in /Users/manta/source/repos/manta/amoeba/tests/test_wiring.py"
  - "grep in OperationName|set\\(OperationName\\)|list\\(OperationName\\)|len\\(OperationName|IN_PROCESS_TOOLS|REFUSED\\b|CASES\\b|ARGV|INTERNAL_LINES|CLI_LINES|OperationName\\]|\\.keys\\(\\)|for name, |for name in CASES|in CASES|in REFUSED|in ARGV in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep class ToolSpec|timeout_advice|mode:|mode=|RunMode|def __post_init__|raise|assert|IN_PROCESS|CLI_ONLY in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/tools.py"
  - "grep timeout_advice|class ToolSpec|mode: |RunMode in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/tool_spec.py"
  - "grep ^QUOTED_DATA_NOTICE|def from_record|^class SaidRecordView|^SAID_NOTICE|^class SaidRecord\\b|^class SaidRecord\\(|class SaidResult|def said_of_session|class SaidRecord in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def test_|resolve|symlink|working_directory|tmp_path|tempfile in /Users/manta/source/repos/manta/amoeba/tests/operations/test_run_gather.py"
  - "grep \\.resolve\\(\\)|class Checkout\\b|class Checkout:|class Checkout\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep directory in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/session.py"
  - "grep cwd\\(\\)|directory=|resolve|absolute in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep directory in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/presence.py"
  - "grep def _directory|def identity|directory|Path\\(|resolve in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/tick.py"
  - "grep \\.directory = |directory=str\\(|directory=os\\.getcwd|getcwd|cwd\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep silent|no report|Waiting on you|waiting|idle|working in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "grep silent|no report|class SessionState|SessionState|ReportSource|hook_order|reported_at|prune_after_days in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/381-tasks.session-report.md"
  - "grep walk|every name|refused|not_served|code=|#/|replaces the address|address in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/380-tasks.browser-door.md"
  - "grep ^type ServedResult|ServedResult = |uuid4\\(\\)\\.hex|class MachineRunLine|class MachineEntry in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\.local/bin|HOME|def _entry|command=|f\"\\{|amoeba_script|resolve_amoeba|def hook_settings|def settings_hooks|return \\{ in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/claude_hooks.py"
  - "grep working_directory|directory in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status_runs.py"
  - "grep \"document\"|document wrapper|/view/call/|view/call/\\{|body \\{ in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/380-tasks.browser-door.md"
  - "grep \"document\"|/view/call/|document wrapper in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep found\\s*=|found: |_directories\\(|def _gather|lookups|= dict\\(|\\{directory|for directory in in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/run_gather.py"
  - "grep def two_machine_hub|def two_machine_fixture|two_machine_hub\\b in /Users/manta/source/repos/manta/amoeba/tests"
sectionsInDocument: 16
sectionsCovered: 2
sectionsNotCovered:
  - "1. The column and the schema-20 fixture (D1, Database / Storage Schema; effort 2)"
  - "2. The report names its conversation (D1, D8; effort 3)"
  - "3. The store reads (D1, D2, D3, D4; effort 3)"
  - "4. One checkout rule (D3; effort 2)"
  - "5. Reported runs, resolved (D3; effort 2)"
  - "6. The operation `session` (D2, D3, D4, API Contracts; effort 5)"
  - "7. Registration, the command and the page call (D2, D8, API Contracts; effort 3)"
  - "8. The order and the `Session` column of `list sessions` (D6; effort 2)"
  - "9. The address and the layout (D5, D6; effort 3)"
  - "10. The board (D6, D7, UI Specifications; effort 4)"
  - "11. The session's page (D4, D5, UI Specifications; effort 4)"
  - "12. Browser tests and the load case (Success Criteria, Technical Requirements; effort 4)"
  - "13. The documents (D8, Operator walkthrough; effort 1)"
  - "14. Walkthrough and final validation (effort 3)"
effort: xhigh
turns: 91
promptTokens: 9426717
cachedTokens: 9115432
cacheWriteTokens: 311185
completionTokens: 173250
durationSeconds: 763.8
costUsd: 1.048721
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "D8 keeps door version 8 while the new request field is refused by an older hub"
    location: "project-documents/user/slices/382-slice.agents-board.md:209"
  - id: F002
    severity: concern
    category: error-handling
    summary: "A missing or malformed hook `session_id` is sent as `None` with no record"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:90"
  - id: F003
    severity: concern
    category: correctness
    summary: "5.2 invites a KeyError by resolving the path before a lookup keyed on the unresolved path"
    location: "src/amoeba/operations/run_gather.py:225-239"
  - id: F004
    severity: concern
    category: completeness
    summary: "7.2 leaves the tool row's mode, directory flag and timeout advice unstated"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:170"
  - id: F005
    severity: concern
    category: test-coverage
    summary: "7.6 says 380's refusal walk \"now reaches `session`\" without saying what changes"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:180"
  - id: F006
    severity: concern
    category: granularity
    summary: "Section 6 bundles five reads, their tests and one commit"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:132"
  - id: F007
    severity: note
    category: completeness
    summary: "7.1 names four pinned tests and does not say whether `session` needs config"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:169"
  - id: F008
    severity: note
    category: docs
    summary: "Status run directories change for runs started through a link, which 5.1 and the Technical Requirement say does not happen"
    location: "src/amoeba/operations/status_runs.py:137"
  - id: F009
    severity: note
    category: completeness
    summary: "The pinned-column rule needs its reason named"
    location: "tests/store/test_schema_holds_no_mirrored_state.py:22"
  - id: F010
    severity: note
    category: performance
    summary: "The question read is unbounded on every poll"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:106"
  - id: F011
    severity: note
    category: determinism
    summary: "Waiting cards with equal report times have no tie-break"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:188"
  - id: F012
    severity: note
    category: test-coverage
    summary: "The sub-folder run case is checked at rule level only"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:120"
  - id: F013
    severity: note
    category: commit-cadence
    summary: "Commit markers sit after nearly every section"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:72"
  - id: F014
    severity: note
    category: verification
    summary: "The live Claude Code walkthrough can be skipped and the slice still completes"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:259"
  - id: F015
    severity: note
    category: granularity
    summary: "Some items have no work in them"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:213"
  - id: F016
    severity: note
    category: docs
    summary: "Code facts mark `SESSION_HEADERS` as created by 380"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:52"
  - id: F017
    severity: pass
    category: verification
    summary: "Precondition and code facts match main"
    location: "project-documents/user/tasks/382-tasks.agents-board.md:43"
  - id: F018
    severity: pass
    category: coverage
    summary: "Coverage, sequencing and scope"
    location: "project-documents/user/slices/382-slice.agents-board.md:444"
  - id: F019
    severity: pass
    category: verification
    summary: "The load case is gated in CI"
    location: ".github/workflows/ci.yml:39"
---

# Review: tasks — slice 382

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] D8 keeps door version 8 while the new request field is refused by an older hub

D8 says the door version stays 8, because `session` is a new call and `conversation` is an optional field. But `StepModel` is `extra="forbid"` (`src/amoeba/operations/steps/model_base.py:18`), so a hub at version 8 (381's bump) refuses any `session_report` that carries `conversation`. A 382 machine and a 381 hub both report 8, so the handshake check (`src/amoeba/client/call.py:126`) cannot catch the mismatch. The design accepts that the machine's hook reports are refused until the hub is upgraded (line 209; operator table line 495).

The repo's precedent points the other way. 262's review failed a change that "older clients cannot use, but the door version does not change", and bumped it (`project-documents/user/reviews/262-review.slice.local-work-through-the-hub.md:224`). 263 did not bump for added calls and headers. A new body field that an older hub refuses falls on 262's side. Task 14.2 (`382-tasks.agents-board.md:264`) pins `DOOR_VERSION` at 8, so the task file hard-codes an open decision. The PM should either bump to 9 and update 14.2 and the Technical Requirement, or record in D8 why this case differs from 262.

### [CONCERN] A missing or malformed hook `session_id` is sent as `None` with no record

2.2 says that a hook input with no `session_id`, or one not of `is_entry_id`'s shape, "sends `None`". The report is then stored with no conversation, so its words never reach the page, and nothing says why. AGENTS.md's core principles forbid silent fallback values. 381's report log already records failed hook reports, so the fix is small: log the bad input there, without quoting it, and still send `None` so the state report is kept. Write that into 2.2.

### [CONCERN] 5.2 invites a KeyError by resolving the path before a lookup keyed on the unresolved path

`_open_run` reads `found[directory]` (line 230). `found` comes from `look_up(_directories(open_items), ..., known={directory: ...})` (lines 114–120, `_directories` at 169–175), so its keys are the unresolved `item.working_directory` values. Task 5.2 says `_open_run` and `_facts_of` "send `working_directory` resolved". If the implementer resolves the variable at the top of `_open_run`, the lookup raises `KeyError` for every run started through a link. The task should say to resolve only the value written at lines 236 and 264, for example `str(directory.resolve())`, and to keep the lookup key unresolved. `tests/operations/test_run_gather.py` would catch the error, but the task should prevent it.

### [CONCERN] 7.2 leaves the tool row's mode, directory flag and timeout advice unstated

7.2 says only "a `mcp/tools.py` row taking `session`" with a description. A `ToolSpec` also needs `mode`, `takes_directory` and `timeout_advice` (`src/amoeba/mcp/tool_spec.py:36-47`). `tests/mcp_server/test_in_process.py:310-325` parametrizes over every in-process tool and asserts `timeout_advice is not None`; only detached tools may be `None`. The design's tool takes only `session`, so `takes_directory` should be `False`. `said`'s row (`src/amoeba/mcp/tools.py:213-229`) shows the other values. Name all three in 7.2.

### [CONCERN] 7.6 says 380's refusal walk "now reaches `session`" without saying what changes

380's task (`project-documents/user/tasks/380-tasks.browser-door.md:261`) asserts that every name in `SERVED_OPERATIONS` and `STEP_CALLS` is refused on `/view/call/`. 380's design (`project-documents/user/slices/380-slice.browser-door.md:439`) says a name is refused "until it is added to `PAGE_CALLS`". Task 7.5 adds `session` to `PAGE_CALLS`, so the walk must now exclude `session`. "Now reaches `session`" can be read as the walk still expecting a refusal, which fails. 7.6 should say the walk's refused set is the names not in `PAGE_CALLS`, and what `session` should return instead.

### [CONCERN] Section 6 bundles five reads, their tests and one commit

Section 6 has seven subsections, about thirty bullets and effort 5. It covers the row, reports, words, questions and runs, their tests, and one commit. Split it: 6A is 6.1 to 6.5 (the models, the row, reports and words, with their tests and a commit), and 6B is 6.6 and 6.7 (questions and runs, the helper module, their tests). 6B depends on 3.3, 3.4, 4 and 5, which are already committed, so the split is clean.

### [NOTE] 7.1 names four pinned tests and does not say whether `session` needs config

"Pins in the four tests the code facts name" conflicts with the general rule, which covers mechanical pins. A literal reader would still miss three tests. `tests/cli/test_old_state_cli.py:91` indexes `OPERATION_ARGUMENTS[command]` for every `OperationName`, and its comment at line 25 says a new operation fails there. `tests/operations/test_served.py:103-117` pins the set of operations with `needs_config`. Also, 7.1 does not say whether `session` has `needs_config=True` (`src/amoeba/operations/served.py:111`). The runners call `edges.load_config()` themselves, so the read works either way. But without the flag, a broken config surfaces inside the call instead of as a refusal before the scope. Set the flag as `list` and `status` do, and name the extra test.

### [NOTE] Status run directories change for runs started through a link, which 5.1 and the Technical Requirement say does not happen

5.1 says the status documents do not change, and the Technical Requirement says the `status` document does not change. 5.2 changes `working_directory` for symlinked runs, and `status_runs.py:137` carries it into `RunEntry.working_directory`, so `status` shows the resolved path for those runs. The shape is unchanged, but the value is not. Say so in 5.2 and in the Technical Requirement.

### [NOTE] The pinned-column rule needs its reason named

1.2 says the new column "gains it" in the pin test. That test pins each column under one reason (line 22), and `docs/store-contract.md` must list the same columns under the same reason. 1.2 should name the reason 381 gives `session_reports`' columns, so the implementer does not invent a mismatch.

### [NOTE] The question read is unbounded on every poll

3.3 reads every question of the member on the machine. 6.6 then applies `same_checkout` and the cap of 50 in Python. The page calls `session` every five seconds, so each poll reads the member's whole question history on that machine, which grows without bound. 12.2 seeds no question history. The cap only bounds the output. Either filter in SQL where possible, or add a long question history to 12.2 and state a bound.

### [NOTE] Waiting cards with equal report times have no tie-break

8.1 orders waiting rows by newest report time only. Two waiting sessions with the same `reported_at` could swap between reads, which is the jumping D6 is meant to prevent. Add the session id as a tie-break, as the other states have.

### [NOTE] The sub-folder run case is checked at rule level only

4.2 tests the pair "a run in a folder below the checkout, and a session started in another" against `same_checkout`. No test asserts that the run appears on that session's page. The symbolic-link case in 6.7 uses the same comparison, so this is probably covered. Add the page-level assertion to 6.7 to match the Test Case.

### [NOTE] Commit markers sit after nearly every section

There are eleven markers for fourteen sections. Each is at a working, tested point, so this is not a defect. But the 1.1 marker commits only a fixture and one test, and 13's docs-only commit comes before 14. Consider folding 1.1 into the section 2 commit and 13 into 14's commit.

### [NOTE] The live Claude Code walkthrough can be skipped and the slice still completes

"Write `not observed` for any step that could not be done" is an explicit marker, so it is not silent. But 14.2 does not require any step to be observed, and the final commit is "complete slice 382". Step 4 is the only check of the hook path against real Claude Code. Require the completion commit to name any step marked "not observed".

### [NOTE] Some items have no work in them

10.1 says "no change but what 9.2 reads", but 9.2 reads no new key, so the item is empty. The 2.2 item for `mcp/session_tools.py` says "nothing changes there". 13.2 re-checks docs items already done in 1.3, 2.3, 7.6 and 8.3. Remove 10.1 and the 2.2 item, and reduce 13.2 to a single check.

### [NOTE] Code facts mark `SESSION_HEADERS` as created by 380

`SESSION_HEADERS` and `_session_cells` already exist in `src/amoeba/cli/render/sessions.py:27,72`, in the `status` Live sessions section. 380 renames `_session_cells` to `session_cells` and extends the headers. The note should say these are renamed or extended, not created.

### [PASS] Precondition and code facts match main

Main has schema 18 and `DOOR_VERSION` 7 (`src/amoeba/store/migrations.py:25`, `src/amoeba/wire/times.py:13`). The names in the code facts exist as described, including `is_entry_id`, `said_of_session`, `_COLUMNS`, `_LIVE`, `_NEWEST_FIRST`, the `QuestionRecord` fields, `QuestionState`, `latest_answer` with `recorded_at`, `checkouts_on_machine`, `get_machine_runs`, `get_member_any`, `_open_run` and `_facts_of`, `ServedOperation`, the `assert_never` match in `wiring.py`, `_document_for` and `render_result`. The 380 and 381 names are absent, as expected. 381 adds `session_reports` with no foreign key, so the orphan report row in the 1.1 fixture is valid.

### [PASS] Coverage, sequencing and scope

Every Test Case maps to a task (only the sub-folder case is rule-level, see the NOTE above). The Success Criteria map to 6.5, 7.6, 10.4, 12.1 and 12.2. Each section depends only on earlier sections, and `BOARD_STATE_ORDER` (8.1) precedes the layout that uses it (9.2). No task traces to nothing.

### [PASS] The load case is gated in CI

The `Tests` step runs a bare `uv run pytest`, and `pyproject.toml:72` ignores only `tests/live`, so `tests/load` already runs in CI. 12.2 gates correctly without a new CI step.

### Run Digest

- Response length: 29564 chars
- Response is newline-free: no
- Tool calls made: 90
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 91
- Tokens — prompt / cached / cache write / completion / reasoning: 9426717 / 9115432 / 311185 / 173250 / not computed
- Duration: 763.8 s
- Cost: $1.05 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 19
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 19
- Finding-shaped matches — surviving validation: 19
