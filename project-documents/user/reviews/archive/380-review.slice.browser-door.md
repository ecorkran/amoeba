---
docType: review
layer: project
reviewType: slice
slice: browser-door
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/380-slice.browser-door.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261217
dateUpdated: 20261217
reviewedSha: d2d1434762af690eb57584437c3c01f3462e12b6
reviewedBlob: a53f44563988761756cd5e04f0b7856de55da9c6
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 108
injected:
  - key: input
    path: "project-documents/user/slices/380-slice.browser-door.md"
    chars: 39921
    sha256: cbbe61713f02c872344ea3f14d4257367b9910cef2e1af53d02e16d6b98675c6
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 31469
    sha256: 830e946b8c9d61f00c920d8882c7abc562ece8328e44b502172652a8a5733574
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "pyproject.toml"
  - ".gitignore"
  - ".github/workflows/ci.yml"
  - "src/amoeba/store/store.py"
  - "src/amoeba/hub/store_open.py"
  - "src/amoeba/operations/local_store.py"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/hub/app.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/hub/call_refusals.py"
  - "src/amoeba/hub/call_sessions.py"
  - "src/amoeba/hub/join_exchange.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/operations/steps/model_base.py"
  - "src/amoeba/operations/steps/models.py"
  - "src/amoeba/operations/steps/dispatch.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/hub/call_work.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/store/sessions.py"
  - "src/amoeba/store/programs.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/operations/status_sessions.py"
  - "src/amoeba/operations/status_models.py"
  - "src/amoeba/cli/render/dispatch.py"
  - "tests/test_store_opened_only_by_openers.py"
  - "tests/test_wheel_contents.py"
  - "tests/test_ci_gates_load.py"
  - "tests/answering/test_wheel_contents.py"
  - "tests/store/test_store_tables.py"
  - "tests/wire/test_protocol.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/config/user_config.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/cli/init_command.py"
  - "src/amoeba/config/starter.py"
  - "src/amoeba/hub/hub.yaml.example"
  - "src/amoeba/wiring.py"
  - "src/amoeba/hub/init.py"
  - "src/amoeba/operations/name_by_id.py"
  - "src/amoeba/hub/certificate.py"
  - "tests/hub_fixture.py"
  - "tests/cli/test_parser_names.py"
  - "src/amoeba/wire/fingerprint.py"
  - "src/amoeba/cli/exit_codes.py"
  - "tests/user_configs.py"
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "src/amoeba/mcp/tools.py"
  - "tests/hub/test_app.py"
searches:
  - "list_files **/380-slices*.md in ."
  - "list_files src/amoeba/**/*.py in ."
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep RefusalCode|REFUSAL_STATUS|STEP_CALLS|STEP_MODELS|STEP_FUNCTIONS|WRITING_STEPS|WRITING_CALLS|SERVED_OPERATIONS|MAX_CALL_BYTES|keeps_result|class Step|DOOR_VERSION\\s*[:=]|ADOPT_UPLOAD_PATH|JOIN_PATH|CALL_PATH_PREFIX in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ListSubject|SUBJECT_ALIASES|ALL_NOT_ACCEPTED|PROGRAM_NOT_ACCEPTED|ListOutcome|_LIST_VIEWS|ServedResult|OperationResult|def render_result|def read_machines|def machines_view|def live_sessions|def programs_of|def get_member|def run_served|class ActingOwner|class ActingMachine|NoActingMachineError|def \u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files tests/**/*.py in ."
  - "grep STORE_TABLES|HUB_EMPTIED|COPY_RUNTIME_TABLES|def hub_empty|hub empty|\"empty\" in /Users/manta/source/repos/manta/amoeba"
  - "grep open\\(|open_for_reading|mode=|ast\\.Call|\"open\" in /Users/manta/source/repos/manta/amoeba/tests/test_store_opened_only_by_openers.py"
  - "list_files tests/**/{test_store_opened_only_by_openers,test_wheel_contents,test_ci_gates_load,test_contract_docs,hub_fixture,test_store_tables,test_protocol,test_list_view}*.py in ."
  - "grep \"build\"|uv\", \"build|hatch|sdist|\\.whl|wheel in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep STORE_TABLES|HUB_EMPTIED|COPY_RUNTIME_TABLES|EXPECTED_SCHEMA_VERSION|len\\(RefusalCode|len\\(STEP|WRITING_STEPS|REFUSAL_STATUS|SUBJECT_ALIASES|len\\(\\s*tuple|== 14|== 18|== 15|== 16 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^(STORE_TABLES|HUB_EMPTIED|COPY_RUNTIME_TABLES|RECORD_TABLES|[A-Z_]*KIND[A-Z_]*)\\b|HUB_EMPTIED\\s*[:=]|COPY_RUNTIME_TABLES\\s*[:=]|STORE_TABLES\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep COPY_RUNTIME_TABLES|EMPTIED_TABLES|empty_records|TableKind in /Users/manta/source/repos/manta/amoeba"
  - "grep DELETE_COPY_RUNTIME|def empty\\b|def init\\(|def hub_init|add_missing|missing key|ensure_config|def write_starter|starter_config|said_keep_days|prune_after_days in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep serving on|load_user_config\\(|config_path\\(\\)|def join_command|def run_join|--id|--address|def run_invite|def invite|hub.yaml.example in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep load_config\\(\\)|load_config=|def invoke|def _config|config_path\\(\\)|ConfigError in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep load_config\\(|config_path\\(|load_user_config|ConfigError in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep def two_machine_hub|def hub_fixture|class .*Hub|uvicorn|TestClient|serve|self-signed|cert|fingerprint in /Users/manta/source/repos/manta/amoeba/tests/hub_fixture.py"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS|50|ticking|def test_ in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep subject|machines|list in /Users/manta/source/repos/manta/amoeba/tests/mcp_server/test_protocol_pin.py"
  - "grep fingerprint|SHA-256|sha256 in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep fingerprint in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {docs/*.md,README.md,scripts/*.py,.claude/skills/**/*.md,.claude/commands/**/*.md,page/**/*,hatch_build.py} in ."
  - "grep Go back a version|restore|move the store|hub empty|sign-in|view in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep def |subcommand|add_parser|STORE_BACKUP|CONFIG_BACKUP|fill_missing|starter|restore|config in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep ruff|pyright|pytest|check|lint|build in /Users/manta/source/repos/manta/amoeba/.claude/skills/release/SKILL.md"
  - "grep said_keep_days in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def steps_for|def hub_refusal|len\\(|count|== 1[0-9]|== 2[0-9] in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep def steps_for in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep said_keep_days|starter|def |prune_after_days in /Users/manta/source/repos/manta/amoeba/tests/user_configs.py"
  - "grep said_keep_days|fields|model_fields|len\\(|== \\{|missing|lacks in /Users/manta/source/repos/manta/amoeba/tests/config/test_user_config.py"
  - "grep said_keep_days in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep user_configs|from user_configs import in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep 380|browser|browser door|Browser|list sessions|sessions read|look|React|Tailwind|fixture|load in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/380-slices.hub-view.md"
  - "grep TRIGGER in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/017_memberships.sql"
  - "grep owner|ActingMachine|acting in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/tool_spec.py"
  - "grep machines|subject in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep ListSubject|SUBJECT|subject in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/registration_arguments.py"
  - "grep shows who is on|machines` shows|tool description|description in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def name_members|def _|unnamed|return|subprocess|cf in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/naming.py"
  - "grep Tailwind|TanStack|Zod|Vitest|Testing Library|ESLint|Vite|query|Zod|zod in /Users/manta/source/repos/manta/amoeba/project-documents/ai-project-guide/project-guides/rules"
  - "grep def gather_list|def gather_caller_always|def gather_status|NOTHING_GATHERED|subject in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/served_runners.py"
  - "grep for code in RefusalCode|in RefusalCode|list\\(RefusalCode\\)|RefusalCode\\) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep UserConfig\\(|UserConfig\\.model_validate|model_construct in /Users/manta/source/repos/manta/amoeba"
  - "grep OPERATION_ERRORS|ConfigError|AmoebaHomeError|StoreError\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/errors.py"
  - "grep OPERATIONAL_ERRORS in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep ALL_NOT_ACCEPTED|PROGRAM_NOT_ACCEPTED|SUBJECT_ALIASES|_LIST_VIEWS|ListSubject\\)|set\\(ListSubject|len\\(ListSubject in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep SESSION_HEADERS|Live sessions|LIVE_SESSIONS|sessions_section in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep list|List in /Users/manta/source/repos/manta/amoeba/tests/operations/test_status_sessions.py"
  - "grep def test_|sessions|run_list|list_view|status\\( in /Users/manta/source/repos/manta/amoeba/tests/operations/test_status_sessions.py"
  - "grep \"rm\"|\"invite\"|\"empty\"|\"list\"|\"serve\"|\"init\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/hub_commands.py"
  - "grep context_forge|ContextForge|cf list|CfRun in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/add_gather.py"
  - "grep parser\\.error|exit|return 2|EXIT_USAGE in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/join_command.py"
sectionsInDocument: 46
sectionsCovered: 45
sectionsNotCovered:
  - "Technical Decisions"
effort: xhigh
turns: 109
promptTokens: 12587948
cachedTokens: 12180749
cacheWriteTokens: 407101
completionTokens: 225127
durationSeconds: 1016.3
costUsd: 1.446772
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: fail
    category: test-impact
    summary: "The changed-test list misses two existing tests that the design breaks"
    location: "tests/answering/test_wheel_contents.py:15"
  - id: F002
    severity: fail
    category: deferral
    summary: "Phone sign-in is deferred to a documentation fallback"
    location: "project-documents/user/slices/380-slice.browser-door.md:550"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F003
    severity: concern
    category: design-consistency
    summary: "The `list sessions` text cannot reuse `status`'s table as written"
    location: "src/amoeba/cli/render/sessions.py:40"
  - id: F004
    severity: concern
    category: contract
    summary: "The hub page reader inherits a write from `open_hub_store`"
    location: "src/amoeba/hub/store_open.py:91"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F005
    severity: concern
    category: proportionality
    summary: "The sign-in exchange reloads config only to get the sign-in's length"
    location: "project-documents/user/slices/380-slice.browser-door.md:157"
  - id: F006
    severity: concern
    category: operator-walkthrough
    summary: "Walkthrough steps 6–8 cannot run as written"
    location: "project-documents/user/slices/380-slice.browser-door.md:502"
  - id: F007
    severity: note
    category: contract
    summary: "The loopback reader's point of opening is not stated"
    location: "project-documents/user/slices/380-slice.browser-door.md:534"
  - id: F008
    severity: note
    category: operator-walkthrough
    summary: "The upgrade row names the failure but not the way on"
    location: "project-documents/user/slices/380-slice.browser-door.md:577"
  - id: F009
    severity: note
    category: scope
    summary: "The starter config is missing from the file list"
    location: "project-documents/user/slices/380-slice.browser-door.md:68"
  - id: F010
    severity: note
    category: cli-behavior
    summary: "`--port` on a joined machine exits 1, not 2"
    location: "project-documents/user/slices/380-slice.browser-door.md:290"
  - id: F011
    severity: note
    category: compatibility
    summary: "An older hub answers `list sessions` with a malformed rejection"
    location: "project-documents/user/slices/380-slice.browser-door.md:221"
  - id: F012
    severity: note
    category: error-handling
    summary: "A malformed sign-in body has no stated reply"
    location: "project-documents/user/slices/380-slice.browser-door.md:310"
  - id: F013
    severity: note
    category: contract
    summary: "`view_code` has no request, but the route needs a `document` key"
    location: "src/amoeba/hub/calls.py:182"
  - id: F014
    severity: note
    category: contract
    summary: "The `--sign-out-all` count is described two ways"
    location: "project-documents/user/slices/380-slice.browser-door.md:302"
  - id: F015
    severity: note
    category: proportionality
    summary: "The wheel test builds the tree several times in every Python run"
    location: "project-documents/user/slices/380-slice.browser-door.md:273"
  - id: F016
    severity: pass
    category: existing-code
    summary: "The existing-code claims this design relies on hold"
    location: "project-documents/user/slices/380-slice.browser-door.md:178"
  - id: F017
    severity: pass
    category: alignment
    summary: "The sign-in design follows the architecture's browser rules"
    location: "project-documents/user/slices/380-slice.browser-door.md:146"
---

# Review: slice — slice 380

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] The changed-test list misses two existing tests that the design breaks

This test runs `uv build --wheel` on the repository root (`REPOSITORY_ROOT` at line 11, `cwd` at line 18). CI's `check` job runs a bare `uv run pytest` with no Node (`.github/workflows/ci.yml:39-40`). Once D13's hook stops any build without `index.html` (design line 269), this test fails in `check`. The design says the Python tests need no Node (line 269), but it lists only `tests/test_wheel_contents.py` as affected (line 72).

`tests/user_configs.py:64-84` builds `UserConfig(...)` by keyword. `UserConfig` has no defaults (`src/amoeba/config/user_config.py:76-129`), so a required `view_sign_in_hours` makes that builder raise. At least 60 test files name this builder, and each test that calls it fails. Neither file is in Technical Scope (lines 71–72), so the acceptance criterion at line 441 ("the existing tests pass with only the changes Technical Scope lists") is false as written.

Fix: add both files to line 72. The builder should pass `view_sign_in_hours` from the contract example, as its other keys do. The answering wheel test should build with a stand-in page or move to the page job.

### [FAIL] Phone sign-in is deferred to a documentation fallback

The architecture requires that a link "can be opened on another device on the LAN, a phone included" (arch line 105). The design says a phone "has not been tried" (line 545). Its first task tries Chrome and Safari (line 550). If a browser refuses, "`docs/hub-setup.md` says which browser to use". No phone outcome is designed and no test covers a phone, so the required behaviour is left to implementation and a docs note. The design rules say a review that finds a deferral rejects it.

Fix: decide it in the design. Name the phone browser to test and the behaviour when it refuses. Or take the change to arch line 105 to the Project Manager, since it narrows a stated requirement.

### [CONCERN] The `list sessions` text cannot reuse `status`'s table as written

D7 says the text is "the Live sessions table of `status`", and that both "use the headers and cells already in cli/render/sessions.py" (design line 219). `sessions_section` takes a `StatusResult` and a `StatusScope` (lines 40–47). Its directory rule shortens a path when the machine is the calling one, using `result.machines[].calling` (lines 49–57). `SessionsView` as defined (line 329) carries only `hub_door_version` and `sessions`, so that rule has no source. `_session_cells` is private (line 72).

Also missing from D7: the `ListOutcome` union (`operations/list_view.py:126-134`) and the `list_view` dispatch, which has no default arm (lines 181–191) and needs a `SESSIONS` case. D7 names `_LIST_VIEWS`, the unions and `render_result`, but neither of these.

Fix: name the function that is factored out, say where `calling` comes from for `list sessions`, and name the two `list_view` changes.

### [CONCERN] The hub page reader inherits a write from `open_hub_store`

D4 says `open_hub_store_for_reading` takes "`open_hub_store`'s guards" (design line 183). Those guards include `name_by_id(store)` (`store_open.py:91-92`). `name_by_id` calls `store.write()` whenever a member is unnamed (`operations/name_by_id.py:40-52`). On the `query_only` connection that D4 requires (line 181), that write fails, so the page read errors on any such store. The architecture says "nothing they call may write, the sweep included" (arch line 195). D4 spells out what the loopback reader drops (line 184) but says nothing for the hub reader.

Fix: name the hub reader's guards (client-file check and missing-store check) and state that it skips `name_by_id`.

### [CONCERN] The sign-in exchange reloads config only to get the sign-in's length

D2 has the exchange load config "before it spends the code" (line 157). That gives the exchange its own `hub_error` path and the test at line 524. The only config value the exchange uses is the sign-in length (D9, line 235), and `view_code` already loads config (line 301).

The lighter option: `view_codes` stores the length as one integer column (line 337). The exchange then needs no config, and the failure path, its reply and the line-524 case all go. A change still applies to the sign-ins that codes made after it will produce, as D9 says.

### [CONCERN] Walkthrough steps 6–8 cannot run as written

Step 7 needs "a registered checkout of the joined home" and an `amoeba-mcp` session, and gives no command for either. A checkout is registered by `amoeba add`, which gathers through a `CfRun` (`operations/add_gather.py:22`), so `cf` is needed too. Step 8 ("restart the hub", line 504) gives no command. Step 6's wait at line 486 (`until grep -q 'serving on' ...; do sleep 1; done`) has no exit if the hub stops, so the operator hangs. The walkthrough is "A draft, to be refined in Phase 6" (line 451), which leaves all of this open.

Fix: give step 7 its commands or the `serve_mcp` harness call that `tests/hub_fixture.py:38` already imports. Give step 8 its stop and start commands. In step 6, bound the wait and fail when the hub's process has exited.

### [NOTE] The loopback reader's point of opening is not stated

The test case expects reads to fail "with the store's own message" after the machine joins (line 534). That holds only if each read opens `open_state_store_for_reading`, so the three guards run again. Line 105 does not say. If the loopback server holds one connection from start-up, reads keep working on the moved file and the test fails. Say that reads open per request.

### [NOTE] The upgrade row names the failure but not the way on

The claim holds. `UserConfig` is `extra="forbid"` with no defaults (`config/user_config.py:76-79`), so only commands that load the file fail, and each names the key. The message is `path: key: msg` (`user_config.py:217-222`) and gives no fix. For a missing file, the same module prints the command to run (`user_config.py:171-176`). Give the missing-key message the same hint.

### [NOTE] The starter config is missing from the file list

D9 says "the starter config has 72" (line 235). `fill_missing_keys` takes its values from `config/starter_config.yaml` (`config/starter.py:103-125`). If the key is missing there, `filled_text` refuses with "there is no example for them" (`starter.py:92-93`), and `amoeba init` and `amoeba hub init` both break. Technical Scope lists the key (line 68) and the package files (line 71), but not this file. Add `src/amoeba/config/starter_config.yaml`.

### [NOTE] `--port` on a joined machine exits 1, not 2

Line 290 says exit 1. Join's usage refusals go through `parser.error` and exit 2 (`cli/join_command.py:84-98`), and `cli/exit_codes.py:10` defines exit 2 as bad arguments. Pick 2, or say why this case is different.

### [NOTE] An older hub answers `list sessions` with a malformed rejection

D7 says the new subject leaves the door version alone, relying on the architecture's rule for request fields (arch line 194). An older hub's `ListRequest` rejects `sessions` as `malformed` (`operations/list_view.py:161-163`), so the operator sees a rejected list. D2 and the `not_served` case give an upgrade message for `view_code`, but `list sessions` gets none. Say what the CLI prints in that case.

### [NOTE] A malformed sign-in body has no stated reply

The route row says "own origin, a code" and gives the done reply. It does not say what a body that is not JSON, has no `code`, or has a non-string `code` gets. The call path answers `malformed_call` (`hub/calls.py:177-183`). Say the sign-in does the same, and add one test-case line.

### [NOTE] `view_code` has no request, but the route needs a `document` key

The step table says `view_code` takes "none" (design line 301). `_check_without_store` refuses any body without a `document` key as `malformed_call` (`hub/calls.py:182-183`). The client must send `{"document": {}}`. Say so in the table.

### [NOTE] The `--sign-out-all` count is described two ways

Line 291 says it "prints how many sign-ins ended". Line 302 says the count is sign-ins "that had not expired". Expired rows are deleted too (D8). The walkthrough's `1` (line 473) follows line 302. Make line 291 match.

### [NOTE] The wheel test builds the tree several times in every Python run

D13 has the wheel test build a copy of the tree with and without a stand-in page, and once through the source archive. The no-page refusal can be tested by calling the hook's check directly on a temporary directory. Keep one real build in the `page` job. That removes the full builds from every Python run.

### [PASS] The existing-code claims this design relies on hold

Checked against the code: `open_state_store` has the three guards named (`operations/local_store.py:112-114`). `CALL_ORDER` is a `threading.Lock` taken inside a worker thread (`hub/calls.py:375`, `hub/app.py:95`), so waiting calls hold a pool thread, as D4 says. `live_sessions` does not join members and `get_member` skips removed ones (`store/sessions.py:93-101`, `store/programs.py:97-99`). `view_code` and `view_sign_out_all` with `keeps_result=False` stay out of `WRITING_STEPS`, as `session_tick` does (`wire/protocol.py:86-101`, `operations/steps/models_session.py:110`). The `sed` expressions match `hub/hub.yaml.example` lines 5, 10 and 13. `hub serve` prints "serving on" (`hub/serve.py:81`). `amoeba init` puts its hooks under `AMOEBA_HOME` (`config/home.py:336`). `scripts/update_live.py` fills missing keys (`:223`) and restores both files (`:399`). `hub rm` exists (`cli/hub_commands.py:61`). The certificate has no expiry and names no host (`hub/certificate.py:30-32, 67`).

### [PASS] The sign-in design follows the architecture's browser rules

D1–D3, D5 and D6 follow the architecture. The code rides in the fragment (arch line 105). Codes and sign-ins are stored as hashes (arch line 106). The cookie is `HttpOnly` and `SameSite=Strict`, and writes are checked by `Origin` against `Host` (arch line 111, design line 176). The owner acts with no machine (arch line 109), and `PAGE_CALLS` is the one list a sign-in reaches (arch line 110). The 380 plan entry (`project-documents/user/architecture/380-slices.hub-view.md:34-53`) is covered and nothing in it is dropped, including the sessions read on the first page (plan line 40).

### Run Digest

- Response length: 31675 chars
- Response is newline-free: no
- Tool calls made: 108
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 109
- Tokens — prompt / cached / cache write / completion / reasoning: 12587948 / 12180749 / 407101 / 225127 / not computed
- Duration: 1016.3 s
- Cost: $1.45 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 17
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 17
- Finding-shaped matches — surviving validation: 17
