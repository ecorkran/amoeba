---
docType: review
layer: project
reviewType: tasks
slice: browser-door
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/380-tasks.browser-door.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261220
dateUpdated: 20261220
reviewedSha: bbc17207551e5b0dac62e022ac2cb8fa690ab86f
reviewedBlob: 37acd71aadaa046237c4928772e314710146128d
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 93
injected:
  - key: input
    path: "project-documents/user/tasks/380-tasks.browser-door.md"
    chars: 44101
    sha256: ada6b7947ad39f15d6544ceec1135ef51158f1b77265366e8d3178360a90d937
    whole: true
  - key: against
    path: "project-documents/user/slices/380-slice.browser-door.md"
    chars: 43858
    sha256: e115f538e8c3ab8acf47425e14233f04034521a3e3431604ed94c508a070d817
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/operations/status_sessions.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/cli/registration_arguments.py"
  - "src/amoeba/operations/status_machines.py"
  - "pyproject.toml"
  - ".github/workflows/ci.yml"
  - "tests/test_ci_gates_load.py"
  - "tests/test_wheel_contents.py"
  - "tests/store/schema_17.py"
  - "tests/hub/test_schema_17_start.py"
  - "tests/test_contract_docs.py"
  - "src/amoeba/store/store.py"
  - "src/amoeba/hub/store_open.py"
  - "src/amoeba/operations/local_store.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/hub/join_exchange.py"
  - "src/amoeba/hub/app.py"
  - "src/amoeba/hub/call_refusals.py"
  - "src/amoeba/hub/call_work.py"
  - "tests/test_json_unchanged_269.py"
  - "docs/hub-setup.md"
  - "tests/test_store_opened_only_by_openers.py"
  - "tests/cli/test_parser_names.py"
  - "tests/test_import_boundaries.py"
  - "src/amoeba/cli/join_command.py"
  - "tests/mcp_server/test_tools.py"
  - "tests/hub/test_hub_empty.py"
  - "src/amoeba/mcp/server.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/cli/render/machines.py"
  - "tests/store/seed_all.py"
searches:
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "list_files tests/store/schema_*.py in ."
  - "list_files {page,dist,tests/browser,tests/hub/call_support.py,tests/hub/in_process_hub.py,tests/hub_version_support.py,tests/process_containment.py,tests/hub_fixture.py,tests/user_configs.py,tests/cli/test_list_cli.py,hatch_build.py,README.md,docs/*.md,.claude/skills/release/SKILL.md,.github/workflows/ci.yml,.\u2026 in ."
  - "grep DOOR_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION\\s*[:=] in src/amoeba"
  - "grep create_app\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep class RefusalCode|REFUSAL_STATUS|STEP_CALLS|WRITING_STEPS|MAX_CALL_BYTES|UPGRADE_COMMAND|SERVED_OPERATIONS|NOT_SERVED|MALFORMED in src/amoeba"
  - "grep keeps_result|\\bwrites\\b|WRITING_STEPS|needs_config in src/amoeba"
  - "grep def _entry|def session_entry|def _session_cells|SESSION_HEADERS|def read_machines|def machines_view|def live_sessions|def programs_of|def get_member\\b|def acting\\b|def _acting_machine|def act_as\\b|def caller|class NoActingMachineError|def acting_machine_name|def name_by_id|def open_hub_store\\b|def o\u2026 in src/amoeba"
  - "grep def _acting_machine|Transaction\\(|def caller|NoActingMachineError|acting_machine_name in src/amoeba/store"
  - "grep register_join|register_list|def register_|register_\\w+\\( in src/amoeba/cli"
  - "grep uv build|def test_|wheel in tests/answering/test_wheel_contents.py"
  - "list_files tests/load/*.py in ."
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS|def test_fifty|def _step_documents|def test_|SIXTEEN|sixteen|ticking in tests/load"
  - "grep STORE_TABLES|COPY_RUNTIME|len\\(|== 23|TABLES|emptied|EMPTIED|= 23|23 in tests/store/test_store_tables.py"
  - "grep TABLES|== 23|== 25|23|len\\(|RefusalCode|== 11|== 19|STEP_CALLS|WRITING_STEPS|aliases|SUBJECT_ALIASES|session|pre-migration|_schema_version|== 18|== 17 in tests"
  - "grep said_keep_days|TOP_LEVEL_KEYS|TOKEN_BYTES|def hash_token|token_urlsafe|MAX_SAID|def load_config|class UserConfig|session_stale_seconds in src"
  - "grep said_keep_days|TOP_LEVEL_KEYS|TOKEN_BYTES in tests"
  - "grep OPERATION_ERRORS|class .*Error\\(|^from|^import in src/amoeba/operations/errors.py"
  - "grep machines|subject|SUBJECT|ListSubject in src/amoeba/mcp"
  - "grep ListSubject|SUBJECT_ALIASES|\"machines\"|'machines'|machine\\b.*list|list machines in tests"
  - "grep mcp|MCP|list in .claude/skills/release/SKILL.md"
  - "grep ListSubject|subjects|\"members\", \"dependencies\"|dependencies.*standing|choices|list machines|\\bmachines\\b.*\\bstanding\\b in tests"
  - "list_files project-documents/ai-project-guide/project-guides/lint/typescript/* in ."
  - "list_files project-documents/ai-project-guide/{project-guides/rules/react.md,project-guides/rules/typescript.md,tool-guides/tailwindcss/guide.tailwindcss.v4.md,tool-guides/tailwindcss/guide.themes.v4.md,tool-guides/manta-templates/knowledge.md} in ."
  - "list_files ../manta-templates/packages/src/lib/ui-core/styles/{radixColors.css,semanticColors.css} in ."
  - "grep ^#+ |restore|Go back a version|Upgrade|update_live|hub init in docs/hub-setup.md"
  - "list_files **/radixColors.css in /Users/manta/source/repos/manta"
  - "grep def two_machine_hub|def contained_popen|class HubUnreachableError|class HubCertificateError|class HubHomeError|STEP_FUNCTIONS\\s*[:=]|class OperationResult|OperationResult\\s*=|MachineLine\\b|def render_result|def hub_error|class ServedResult|ServedResult\\s*=|def session_tick|SESSION_TICK\\s*=|SESSION_T\u2026 in src"
  - "grep def two_machine_hub|def contained_popen in tests"
  - "grep FORBIDDEN|forbid|ALLOWED|def test_|amoeba\\.|wiring|cli|client|operations in tests/test_import_boundaries.py"
  - "grep SESSION_STORE_FUNCTIONS|SESSION_STEPS\\b in tests/test_import_boundaries.py"
  - "grep \"--code\"|--code\\b|\"code:|code: |def fill_missing_keys|def add_missing_keys|def restore|\"restore\"|exit_codes|EXIT_|def main in src"
  - "grep def add_missing_keys|def restore|restore|add_missing in scripts"
  - "grep CLI_ONLY|cli_only|JOIN_COMMAND|LEAVE_COMMAND|ADOPT_COMMAND|cli-only|CLI-only|CLI only in tests"
  - "grep def _hand_edited_without|def _config_without|def _drop_key|def live|starter|said_keep_days|examples in tests"
  - "grep CLI_ONLY_COMMANDS in src/amoeba/cli/wake_command.py"
  - "grep COPY_RUNTIME|DELETE_COPY_RUNTIME|EMPTIED_TABLES|HUB_EMPTIED|\"call_results\"|\"machine_runs\"|migration_files\\(\\)\\)\\s*==|len\\(migration_files|== 18\\b in tests"
  - "grep load_config|user_config|UserConfig\\(|config_path\\( in src/amoeba"
  - "grep class StoreSchemaError|class SessionEntry|def live_sessions in src/amoeba"
  - "grep load_config\\b in src/amoeba"
  - "grep def check_deadline|def load_config|config_path|def joined in src/amoeba"
  - "grep ^(bind|address|backup_dir): in src/amoeba/hub/hub.yaml.example"
  - "grep ^#+ |fingerprint|laptop|lost|sign-out|sign_out|browser in docs/hub-setup.md"
  - "list_files dist/* in ."
  - "grep 018|017_|highest|migration in docs/store-contract.md"
  - "grep said_records|Why each column exists in docs/store-contract.md"
  - "grep second|latency|NFR|non-functional|within|bound|load|tick in project-documents/user/architecture/380-slices.hub-view.md"
  - "grep OPERATIONAL_ERRORS\\s*[:=]|upgrade the hub|hub is older|older than this|is older|the hub is the one to upgrade|UPGRADE_HUB|UPGRADE_THIS_HUB in src/amoeba"
  - "grep cli_only|OPERATIONAL|HubUnreachableError|HubCertificateError|HubHomeError|EXIT_ERROR in src/amoeba/cli/main.py"
  - "grep def seed_every_table|STORE_TABLES|RECORD_TABLES|EMPTIED|TABLES|assert|def _seed_|^def |\"sessions\" in tests/store/seed_all.py"
  - "grep TRIGGER\\s+\\w+|owner_required|RAISE\\(ABORT in src/amoeba/store/schema"
  - "grep said_records_owner_required in src/amoeba/store/schema"
sectionsInDocument: 16
sectionsCovered: 16
effort: xhigh
turns: 94
promptTokens: 9934404
cachedTokens: 9593752
cacheWriteTokens: 340568
completionTokens: 186615
durationSeconds: 827.6
costUsd: 1.174135
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "Task 2.2 names a trigger that already exists, so copying it breaks the migration"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:104"
  - id: F002
    severity: concern
    category: test-quality
    summary: "Task 2.4's `hub empty` test would pass without checking the new tables"
    location: "tests/store/seed_all.py:216"
  - id: F003
    severity: concern
    category: convention
    summary: "Two Section 12 bullets have no checkbox"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:381"
  - id: F004
    severity: concern
    category: test-with
    summary: "Test tasks trail their implementation instead of following it"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:119"
  - id: F005
    severity: concern
    category: code-facts
    summary: "The routes need response headers that the reply type cannot carry"
    location: "src/amoeba/hub/call_refusals.py:23"
  - id: F006
    severity: concern
    category: code-facts
    summary: "Task 5.2 leaves the sessions renderer's inputs and directory rule open"
    location: "src/amoeba/cli/render/sessions.py:40"
  - id: F007
    severity: concern
    category: code-facts
    summary: "Task file says no message says a hub is older; one does, and task 5.3 duplicates it"
    location: "src/amoeba/cli/render/machines.py:51"
  - id: F008
    severity: concern
    category: coverage
    summary: "Task 13.1 leaves out two operator actions the design requires"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:388"
  - id: F009
    severity: concern
    category: proportionality
    summary: "Task 7.9 bundles too many behaviours into one task"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:254"
  - id: F010
    severity: note
    category: code-facts
    summary: "`register_join` is not in `cli/parser.py`"
    location: "src/amoeba/cli/join_command.py:35"
  - id: F011
    severity: note
    category: test-pins
    summary: "`view` must be added to `CLI_ONLY_COMMANDS`"
    location: "src/amoeba/cli/wake_command.py:32"
  - id: F012
    severity: note
    category: code-facts
    summary: "The owner branch of `read_machines` would mark every row as calling if written naively"
    location: "src/amoeba/operations/status_machines.py:90"
  - id: F013
    severity: note
    category: convention
    summary: "Task 12.1 presents an existing test as new"
    location: "tests/load/test_door_load.py:157"
  - id: F014
    severity: note
    category: coverage
    summary: "Three UI rules and the dev proxy have no test named"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:324"
  - id: F015
    severity: note
    category: sequencing
    summary: "Task 7.6's order contradicts 7.5's \"refused before the store is read\""
    location: "project-documents/user/tasks/380-tasks.browser-door.md:238"
  - id: F016
    severity: note
    category: sequencing
    summary: "Task 2.1 creates a test file that 2.4 rewrites"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:98"
  - id: F017
    severity: note
    category: code-facts
    summary: "Store opener URI should follow the existing `as_uri()` form"
    location: "src/amoeba/hub/store_open.py:48"
  - id: F018
    severity: pass
    category: coverage
    summary: "Every design Test Case has a task"
    location: "project-documents/user/slices/380-slice.browser-door.md:524"
  - id: F019
    severity: pass
    category: coverage
    summary: "Every Success Criterion and Technical Requirement has a task"
    location: "project-documents/user/slices/380-slice.browser-door.md:424"
  - id: F020
    severity: pass
    category: commit-cadence
    summary: "Commit markers sit at tested points"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:92"
  - id: F021
    severity: pass
    category: coverage
    summary: "Load case and its CI gate are covered"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:380"
  - id: F022
    severity: pass
    category: code-facts
    summary: "Most code facts in the Context Summary check out"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:52"
---

# Review: tasks — slice 380

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 2.2 names a trigger that already exists, so copying it breaks the migration

Line 104 gives each new table "an owner-required trigger worded as `said_records_owner_required`". That trigger is already created on `said_records` in `src/amoeba/store/schema/018_said_records.sql:28`. SQLite trigger names share one namespace per database, so the second `CREATE TRIGGER` with that name fails and migration 019 does not apply. The convention is `<table>_owner_required` (`011_hub_and_door.sql:55` onward). Name the triggers `view_codes_owner_required` and `view_sign_ins_owner_required`.

### [CONCERN] Task 2.4's `hub empty` test would pass without checking the new tables

`tests/hub/test_hub_empty.py`'s `hub_home` fixture fills the store with `seed_every_table` (test_hub_empty.py:75). That function writes the tables its helpers cover and says it "fills every table that can hold rows" (seed_all.py:216-222). The view tables are not among them. Task 2.4 (line 123) asks that `hub empty` delete both tables, but the fixture never puts rows there, so an assertion that they are empty afterwards holds before and after. Have 2.4 insert one code and one sign-in on the fixture through `insert_code` and `insert_sign_in`, assert both exist, run `hub empty --yes`, and assert both are gone. Update the seed's docstring to match.

### [CONCERN] Two Section 12 bullets have no checkbox

Lines 381 and 382 are plain bullets. Document Conventions require `[ ]` on every item and subitem. Line 382 ("Success: `uv run pytest tests/load` passes") cannot be checked off as written. Make both `- [ ]`.

### [CONCERN] Test tasks trail their implementation instead of following it

In most sections the tests come after every implementation task they cover, not right after each one. Examples: 2.2 and 2.3 are tested only in 2.4 (line 119); 3.1 and 3.2 only in 3.3 (line 136); 4.2 to 4.4 only in 4.5 (line 162); 5.1 to 5.3 only in 5.4 (line 189); 7.5 to 7.8 only in 7.9 (line 254); 8.1 and 8.2 only in 8.3 (line 283). Section 7 already has a commit after 7.4, and 7.4 and 9.2 put their tests right after the code. Put each test bullet under the task it covers, or say which task each test belongs to.

### [CONCERN] The routes need response headers that the reply type cannot carry

`CallReply` has two fields, `status` and `body` (lines 23-28). `response_of` in `hub/app.py:60-66` sets only `Amoeba-Door-Version`. Task 7.3 needs a `Set-Cookie` on the done sign-in reply. Task 7.6 needs `Amoeba-Hub-Time` on done and refused reads. Task 7.7 needs `nosniff`, `Referrer-Policy`, the CSP and `no-cache`. Task 7.9 needs `no-store` on POST replies. The plan names no change that carries these. Say what the change is: add a `headers` field with an empty default to `CallReply`, and have `response_of` apply it. `handle_join` returns the same type, so that route is affected too. The design lists the headers at lines 317 and 329.

### [CONCERN] Task 5.2 leaves the sessions renderer's inputs and directory rule open

`sessions_section` builds member and program cells from `scope.member_cells` and `scope.member_headers()`, which need a `StatusScope` that `list sessions` never builds. Its directory cell is shortened only when the machine is marked `calling` in `result.machines` (lines 49-57). `SessionsView` has neither. Task 5.2 (line 182) says only that `_session_cells` becomes `session_cells` and that the new renderer shares it and `SESSION_HEADERS`. The Directory header is in `SESSION_HEADERS`, but its cell is not in `session_cells`. Name the two decisions: the new renderer builds its own member and program cells, and it writes the directory whole (design line 221).

### [CONCERN] Task file says no message says a hub is older; one does, and task 5.3 duplicates it

Line 63 of the task file says no message anywhere says a hub is older than its client. `UPGRADE_HUB_NOTE` ("A version marked ahead means the hub is the one to upgrade.") is printed by `status` and by `list machines` (machines.py:105-106 and 129). Task 5.3 (line 186) adds `HUB_OLDER_MESSAGE` with the same meaning. That is two wordings for one fact, against the no-duplication rule. Correct line 63, and have 5.3 reuse the existing constant or move it so both share one definition.

### [CONCERN] Task 13.1 leaves out two operator actions the design requires

The design's operator walkthrough gives two ways on that the runbook must carry. Design line 588: a fingerprint that differs means do not accept it, and check the address. This is the one action that defeats the browser warning. Design line 592: a lost laptop gets `--sign-out-all` from any joined machine, and its machine token is ended with `amoeba hub rm`. Line 388 says only "comparing the fingerprint" and omits both. Add them to 13.1.

### [CONCERN] Task 7.9 bundles too many behaviours into one task

7.9 has 13 test bullets, covering the sign-in then reads, origin refusals, lock holding, config breakage, call-route refusals, expiry, sign-out, restart, limiter saturation, adoption, the laptop case, and the static page. It sits behind four implementation tasks. Split it into 7.9a for routes, origin, cookie and refusals, and 7.9b for limiter, lock, config, adoption and restart. The split keeps each task at a size a junior can finish and check off in one pass.

### [NOTE] `register_join` is not in `cli/parser.py`

Line 64 says `register_join` is in `cli/parser.py`. It is defined in `cli/join_command.py:35` and only imported and called from `parser.py` (lines 19 and 158). Task 8.1 (line 273) repeats the error with `register_view` in `parser.py`. Follow the join pattern: define `register_view` in `cli/view_command.py` and call it from `parser.py`.

### [NOTE] `view` must be added to `CLI_ONLY_COMMANDS`

`tests/cli/test_parser_names.py:31-36` and `tests/mcp_server/test_tools.py:80-89` require every registered subcommand to be an operation or in `CLI_ONLY_COMMANDS`. Adding `amoeba view` (8.1) fails both until `VIEW_COMMAND` joins that set. The mechanical-update rule covers it, so this is a note. Naming the set in 8.1 would save the implementer a failing run.

### [NOTE] The owner branch of `read_machines` would mark every row as calling if written naively

`_entry` sets `calling=reports is None` (line 90), and `read_machines` passes `None` for the calling machine's row (line 75). The owner branch in task 4.4 (line 160) must pass a non-None `reports` for every row. Test 4.5 (line 168) would catch a mistake. Say so in 4.4.

### [NOTE] Task 12.1 presents an existing test as new

`test_fifty_ticking_sessions_beside_the_sixteen_clients` already exists here. Task 12.1 (line 380) describes ten page readers as if the test were new. The design says "extended" (line 442). Write "extend".

### [NOTE] Three UI rules and the dev proxy have no test named

Task 9.4's test list covers the states table, grouping and markup. It does not name tests for "members in no program last" (design line 374), for "no calls yet" and the no-hub row (line 375), or for `pnpm dev` rewriting `Origin` and `Host` (design line 396, task 9.5 line 330). The proxy rewrite keeps the own-page check working in development. Add a test for each, or say why the design does not need one.

### [NOTE] Task 7.6's order contradicts 7.5's "refused before the store is read"

Line 238 says `run_page_call` refuses names outside `PAGE_CALLS` before any store read. Line 241 puts the cookie check, which reads the store, before `PAGE_CALLS`. An unknown name without a cookie therefore gets `signed_out`, and with one gets `not_served` after a read. Design D6 (line 208) says "before the store is read for it", which supports checking names first. Choose one order and state it.

### [NOTE] Task 2.1 creates a test file that 2.4 rewrites

2.1 makes `tests/store/test_migration_019.py` assert the stamp is 18. Line 120 then rewrites the same file to test migration 19. Either keep 2.1's check in a file named for the fixture, or state that 2.4 replaces it.

### [NOTE] Store opener URI should follow the existing `as_uri()` form

Task 4.1 (line 147) says to open `file:<path>?mode=rw`. The existing code builds the URI with `store_path.absolute().as_uri()` (lines 47-48). A raw path breaks on `?`, `#` or `%` in the directory name. Follow the existing form.

### [PASS] Every design Test Case has a task

All 24 Test Case lines (design 526 to 549) map to a task: the double-spend race and wrong code under a held lock to 7.4, the adoption load and the one-second limiter to 7.9, the Android and iPad cases to 11.2, the loopback port and config cases to 8.3. None is uncovered.

### [PASS] Every Success Criterion and Technical Requirement has a task

The functional criteria (design 428 to 435) and technical requirements (439 to 446) trace to tasks 7.9, 8.3, 9.2, 10.2, 11.2, 11.3, 12.1 and 14.2. The two integration requirements (450 and 451) belong to slices 381 and 383 and need no task here.

### [PASS] Commit markers sit at tested points

Markers appear at lines 92, 100, 126, 142, 171, 195, 209, 234, 268, 294, 306, 313, 326, 334, 352, 376, 384, 392 and 407. Each follows work the suite passes after. None is a checkbox. Line 234 gives the sign-in exchange its own point.

### [PASS] Load case and its CI gate are covered

The parent architecture restates the load bound (`project-documents/user/architecture/380-slices.hub-view.md:49`). Task 12.1 covers it in `tests/load`. The gate is the bare `Tests` step, which `tests/test_ci_gates_load.py` pins, and 11.1 updates that test for the new `addopts` entry.

### [PASS] Most code facts in the Context Summary check out

Verified: schema 18 and last migration `018` (`store/migrations.py:25`), `DOOR_VERSION` 7 (`wire/times.py:13`), 23 store tables, 11 refusal codes, 19 `STEP_CALLS`, the sweep at `hub/calls.py:328-330`, the two `create_app` callers, the opener guards, the `said_keep_days` tests in three files, exit codes 1 and 3, `join --code`, the `code:` line of `hub invite`, the `hub.yaml.example` keys the walkthrough edits, and that `dist/` holds files. Two claims are wrong, at lines 63 and 64 (findings above).

### Run Digest

- Response length: 29668 chars
- Response is newline-free: no
- Tool calls made: 93
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 94
- Tokens — prompt / cached / cache write / completion / reasoning: 9934404 / 9593752 / 340568 / 186615 / not computed
- Duration: 827.6 s
- Cost: $1.17 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 22
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 22
- Finding-shaped matches — surviving validation: 22
