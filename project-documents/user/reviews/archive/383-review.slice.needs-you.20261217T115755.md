---
docType: review
layer: project
reviewType: slice
slice: needs-you
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/383-slice.needs-you.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261217
dateUpdated: 20261217
reviewedSha: 99accd3bfb4367a4172826af6db0cc6cf302436a
reviewedBlob: 6daf4360ffdea4ead004e82da893576fa097a242
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 139
injected:
  - key: input
    path: "project-documents/user/slices/383-slice.needs-you.md"
    chars: 36196
    sha256: 879fb8daf8e576f978af602f03d665492ce4c25c99b0e7eaf966b0b3d870a39a
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 33006
    sha256: 5aaa33f3b4903a352d3c5d98af53c6f11875ef82edacd0fa3de24c4b52f12949
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/operations/steps/work.py"
  - "src/amoeba/store/store.py"
  - "src/amoeba/operations/dismiss.py"
  - "src/amoeba/operations/answer.py"
  - "src/amoeba/operations/steps/models_work.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/operations/served_runners.py"
  - "src/amoeba/operations/runs_document.py"
  - "src/amoeba/upstream/squadron/run_file.py"
  - "src/amoeba/upstream/squadron/run_list.py"
  - "tests/fixtures/squadron/runs_list/list_mixed.json"
  - "tests/fixtures/squadron/run_file_schema5.json"
  - "src/amoeba/operations/question_judge.py"
  - "tests/test_json_unchanged_269.py"
  - "src/amoeba/cli/render/waiting.py"
  - "src/amoeba/cli/init_command.py"
  - "tests/live/pause/test_hook_opt_out.py"
  - "tests/live/pause/asks_unsettled_question.yaml"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/store/machine_runs.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/operations/pause_class.py"
  - "src/amoeba/operations/status_placement.py"
  - "src/amoeba/operations/pause_observed.py"
  - "src/amoeba/store/answers.py"
  - "src/amoeba/store/questions.py"
  - "tests/user_configs.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/upstream/bounded_text.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/config/starter_config.yaml"
  - "src/amoeba/store/schema/014_sessions_across_machines.sql"
  - "src/amoeba/store/question_closing.py"
searches:
  - "list_files project-documents/user/slices/38[0-9]-*.md in ."
  - "list_files project-documents/user/architecture/380-*.md in ."
  - "list_files **/classify_pause* in ."
  - "list_files **/question_judge* in ."
  - "list_files **/run_gather* in ."
  - "list_files **/page_calls* in ."
  - "list_files **/view_calls* in ."
  - "list_files **/view_local* in ."
  - "list_files **/same_checkout* in ."
  - "list_files **/work_start* in ."
  - "list_files **/shown_commands* in ."
  - "list_files **/render/commands* in ."
  - "list_files **/render/waiting* in ."
  - "list_files **/run_file* in ."
  - "list_files **/run_list* in ."
  - "list_files **/migrations.py in ."
  - "list_files **/schema/0*.sql in ."
  - "list_files **/vocabulary.py in ."
  - "list_files **/wire/times.py in ."
  - "list_files **/served*.py in ."
  - "list_files **/machine_runs.py in ."
  - "list_files **/steps/work.py in ."
  - "list_files page/** in ."
  - "grep classify_pause|def place_runs|def judge_in|def cut_to_bound|class OpenRun|starts_exhausted|awaits_human|EXPECTED_SCHEMA_VERSION\\s*= in src"
  - "grep open_for_reading|CALL_ORDER|call_scope|act_as_owner|def owner_for|def acting|def add_pm_answer|def record_answer|def dismiss|class Door|machine_report_seconds|notify_poll_seconds in src"
  - "grep STORE_TABLES|DOOR_VERSION|door_version|work_waiting|def claim_work|report_claim in src"
  - "grep EXPECTED_SCHEMA_VERSION|open_for_reading|act_as_owner|STORE_TABLES\\s*[:=]|^DOOR_VERSION|def work_waiting|def claim_work|PAGE_CALLS\\s*[:=] in src"
  - "grep answers|sqlite_sequence|AUTOINCREMENT|TRIGGER|CHECK\\s*\\(\\s*via|via IN|'cli'|'mcp' in src/amoeba/store/schema"
  - "grep EXPECTED_SCHEMA_VERSION|schema_version|== 18|\\b18\\b.*schema|read_schema_version in tests"
  - "grep migration|schema|0(19|20|21|22)|DOOR|door version|machine_report|session_reports|report_machine|needs_you|needs-you in project-documents/user/slices"
  - "list_files tests/{wire/test_protocol.py,wire/test_times.py,cli/test_parser_names.py,mcp_server/test_tools.py,operations/test_served.py,test_contract_docs.py,user_configs.py,config/test_user_config.py,mcp_server/presence_rig.py,cli/render/test_waiting.py,test_json_unchanged_269.py,store/test_migrations.py,brows\u2026 in ."
  - "list_files docs/*.md in ."
  - "list_files {scripts/update_live.py,tests/live/pause/asks_unsettled_question.yaml,src/amoeba/operations/answer.py,src/amoeba/operations/dismiss.py,src/amoeba/operations/status_runs.py,src/amoeba/operations/status.py,src/amoeba/operations/status_models.py,src/amoeba/cli/report_machine_command.py,src/amoeba/opera\u2026 in ."
  - "grep ActingOwner|class ActingMachine|WorkItem\\s*=|MAX_WORK_PER_CLAIM\\s*[:=]|MAX_AUTOMATIC_STARTS\\s*[:=]|def pause_claim_seconds|def resume_claim_seconds|def wake_limits in src"
  - "grep Waiting on you|Paused, not handled|Unplaced runs|Other runs|Nothing needs you|waiting_on_pm|unplaced_runs|\"runs\"|notice in src/amoeba"
  - "grep \\bvia\\b in src/amoeba/hub"
  - "grep Waiting on you|Paused, not handled|Unplaced runs|Other runs|waiting on you|paused, not handled|unplaced runs in tests"
  - "grep Door\\.|class Door|CLI = |MCP = |\"cli\"|\"mcp\" in src/amoeba"
  - "grep Waiting on you|Paused, not handled|Unplaced runs|Other runs|Nothing needs you in tests"
  - "grep \\bvia\\b in src/amoeba/operations"
  - "grep def _parse_via|def _parse_logs|Door\\(|Door\\[|VIA_KEY|def parse_client_values|def _caller in src/amoeba"
  - "grep reason|checkpoint|paused_at|started_at|class |def |awaits|error in src/amoeba/upstream/squadron/run_file.py"
  - "grep reason|checkpoint|paused|def |class |directory|since|time in src/amoeba/upstream/squadron/run_list.py"
  - "grep awaits_human|\"reason\"|BLOCKED in tests/fixtures/squadron"
  - "grep judge_in|question_judge|close_sweep|def _close|sweep in src/amoeba/operations"
  - "grep last_called|runs_reported_at|def store_runs|def read_runs|def machine_runs|CREATE TABLE machine_runs|CREATE TABLE machines|reported_at in src"
  - "list_files tests/**/readable_baseline* in ."
  - "grep \"waiting_on_pm\": \\[\\s*\\{|\"waiting_on_pm\": \\[$|\"unplaced_runs\": \\[\\s*\\{|\"paused\" in tests"
  - "grep waiting_on_pm|paused|BASELINE_DIR|question|checkpoint|def _seed|def fixed_store|def capture in tests/readable_baseline.py"
  - "list_files tests/fixtures/before_269/*.json in ."
  - "grep \"waiting_on_pm\": \\[|\"unplaced_runs\": \\[|\"runs\": \\[|\"state\": \"paused\"|\"status\": \"paused\" in tests/fixtures/before_269/status.json"
  - "grep runs prune|no-pause-hook|no_pause_hook|\"--run-id\"|\\\"--resume\\\"|on_pause_command|sign-out-all|sign_out_all in src"
  - "grep \"(needs-you|retract|said|decisions|retract|hub empty|hub rm|hub init|report-machine|resume-run|handle-pause|wake-run)\"|add_parser\\(\"(add|init|view|answer|dismiss|hub)\" in src/amoeba/cli/parser.py"
  - "grep def init|add_missing|missing key|existing config|already|config\\.yaml in src/amoeba/cli"
  - "grep prune|\"retract\"|\"said\"|\"decisions\"|\"empty\"|\"rm\"|\"add\"|\"view\"|\"sign-out|--lite|project_rm|\"project\" in src/amoeba/operations/names.py"
  - "grep prune in docs"
  - "grep \\.squadron\\.toml|on_pause_command|pause_hook|\"--lite\"|--lite|\"project\", \"rm\"|\\(\"project\", \"rm\"|\"rm\", in src"
  - "grep squadron\\.toml|on_pause_command|--lite|project rm|cf project in tests"
  - "grep AMOEBA_HOME|AMOEBA_STATE|XDG_STATE_HOME in src/amoeba/config/home.py"
  - "grep logs|report-machine|report_machine|machine_report|PAGE_CALLS|page call|needs-you|needs_you|#/ in project-documents/user/slices/382-slice.agents-board.md"
  - "grep def _check_without_store|load_config\\(\\)|def flagged|def _operation_reply|def _writes in src/amoeba/hub/calls.py"
  - "grep after_step|def run_after_step|def after_step|flagged\\( in src/amoeba"
  - "grep def register_view|\"view\"|view_command|def run_view|sign-out in src/amoeba/cli"
  - "grep def start_claimed|ResumeItem|HandlePauseItem|WakeItem|isinstance\\(item|case ResumeItem|case WakeItem|case HandlePauseItem in src"
  - "grep timeout|_seconds in src/amoeba/config/starter_config.yaml"
  - "grep timeout_seconds\\s*=|TIMEOUT[A-Z_]*\\s*[:=]|_TIMEOUT_SECONDS|timeout=\\d+|= 43|43\\b in src/amoeba"
  - "grep [A-Z_]+_SECONDS\\s*[:=]\\s*(Final\\s*=\\s*)?[0-9.]+|LOOKUP|lookups?_timeout|max_workers|ThreadPool in src/amoeba/operations"
  - "grep RUNS_GATHER_SECONDS|RUN_POLL_TIMEOUT_SECONDS|list_runs\\(|poll_run\\( in src/amoeba/operations"
  - "grep project_id in src/amoeba/store"
  - "grep def is_unhandled|CLAIM_STALE|UNHANDLED|ANSWERED_UNRESUMED|def _paused|def paused_section in src/amoeba/cli/render"
  - "grep CLAIM_STALE|PauseClass\\.UNHANDLED|UNHANDLED|paused_entries|is_unhandled|PAUSED_ENTRY|_NEEDS in src/amoeba/operations"
  - "grep sweep_run\\(|sweep_scope\\(|apply_sweep\\(|fate_of_poll\\(|judge_in\\( in src/amoeba"
  - "grep \\.acting\\(|acting_machine_id\\(|acting_machine_name\\( in src/amoeba"
  - "grep session_stale_seconds|resume_wait_seconds: |notify_poll_seconds: in tests"
  - "grep STARTER|starter_values|write_starter|starter_config in tests"
  - "grep user_configs|CONFIG_TEXT|def .*config.*\\(|config_text|USER_CONFIG in tests"
  - "grep UserConfig\\( in tests"
  - "grep UserConfig\\( in src/amoeba"
  - "grep example_config_text\\(\\)|read_text\\(\\).*config|config\\.yaml\"\\)\\.write_text|write_text\\(\\s*f?\"\"\"|CONFIG_YAML|yaml_text|config_yaml in tests"
  - "grep config|yaml in tests/hub_fixture.py"
  - "grep config|yaml|starter in tests/cli/cli_support.py"
  - "grep config|yaml|starter in tests/readable_home.py"
  - "grep starter_values|fill_missing|KEYS|keys|set\\(|assert .*== in tests/config/test_starter_text.py"
  - "grep fill_missing|missing key|adds|add the key|keys an older in tests/cli/test_init_command.py"
  - "grep WAKE_LOG_DIRECTORY|MCP_LOG_DIRECTORY|\"logs\"|logs_dir|prune_logs|def prune|LOG_DIRECTORIES|log_dirs|calls-log|calls_log in src/amoeba/operations"
  - "grep STDERR_TAIL_LIMIT_BYTES\\s*[:=] in src/amoeba/upstream/squadron/launch.py"
  - "grep RENAME|DROP TABLE|CREATE TABLE \\w+_new|INSERT INTO \\w+ SELECT|PRAGMA|TRIGGER answers|answers_owner in src/amoeba/store/schema"
  - "grep EXPECTED_SCHEMA_VERSION|\\b18\\b|\\b17\\b|schema_version|== 1[0-9]|range\\( in tests/store/test_migrations.py"
  - "grep DOOR_VERSION|== 7|\\b7\\b in tests/wire/test_times.py"
  - "grep Go back a version|restore|machine_report|delete in docs/hub-setup.md"
  - "grep \"restore\"|add_parser\\(\"restore|subcommand|\"rm\"|\"empty\"|\"init\" in scripts/update_live.py"
  - "grep HubCommand|OperationName\\.RM_MACHINE|\"empty\"|\"rm\"|machine_rm|rm_machine|EMPTY in src/amoeba/cli/hub_commands.py"
  - "grep same_checkout|command|resolved|run director in project-documents/user/slices/382-slice.agents-board.md"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS in tests"
  - "grep run_facts|RunFileProblem|read_run_facts|run file in src/amoeba/operations/handle_pause.py"
  - "grep RunFileProblem|run_file_problem|read_run_facts|raise SquadronError|SquadronError\\( in src/amoeba/operations"
  - "grep ^def |directory|caller in src/amoeba/operations/run_gather.py"
  - "grep put_machine_runs\\(|delete_machine_runs\\(|runs_problem in src/amoeba"
  - "grep machine_runs|DELETE FROM machines|ON DELETE CASCADE in src/amoeba/store"
  - "grep def rm_machine|DELETE_MACHINE|DELETE FROM machines|delete_machine in src/amoeba"
sectionsInDocument: 39
sectionsCovered: 39
effort: xhigh
turns: 140
promptTokens: 13323441
cachedTokens: 13006801
cacheWriteTokens: 316514
completionTokens: 209264
durationSeconds: 891.2
costUsd: 1.359457
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: concern
    category: accuracy
    summary: "Value promises no per-machine command, but D2 requires one"
    location: "project-documents/user/slices/383-slice.needs-you.md:45"
  - id: F002
    severity: concern
    category: error-handling
    summary: "An unreadable run file makes the whole `needs_you` read raise"
    location: "project-documents/user/slices/383-slice.needs-you.md:166"
  - id: F003
    severity: concern
    category: state-exit
    summary: "An unreadable run file has no exit"
    location: "project-documents/user/slices/383-slice.needs-you.md:166"
  - id: F004
    severity: concern
    category: accuracy
    summary: "Stale claims are not \"shown as `status` does today\""
    location: "src/amoeba/operations/status_runs.py:47"
  - id: F005
    severity: concern
    category: boundary
    summary: "`Door.PAGE` would let a machine send `via: page` unless the parser is narrowed"
    location: "project-documents/user/slices/383-slice.needs-you.md:224"
  - id: F006
    severity: concern
    category: integration
    summary: "Session entries say nothing about how they are cleared"
    location: "project-documents/user/slices/383-slice.needs-you.md:285"
    conflictsWith: "project-documents/user/architecture/380-slices.hub-view.md"
  - id: F007
    severity: concern
    category: architecture
    summary: "Any command starts a report, which the architecture rules out"
    location: "project-documents/user/slices/383-slice.needs-you.md:241"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F008
    severity: concern
    category: architecture
    summary: "Refused resumes get page writes the architecture does not allow"
    location: "project-documents/user/slices/383-slice.needs-you.md:334"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F009
    severity: concern
    category: consistency
    summary: "A paused run's `since` uses the machine's clock"
    location: "project-documents/user/slices/383-slice.needs-you.md:150"
  - id: F010
    severity: concern
    category: boundary
    summary: "Any joined machine can read every program's entries"
    location: "project-documents/user/slices/383-slice.needs-you.md:141"
  - id: F011
    severity: concern
    category: operator-walkthrough
    summary: "The operator walkthrough misses the upgrade window"
    location: "project-documents/user/slices/383-slice.needs-you.md:547"
  - id: F012
    severity: concern
    category: tests
    summary: "The test list's expectation for `status -j` is wrong"
    location: "project-documents/user/slices/383-slice.needs-you.md:403"
  - id: F013
    severity: concern
    category: error-handling
    summary: "The BLOCKED text parser has no real-format fixture and falls back silently"
    location: "project-documents/user/slices/383-slice.needs-you.md:183"
  - id: F014
    severity: concern
    category: proportionality
    summary: "Failure logging is more mechanism than the failure needs"
    location: "project-documents/user/slices/383-slice.needs-you.md:239"
  - id: F015
    severity: note
    category: dependencies
    summary: "Prerequisites list one thing the design never uses and omit two it does"
    location: "project-documents/user/slices/383-slice.needs-you.md#prerequisites"
  - id: F016
    severity: note
    category: architecture
    summary: "The component table has no config row"
    location: "project-documents/user/slices/383-slice.needs-you.md#component-structure"
  - id: F017
    severity: note
    category: accuracy
    summary: "\"Fifth kind of item\" miscounts"
    location: "project-documents/user/slices/383-slice.needs-you.md:231"
  - id: F018
    severity: note
    category: accuracy
    summary: "The config is not loaded before the lock, and the \"page's four\" is unclear"
    location: "project-documents/user/slices/383-slice.needs-you.md:211"
  - id: F019
    severity: note
    category: accuracy
    summary: "D7 names two of the three places that close moved-on questions"
    location: "project-documents/user/slices/383-slice.needs-you.md:246"
  - id: F020
    severity: note
    category: state-exit
    summary: "The report's log file has no named cleanup"
    location: "project-documents/user/slices/383-slice.needs-you.md:239"
  - id: F021
    severity: note
    category: tests
    summary: "The test list is incomplete"
    location: "project-documents/user/slices/383-slice.needs-you.md:402"
  - id: F022
    severity: note
    category: scope
    summary: "Status sections left unaddressed"
    location: "project-documents/user/slices/383-slice.needs-you.md:193"
  - id: F023
    severity: note
    category: consistency
    summary: "\"The list is never cut\" conflicts with the report's byte budget"
    location: "project-documents/user/slices/383-slice.needs-you.md:154"
  - id: F024
    severity: note
    category: proportionality
    summary: "Small unused fields in the results"
    location: "project-documents/user/slices/383-slice.needs-you.md:272"
  - id: F025
    severity: note
    category: state-exit
    summary: "An answer waiting on an absent machine is invisible in the list"
    location: "project-documents/user/slices/383-slice.needs-you.md:152"
  - id: F026
    severity: note
    category: walkthrough
    summary: "Walkthrough step 3's expected reason is probably wrong"
    location: "project-documents/user/slices/383-slice.needs-you.md:448"
  - id: F027
    severity: note
    category: unverified
    summary: "Two external commands are unverified"
    location: "project-documents/user/slices/383-slice.needs-you.md:475"
  - id: F028
    severity: note
    category: nfr
    summary: "The load targets are named as constants, not numbers"
    location: "project-documents/user/slices/383-slice.needs-you.md:397"
---

# Review: slice — slice 383

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Value promises no per-machine command, but D2 requires one

Line 45 says the PM clears what waits "without running a command on each machine first." D2 lists commands that run on the entry's own machine for unrecorded paused runs (line 165), runs with no directory (line 180, `sq runs prune`), other checkpoints (line 167, `sq run --resume`), and run-file problems (line 166). Walkthrough step 3 has the PM run `handle-pause` in the checkout. Either narrow the Value to what the page clears, or make unrecorded pauses page-triggered (a claimed work item) and say so in D2.

### [CONCERN] An unreadable run file makes the whole `needs_you` read raise

Line 166 lists a paused run whose run file cannot be read, and line 161 judges every stored pause with `classify_pause`. That function raises `ValueError` when a paused agent question has no question row and no run facts (src/amoeba/operations/pause_class.py:76-78). A stored run-file problem leaves the facts empty, so the one read fails for every entry. Separately, `classify_run_only` returns early for non-agent checkpoints (pause_class.py:73-75) whatever the row says, so the "recorded for this pause → not listed" rule (line 170) does not hold for them. The design also never says what it passes to `classify_pause`, which takes an `ObservedPause`, not a stored `OpenRun`. Name the branch that runs before `classify_pause`, state the precedence, and add a test line for an unreadable file beside a working list.

### [CONCERN] An unreadable run file has no exit

The row's command, `handle-pause` ("The same", line 166), cannot clear it. A run-file problem in a member's repo raises `SquadronError` (src/amoeba/operations/pause_eligibility.py:179-181; handle_pause.py:68). The state table (line 130) names no exit that works while the listing still shows the run paused. What remains is `sq runs prune` on the machine, which D2 offers only for missing directories (line 180), or `hub rm`, which drops the machine's whole list. Name an exit for this row and add it to the state table. The project rule is that every state has an exit that needs no file edits.

### [CONCERN] Stale claims are not "shown as `status` does today"

Line 174 says a stale claim "is no longer shown as needing him, as `status` does today." Today `status` does show it. `HANDLED_BY_HANDLE_PAUSE` includes `CLAIM_STALE` (status_runs.py:44-50), `is_unhandled` tests that set (src/amoeba/cli/render/runs.py:116-118), and "Paused, not handled" renders it as "answering stopped part-way" (src/amoeba/cli/render/waiting.py:69, 240-246). Dropping stale claims changes what the PM sees. Say so in D2 and give the reason it is safe.

### [CONCERN] `Door.PAGE` would let a machine send `via: page` unless the parser is narrowed

`_parse_via` accepts any value of `Door` (src/amoeba/operations/served.py:207-211), and the hub takes `via` from the request body (served.py:202; served_runners.py:235-247). Adding `PAGE` to the enum (src/amoeba/store/vocabulary.py:63-71) therefore lets a machine write a record that says it came from a sign-in. Line 224 states the refusal but not how it is done. Name the doors a machine may send (CLI and MCP) and check them in `_parse_via`. Development step 1 (line 531) adds the enum before any such guard exists.

### [CONCERN] Session entries say nothing about how they are cleared

`commands` is empty for a session (line 285), and no other key says how to clear it. The slice plan requires each entry to name its machine and member and how it is cleared (380-slices.hub-view.md:99). The page shows "Open the session" (line 329), but the CLI and JSON show nothing. Add a text line naming the session's window, which stays the way until 386.

### [CONCERN] Any command starts a report, which the architecture rules out

The architecture says each machine reports "while any session there is ticking" (380-arch.hub-view.md:51) and that "a machine with no session running sends nothing" (line 136). The slice plan says the same (380-slices.hub-view.md:101). D6 lets any command trigger the report. The code already runs the after-step after every CLI command routed through `invoke` (src/amoeba/wiring.py:224-225), so building it is small, but it changes the rule. Either amend the architecture's rule and its Changes row (line 51) with the reason, or limit the trigger to sessions and `amoeba view`, which the architecture allows (line 135). Walkthrough step 2's "amoeba add claimed the first one" (line 440) depends on the choice.

### [CONCERN] Refused resumes get page writes the architecture does not allow

The architecture says a refused resume "names the command and the machine to run it on" (380-arch.hub-view.md:149). The sign-in writes only "answer or dismiss a waiting question" (line 110). A refused resume is `answered`, not waiting. The UI puts "Answer again" and "Dismiss…" on it (line 334), and the test cases at lines 484–485 depend on that. The API names only `handle-pause` as its command (line 290). Keep the command only, or amend those two architecture lines in the same change, and remove the contradiction inside this design.

### [CONCERN] A paused run's `since` uses the machine's clock

The other kinds use the hub's clock (lines 147–149). D7 says its times are "the hub's" (line 248), and the architecture's Activity uses the hub's clock (380-arch.hub-view.md:155). D1 sorts all kinds together "oldest first," and the page shows ages (the mock shows "1d," line 336). A machine with a skewed clock would misplace its runs and show the wrong age. Use the hub's time for when the report first showed the pause, and keep Squadron's time as display only.

### [CONCERN] Any joined machine can read every program's entries

Line 141 says any joined machine may read `needs_you`, which is hub-wide. D3 scopes `status` to the caller's members, plus entries with no member (line 190). A machine in one program would then see other programs' question text. The architecture gives a member caller its member's scope (380-arch.hub-view.md:47) and gives the owner everything (line 99). Either scope a machine's read as `status` does, or state why a machine may see every program.

### [CONCERN] The operator walkthrough misses the upgrade window

Once the hub is on door 9, `_check_without_store` refuses every call whose door version differs (src/amoeba/hub/calls.py:165-167). So an old machine's ticks, inbox, answers, resumes and claims are all refused, not only its reports. Line 262 says such a machine "keeps its last report, with its age," and the upgrade row gives only the order. State the window, what each session and answer does during it, and what the page shows. The architecture's "its sessions appear without reports" (380-arch.hub-view.md:183) needs the same correction.

### [CONCERN] The test list's expectation for `status -j` is wrong

Line 403 says the expected `status` document "gains the two keys." The baseline seeds paused and unplaced runs (tests/readable_baseline.py:256-265; tests/fixtures/before_269/status.json:137-155, 174-180), so `needs_you` will hold entries. `_expected` builds the expected document from the captured JSON (tests/test_json_unchanged_269.py:51-59), so the test needs those entries derived from the baseline, or the design must say why the baseline yields none. The captured files stay unedited either way.

### [CONCERN] The BLOCKED text parser has no real-format fixture and falls back silently

`stopped_because` reads the `awaits_human` action's error from the run file. Today's reader keeps only params, execution mode and working directory (src/amoeba/upstream/squadron/run_file.py:62-69), and the checkpoint model keeps only kind, paused_at and question (src/amoeba/upstream/squadron/run_list.py:11-12). The only run-file fixture with that structure has `awaits_human: false` (tests/fixtures/squadron/run_file_schema5.json:24-31), and no fixture has `true`. If the error is missing, the design shows the listing's `reason`, which is `checkpoint`. That is a silent fallback, and the project rule for parsers requires a real-format fixture. Line 379 calls the fallback "the listing's `checkpoint`," not `reason`. The 4 KB bound also borrows `STDERR_TAIL_LIMIT_BYTES` (src/amoeba/upstream/squadron/launch.py:53). Add a real `awaits_human: true` fixture as a test line, and show "stop reason not recorded" instead of `checkpoint`.

### [CONCERN] Failure logging is more mechanism than the failure needs

A failing report gets a daily JSONL file, a 24-hour status warning fed by 381's function, and a fixed output pair. The machines list already shows `runs_reported_at` (line 275), and the page shows the age (line 336). The status warning that line 239 already describes covers the same failure on demand. Cut the JSONL and the 24-hour warning, and keep the child's fixed output pair for diagnosis. That removes a file type with no named cleanup (see the note below) and a cross-slice dependency on 381.

### [NOTE] Prerequisites list one thing the design never uses and omit two it does

Line 73 lists `operations/same_checkout.py`, which no section of this design uses. Migration 022 assumes 019–021 from 380–382, and the store is at 18 today (src/amoeba/store/migrations.py:25), so the prerequisite should name those migrations. D5 (line 220) names an `ActingOwner` that does not exist. `Store.act_as` takes only an `ActingMachine` (src/amoeba/store/store.py:122; src/amoeba/store/machines.py:35), so the prerequisite should assign it to 380.

### [NOTE] The component table has no config row

`machine_report_seconds`, with its 180–86400 bounds (line 235), lives in the config model and the starter (src/amoeba/config/user_config.py; src/amoeba/config/starter_config.yaml). Neither appears in the table, and the test list names only the config tests. Add the row.

### [NOTE] "Fifth kind of item" miscounts

`WorkItem` has three kinds today: resume, handle_pause and wake (src/amoeba/operations/steps/models_work.py:38-40). The report is the fourth item kind. "Fifth" counts work sources, of which `work_waiting` has four (src/amoeba/operations/steps/work.py:59-78). Reword.

### [NOTE] The config is not loaded before the lock, and the "page's four" is unclear

Line 211 says the config "is loaded before the lock, as for a machine's call." The hub loads it inside `_check_without_store`, which runs under `CALL_ORDER` (src/amoeba/hub/calls.py:193, 300, 404). Line 208's "The page's four" does not say what the four are.

### [NOTE] D7 names two of the three places that close moved-on questions

`pause_begin` also judges with `judge_in` (src/amoeba/operations/steps/begin.py:100). The conclusion holds; correct the list.

### [NOTE] The report's log file has no named cleanup

The project rule asks that every written file have a named cleanup or a stated bound. The existing prune already removes files under the logs directory older than `prune_after_days` (src/amoeba/operations/prune.py:83-112), so the path is covered. Name it here. This is moot if the JSONL is cut.

### [NOTE] The test list is incomplete

"The other tests of `status`'s text" should be named. tests/cli/test_readable_walkthrough.py:124-128, tests/cli/test_read_side_cli.py:156, tests/cli/test_list_cli.py:139-142 and tests/live/pause/test_status_walkthrough_live.py:144 pin the section headings. The add-key tests for `init` and `hub init` (tests/cli/test_init_command.py:66-83; tests/hub/test_hub_init.py) need a case for the new key. The migration 022 test has no name, though the repo keeps one per migration (tests/store/test_migration_004.py; tests/store/schema_11.py to schema_17.py).

### [NOTE] Status sections left unaddressed

D3 replaces three sections with Needs you. "Problems" (src/amoeba/cli/render/waiting.py:63) and "Closed by this check" (waiting.py:62) are not mentioned, and D7 relies on closures showing somewhere. Say whether each stays, and where closures appear.

### [NOTE] "The list is never cut" conflicts with the report's byte budget

A machine's runs document is cut at 768 KB, and paused runs past the cut are counted, not kept (src/amoeba/operations/runs_document.py:29, 178-194). Say how that cut shows in `needs_you`, as the status sentence does.

### [NOTE] Small unused fields in the results

The `needs_you` read takes no arguments, yet its result carries `outcome`, `rejection` and `problems`, with a `rejected` branch (lines 268, 272). Page writes return `AnswerRecorded`, whose `claim` is always null (line 292). Use the plain result types, or drop the fields.

### [NOTE] An answer waiting on an absent machine is invisible in the list

An answer not yet handed over is not listed (line 152), so one waiting on an absent machine shows only in the machines line (line 275). Its exit, `hub rm` (line 550), is hard to find. Show it in the outcome or the machines line.

### [NOTE] Walkthrough step 3's expected reason is probably wrong

The starter ships placeholder aliases (src/amoeba/config/starter_config.yaml:5-6), and the walkthrough never sets them. `handle-pause` will then probably run an answering run against a placeholder alias, so the "nothing to settle it with" reason is unlikely. The step may still pass, but its stated reason is wrong. Set real aliases in step 2, or state the expected reason.

### [NOTE] Two external commands are unverified

I have no shell in this review, so I could not run `sq` or `cf`. The repo does not reference `cf project rm` or `sq runs prune` (the latter also appears at line 180). Verify both against the installed tools before relying on the walkthrough.

### [NOTE] The load targets are named as constants, not numbers

The architecture's no-slowdown requirement is restated as `MAX_TICK_SECONDS` and `MAX_GAP_SECONDS`, whose values (2.0 and 3.0 seconds) are in tests/load/door_load_support.py:242-243. Restate the numbers in this design.

### Run Digest

- Response length: 38846 chars
- Response is newline-free: no
- Tool calls made: 139
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 140
- Tokens — prompt / cached / cache write / completion / reasoning: 13323441 / 13006801 / 316514 / 209264 / not computed
- Duration: 891.2 s
- Cost: $1.36 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 28
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 28
- Finding-shaped matches — surviving validation: 28
