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
reviewedSha: 38597a2a1474d3604029982815ce8077e499962e
reviewedBlob: 0771a285434a3974923482328ca896498f712c4c
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 65
injected:
  - key: input
    path: "project-documents/user/tasks/380-tasks.browser-door.md"
    chars: 41233
    sha256: 75908dc43c5db8cac35ec71a877c9cd657bd0b204e41518c2fda879fc9d2558d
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
  - "src/amoeba/operations/steps/models.py"
  - "src/amoeba/operations/steps/dispatch.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/store/migrations.py"
  - "tests/store/schema_17.py"
  - "tests/hub/test_schema_17_start.py"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/hub/store_open.py"
  - "src/amoeba/operations/local_store.py"
  - "src/amoeba/store/store.py"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/operations/status_models.py"
  - "src/amoeba/operations/status_sessions.py"
  - "src/amoeba/store/sessions.py"
  - "tests/test_store_opened_only_by_openers.py"
  - "src/amoeba/hub/adoption_load.py"
  - "tests/load/test_door_steps_load.py"
  - "src/amoeba/store/machines.py"
  - "tests/test_import_boundaries.py"
  - "project-documents/ai-project-guide/tool-guides/manta-templates/knowledge.md"
  - "docs/hub-setup.md"
  - "scripts/update_live.py"
searches:
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep create_app\\(|WRITING_STEPS|\\.acting\\( in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/operations/steps/*.py in ."
  - "grep EXPECTED_SCHEMA_VERSION|def read_schema_version|pre-migration in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep len\\(|== 1[0-9]|== 2[0-9]|== 11|== 19|== 23|TABLES|STEP_CALLS|RefusalCode|SERVED_OPERATIONS in /Users/manta/source/repos/manta/amoeba/tests/wire/test_protocol.py"
  - "list_files tests/store/schema_*.py in ."
  - "list_files tests/hub/test_schema_1*_start.py in ."
  - "grep class |def |no read-only|read-only|_acting_machine|act_as|query_only|mode= in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "grep class ActingMachine|class ActingOwner|LOCAL_MACHINE_NAME|def get_member|def programs_of|def live_sessions|def read|_acting|Transaction\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class ServedEdges|class ServedResult|ServedResult =|ListOutcome|OperationResult|StatusResult \\| in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def run_list|def gather_list|list_view\\(|def machines_view|store\\.read\\(\\)|acting in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep def run_list|def gather_list|def run_status|list_view|load_config in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/served_runners.py"
  - "grep def _check_without_store|ConfigError|def load_config|needs_config|class CheckedCall|refusal in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/calls.py"
  - "grep _session_cells|SESSION_HEADERS|def render_sessions|def _session in /Users/manta/source/repos/manta/amoeba"
  - "grep Transaction\\(|_acting_machine\\b|acting_machine= in /Users/manta/source/repos/manta/amoeba"
  - "grep == 23|== 25|== 19|== 21|== 11|== 14|len\\(|TABLES|HUB_EMPTIED|EMPTIED|aliases|SUBJECT_ALIASES|session in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files tests/**/{test_store_tables,test_contract_docs,test_schema,test_schema_holds_no_mirrored_state,test_list_view,test_door_steps_load,test_ci_gates_load,test_wheel_contents,test_init_command,test_hub_init,test_update_live,test_user_config,user_configs,call_support,in_process_hub,process_containment,hub\u2026 in ."
  - "grep TOP_LEVEL_KEYS|said_keep_days|def two_machine_hub|def contained_popen|def test_fifty_ticking|MAX_TICK_SECONDS|MAX_GAP_SECONDS|def _step_documents|assert len\\(bodies\\)|def test_|addopts|ignore=|name: Tests|tests/live|tests/load in /Users/manta/source/repos/manta/amoeba"
  - "grep said_keep_days in /Users/manta/source/repos/manta/amoeba"
  - "grep def register_join|register_join\\(|def create_app|create_app|CALL_ORDER|EXIT_|def add_missing_keys|def fill_missing_keys|def restore|\\\"restore\\\"|artifacts|hatch|\\[tool\\.hatch|page|node_modules|^/?dist|^lib|Go back a version|def handle_hub_empty|def empty in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/hub/test_adopt.py,tests/hub/test_hub_empty.py,tests/cli/test_list_cli.py,tests/operations/test_served.py,tests/test_import_boundaries.py,tests/test_wheel_contents.py,tests/answering/test_wheel_contents.py,.claude/skills/release/SKILL.md,src/amoeba/hub/hub.yaml.example,tests/hub/test_door_step\u2026 in ."
  - "grep serving on|\\\"invite\\\"|\\\"--id\\\"|\\\"empty\\\"|\\\"serve\\\"|amoeba-mcp|^bind:|^address:|^backup_dir:|description=|machines in /Users/manta/source/repos/manta/amoeba"
  - "grep def refuse\\b|def for_exception|class Refuser|def steps_for|def acting_machine_name|def acting_machine_id|def acting_machine_name|def _acting|class ActingMachine|def act_as_local|def give_old_rows in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep keeps_result|WRITING_STEPS|writes=|\\bwrites\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION[: ]*(=|:)|add_route|Route\\(|\\\"/call|/join|/adopt|/view in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\.acting\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/calls.py"
  - "grep _session_cells|SESSION_HEADERS|read_machines\\(|machines_view\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files project-documents/ai-project-guide/**/{react.md,typescript.md,guide.tailwindcss.v4.md,guide.themes.v4.md,knowledge.md,eslint.config.mjs,required-rules.mjs} in ."
  - "list_files {page/**,tests/browser/**,hatch_build.py,project-documents/user/architecture/380-slices.hub-view.md,project-documents/user/architecture/*.md} in ."
  - "grep extra=|extra ==|forbid|unknown key|TOP_LEVEL_KEYS|def _unknown in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "list_files **/radixColors.css in /Users/manta/source/repos/manta"
  - "grep class HubUnreachableError|class HubCertificateError|class HubHomeError|uvicorn|\\\"build\\\"|uv build|hatch in /Users/manta/source/repos/manta/amoeba"
  - "grep stale_seconds|def _stale|session_stale in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status.py"
  - "grep hexdigest\\(\\)|token_bytes|token_urlsafe|secrets\\.|def token_hash|def hash_|def new_token|def make_token|def _token in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep TOKEN_BYTES|def .*token|def _new|token_urlsafe in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {src/amoeba/cli/render/commands.py,src/amoeba/cli/render/dispatch.py,docs/mcp-server.md,docs/cli-contract.md,docs/config-contract.md,docs/store-contract.md,README.md,tests/cli/test_list_cli.py,tests/hub/call_support.py,tests/hub/test_door_steps.py,tests/hub_version_support.py,tests/process_containme\u2026 in ."
  - "grep getpass|isatty|stdin|--code|CODE_OPTION|def read_code|input\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/join_input.py"
sectionsInDocument: 16
sectionsCovered: 16
effort: xhigh
turns: 66
promptTokens: 5306464
cachedTokens: 4980247
cacheWriteTokens: 326163
completionTokens: 175168
durationSeconds: 733.6
costUsd: 0.87458
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: concern
    category: error-handling
    summary: "Page reads have no defined reply for a broken config"
    location: "src/amoeba/operations/served_runners.py:163-176"
  - id: F002
    severity: concern
    category: coverage
    summary: "No test that a page read runs while `CALL_ORDER` is held"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:163-166"
  - id: F003
    severity: concern
    category: coverage
    summary: "The page's sessions document is never compared with `amoeba list sessions`"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:190"
  - id: F004
    severity: concern
    category: test-validity
    summary: "The joined-machine config case checks the wrong config"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:274"
  - id: F005
    severity: concern
    category: dry
    summary: "Two helpers repeat existing code, and the code's encoding is unstated"
    location: "src/amoeba/store/machines.py:187-190"
  - id: F006
    severity: concern
    category: dry
    summary: "`list_sessions` would repeat the status session mapping"
    location: "src/amoeba/operations/status_sessions.py:40-51"
  - id: F007
    severity: concern
    category: test-validity
    summary: "The `data_version` check cannot show that nothing was written"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:165"
  - id: F008
    severity: concern
    category: proportionality
    summary: "Section 7 is too large for one commit"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:209-257"
  - id: F009
    severity: concern
    category: feasibility
    summary: "The browser observations have no stated method"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:85-88"
  - id: F010
    severity: concern
    category: feasibility
    summary: "Walkthrough step 6 cannot run non-interactively"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:383-386"
  - id: F011
    severity: concern
    category: state-exit
    summary: "Going back a version needs a hand edit"
    location: "docs/hub-setup.md:208-209"
  - id: F012
    severity: concern
    category: ci
    summary: "The load test's CI gate is left implicit"
    location: ".github/workflows/ci.yml:39"
  - id: F013
    severity: note
    category: signature
    summary: "`list_sessions`' signature omits the clock"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:176"
  - id: F014
    severity: note
    category: fact
    summary: "The opener-scan description is loose"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:59"
  - id: F015
    severity: note
    category: fact
    summary: "The import-boundary description overstates what is followed"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:58"
  - id: F016
    severity: note
    category: operator
    summary: "The missing-key message does not say how to fix it"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:136"
  - id: F017
    severity: note
    category: error-handling
    summary: "A malformed sign-in body has no stated refusal"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:224"
  - id: F018
    severity: note
    category: docs
    summary: "Some operator way-ons are missing from the docs task"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:375"
  - id: F019
    severity: note
    category: traceability
    summary: "The final step defers coverage gaps to the end"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:390"
  - id: F020
    severity: note
    category: completability
    summary: "The manta-templates paths have no root"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:296-299"
  - id: F021
    severity: note
    category: completability
    summary: "The build hook is named but not registered"
    location: "project-documents/user/tasks/380-tasks.browser-door.md:327-328"
  - id: F022
    severity: pass
    category: verification
    summary: "The code facts the task file states match the code"
    location: "src/amoeba/wire/protocol.py:63-83"
---

# Review: tasks — slice 380

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Page reads have no defined reply for a broken config

`run_list` calls `edges.load_config()` on every `list` (line 171), so every page read needs a loadable config. On the call path, `_check_without_store` turns a config failure into `hub_error` (`src/amoeba/hub/calls.py:193-196`), and `_serve` turns any other exception into a refusal (`hub/calls.py:363-364`). Task 7.5 (line 228) says only "a store error is `hub_error`", so a config failure during a page read has no defined reply. Line 227-229 also leaves open whether the cookie check and the read share one connection, while the design says each page read opens one (design line 186). Fix: 7.5 maps every operation error to `hub_error`, as calls do. 7.8 gains a test: break the config after sign-in, and a page read is `hub_error` naming the key; fix it, and the lists return.

### [CONCERN] No test that a page read runs while `CALL_ORDER` is held

Design line 441 requires "a page read completes while another connection holds the write lock and `CALL_ORDER` is taken." Task 4.5 (line 163) tests only `BEGIN IMMEDIATE`. Task 7.8 (line 244) tests a wrong code waiting on `CALL_ORDER`, which is the opposite path. The design's point for the read connection is that it "waits behind no call" (design line 54), so this gap is central. Fix: add a 7.8 test that holds `CALL_ORDER` on a thread and checks both reads answer within a bound.

### [CONCERN] The page's sessions document is never compared with `amoeba list sessions`

The success criterion (design line 435) says `amoeba list sessions` gives the document the page gets. Line 190 compares the CLI with the in-process read, which is not the page's reply. Tasks 7.8 and 9.5 check the page against the Python models, and walkthrough step 7 (design line 507; 14.1) compares "the same row" by eye. Fix: one test on `two_machine_hub` that compares the `/view/call/list` `sessions` reply with the CLI's `--json` output, and the same for `machines`.

### [CONCERN] The joined-machine config case checks the wrong config

The design's test case (design line 528) says "on a hub and on a machine with no hub". Task 8.3 says "on a joined machine". On a joined machine, `view_code` runs on the hub, and the hub loads its own config (`src/amoeba/hub/calls.py:193-196`). The machine's own config is not the one that applies (`src/amoeba/cli/commands.py:249-251`). As written, the joined case either passes for the wrong reason or requires `amoeba view` to read a local config the design never asks for. The hub's case is not covered: 7.8 line 245 covers a config that breaks after the code is printed. Fix: test a hub config without the key (the joined command exits 3 naming it, with no link), and keep the no-hub case.

### [CONCERN] Two helpers repeat existing code, and the code's encoding is unstated

Task 2.3 (line 116) adds `hash_secret` (SHA-256 hex) and a maker of 32 random bytes. `hash_token` (`store/machines.py:187-190`) is already SHA-256 hex, and `hub/join_exchange.py:151` already makes `secrets.token_urlsafe(TOKEN_BYTES)`, with `TOKEN_BYTES` 32 (line 60). The task also doesn't say the code is URL-safe. The code travels in a URL fragment (design line 146), and raw bytes would not survive the link. Fix: reuse `hash_token` and `token_urlsafe(TOKEN_BYTES)`, as design line 166 ("as a machine's token") already implies.

### [CONCERN] `list_sessions` would repeat the status session mapping

Task 5.1 (lines 174-176) builds `SessionRow` from `live_sessions` rows. `status` already does that in `_entry`, including the `behind` rule. The existing design review asks for the same reuse (`project-documents/user/reviews/380-review.slice.browser-door.md:293`), but the task doesn't carry it. Fix: make `_entry` public and have `status` and `list_sessions` both call it.

### [CONCERN] The `data_version` check cannot show that nothing was written

`PRAGMA data_version` is a per-connection counter, not a property of the file, so a new connection's value says nothing about an earlier write. The write the test must rule out is `name_by_id`'s (`src/amoeba/operations/name_by_id.py:40-46`), which takes the write lock for an unnamed member. Fix: compare the rows and the file's bytes before and after, and assert that the write path is not entered (for example, by counting calls to `write()` on a wrapper).

### [CONCERN] Section 7 is too large for one commit

Section 7 has eight subtasks, about fifteen test bullets, effort 5, and one commit (line 257). Split it into 7A (7.1 to 7.4 with their sign-in tests) and 7B (7.5 to 7.7 with the page-call and route tests), partitioning 7.8 by the same cut. Each part then commits at a tested point. The sign-in can be tested in process before the page calls and mounting exist.

### [CONCERN] The browser observations have no stated method

Task 1.2 asks for the warning text, whether the fingerprint can be read, and whether there is a way past the warning, in Safari on a Mac, Safari in an iPad simulator, and Chrome on a Mac. The agent has shell and file tools only. It can take screenshots (`xcrun simctl io ... screenshot`, `screencapture`) and read the images, but nothing in the plan clicks through a warning. Walkthrough 14.1 (lines 383-386) has the same problem: step 1 edits a colour and watches the page, and step 6 accepts a certificate. Fix: say how each observation is made, with "not observed" recorded for any step that cannot be done, and name which browser steps the Playwright tests of 11.2 and 11.3 cover.

### [CONCERN] Walkthrough step 6 cannot run non-interactively

The design's step 6 (design lines 492-493) runs `hub invite alpha`, then `amoeba join ... --id alpha` with no `--code`. Without `--code`, `join` needs a terminal and exits 2 otherwise (`src/amoeba/cli/join_input.py:70-71`). The walkthrough never carries the code from `invite`'s output to `join`. Task 14.1 says "run them as written, with one change", and that change concerns the build directory. Fix: take the code from `invite`'s output (confirm it prints the code there) and pass `--code`, and record the change in the design.

### [CONCERN] Going back a version needs a hand edit

After an upgrade, the older release refuses the new key (`src/amoeba/config/user_config.py:65,79`, `extra="forbid"`). The existing text says the older hub "does not start and names the key: delete that line" (`hub-setup.md:208-209`), and task 13.1 (line 375) keeps it. The amoeba design rule that every state has an exit "with nobody editing files" is not met. Options: have the hub's restore put `config.yaml` back, as `scripts/update_live.py restore` already does (`scripts/update_live.py:399-411`), or record in the design why a hand edit is accepted.

### [CONCERN] The load test's CI gate is left implicit

Task 12.1 adds a test under `tests/load/` and names no CI step. The gate is the bare `Tests` step (`ci.yml:39`), which runs `tests/load` because `addopts` ignores only `tests/live` (`pyproject.toml:72`). `tests/test_ci_gates_load.py:65-71` pins that. The gate is real, but the task never names it. Fix: add one line to 12.1 naming the `Tests` step and the gate test, and check that 11.1 keeps that test passing.

### [NOTE] `list_sessions`' signature omits the clock

`live_sessions` takes `now` and `stale_seconds` (`src/amoeba/store/sessions.py:93-95`). `status` passes `clock()` and `config.session_stale_seconds` (`src/amoeba/operations/status.py:240-243`). The signature `list_sessions(store, config, hub_door_version)` has no clock. Add one, as `list_view` does.

### [NOTE] The opener-scan description is loose

`tests/test_store_opened_only_by_openers.py:21-29` matches an attribute `open` on the name `Store`, not any `.open` call. Task 4.1 (line 147) should say the matcher also covers `Store.open_for_reading`.

### [NOTE] The import-boundary description overstates what is followed

`tests/test_import_boundaries.py:49-63` checks `cli` and `wiring*` by direct import only. Transitive following exists only for `amoeba.client` (lines 171-177) and the client-part modules (lines 293-297). The conclusion still holds for `operations/local_store.py`, which imports `amoeba.client.client_file`, so the transitive test catches it.

### [NOTE] The missing-key message does not say how to fix it

The design's operator table says the way on is `amoeba init` (design line 587). Task 3.3 tests that the key is named, not that the message says how to add it. A one-sentence message would close this.

### [NOTE] A malformed sign-in body has no stated refusal

Task 7.4 orders the body check but does not say which refusal a missing `code`, a non-JSON body, or an over-length body gets. D2 says every refused code is `sign_in_refused`. This is not normal use, so it is a note; one line would settle it.

### [NOTE] Some operator way-ons are missing from the docs task

The design's operator table gives a lost laptop (`--sign-out-all` from any joined machine, then `amoeba hub rm`), a browser that cannot open over `ssh`, and a link opened late or twice (design lines 589-592). Task 13.1 covers the restore and the fingerprint, but not the lost laptop or the late link.

### [NOTE] The final step defers coverage gaps to the end

Task 14.2 says to add any missing design test "in its file if one is missing". That is how the gaps above would surface after implementation. Map each design test case and criterion to a task now, as this review did, so 14.2 only checks the mapping.

### [NOTE] The manta-templates paths have no root

`radixColors.css`, `semanticColors.css`, `utils/cn.ts` and `components/ui/card.tsx` are in a sibling checkout, `../manta-templates` (copies also exist under `manta-templates-pro` and `templates/`), not in this repo. Name the path.

### [NOTE] The build hook is named but not registered

`pyproject.toml` has the wheel target and its `artifacts` (lines 26-30). A custom hook also needs a `[tool.hatch.build.hooks.custom]` table pointing at `hatch_build.py`, and a hook class. Task 10.1 names the file only.

### [PASS] The code facts the task file states match the code

Verified: 19 step calls (`wire/protocol.py:63-83`), 11 refusal codes (`:173-190`), 23 store tables (`store/adoption.py:39-63`), 23 `.acting(` sites, `hub/calls.py` at 412 lines with the sweeps at 328-330, `create_app` called only from `cli/hub_commands.py:166` and `tests/hub/in_process_hub.py:99`, `DOOR_VERSION` 7 (`wire/times.py:13`), `UPGRADE_COMMAND`, the "serving on" line (`hub/serve.py:81`), the `hub.yaml.example` keys the walkthrough edits, `register_join`, the exit codes, `contained_popen`, `two_machine_hub`, the existing routes (`hub/app.py:121-123`), and the test files and helpers the pins name. All 24 design test cases map to tasks.

### Run Digest

- Response length: 25496 chars
- Response is newline-free: no
- Tool calls made: 65
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 66
- Tokens — prompt / cached / cache write / completion / reasoning: 5306464 / 4980247 / 326163 / 175168 / not computed
- Duration: 733.6 s
- Cost: $0.87 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 22
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 22
- Finding-shaped matches — surviving validation: 22
