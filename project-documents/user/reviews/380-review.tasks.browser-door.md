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
reviewedSha: 22d3c308a75790100cd031aadcffe2396f55c2cf
reviewedBlob: a45feb7b1ec1f5828645a87e66cf7db2ae349e65
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 113
injected:
  - key: input
    path: "project-documents/user/tasks/380-tasks.browser-door.md"
    chars: 45637
    sha256: 3aa49faf5c3de62593eb7cab717454831986a6e88bf816ca48a19c82df7b926f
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
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/store/adoption.py"
  - "tests/store/schema_17.py"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/hub/app.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/store/store.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/hub/store_open.py"
  - "src/amoeba/cli/exit_codes.py"
  - "src/amoeba/operations/local_store.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/operations/status_sessions.py"
  - "src/amoeba/operations/status_models.py"
  - "tests/test_ci_gates_load.py"
  - ".github/workflows/ci.yml"
  - "pyproject.toml"
  - "tests/test_store_opened_only_by_openers.py"
  - "tests/test_import_boundaries.py"
  - "tests/store/seed_all.py"
  - "tests/test_wheel_contents.py"
  - "tests/answering/test_wheel_contents.py"
  - ".gitignore"
  - "src/amoeba/hub/call_refusals.py"
  - "src/amoeba/hub/join_exchange.py"
  - "src/amoeba/operations/errors.py"
  - "src/amoeba/operations/list_registry.py"
  - "tests/load/test_door_steps_load.py"
  - "src/amoeba/operations/served_runners.py"
  - "tests/test_contract_docs.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "tests/hub_fixture.py"
  - "tests/process_containment.py"
  - "tests/store/test_store_tables.py"
  - "src/amoeba/cli/main.py"
  - "src/amoeba/client/errors.py"
  - "tests/cli/test_parser_names.py"
  - "src/amoeba/cli/registration_arguments.py"
  - "src/amoeba/cli/wake_command.py"
  - "src/amoeba/mcp/tools.py"
  - "src/amoeba/hub/hub.Dockerfile"
  - "src/amoeba/wiring.py"
searches:
  - "grep TOKEN_BYTES|def hash_token|HUB_EMPTIED|COPY_RUNTIME_TABLES|STORE_TABLES\\b in src"
  - "list_files src/amoeba/store/schema/* in ."
  - "list_files tests/store/schema_*.py in ."
  - "grep create_app\\b in ."
  - "grep MAX_CALL_BYTES|SERVED_OPERATIONS|def handle_join|def _list_result|HUB_OLDER|hub_fault in src"
  - "grep CALL_ORDER|def handle_call|def _serve|delete_expired in src/amoeba/hub/calls.py"
  - "grep def live_sessions|def programs_of|def get_member\\b|session_stale_seconds|def _entry|class SessionEntry|class MachineLine|class MachinesView|class SessionsView|def read_machines|def machines_view|def session_entry|def acting_machine_name|def _acting_machine|class ActingMachine|class ActingOwner|def a\u2026 in src/amoeba"
  - "grep \\.acting\\( in src/amoeba"
  - "grep Transaction\\(|_acting_machine\\b in ."
  - "grep def open_state_store\\b|def refuse_joined_or_hub_home|def _refuse_set_aside_without_store|def refuse_old_store|def give_old_rows_the_machine|def name_members|def open_hub_store\\b|def refuse_unless_a_ready_hub|def open_state_store|def steps_for|def name_by_id|class HubHomeError|class HubUnreachableErr\u2026 in src/amoeba"
  - "grep said_keep_days|fill_missing_keys|add_missing_keys|UPGRADE_HUB_NOTE|_session_cells|SESSION_HEADERS|TOP_LEVEL_KEYS|user_config_from_text|def user_config in src"
  - "grep said_keep_days|TOP_LEVEL_KEYS|UPGRADE_HUB_NOTE|SESSION_HEADERS|_session_cells in tests"
  - "grep ^(\\s*)(config\\.yaml|\\\"config\\.yaml\\\"|CONFIG_FILE_NAME)|write_text\\(.*(config|yaml)|config_text|CONFIG_TEXT|user_config_text in tests"
  - "grep len\\(|== 2[0-9]\\b|== 1[0-9]\\b|== 1[0-9]$|twenty|nineteen|eleven|twelve|fourteen|thirteen|EXPECTED_SCHEMA_VERSION|== 18\\b in tests/store/test_store_tables.py"
  - "grep len\\(|== 2[0-9]\\b|== 1[0-9]\\b|twenty|nineteen|eleven|twelve|fourteen|thirteen|EXPECTED_SCHEMA_VERSION in tests/test_contract_docs.py"
  - "grep len\\(|== 1[0-9]\\b|== 2[0-9]\\b|eleven|nineteen|eighteen|seventeen|STEP_CALLS|WRITING_STEPS|REFUSAL_STATUS|RefusalCode in tests/wire/test_protocol.py"
  - "grep EXPECTED_SCHEMA_VERSION|== 18|== 17|schema_version|= 18\\b|18\\)|\"018\"|018_ in tests"
  - "grep 018|019|highest|TABLES\\s*=|SERVED_OPERATIONS|_step_documents|SUBJECT_ALIASES|\"machine\"|\"singular\"|alias in tests/store/test_migrations.py"
  - "grep TABLES|said_records|view_|column|COLUMNS in tests/store/test_schema.py"
  - "grep _step_documents|def |STEP_MODELS|bound|MAX_|seconds in tests/load/test_door_steps_load.py"
  - "grep alias|SUBJECT_ALIASES|\"machine\"|\"member\"|\"program\"|\"dependency\" in tests/operations/test_list_view.py"
  - "grep def test_fifty_ticking|MAX_TICK_SECONDS\\s*[:=]|MAX_GAP_SECONDS\\s*[:=]|def test_ in tests/load"
  - "list_files tests/{hub_fixture.py,process_containment.py,hub_version_support.py,user_configs.py,hub/call_support.py,hub/test_adopt.py,hub/test_hub_empty.py,hub/test_schema_17_start.py,hub/test_hub_init.py,store/seed_all.py,store/test_schema_holds_no_mirrored_state.py,test_wheel_contents.py,answering/test_wheel_\u2026 in ."
  - "grep def two_machine_hub|def contained_popen|def seed_every_table|def seed_all|left empty|leaves? .* empty|def in_process|class InProcessHub|def session_tick|def build_rig|class HubRig in tests"
  - "grep \"--code\"|--code|add_argument\\(\\s*\"--id\"|\"--id\"|add_argument\\(\"address\"|code:|\"invite\"|def register_invite|\"serve\" in src/amoeba/cli"
  - "list_files {.claude/skills/release/SKILL.md,src/amoeba/hub/hub.yaml.example,src/amoeba/hub/hub.Dockerfile,docs/hub-setup.md,docs/store-contract.md,docs/config-contract.md,docs/cli-contract.md,docs/mcp-server.md,README.md,.gitignore,scripts/update_live.py,src/amoeba/mcp/tools.py,src/amoeba/config/starter.py,src\u2026 in ."
  - "grep ^#+ .*(Go back a version|Why each column exists|migration|Keys|Example|Live|restore|Upgrade)|^\\| *`?(said_keep_days|session_stale_seconds)|^bind:|^address:|^backup_dir: in ."
  - "grep def restore|def add_missing_keys|def update|add_parser\\(\\s*\"(restore|update)\"|\"restore\"|\"update\"|add_missing_keys|pre-migration|PRE_MIGRATION in scripts"
  - "grep \"rm\"|def register_hub_rm|\"empty\"|\"init\"|hub rm|\\brm\\b in src/amoeba/cli/hub_commands.py"
  - "grep keeps_result|needs_config|class Step\\b|class Step\\(|writes\\s*[:=]|SESSION_TICK\\s*[:=]|STEP_MODELS|STEP_FUNCTIONS|def steps_for in src/amoeba/operations/steps"
  - "grep OPERATION_ERRORS|class CallRefused|MALFORMED_CALL\\s*[:=] in src/amoeba/operations/errors.py"
  - "grep ^type ServedResult|^ServedResult|^type OperationResult|^OperationResult|def render_result|ListOutcome|def list_description|\"list\"|name=\\\"list\\\"|description= in src/amoeba"
  - "grep UPGRADE_HUB_NOTE|A version marked ahead|hub is the one to upgrade in tests"
  - "grep one to upgrade|to upgrade the hub|upgrade the hub in src/amoeba"
  - "grep MAX_CALL_SECONDS\\s*[:=]|sixteen|len\\(STEP|== 16|== 19|== 18|== 20 in tests/load"
  - "grep def run_list|def gather_list|def gather_caller_always|def gather_said in src/amoeba/operations/served_runners.py"
  - "grep def _writes|def _needs_config|def token_hash_of|WRITING_CALLS|WRITING_STEPS in src/amoeba/hub/calls.py"
  - "list_files project-documents/ai-project-guide/**/{react.md,typescript.md,guide.tailwindcss.v4.md,guide.themes.v4.md,knowledge.md,eslint.config.mjs,required-rules.mjs} in ."
  - "list_files **/{radixColors.css,semanticColors.css,card.tsx,cn.ts} in /Users/manta/source/repos/manta/manta-templates"
  - "grep register_join|register_view|register_adopt in src/amoeba/cli"
  - "grep FILE_SIZE_LIMIT_BYTES\\s*[:=]|REAP_GRACE_SECONDS\\s*[:=] in tests/process_containment.py"
  - "grep def _build|uv\", \"build|subprocess\\.run\\(\\s*\\[\\s*\\\"uv\\\"|contained_popen in tests"
  - "grep ^DOOR_VERSION\\s*[:=]|DOOR_VERSION: Final in src/amoeba/wire"
  - "list_files src/amoeba/cli/render/{commands.py,dispatch.py,machines.py,scope.py} in ."
  - "grep class .*Refus|HUB_ERROR|hub_error|RefusedError|EXIT_ERROR|EXIT_REJECTED in src/amoeba/client"
  - "grep EXIT_ERROR|HubUnreachableError|HubCertificateError|HubHomeError|ClientFileError in src/amoeba/cli/main.py"
  - "grep fingerprint|def .*sha256.*cert|cert.*sha256|SHA-256|OPERATIONAL_ERRORS\\s*[:=] in src/amoeba"
  - "grep TOKEN_BYTES|app\\.routes|len\\(.*routes|\"leave\"\\s*,|\\bregister_leave\\b|list_subjects|ListSubject\\)|len\\(ListSubject|len\\(OperationName|len\\(SERVED in tests"
  - "grep description|instructions in tests/mcp_server"
  - "grep COMMANDS|subcommand|--help|help_text|command_names|\"hub\", \"join\"|\"join\", \"leave\" in tests/cli"
  - "grep CLI_ONLY_COMMANDS|JOIN_COMMAND\\s*[:=]|LEAVE_COMMAND\\s*[:=]|ADOPT_COMMAND\\s*[:=]|HUB_COMMAND\\s*[:=] in src/amoeba"
  - "grep join|leave|adopt|\"hub\" in tests/cli/test_help_format.py"
  - "grep subject|machines|description|\"list\" in tests/mcp_server/test_tools.py"
  - "grep machines|subject in src/amoeba/mcp/tools.py"
  - "grep seed_every_table|seed_all|def test_ in tests/hub/test_hub_empty.py"
  - "grep COPY_RUNTIME|DELETE_COPY_RUNTIME|sessions.*machine_runs|call_results in tests/hub/test_adopt.py"
  - "grep serving on in src/amoeba"
  - "list_files {uv.lock,src/amoeba/hub/hub.compose.yaml,docs/*.md} in ."
  - "grep \"build\"|uv build|tool install|pip install|--from|\\.\\.?/?\\s*\\\"\\]|install\\\", \\\"\\.|hatch in tests"
  - "grep uv build|tool install|pip install|--from|uv pip|build --|\"build\" in scripts"
  - "grep OPERATIONAL_ERRORS\\b.*=|HubRefusedError,|HubRefusedError\\) in src/amoeba"
  - "grep ^OPERATIONAL_ERRORS|OPERATIONAL_ERRORS:\\s*Final|OPERATIONAL_ERRORS =  in src/amoeba"
sectionsInDocument: 16
sectionsCovered: 16
effort: xhigh
turns: 114
promptTokens: 11900791
cachedTokens: 11536494
cacheWriteTokens: 364195
completionTokens: 209531
durationSeconds: 942.8
costUsd: 1.340361
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: requirement-gap
    summary: "Page POST routes lack the declared-length check that calls and joins make"
    location: "src/amoeba/hub/app.py:79-96"
  - id: F002
    severity: concern
    category: duplicated-logic
    summary: "\"Worded once\" misses the client's copy of the upgrade sentence"
    location: "src/amoeba/client/call.py:60"
  - id: F003
    severity: concern
    category: existing-code
    summary: "The CLI-only recipe omits `CLI_ONLY_COMMANDS`, which an existing test checks"
    location: "src/amoeba/cli/wake_command.py:32-44"
  - id: F004
    severity: concern
    category: test-coverage
    summary: "Task 9.3 has no tests, and three of its rules are untested"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:318"
  - id: F005
    severity: concern
    category: scope-size
    summary: "Task 7.6 bundles about nine testable behaviors and has no tests, and 7.5 to 7.8 have none either"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:241"
  - id: F006
    severity: concern
    category: wrong-claim
    summary: "Task 2.4 says the seed docstring names two tables it leaves empty; it does not"
    location: "tests/store/seed_all.py:1-6"
  - id: F007
    severity: note
    category: wrong-claim
    summary: "`_step_documents()` covers 15 of the 19 steps, not every step"
    location: "tests/load/test_door_steps_load.py:194"
  - id: F008
    severity: note
    category: under-specified
    summary: "No decision on which reason each new column falls under"
    location: "tests/store/test_schema_holds_no_mirrored_state.py:23"
  - id: F009
    severity: note
    category: code-structure
    summary: "`store/store.py` is already at about 296 lines, and 4.1 and 4.2 add to it"
    location: "src/amoeba/store/store.py"
  - id: F010
    severity: note
    category: under-specified
    summary: "The hatch hook is never registered in `pyproject.toml`"
    location: "pyproject.toml:22-38"
  - id: F011
    severity: note
    category: under-specified
    summary: "`uv.lock` is not in any commit"
    location: "uv.lock"
  - id: F012
    severity: note
    category: duplicated-logic
    summary: "The fingerprint format duplicates an existing function"
    location: "src/amoeba/wire/fingerprint.py:9-13"
  - id: F013
    severity: note
    category: test-coverage
    summary: "No test checks that the MCP `list` description names `sessions`"
    location: "tests/mcp_server/test_tools.py:278"
  - id: F014
    severity: note
    category: error-handling
    summary: "Task 7.3 does not say how a write-store failure reaches the page"
    location: "src/amoeba/operations/local_store.py:101-128"
  - id: F015
    severity: note
    category: under-specified
    summary: "The `../manta-templates` path is relative to the repo root, not to `page/`"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:312"
  - id: F016
    severity: note
    category: under-specified
    summary: "Task 8.1 does not name `HubRefusedError`, which is how a joined machine gets the hub's refusals"
    location: "src/amoeba/wiring.py:108-117"
  - id: F017
    severity: note
    category: test-coverage
    summary: "Many implementation tasks have no success line"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:175"
  - id: F018
    severity: pass
    category: coverage
    summary: "Every Success Criterion, Technical Requirement and Test Case maps to a task"
    location: "project-documents/user/tasks/380-tasks.browser-door.md"
  - id: F019
    severity: pass
    category: sequencing
    summary: "Sequencing and commit markers hold"
    location: "project-documents/user/tasks/380-tasks.browser-door.md"
---

# Review: tasks — slice 380

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Page POST routes lack the declared-length check that calls and joins make

The design requires both POSTs under `/view/` to need a Content-Length within `MAX_CALL_BYTES`, "as calls do" (design line 317). The existing `call` and `join_exchange` routes refuse a missing or oversized length before they read the body (app.py:82 and app.py:101). Task 7.3 checks body size only after the exchange has the body (task line 223). Task 7.6 says nothing about the page-call body (line 242). No test in 7.9 or 7.10 (lines 255–269) covers a missing or oversized length on `/view/call/` or `/view/sign-in`. Fix: 7.8 should apply the same declared-length check before reading, and 7.9 should test both POSTs.

### [CONCERN] "Worded once" misses the client's copy of the upgrade sentence

Task 5.3 (line 186) says "The hub is the one to upgrade" is worded once, with `UPGRADE_HUB_NOTE` rebuilt from the constant. `client/call.py:60` already has `UPGRADE_THE_HUB = "The hub is the one to upgrade"`, which the client's version-mismatch refusal uses. `tests/hub/test_access.py:126` pins that text. After 5.3 there would be three copies. Fix: 5.3 should also rebuild `UPGRADE_THE_HUB` from the constant in `wire/protocol.py`, which the client already imports from.

### [CONCERN] The CLI-only recipe omits `CLI_ONLY_COMMANDS`, which an existing test checks

`tests/cli/test_parser_names.py:31-36` requires every registered command to be either an operation or in `CLI_ONLY_COMMANDS`. That set lists `join`, `leave`, `hub` and `adopt`. Code fact line 64 says a CLI-only command "registers like `join`", and task 8.1 (line 276) names only the register, parser and dispatch steps. `cli/main.py:120-127` also dispatches on a `cli_only` argument that the registration must set. Without adding `view` to the set, that test fails at the 8.3 commit. Fix: 8.1 should add `VIEW_COMMAND` to `CLI_ONLY_COMMANDS` and set `cli_only` the way `join` does.

### [CONCERN] Task 9.3 has no tests, and three of its rules are untested

9.3 (lines 318–321) adds the Zod schemas, `post()` and the query timer, with no test bullet. The tests in 9.4 (line 327) cover the state table and stopping after `signed_out`. No test covers these rules: the 15-second abort per request (design line 389), nothing stored in `localStorage` or `sessionStorage` (task line 320; design line 138), and a reply that fails its schema showing as the hub's error (line 319). The browser test in 11.2 covers visibility timing only. Fix: add these as test bullets under 9.3.

### [CONCERN] Task 7.6 bundles about nine testable behaviors and has no tests, and 7.5 to 7.8 have none either

7.6 (lines 241–243) covers the origin check, the `PAGE_CALLS` refusal, one read connection closed in every case, four cookie outcomes, the `Authorization` rule, `act_as_owner`, `run_page_call`, two error mappings and the headers. It has no test bullet, so the first test is the HTTP-route test in 7.9. Tasks 7.5 to 7.8 (lines 237–253) have no tests either. The design says these handlers are plain functions tested with no network (design line 117), and only 7.4 follows that. Fix: split 7.6 into the gate (origin, `PAGE_CALLS`, cookie) and the read with its error mapping, each with plain-function tests.

### [CONCERN] Task 2.4 says the seed docstring names two tables it leaves empty; it does not

Line 123 says `seed_all.py`'s docstring "names the two tables it leaves empty". Its docstring names the four tables it writes (`sessions`, `machine_runs`, `call_results`, `adoption`). Lines 216–217 say `seed_every_table` fills "every table that can hold rows", which becomes false once the two view tables exist and stay empty. Fix: 2.4 should say to rewrite that docstring to name the two tables left empty.

### [NOTE] `_step_documents()` covers 15 of the 19 steps, not every step

Code fact line 60 says `_step_documents()` "runs every step once". It has 15 entries. `resume_claim`, `resume_read`, `resume_record` and `claim_work` have none. Task 6.1 still needs documents for the two view steps (line 202), so the plan holds. Correct the code fact.

### [NOTE] No decision on which reason each new column falls under

The test requires each `(table, column)` to appear under exactly one reason (lines 23–276), and `docs/store-contract.md` must list the same set (lines 307–312). Task 2.2 (line 106) says to add the view columns but does not choose their reasons. Likely `ownership` for `owner_id`, but `code_hash`, `sign_in_hash`, `created_at` and `expires_at` need a decision, and it may need a new reason.

### [NOTE] `store/store.py` is already at about 296 lines, and 4.1 and 4.2 add to it

The rule is about 300 lines per source file where practical. Tasks 4.1 and 4.2 (lines 146–153) add roughly 30 lines to this file. The design puts `open_for_reading` here, so either accept the overrun or say where it goes.

### [NOTE] The hatch hook is never registered in `pyproject.toml`

Task 10.1 (line 342) says "a custom build hook at `hatch_build.py`". Hatch runs a hook only when `[tool.hatch.build.hooks.custom]` names it, and `pyproject.toml` has no hooks table. Test 10.2's no-page build would catch a missing registration, but the task should name the table. 10.1 also has no Success line.

### [NOTE] `uv.lock` is not in any commit

Task 11.1 (line 360) adds `playwright` to the dev group. The repo has `uv.lock` at its root, and no task says to commit it.

### [NOTE] The fingerprint format duplicates an existing function

Task 8.1 (line 277) asks for the fingerprint as upper-case colon pairs. `fingerprint()` already returns the SHA-256 as lower-case hex with no separators. The task should say to format that function's output, not hash the certificate again.

### [NOTE] No test checks that the MCP `list` description names `sessions`

Task 5.2 (line 183) changes the MCP `list` description. The tool's schema is built from `ListRequest` (src/amoeba/mcp/tools.py:86-101), so `sessions` is accepted with no further change. The existing test pins only the description's opening sentence. Add one assertion to 5.4.

### [NOTE] Task 7.3 does not say how a write-store failure reaches the page

7.3 (line 223) opens the write store before taking `CALL_ORDER`. `open_state_store` can raise `LocalStoreClosedError` (the machine joined since the page loaded) or `StoreBusyError`. The task should say these become `hub_error` with their message, as 7.6 does for reads.

### [NOTE] The `../manta-templates` path is relative to the repo root, not to `page/`

The sibling checkout exists at that path from the repo root. From `page/src/look` the same location is `../../manta-templates`. Say the path is from the repo root.

### [NOTE] Task 8.1 does not name `HubRefusedError`, which is how a joined machine gets the hub's refusals

8.1 (lines 277–278) lists the existing errors that exit 3 but omits `HubRefusedError`. That is the error a joined machine raises for the hub's `hub_error` (a config that will not load on the hub) and for `not_served` on `view_code`. It is in `OPERATIONAL_ERRORS`, so the exit-3 test in 8.3 holds, but the `not_served` message change depends on catching it.

### [NOTE] Many implementation tasks have no success line

Tasks 4.1–4.4 (lines 146–160), 5.1–5.3 (175–187), 6.1 (199–202), 7.1–7.3 (213–224), 7.5–7.8 (237–253) and 8.1–8.2 (275–284) have no success line. The test task that follows each usually serves as the check, so this is informational.

### [PASS] Every Success Criterion, Technical Requirement and Test Case maps to a task

I traced each of the 24 Test Cases (design lines 526–549), the functional criteria (428–435) and the technical criteria (439–446) to a task. The sign-in race (7.4, 11.2), the no-secret-in-logs rule (7.4, 7.9) and the loopback shutdown (8.3, 11.3) are covered. The one gap is the POST length check above.

### [PASS] Sequencing and commit markers hold

Dependencies run forward: 2 before 3 and 4, 3.2 uses 2.3, 7 before 8 and 11, 11 before 12 and 14. The app (9) comes after the Python side, as the header says. Every section ends at a working point with its tests passing. I found no step that leaves state no later step can undo.

### Run Digest

- Response length: 29130 chars
- Response is newline-free: no
- Tool calls made: 113
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 114
- Tokens — prompt / cached / cache write / completion / reasoning: 11900791 / 11536494 / 364195 / 209531 / not computed
- Duration: 942.8 s
- Cost: $1.34 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 19
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 19
- Finding-shaped matches — surviving validation: 19

## Resolution

- F1 (concern, POST length check): fixed. 7.8 makes both `POST`s refuse a missing, invalid or oversized `Content-Length` as `malformed_call` before reading, with `declared_length`; 7.9 tests it on `/view/sign-in` and `/view/call/list`.
- F2 (concern, client copy of the upgrade sentence): fixed. 5.3 moves `UPGRADE_THE_HUB` from `client/call.py` to `wire/protocol.py` with the same text, and builds `HUB_OLDER_MESSAGE`, `UPGRADE_HUB_NOTE` and the client's refusal from it.
- F3 (concern, `CLI_ONLY_COMMANDS`): fixed. The code fact and 8.1 name `cli_only=VIEW_COMMAND` and adding `VIEW_COMMAND` to `CLI_ONLY_COMMANDS`.
- F4 (concern, 9.3 untested): fixed. 9.3 gains Vitest tests for the 15-second abort, a reply that fails its schema, and empty `localStorage`/`sessionStorage`.
- F5 (concern, 7.6 bundled and untested): fixed. 7.6 is split into the gate and the read, followed by plain-function tests in `tests/hub/test_view_calls.py` that cover each outcome; 7.5's walk of the lists and 7.7/7.8 stay covered by 7.9.
- F6 (concern, seed docstring): fixed. 2.4 says to rewrite the module and `seed_every_table` docstrings to name `view_codes` and `view_sign_ins` as left empty.
- F7 (note, `_step_documents()` count): fixed as a wrong fact; the code fact says it holds documents for 15 of the 19 steps.
- F8 (note, column reasons): no change. The reason for each column is chosen when the columns are added in 2.2, and the test fails until each has exactly one.
- F9 (note, `store/store.py` length): no change. The design places `open_for_reading` there, and files already over the guide are not split.
- F10 (note, hook registration): no change. "A custom build hook" means registering it, and 10.2's no-page build fails if it is not.
- F11 (note, `uv.lock`): no change. Adding the dependency with `uv add` updates the lock, and the commit includes it.
- F12 (note, fingerprint): fixed as a duplication. 8.1 formats `wire/fingerprint.fingerprint`'s output instead of hashing again.
- F13 (note, MCP description test): no change. Notes add no material.
- F14 (note, write-store failure): no change. 7.3's refusals go through `Refuser`, which maps store errors to `hub_error` as for calls.
- F15 (note, manta-templates path): fixed as a wrong fact; 9.2 says the path is from the repo root.
- F16 (note, `HubRefusedError`): no change. 8.3's test of an older hub's `not_served` checks the message, whichever error carries it.
- F17 (note, success lines): no change. Each implementation group's test task is its check.
- F18 (pass): no change.
- F19 (pass): no change.
