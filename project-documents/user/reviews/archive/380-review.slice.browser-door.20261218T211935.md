---
docType: review
layer: project
reviewType: slice
slice: browser-door
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/380-slice.browser-door.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261217
dateUpdated: 20261217
reviewedSha: 119a6b62bce0bd859d87b94b3e7501c7547fbcb2
reviewedBlob: 24cc05ffc52460a971b4c1b231453a0c32825be5
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 76
injected:
  - key: input
    path: "project-documents/user/slices/380-slice.browser-door.md"
    chars: 37922
    sha256: a598efb633357bdf21810a3d74afbc55948b949e3b94851be7e8899ac59b5e81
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
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "pyproject.toml"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/hub/call_refusals.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/hub/call_work.py"
  - "src/amoeba/config/starter.py"
  - "src/amoeba/hub/init.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/store/store.py"
  - "src/amoeba/operations/local_store.py"
  - "src/amoeba/hub/store_open.py"
  - "tests/test_store_opened_only_by_openers.py"
  - "tests/test_wheel_contents.py"
  - "tests/test_ci_gates_load.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/store/sessions.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/store/machines.py"
  - "tests/hub_fixture.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/hub/hub.yaml.example"
  - ".github/workflows/ci.yml"
  - "docs/hub-setup.md"
  - "src/amoeba/hub/hub.Dockerfile"
  - "tests/test_contract_docs.py"
  - "src/amoeba/wire/fingerprint.py"
  - "src/amoeba/store/sql.py"
searches:
  - "grep def open_hub_store|def open_state_store|def act_as|class ActingMachine|class ActingOwner|class NoActingMachineError|class StoreSchemaError|CALL_ORDER\\s*=|MAX_CALL_BYTES\\s*=|DOOR_VERSION\\s*=|HUB_EMPTIED|COPY_RUNTIME_TABLES|^STORE_TABLES|SERVED_OPERATIONS\\s*=|STEP_CALLS\\s*=|_LIST_VIEWS|def read_machin\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files project-documents/user/**/*380* in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "grep def open_hub_store|def open_state_store|def act_as|class ActingMachine|class ActingOwner|class NoActingMachineError|class StoreSchemaError|CALL_ORDER\\s*=|MAX_CALL_BYTES\\s*=|DOOR_VERSION\\s*=|HUB_EMPTIED|COPY_RUNTIME_TABLES|^STORE_TABLES|SERVED_OPERATIONS\\s*=|STEP_CALLS\\s*=|_LIST_VIEWS|def read_machin\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep CALL_ORDER|MAX_CALL_BYTES|DOOR_VERSION\\b|DOOR_VERSION:|uvicorn|starlette|anyio|run_in_threadpool|to_thread in /Users/manta/source/repos/manta/amoeba/src"
  - "grep uvicorn|starlette|fastapi|hypercorn|http\\.server|aiohttp|playwright|hatchling|hatch|artifacts|addopts|ignore|\\[project\\.optional|dependency-groups|dev\\s*= in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep lib|dist|build|node_modules|page|hub/page in /Users/manta/source/repos/manta/amoeba/.gitignore"
  - "grep def _writes|def _needs_config|def flagged|def keep\\b|def keep\\(|WRITING|_READ_ONLY|READ_CALLS|class RefusalCode|BAD_TOKEN\\s*=|NOT_SERVED|HUB_ERROR\\s*=|HUB_FAULT|CALL_ID_REUSED\\s*=|SIGNED_OUT|DOOR_VERSION\\s*=\\s*\"|DOOR_VERSION\\s*=\\s*\\d|DOOR_VERSION:|SERVED_OPERATIONS|STEP_CALLS|HELLO_CALL\\s*=|ADOPT_BE\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep prune_after_days|said_keep_days|def load_config|def read_config|class UserConfig|def add_missing|missing key|STARTER|starter_config in /Users/manta/source/repos/manta/amoeba/src"
  - "grep amoeba init|hub init|restore|config in /Users/manta/source/repos/manta/amoeba/scripts"
  - "grep TRIGGER|owner_id in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep len\\(|== \\d+|assert .*count|STEP_CALLS|SERVED_OPERATIONS|RefusalCode|TABLE|alias|session|MAX_TICK_SECONDS|MAX_GAP_SECONDS|HUB_EMPTIED|COPY_RUNTIME in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS|def test_.*load|ticking|sessions in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep SELECT_LIVE_SESSIONS|SELECT_SESSION_MACHINES|ACTIVE_MEMBER|SELECT_LIVE_MEMBER_IDS|LIVE_SESSION\\b|LIVE_SESSION =|STALE in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep class ListSubject|class ListRequest|DefaultListView|MACHINES = |SESSIONS|session|PROGRAMS = |alias|ALIAS|_SUBJECT_ALIASES|subject_for|\"machine\"|\"machines\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_view.py"
  - "grep SELECT_LIVE_SESSIONS|SELECT_SESSION_MACHINES|SELECT_LIVE_MEMBER_IDS in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_sessions.py"
  - "grep ^LIVE_SESSION|^WAKING_SESSION|LIVE_SESSION: Final|ServedResult\\s*=|ServedResult\\b.*\\||OperationResult\\s*=|OperationResult\\b.*\\||ListOutcome|def render_result|def render_machines|render_status_sessions|def render_sessions in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/cli/render/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep live_sessions\\(|session_machine_names\\(|SessionEntry|class .*Session.*\\(|\\bbehind\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep SessionEntry\\(|class SessionEntry|class MachineEntry|def machine_sessions|sessions= in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep Route\\(|Mount\\(|path=|/call/|/join|/adopt|def build_app|def create_app|def app\\(|routes= in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep STEP_MODELS|def run_step|needs_config: bool|class StepModel|class StepRow in /Users/manta/source/repos/manta/amoeba/src"
  - "grep AMOEBA_HOME|settings\\.json|def _write_hooks|hooks_file|claude_settings|\\.claude in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep cert|certificate|generate|make_cert|ensure in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/start.py"
  - "grep def claude_settings_path|def sandbox|def _is_sandbox|HOME_VARIABLE|return .*SANDBOX|OPERATION_ERRORS\\s*[:=]|ConfigError in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep OPERATION_ERRORS|Go back a version|restore the backup|view_sign_in_hours|release in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/*release* in /Users/manta/source/repos/manta/amoeba/.claude"
  - "list_files **/SKILL.md in /Users/manta/source/repos/manta/amoeba"
  - "grep OPERATION_ERRORS\\s*(:|=)|^OPERATION_ERRORS|^class .*Error\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/errors.py"
  - "grep ^#+ .*|back|restore|backup in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "list_files {page,tests/browser,src/amoeba/hub/page,src/amoeba/cli/view_command.py,src/amoeba/cli/view_local.py,src/amoeba/hub/view_routes.py,src/amoeba/hub/view_sign_in.py,src/amoeba/hub/view_calls.py,src/amoeba/hub/view_page.py,src/amoeba/operations/page_calls.py,src/amoeba/operations/list_sessions.py,src/amo\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep SUBJECT_ALIASES|ListSubject|\"session\"|machines|ALL_NOT_ACCEPTED|PROGRAM_NOT_ACCEPTED in /Users/manta/source/repos/manta/amoeba/tests/operations/test_list_view.py"
  - "grep HUB_EMPTIED|COPY_RUNTIME|STORE_TABLES|EMPTIED|len\\(|== \\{|sessions|call_results in /Users/manta/source/repos/manta/amoeba/tests/store/test_store_tables.py"
  - "grep \"machines\"|'machines'|ListSubject|subject in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep TanStack|Tanstack|tanstack|Zod|zod|Tailwind|tailwind|Vitest|vitest|Testing Library|ESLint|eslint|typed|router in /Users/manta/source/repos/manta/amoeba/project-documents/ai-project-guide/project-guides/rules"
  - "list_files {radixColors.css,semanticColors.css,ui/card.tsx,cn.ts} in /Users/manta/source/repos/manta/manta-templates"
  - "grep fingerprint in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep subject|machines in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "list_files * in /Users/manta/source/repos/manta"
  - "list_files manta-templates in /Users/manta/source/repos/manta"
  - "grep \"--code\"|getpass|input\\(|prompt in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep EXPECTED_SCHEMA_VERSION|schema_version.{0,20}== ?18|== 18\\b|\\b018_|\"018|018_said|_said_records|== 19\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep EXPECTED_SCHEMA_VERSION\\s*(:|=)|def migrate|BACKUP|backup in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/migrations.py"
  - "grep open_hub_store\\(|HubStoreMissingError|def invite|def hub_invite|create=True in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep . in /tmp"
sectionsInDocument: 47
sectionsCovered: 43
sectionsNotCovered:
  - "Technical Decisions"
  - "Implementation Details"
  - "Provides to Other Slices"
  - "Consumes from Other Slices"
effort: xhigh
turns: 77
promptTokens: 7681545
cachedTokens: 7354512
cacheWriteTokens: 326955
completionTokens: 199181
durationSeconds: 902.1
costUsd: 1.043147
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: concern
    category: integration
    summary: "\"Writes, no kept result\" for `view_code` and `view_sign_out_all` has no mechanism in the registries"
    location: "project-documents/user/slices/380-slice.browser-door.md:223"
  - id: F002
    severity: concern
    category: integration
    summary: "The sign-in insert's owner contradicts D5's \"every insert uses acting\""
    location: "project-documents/user/slices/380-slice.browser-door.md:194"
  - id: F003
    severity: concern
    category: integration
    summary: "`list sessions` would list sessions of removed members"
    location: "src/amoeba/store/sql_sessions.py:15"
  - id: F004
    severity: concern
    category: proportionality
    summary: "D7's renderer and row model duplicate the existing `status` sessions section"
    location: "project-documents/user/slices/380-slice.browser-door.md:214"
  - id: F005
    severity: concern
    category: test-coverage
    summary: "The success criterion \"existing door tests pass unchanged\" is false"
    location: "project-documents/user/slices/380-slice.browser-door.md:439"
  - id: F006
    severity: concern
    category: under-specification
    summary: "Technical Scope omits the registries the two steps and new codes must join"
    location: "project-documents/user/slices/380-slice.browser-door.md:64-72"
  - id: F007
    severity: concern
    category: error-handling
    summary: "`amoeba view`'s failure outputs are undecided, except `not_served`"
    location: "project-documents/user/slices/380-slice.browser-door.md:288-293"
  - id: F008
    severity: concern
    category: operator-walkthrough
    summary: "Walkthrough step 6 can race: `hub invite` runs before the store exists"
    location: "project-documents/user/slices/380-slice.browser-door.md:483-484"
  - id: F009
    severity: concern
    category: operator-walkthrough
    summary: "The no-hub upgrade is missing from the operator walkthrough, and its failure surfaces in the browser"
    location: "project-documents/user/slices/380-slice.browser-door.md:570"
  - id: F010
    severity: concern
    category: operator-walkthrough
    summary: "The no-hub undo needs a store copy that a plain upgrade never makes"
    location: "project-documents/user/slices/380-slice.browser-door.md:579"
  - id: F011
    severity: concern
    category: proportionality
    summary: "D14's reload mechanism is not needed by 380's reply shapes; cut it"
    location: "project-documents/user/slices/380-slice.browser-door.md:270-273"
  - id: F012
    severity: concern
    category: test-coverage
    summary: "Test Cases lack a migration line and the failed-sign-in case"
    location: "project-documents/user/slices/380-slice.browser-door.md#test-cases"
  - id: F013
    severity: note
    category: unverified-claim
    summary: "The WAL claim behind `mode=rw` is not verified here"
    location: "project-documents/user/slices/380-slice.browser-door.md:187"
  - id: F014
    severity: note
    category: dry
    summary: "The fingerprint display form needs one formatter beside the existing helper"
    location: "project-documents/user/slices/380-slice.browser-door.md:235"
  - id: F015
    severity: note
    category: alignment
    summary: "Testing Library is not in the project's rules"
    location: "project-documents/user/slices/380-slice.browser-door.md:248"
  - id: F016
    severity: note
    category: unverified-claim
    summary: "The manta-templates sources are not in this checkout"
    location: "project-documents/user/slices/380-slice.browser-door.md:257"
  - id: F017
    severity: note
    category: integration
    summary: "A new `list` subject and the door version: the older-hub message is unstated"
    location: "project-documents/user/slices/380-slice.browser-door.md:216"
  - id: F018
    severity: note
    category: error-handling
    summary: "`--port N` already in use is undecided"
    location: "project-documents/user/slices/380-slice.browser-door.md:290"
  - id: F019
    severity: note
    category: proportionality
    summary: "The verification walkthrough restates the test cases"
    location: "project-documents/user/slices/380-slice.browser-door.md#verification-walkthrough"
  - id: F020
    severity: note
    category: proportionality
    summary: "Edge-case prose duplicates a test line"
    location: "project-documents/user/slices/380-slice.browser-door.md:156"
  - id: F021
    severity: note
    category: alignment
    summary: "The Safari check has no owner"
    location: "project-documents/user/slices/380-slice.browser-door.md:544"
  - id: F022
    severity: note
    category: test-coverage
    summary: "The load case is extended, not existing"
    location: "project-documents/user/slices/380-slice.browser-door.md:436"
  - id: F023
    severity: pass
    category: alignment
    summary: "No new runtime dependency, and the routes the cookie checks name exist"
    location: "project-documents/user/slices/380-slice.browser-door.md:86"
  - id: F024
    severity: pass
    category: integration
    summary: "Opener guards and the named functions match the code"
    location: "project-documents/user/slices/380-slice.browser-door.md:182-183"
  - id: F025
    severity: pass
    category: operator-walkthrough
    summary: "The walkthrough's Claude hook settings path is correct"
    location: "project-documents/user/slices/380-slice.browser-door.md:467"
  - id: F026
    severity: pass
    category: alignment
    summary: "The hub image installs from PyPI, so the build hook does not reach it"
    location: "project-documents/user/slices/380-slice.browser-door.md:266"
---

# Review: slice — slice 380

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] "Writes, no kept result" for `view_code` and `view_sign_out_all` has no mechanism in the registries

In the code, a step is kept exactly when it is in `WRITING_STEPS`. `_writes()` (`src/amoeba/hub/calls.py:128-130`) gates `keep()` (`calls.py:263-272`), and `wire/protocol.py:84-85` defines `WRITING_STEPS` as "the steps whose result is kept for a repeated call." Adding the new steps the way other writing steps are added keeps a done reply that carries `code` in `call_results`, which breaks the Technical Requirement at line 434. Leaving them out removes their unknown-outcome advice (`client/call.py:236-237`, `wire/protocol.py:316-319`). The design needs a third category, or a per-step flag that `_writes` reads, and it should name that change.

### [CONCERN] The sign-in insert's owner contradicts D5's "every insert uses acting"

Line 194 says `Transaction.acting`, "which every insert uses, raises for" an owner caller and for no caller. The sign-in exchange (line 154) has no acting machine: it is not `handle_call`, and `open_hub_store` does not `act_as`. Line 338 says a sign-in's owner "is copied from its code." `store/store.py:78-89` raises `NoActingMachineError` when no caller is set, and every owner trigger refuses a NULL `owner_id` (`store/schema/011_hub_and_door.sql:155-158`). As written, the insert raises or writes no owner. The design should say the exchange writes `owner_id` from the code row explicitly, and that this is the only insert that does.

### [CONCERN] `list sessions` would list sessions of removed members

Existing code contradicts the design's claim. D7 (line 212) says `live_sessions` is "the one rule" and lists "every live session ... of every active member." `LIVE_SESSION` is only a heartbeat and door-version test, and `SELECT_LIVE_SESSIONS` (`sql_sessions.py:46-49`) joins no members. The codebase drops removed members in Python for the wake rule (`store/sessions.py:112-131`, via `get_member`). Reusing `live_sessions` as written lists a removed member's session, and its `member_name` is empty. The test case at line 525 would fail. The design must name the active-member filter and the member and program join.

### [CONCERN] D7's renderer and row model duplicate the existing `status` sessions section

D7 adds `render_sessions` ("one table ... member, programs, machine, client, directory, and how long it has been up") and a `SessionRow` model. `src/amoeba/cli/render/sessions.py` already renders the Live sessions table with those columns (`SESSION_HEADERS` lines 27-35, `sessions_section` 40-63, `_session_cells` 72-89). `operations/status_models.py:157-171` `SessionEntry` already has the nine fields that line 327 lists. The component table (line 109) lists `cli/render/sessions.py` as if it were new. Cut: reuse `SessionEntry`, extended with the session id, member id, member name and programs, and reuse `sessions_section`'s cells. The second renderer and model break the no-duplicate-logic rule.

### [CONCERN] The success criterion "existing door tests pass unchanged" is false

Line 71 says the refusal and step counts in `tests/wire/test_protocol.py` change, and the code shows which pins fail. `test_protocol.py:81` asserts `len(RefusalCode) == 11`, and the design adds three codes. `:132` asserts `len(STEP_CALLS) == 19`, and the design adds two. `tests/test_ci_gates_load.py:71` asserts `ignored == ["tests/live"]`, which fails once `tests/browser` is ignored. Reword to: the door tests pass with only these named pins changed, and list each pin.

### [CONCERN] Technical Scope omits the registries the two steps and new codes must join

The "Included" list names no file under `wire/`, `operations/steps/`, or `store/adoption.py`. The change needs:
- `wire/protocol.py`: `STEP_CALLS` (63-83), `WRITING_STEPS` (86-101), `RefusalCode` (173-190), `REFUSAL_STATUS` (194-206), `UNKNOWN_ADVICE` (316-319).
- `operations/steps/models.py:77` (`STEP_MODELS`) and `steps/dispatch.py:36` (`STEP_FUNCTIONS`). `test_protocol.py:131` asserts `STEP_CALLS == STEP_MODELS`.
- `operations/list_view.py:70-76` (`ALL_NOT_ACCEPTED`, `PROGRAM_NOT_ACCEPTED`), `:126-134` (`ListOutcome`), `operations/served.py:257-263` (`_LIST_VIEWS`), and the unions at `served_types.py:48` and `wiring_results.py:52`.
- `store/adoption.py:39-63` (`STORE_TABLES`) and `:104` (`COPY_RUNTIME_TABLES`).
- `store/migrations.py:25`: `EXPECTED_SCHEMA_VERSION` is 18, so 019 needs it at 19.
- `mcp/tools.py:92-95`: the MCP `list` description names subjects.

The registry comment at `operations/served.py:117-120` says to add a new operation to each of these, and the tests fail when they disagree.

### [CONCERN] `amoeba view`'s failure outputs are undecided, except `not_served`

The command table gives the success output and `not_served`. The `view_code` call goes through the door, so an unreachable hub raises `HubUnreachableError` (`client/call.py:229-238`) and a certificate mismatch raises a certificate error (`call.py:212-214`). If `view_code` is in `WRITING_STEPS` (see the first finding), the unreachable message adds "The outcome of this call is unknown ... the next call from this machine starts the work again," which does not apply to `amoeba view`. A hub being down is normal use. Decide the output and exit code for unreachable, certificate mismatch and no reply, and add a test-case line for each.

### [CONCERN] Walkthrough step 6 can race: `hub invite` runs before the store exists

Step 6 runs `amoeba hub serve &` and then `amoeba hub invite alpha` straight away. `invite` opens the store with `open_hub_store(layout)` (`src/amoeba/hub/admin.py:82`), which does not create it. `admin.py:5-7` says a hub that has not finished its first start reports the missing store. The store is made at step 7 of the first start (`src/amoeba/hub/start.py:183-185`). The step can fail as written. It should wait for the serving line, as `docs/hub-setup.md:204` does. The cert step is fine: `hub serve` makes the pair on first start.

### [CONCERN] The no-hub upgrade is missing from the operator walkthrough, and its failure surfaces in the browser

The Upgrade row covers the hub and joined machines only. A machine with no hub keeps a `config.yaml` without `view_sign_in_hours`. Commands that load it then fail naming the missing key, as the `prune_after_days` change did (`CHANGELOG.md:286`, `wiring.py:120`). The design never says to run `amoeba init` (or `scripts/update_live.py`) first. `view_code` is config-free (line 299), and nothing makes `amoeba view` check the key before it prints the link. The sign-in then fails inside the page as `hub_error`. Name the upgrade step, and make `amoeba view` load config before it prints the link, with a test-case line.

### [CONCERN] The no-hub undo needs a store copy that a plain upgrade never makes

"Without it: ... put back a copy of the store made before the upgrade." Only `scripts/update_live.py update` takes that copy (its docstring, lines 8-23). A plain `uv tool install --upgrade` migrates `amoeba.sqlite3` to 019 with no copy. The older release refuses a newer store (`store/migrations.py:102-104`), so the exit needs a file the person never made, and the procedure edits files by hand. The rule is an exit with nobody editing files. Either take the copy at first migration on a no-hub machine, or name `update_live.py restore` as the only stated exit.

### [CONCERN] D14's reload mechanism is not needed by 380's reply shapes; cut it

D14 adds a build-hash header on every `/view/call/` reply, a reload, a `no-cache` rule for `index.html`, and Test Case line 522. The design says "Later slices change what the reads return." In 380 the read shapes do not change. The first change is 381, which the plan says "changes status and the door version" (plan line 76). Cut D14 and line 522 from 380, and put the mechanism in 381's design. The parent architecture does not define a reload.

### [CONCERN] Test Cases lack a migration line and the failed-sign-in case

(a) A store at schema 18 migrating to 019 is the path every existing hub takes, and no line covers it. The convention is one start test per migration (`tests/hub/test_schema_16_start.py`, `test_schema_17_start.py`). Add a line: a schema-18 store opens, migrates to 19, and holds empty view tables. (b) Line 385 decides that a failed sign-in does not sign out an already-signed-in browser. That is normal use (a second tab, a stale link), and no line covers it. Add a line with its expected result.

### [NOTE] The WAL claim behind `mode=rw` is not verified here

This review had no way to run SQLite. The claim that `mode=rw` with `query_only` folds the write-ahead log in on the last close, and Test Case line 530, depend on it. Run the check before relying on it.

### [NOTE] The fingerprint display form needs one formatter beside the existing helper

`src/amoeba/wire/fingerprint.py:9-20` returns lower-case hex. D10 needs upper-case, colon-separated pairs. Name the display function beside `fingerprint()`, so there is one fingerprint function and one display function.

### [NOTE] Testing Library is not in the project's rules

D11 says Vitest, Testing Library and ESLint are "the project's TypeScript rules." `react.md` and `testing.md` name Vitest and ESLint, not Testing Library. Justify it on its own, or drop it.

### [NOTE] The manta-templates sources are not in this checkout

No `manta-templates` directory exists under `/Users/manta/source/repos/manta`, so the files D12 copies from (`radixColors.css`, `semanticColors.css`, `ui/card.tsx`, `cn.ts`) cannot be checked here. Name where the copy comes from.

### [NOTE] A new `list` subject and the door version: the older-hub message is unstated

Plan line 28 ("the others only add calls") is consistent with the door version staying 7. A hub at the same door version refuses an unknown subject with an error the design does not name. Hub-first ordering makes this rare, but say what `amoeba list sessions` prints against an older hub.

### [NOTE] `--port N` already in use is undecided

The loopback socket bind is an I/O path. The design says what happens with a free port and with `--port N`, but not when `N` is in use. Add the one-line expected result.

### [NOTE] The verification walkthrough restates the test cases

Steps 3, 4 and 8 restate Test Cases lines 519, 533 and the state table. Keep the steps a person runs and cut the restatements.

### [NOTE] Edge-case prose duplicates a test line

The config-load failure prose duplicates Test Case line 521. Cut the prose to a pointer. Line 158's log-cause rule is a decided edge case with no test line. It belongs in a Test Cases line, not in prose.

### [NOTE] The Safari check has no owner

The first task "opens a fixture hub in Chrome and Safari and accepts the warning." The design does not say who does this, or what counts as a pass. Safari cannot be scripted here, so name the manual check as a verification step outside the task's pass or fail.

### [NOTE] The load case is extended, not existing

The design calls it "the existing load case ... with ten pages." `tests/load/test_door_load.py:157-209` has no pages. Say the test is extended: the ten pages and the two reads are new code in it.

### [PASS] No new runtime dependency, and the routes the cookie checks name exist

`uvicorn` and `starlette` are already runtime dependencies (`pyproject.toml:14-15`). `/call/{name}`, `/adopt/store` and `/join` are the three routes (`hub/app.py:120-124`), so the cookie-refusal checks in the Technical Requirements name real routes.

### [PASS] Opener guards and the named functions match the code

`open_state_store` has the three guards (`operations/local_store.py:112-114`), and `open_hub_store` has the client-file and missing-store guards (`hub/store_open.py:77-87`). `Refuser`, `steps_for`, `run_served`, `machines_view`, `live_sessions`, `two_machine_hub` and `read_machines` (`operations/status_machines.py:67`) all exist under the names the design uses.

### [PASS] The walkthrough's Claude hook settings path is correct

With `AMOEBA_HOME` set, `claude_settings_path()` writes `claude-settings.json` in the config home, not the real Claude settings (`config/home.py:326-338`). The step 2 claim holds.

### [PASS] The hub image installs from PyPI, so the build hook does not reach it

`hub.Dockerfile:6` runs `pip install amoeba-ai==<version>` and copies nothing from the checkout, so the build hook does not affect `docker compose up --build`. The `/view/` 503 behaviour in a checkout is independent of the image.

### Run Digest

- Response length: 29586 chars
- Response is newline-free: no
- Tool calls made: 76
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 77
- Tokens — prompt / cached / cache write / completion / reasoning: 7681545 / 7354512 / 326955 / 199181 / not computed
- Duration: 902.1 s
- Cost: $1.04 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 26
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 26
- Finding-shaped matches — surviving validation: 26
