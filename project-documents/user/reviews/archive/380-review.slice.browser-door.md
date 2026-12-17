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
reviewedSha: 3b884a86e95825adc100b9023b999e8af867e30f
reviewedBlob: 33c205849c7f01d75b77b961e3723ea110bb5f55
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 90
injected:
  - key: input
    path: "project-documents/user/slices/380-slice.browser-door.md"
    chars: 34002
    sha256: 7bd87b74f305d296edba0d8e3262c80b628cf24fb0e9403abf3e9577355ae3ec
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 31344
    sha256: 3426129dd68c8bd53ce6e79934fe56c8f7ba32a195c2a778dfe33cf43fe493b7
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "pyproject.toml"
  - ".gitignore"
  - "tests/load/test_door_load.py"
  - "tests/load/door_load_support.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/hub/app.py"
  - "src/amoeba/hub/store_open.py"
  - "src/amoeba/wire/protocol.py"
  - "tests/test_store_opened_only_by_openers.py"
  - "src/amoeba/store/store.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/store/sessions.py"
  - "src/amoeba/operations/status_sessions.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/hub/call_refusals.py"
  - "src/amoeba/hub/call_work.py"
  - "src/amoeba/hub/call_sessions.py"
  - "src/amoeba/store/adoption.py"
  - "tests/store/test_store_tables.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/operations/local_store.py"
  - "src/amoeba/config/home.py"
  - "docs/hub-setup.md"
  - "tests/test_contract_docs.py"
  - "tests/wire/test_protocol.py"
  - "tests/hub_fixture.py"
  - "tests/config/test_user_config.py"
  - ".github/workflows/ci.yml"
  - "tests/test_wheel_contents.py"
  - "src/amoeba/hub/join_exchange.py"
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "tests/hub/test_hub_lifecycle.py"
  - "tests/operations/test_served.py"
searches:
  - "list_files src/amoeba/**/*.py in ."
  - "list_files {docs/*.md,README.md,page/**,.github/workflows/*.yml,hatch_build.py} in ."
  - "grep def steps_for|SERVED_OPERATIONS|STEP_CALLS|def run_served|def machines_view|def live_sessions|class Refuser|def two_machine_hub|def acting_machine_name|def read_machines|class NoActingMachineError|class HubHomeError|class StoreSchemaError|STORE_TABLES|HUB_EMPTIED|CALL_ORDER\\b|MAX_CALL_BYTES|MAX_TICK\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep def steps_for|SERVED_OPERATIONS\\s*=|STEP_CALLS\\s*=|def run_served|def machines_view|def live_sessions|class Refuser|def two_machine_hub|def acting_machine_name|def read_machines|class NoActingMachineError|class HubHomeError|class StoreSchemaError|^STORE_TABLES|HUB_EMPTIED\\s*=|^CALL_ORDER|MAX_CALL_BY\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def two_machine_hub|MAX_TICK_SECONDS|MAX_GAP_SECONDS|ten pages|50 ticking|ticking sessions in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ignore|tests/live|tests/browser in /Users/manta/source/repos/manta/amoeba/tests/test_ci_gates_load.py"
  - "grep WRITING_STEPS|WRITING_CALLS|STEP_CALLS|SERVED_OPERATIONS|class RefusalCode|BAD_TOKEN|NOT_SERVED|SIGNED|HUB_ERROR|DOOR_VERSION|MAX_CALL_BYTES|= \\d+$ in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/protocol.py"
  - "grep default_thread_limiter|CapacityLimiter|set_total_tokens|to_thread\\.run_sync|run_in_threadpool in /Users/manta/source/repos/manta/amoeba/src"
  - "grep Store\\.open\\(|Store\\.open\\b|mode=ro|mode=rw|journal_mode|query_only|busy_timeout|def open\\b|def read\\b|def write\\b|def call_scope|def act_as in /Users/manta/source/repos/manta/amoeba/src"
  - "grep Store\\.open\\b|Store\\.open\\(|open_for_reading|journal_mode|mode=ro in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \\\"session\\\"|'session'|\\\"sessions\\\"|subject|\\\"machines\\\"|\\\"members\\\"|\\\"programs\\\"|alias in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_view.py"
  - "grep machines|\"list\"|subject in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep def gather_list|def run_list|def gather_caller_always|machines_view|list_view\\(|needs_here in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep said_keep_days|prune_after_days|class UserConfig|class HubConfig|model_config|extra=|required|def load|def load_config|field_validator|Field\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep said_keep_days|add_missing|missing key|fill|starter in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep said_keep_days|EXPECTED_SCHEMA_VERSION\\s*=|== 18\\b|== 19\\b|018_|017_|schema_version.*== |STORE_TABLES|HUB_EMPTIED|sweep|DOOR_VERSION == 7|== 7\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep EXPECTED_SCHEMA_VERSION|MIGRATIONS|def migrate|OWNER_TRIGGER|owner trigger|trigger in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep TRIGGER|owner_id in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/011_hub_and_door.sql"
  - "grep STORE_TABLES|HUB_EMPTIED|len\\(|fourteen|== 1[0-9]|tables in /Users/manta/source/repos/manta/amoeba/tests/store/test_store_tables.py"
  - "grep DELETE_COPY_RUNTIME|COPY_RUNTIME_TABLES|EMPTIED_TABLES|empty_records|DELETE_STATEMENTS in /Users/manta/source/repos/manta/amoeba/src"
  - "grep load_user_config|load_hub_config|def load_config|config_loader|UserConfig\\b.*load|fill_missing|hub init|HubHomeError in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION|== 18|== 19|schema_version|range\\(|018 in /Users/manta/source/repos/manta/amoeba/tests/store/test_migrations.py"
  - "grep WRITING_STEPS|writes=|\\.writes\\b|writes: in /Users/manta/source/repos/manta/amoeba"
  - "grep keeps_result in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def name_members|def give_old_rows_the_machine|subprocess|def _run|cf in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/naming.py"
  - "grep def give_old_rows_the_machine in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/machines.py"
  - "grep machines|\\\"view\\\"|'view'|\\\"sessions\\\"|subject in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep machines|MachinesView|ListSubject\\. in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep settings\\.json|Path\\.home|expanduser|\\.claude|AMOEBA_HOME|CLAUDE_CONFIG|home\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep AMOEBA_HOME|def state_layout|def config_home|def state_home|XDG_STATE_HOME|XDG_CONFIG_HOME in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep HUB_DIRECTORY_NAME|hub_directory|def hub_dir in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep [Ww]ithout Docker|hub init|amoeba-hub|hub serve|restore|backup|upgrade|hub empty|config.yaml in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep view|store-contract|fourteen|STORE_TABLES|hub_emptied|config.yaml|said_keep_days in /Users/manta/source/repos/manta/amoeba/docs/config-contract.md"
  - "grep def plan_hub_init|exists|refus|already in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/init.py"
  - "grep RefusalCode|\"view\"|\\bview\\b|list sessions|subjects|sessions in /Users/manta/source/repos/manta/amoeba/tests/wire/test_protocol.py"
  - "grep ListSubject|SUBJECT_ALIASES|ALL_NOT_ACCEPTED|PROGRAM_NOT_ACCEPTED|calling|read_machines|machines_view|acting_machine_name|NoActingMachineError in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep class HubProcess|def start|def stop|ssl|https|uvicorn|subprocess|Popen|def url|address|8443|port in /Users/manta/source/repos/manta/amoeba/tests/hub_fixture.py"
  - "grep said_keep_days|def example_config_text|def .*config|STARTER|starter|request_open_ttl_hours in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def example_config_text|config-contract|CONFIG_CONTRACT|read_text in /Users/manta/source/repos/manta/amoeba/tests/user_configs.py"
  - "list_files {.claude/skills/**/*.md,.claude/commands/**/*.md,project-documents/ai-project-guide/**/release*.md} in ."
  - "grep uv |pytest|ruff|pyright|check|build|pnpm|ci\\.yml|workflow in /Users/manta/source/repos/manta/amoeba/.claude/skills"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/hub.Dockerfile"
  - "grep COPY|pip|uv |amoeba-ai|install|build in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/init_files.py"
  - "grep uvicorn|ssl_|certfile|keyfile|Config\\(|def serve|timeout_keep_alive|limit_concurrency|\\bserver\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep not_valid_after|not_valid_before|NameAttribute|SubjectAlternativeName|DNSName|IPAddress|timedelta|def make_certificate|def fingerprint|sha256|hexdigest|:02X|%02X|upper\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep TanStack|Tanstack|tanstack|Tailwind|tailwind|Zod|zod|Testing Library|typed baseline|typescript-eslint|ESLint|eslint|Vitest|vitest|react-query|CSS variable|design token in /Users/manta/source/repos/manta/amoeba/project-documents/ai-project-guide/project-guides/rules"
  - "list_files /Users/manta/source/repos/manta/manta-templates/**/{radixColors.css,semanticColors.css,card.tsx,cn.ts} in ."
  - "list_files project-documents/user/**/380-slices*.md in ."
  - "grep browser door|380|Browser door|\\(380\\) in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/380-slices.hub-view.md"
  - "grep not_valid_after|not_valid_before|SubjectAlternativeName|DNSName|IPAddress|def make_certificate|def fingerprint|fingerprint in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep TOP_LEVEL_KEYS|_owner_required|owner_required|sqlite_master|OWNER_TABLES|OWNED_TABLES|owned in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^DOOR_VERSION|CALL_RESULT_LIFETIME_SECONDS\\s*[:=]|^\\s*DOOR_VERSION in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/times.py"
sectionsInDocument: 47
sectionsCovered: 31
sectionsNotCovered:
  - "D1 \u2014 The code travels in the link's fragment"
  - "D2 \u2014 A code is spent by one exchange, under the call lock"
  - "D3 \u2014 The sign-in is a cookie tied to the page"
  - "D4 \u2014 Page reads use a connection that cannot write, in their own threads"
  - "D5 \u2014 The owner is a caller with no machine"
  - "D6 \u2014 One list of what a sign-in can reach"
  - "D7 \u2014 `list sessions` is the page's second read"
  - "D8 \u2014 Codes and sign-ins are swept like other expiring rows"
  - "D9 \u2014 The sign-in's length is `view_sign_in_hours` in `config.yaml`"
  - "D10 \u2014 The certificate is shown the way browsers show it"
  - "D11 \u2014 The app's stack"
  - "D12 \u2014 The look is copied in and defined once"
  - "D13 \u2014 A build with no page fails; a checkout without one still runs"
  - "D14 \u2014 An open page reloads itself after an upgrade"
  - "D15 \u2014 Browser tests use the real hub fixture"
  - "Implementation Details"
effort: xhigh
turns: 91
promptTokens: 8948353
cachedTokens: 8585135
cacheWriteTokens: 363130
completionTokens: 198777
durationSeconds: 892.8
costUsd: 1.131616
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: concern
    category: data-integrity
    summary: "The adoption load does not clear the sign-in and code tables the design says it clears"
    location: "src/amoeba/store/adoption.py:104"
  - id: F002
    severity: concern
    category: testing
    summary: "Existing tests pin counts and lists this design changes, and the design does not account for them"
    location: "tests/store/test_store_tables.py:55"
  - id: F003
    severity: concern
    category: architecture
    summary: "The loopback page's reads have no named opener, and the existing local opener writes and acts as `local`"
    location: "src/amoeba/operations/local_store.py:118"
  - id: F004
    severity: concern
    category: testing
    summary: "The store-opener test does not cover `Store.open_for_reading`"
    location: "tests/test_store_opened_only_by_openers.py:25"
  - id: F005
    severity: concern
    category: error-handling
    summary: "\"A missing acting machine means the owner\" is a silent fallback in a shared reader"
    location: "project-documents/user/slices/380-slice.browser-door.md:190"
  - id: F006
    severity: concern
    category: error-handling
    summary: "A sign-in that fails because `config.yaml` cannot load has no reply and no page state"
    location: "project-documents/user/slices/380-slice.browser-door.md:155-157"
  - id: F007
    severity: concern
    category: error-handling
    summary: "The page has no request timeout, and a sign-in POST that fails without a reply has no state"
    location: "project-documents/user/slices/380-slice.browser-door.md:364-373"
  - id: F008
    severity: concern
    category: error-handling
    summary: "The page's four-thread limiter has no stated behaviour when full, and no timeout"
    location: "project-documents/user/slices/380-slice.browser-door.md:183"
  - id: F009
    severity: concern
    category: architecture
    summary: "The own-page check compares `Origin` with `Host`, not with the address the architecture requires"
    location: "project-documents/user/slices/380-slice.browser-door.md:174"
    conflictsWith: "project-documents/user/architecture/380-arch.hub-view.md"
  - id: F010
    severity: concern
    category: packaging
    summary: "The packaging and ignore changes D13 relies on are missing from scope, and the claim that the output is git-ignored is false"
    location: ".gitignore"
  - id: F011
    severity: concern
    category: build
    summary: "The `page` and `publish` CI jobs cannot run as specified"
    location: "project-documents/user/slices/380-slice.browser-door.md:385-386"
  - id: F012
    severity: concern
    category: testing
    summary: "The success criterion that the installed wheel serves the page has no test or CI step"
    location: "project-documents/user/slices/380-slice.browser-door.md:424"
  - id: F013
    severity: concern
    category: documentation
    summary: "Verification walkthrough steps 2 and 6 cannot run as written"
    location: "project-documents/user/slices/380-slice.browser-door.md:462"
  - id: F014
    severity: concern
    category: documentation
    summary: "The walkthrough's hub-host row contradicts the API contract and the code"
    location: "project-documents/user/slices/380-slice.browser-door.md:547"
  - id: F015
    severity: concern
    category: architecture
    summary: "`list sessions` has no result type, renderer or registration, and the CLI would crash on its reply"
    location: "src/amoeba/operations/served.py:257"
  - id: F016
    severity: concern
    category: error-handling
    summary: "Going back a version leaves a machine's config that its old code refuses, and no step undoes it"
    location: "project-documents/user/slices/380-slice.browser-door.md:548"
  - id: F017
    severity: concern
    category: proportionality
    summary: "Proportionality: several parts are heavier than the slice needs"
    location: "project-documents/user/slices/380-slice.browser-door.md:251"
  - id: F018
    severity: note
    category: design
    summary: "\"Keep no result\" names no mechanism; the existing one is the `keeps_result` step flag"
    location: "project-documents/user/slices/380-slice.browser-door.md:215"
  - id: F019
    severity: note
    category: design
    summary: "A `mode=rw` reader writes when it closes last"
    location: "project-documents/user/slices/380-slice.browser-door.md:181"
  - id: F020
    severity: note
    category: design
    summary: "Encodings and the page-build hash's timing are not specified"
    location: "project-documents/user/slices/380-slice.browser-door.md:144"
  - id: F021
    severity: note
    category: testing
    summary: "Test Cases omit decided behaviours that developers and operators hit"
    location: "project-documents/user/slices/380-slice.browser-door.md:489"
  - id: F022
    severity: note
    category: error-handling
    summary: "`list sessions` against an older hub gets a malformed rejection, not an upgrade message"
    location: "project-documents/user/slices/380-slice.browser-door.md:208"
  - id: F023
    severity: note
    category: design
    summary: "The loopback app's route mounting and its port-in-use failure are not specified"
    location: "project-documents/user/slices/380-slice.browser-door.md:103"
  - id: F024
    severity: note
    category: process
    summary: "The Safari check is a manual step the agent cannot run"
    location: "project-documents/user/slices/380-slice.browser-door.md:514"
  - id: F025
    severity: note
    category: design
    summary: "No minimum Node or pnpm version is stated"
    location: "project-documents/user/slices/380-slice.browser-door.md:86"
  - id: F026
    severity: note
    category: design
    summary: "D10's fingerprint formatter should sit beside the existing one"
    location: "project-documents/user/slices/380-slice.browser-door.md:227"
---

# Review: slice — slice 380

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The adoption load does not clear the sign-in and code tables the design says it clears

D8 (`project-documents/user/slices/380-slice.browser-door.md:217`) says the adoption load deletes codes and sign-ins from the laptop's copy because both are `HUB_EMPTIED`. The load does not use that kind. `hub/adoption_load.py:124-125` runs `DELETE_COPY_RUNTIME`, which is built from `COPY_RUNTIME_TABLES = ("sessions", "machine_runs", "call_results")`. `HUB_EMPTIED` feeds only `EMPTIED_TABLES`, which `hub empty` uses. As written, a laptop's loopback sign-ins and unspent codes survive onto the hub, and the test at line 496 fails. Fix: add `view_codes` and `view_sign_ins` to `COPY_RUNTIME_TABLES` and say so in D8.

### [CONCERN] Existing tests pin counts and lists this design changes, and the design does not account for them

Each of these fails once the design's changes land, and none is named in Technical Scope, D6–D9 or the test lists:
- `tests/store/test_store_tables.py:55` asserts `len(STORE_TABLES) == 23`. Lines 60–64 assert the emptied non-record set is exactly `sessions`, `call_results`, `adoption`. Migration 019 and D8 add two tables.
- `tests/test_contract_docs.py:125` asserts 23 tables in the store contract.
- `tests/wire/test_protocol.py:81` asserts `len(RefusalCode) == 11`. D3's refusal table adds three codes (lines 309–311).
- `tests/wire/test_protocol.py:132` asserts `len(STEP_CALLS) == 19`. D8 adds `view_code` and `view_sign_out_all`. Lines 130–135 also require every `keeps_result` step to be in `WRITING_STEPS`, so the new steps must be `keeps_result=False`.
- `tests/operations/test_list_view.py:300-305` asserts `SUBJECT_ALIASES` is exactly four pairs. D7 adds `session`.

Fix: list these test updates in Technical Scope so the task breakdown includes them.

### [CONCERN] The loopback page's reads have no named opener, and the existing local opener writes and acts as `local`

The design says the loopback server uses "the local store's openers" (line 103), and D4 and D5 say page reads use `Store.open_for_reading` with no acting machine (lines 179, 188). The only local opener, `open_state_store`, calls `act_as_local` (`local_store.py:118`), which makes `local` the acting machine. It then calls `give_old_rows_the_machine` (line 119), which writes when rows lack a machine, and `name_members` (line 121). A loopback page read through it therefore has an acting machine, which breaks D5's owner path. `read_machines` would also mark `local` as `calling`, which line 190 says never happens. The design needs a read-only local opener that applies the same guards (`refuse_joined_or_hub_home`, `_refuse_set_aside_without_store`, `refuse_old_store`) without `act_as_local` or the writes, and it should name that function.

### [CONCERN] The store-opener test does not cover `Store.open_for_reading`

D4 (line 179) says "the test that enforces this for `Store.open` covers it too." The test matches a call only when `node.func.attr == "open"` (line 25). `Store.open_for_reading(...)` has the attribute `open_for_reading`, so a new caller in `hub/view_*` or `cli/` passes the test. Fix: match `open_for_reading` as well and add a case for it.

### [CONCERN] "A missing acting machine means the owner" is a silent fallback in a shared reader

D5 has `read_machines` treat a missing acting machine as the owner. Today that case is an error: `acting_machine_name` raises through `Transaction.acting`, whose docstring says "there is no default" (`src/amoeba/store/store.py:78-89`, `store/machines.py:61-68`). Any caller that loses its machine context would then get owner-scope data with no error. AGENTS.md forbids silent fallbacks, and the architecture wants the owner path "made in one place" (`380-arch.hub-view.md:192`). Fix: pass an explicit caller value (for example, `ActingMachine | Owner`) so nothing reaches the owner path by omission.

### [CONCERN] A sign-in that fails because `config.yaml` cannot load has no reply and no page state

D2 says every refused code gets `sign_in_refused` (line 157), and the page says "the link was already used or has ended" for that reply (line 368). A config that cannot load is not a bad code. The existing door returns `hub_error` with the key's name for config failures (`src/amoeba/hub/calls.py:192-196`), and Test Case line 494 expects "signing in fails naming the key." The design does not say which reply `/view/sign-in` gives in this case or which page state it reaches. If it arrives as `sign_in_refused`, the PM is told to rerun `amoeba view` for a code that was never spent, and the real cause does not show. Fix: define the `hub_error` reply for this case and its page text.

### [CONCERN] The page has no request timeout, and a sign-in POST that fails without a reply has no state

The table covers "the hub does not answer" (line 370) with no time limit, so a hung read never reaches "cannot reach the hub since…". The "Signing in" row (366) ends at "the first read," which never comes if the POST fails. A dropped connection after the code is spent is neither a refusal nor a read failure, and the table has no row for it. Both are I/O failure modes the rules require to be named with a handling strategy. Fix: give the page's request timeout a value, and say what a sign-in POST with no reply shows (rerun `amoeba view`, since the code is spent and expires).

### [CONCERN] The page's four-thread limiter has no stated behaviour when full, and no timeout

D4 caps page reads at four threads and adds "Four is also the most the page can take from the hub's one process." Neither the full-limiter behaviour nor the basis for "one process" is given. `hub/app.py:95` runs calls with no limiter, so they use anyio's default; no code sets a total. The four-thread cap is the page's own. When a fifth read arrives, the design does not say whether it queues, fails or times out. An unbounded queue is a limit with no stated outcome, which the rules forbid. The load case (line 423) drives ten pages at two reads a second, so this path is exercised. Fix: state the wait bound, the reply on expiry, and the basis for the number.

### [CONCERN] The own-page check compares `Origin` with `Host`, not with the address the architecture requires

The architecture says the hub "refuses a writing request whose `Origin` is not its own address" (`380-arch.hub-view.md:111`). D3 (line 174) compares `Origin` with the scheme and `Host` the request was sent to, and says it does not use `hub.yaml`'s address. The rebound-name argument holds, since a rebound name gets no cookie, but the design contradicts the architecture's named rule and the architecture's changes table does not record it. Fix: record the change in the architecture, or compare with the address and treat the `join --address` case as a refusal.

### [CONCERN] The packaging and ignore changes D13 relies on are missing from scope, and the claim that the output is git-ignored is false

Line 256 says the page output "is git-ignored and listed in Hatch's `artifacts` for both the wheel and the source archive." Neither holds today. `.gitignore` has no entry for `src/amoeba/hub/page/` or `page/node_modules/`; its build entries are only `build/`, `dist/` and `lib/`. `pyproject.toml:26-38` sets `artifacts` for the wheel target only, with no sdist target and no `hatch_build` hook. `pyproject.toml:72` (`--ignore=tests/live`) also needs `tests/browser` (D15, line 270), and `tests/test_ci_gates_load.py:71` pins that list. None of these files appear in Technical Scope (lines 62–71). Fix: add the ignore entries, the sdist and hook configuration, and the `addopts` change to Technical Scope and the task list.

### [CONCERN] The `page` and `publish` CI jobs cannot run as specified

Line 385 lists the `page` job as frozen install, lint, typecheck, Vitest, `pnpm build`, `uv build`, `tests/browser`. The existing workflow sets up only uv and Python 3.13 (`.github/workflows/ci.yml:13-40`). The design names no Node or pnpm setup, no pnpm version source, no `uv sync --dev` for `tests/browser`, and no `playwright install chromium`. Its browser context must also ignore the hub's self-signed certificate, which the design never mentions. `publish` (line 386) runs `pnpm build` before `uv build` in `ci.yml:45-55`, which has no Node step either. Fix: name the setup steps in the CI section and the browser context's HTTPS handling.

### [CONCERN] The success criterion that the installed wheel serves the page has no test or CI step

Line 424 requires that the wheel from `uv build`, installed in a clean environment with no Node on its path, serves the page. The page job runs `tests/browser` through `two_machine_hub`, which starts `amoeba hub serve` as a subprocess from the checkout's environment (`tests/hub_fixture.py:242-251`). That environment is editable, so the page comes from the source tree. `tests/test_wheel_contents.py:40-46` checks only zip names and the entry point. The only check of the installed wheel is manual walkthrough step 10 (line 485). Fix: add a CI step that installs the built wheel into a fresh environment and runs the browser test against it.

### [CONCERN] Verification walkthrough steps 2 and 6 cannot run as written

Step 6 says to start a hub "as `docs/hub-setup.md` describes without Docker." That document describes only the Docker path (its description at line 6, and the `docker compose` steps). `hub init` writes `~/amoeba-hub` through `hub_directory()`, which `AMOEBA_HOME` does not move (`src/amoeba/config/home.py:315-318`). So step 6 is not in a throwaway home, contrary to line 436, and step 11 (line 487) does not remove `~/amoeba-hub`. Step 2 (line 449) runs `pnpm build` in the shell where step 1 left `pnpm dev:fixtures` running in the foreground, so it needs a second terminal in `page/` with dependencies installed. Fix: write the no-Docker procedure, or describe the hub's config home through `AMOEBA_HOME`, and add `~/amoeba-hub` to cleanup.

### [CONCERN] The walkthrough's hub-host row contradicts the API contract and the code

Line 547 says `amoeba view` on the hub's host "serves that machine's own empty store, and says so." Line 285 says that case fails with `HubHomeError`, and the code does that: `refuse_hub_home` raises when `hub.yaml` exists (`src/amoeba/operations/local_store.py:42-50`). The operator cannot tell which is right, and the walkthrough's "No dead end found" (line 550) is wrong. Fix: keep the `HubHomeError` behaviour and correct line 547.

### [CONCERN] `list sessions` has no result type, renderer or registration, and the CLI would crash on its reply

D7 and line 319 give the document's fields but not the result type. `_LIST_VIEWS` (`served.py:257-263`) maps each `ListSubject` to a view that the CLI's `result_from_document` uses. `_list_result` indexes it directly (`served.py:272`), so a `sessions` subject with no entry raises `KeyError`. `cli/render/dispatch.py` has one `case` per result type (line 101) and none for sessions. The CLI's text output is also unspecified, though walkthrough step 7 compares `amoeba list sessions` with the page. Fix: name the result model (for example `SessionsView` in `operations/list_sessions.py`), its `_LIST_VIEWS` entry, the dispatch case and the text format.

### [CONCERN] Going back a version leaves a machine's config that its old code refuses, and no step undoes it

The Undo row says the migration "changes nothing else." But `amoeba init` adds `view_sign_in_hours` to every machine's `config.yaml` (line 222), and `UserConfig` forbids unknown keys (`src/amoeba/config/user_config.py:79`). An older `amoeba` on that machine rejects its own config, so every config-reading command fails. `docs/hub-setup.md:208-209` covers this for the hub's `config.yaml` ("delete that line"), not for a machine with no hub, and the design adds no line for it. A state only a person editing files can end is a finding. Fix: correct the Undo row and state the line to delete for a machine with no hub.

### [CONCERN] Proportionality: several parts are heavier than the slice needs

Cut or shrink, in order of weight:
- D12's raw-colour lint rule (line 251). No rule is named, no success criterion checks it, and "defined once" is met by one tokens file and review. Keep one Vitest check or drop it.
- "File sizes" in Special Considerations (line 557) restates the ~300-line rule from AGENTS.md.
- D4's sizes from the SQLite experiment (line 181). Keep the conclusion that `mode=rw` with `query_only` folds the WAL in, and drop the sizes.
- D10's Chrome run (line 229). It is evidence, not design. One line is enough.

### [NOTE] "Keep no result" names no mechanism; the existing one is the `keeps_result` step flag

`keeps_result` already exists on the step model (`src/amoeba/operations/steps/model_base.py:33`), and `session_tick` and `session_end` use `writes=True, keeps_result=False` (`models_session.py:108-120`). Name that flag for the two view steps. They must stay out of `WRITING_STEPS`, which is pinned to the `keeps_result` rows (`tests/wire/test_protocol.py:130-135`).

### [NOTE] A `mode=rw` reader writes when it closes last

With `query_only`, the reader that closes last still runs the WAL checkpoint, which writes the database file. "A connection that cannot write" (line 106) holds for requests, not for close. Say so, and keep the no-leftover-WAL test (line 503).

### [NOTE] Encodings and the page-build hash's timing are not specified

The code is "32 random bytes" in `#code=...` (line 144), but the text encoding (base64url or hex), what the hub hashes, and the cookie value's encoding (line 164) are not given. The printed link, the page's Zod schema and the hub must agree on them. For `Amoeba-Page-Build` (line 265), say when the hash is computed (at start or per reply) and what `/view/call/` returns when no page is built (line 258).

### [NOTE] Test Cases omit decided behaviours that developers and operators hit

No line covers `/view/` answering 503 in a checkout with no built page (line 258), which a `uv sync`-only developer sees. Nor does one cover a `POST` with no `Origin` (line 311), or the "no machines or no sessions" states (line 369). Each is one line.

### [NOTE] `list sessions` against an older hub gets a malformed rejection, not an upgrade message

Only `view_code` gets the "hub is older" message (line 285). An older hub answers an unknown subject with a `MALFORMED` list result (`src/amoeba/operations/list_view.py:162-163`). That is explicit, so this is a message gap, not a silent failure. Say how the CLI reports it.

### [NOTE] The loopback app's route mounting and its port-in-use failure are not specified

`create_app` takes the call, upload and join handlers (`src/amoeba/hub/app.py:69-75`). The loopback app mounts only `/view/`, so the routes need splitting or a second builder. `--port N` on a busy port (line 282) has no stated error.

### [NOTE] The Safari check is a manual step the agent cannot run

The first task opens the fixture in Safari and accepts the warning (lines 514 and 229). The agent has no Safari. Say that the agent records the Safari result as unverified and does not block the slice, with `docs/hub-setup.md` as the fallback.

### [NOTE] No minimum Node or pnpm version is stated

Line 86 requires Node and pnpm on a build machine with no version. Name the Node floor, and the pnpm version source (`packageManager`), that the page job uses.

### [NOTE] D10's fingerprint formatter should sit beside the existing one

`src/amoeba/wire/fingerprint.py:9-10` already produces the SHA-256 as lower-case hex, and `wire/join_code.py:93` uses it. The upper-case, colon-joined form is a second formatter. Put it in `wire/fingerprint.py` beside `fingerprint()`, so that view and join do not each format the value.

### Run Digest

- Response length: 35332 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 8948353 / 8585135 / 363130 / 198777 / not computed
- Duration: 892.8 s
- Cost: $1.13 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 26
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 26
- Finding-shaped matches — surviving validation: 26
