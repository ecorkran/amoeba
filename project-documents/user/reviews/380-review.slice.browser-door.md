---
docType: review
layer: project
reviewType: slice
slice: browser-door
targetKind: slice
rulesSource: project
conventionsSource: AGENTS.md
projectRules: []
project: amoeba
verdict: PASS
verdictSource: stated
sourceDocument: project-documents/user/slices/380-slice.browser-door.md
aiModel: claude-opus-5-5
aiProfile: sdk
status: complete
dateCreated: 20261218
dateUpdated: 20261218
reviewedSha: 670b2011eb047e8563965627fefb7ffbc492f50e
reviewedBlob: 265e327435e3543ba4ad45ee0ca8ea7d73584fa3
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 89
injected:
  - key: input
    path: "project-documents/user/slices/380-slice.browser-door.md"
    chars: 42791
    sha256: 127fe50a809ae373419474f7db58c300320f21f60dbbde154df447a85f3c973b
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 34579
    sha256: 93f1afa2e065f3769a6d7f948a94c81050b56d2732b48833cd1ac51ab3930deb
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/store/store.py"
  - "src/amoeba/operations/local_store.py"
  - "src/amoeba/hub/store_open.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/operations/steps/models.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/store/sessions.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/operations/status_models.py"
  - "src/amoeba/store/adoption.py"
  - "tests/test_store_opened_only_by_openers.py"
  - "tests/test_wheel_contents.py"
  - "tests/answering/test_wheel_contents.py"
  - "tests/test_ci_gates_load.py"
  - "pyproject.toml"
  - ".github/workflows/ci.yml"
  - ".gitignore"
  - "src/amoeba/hub/hub.yaml.example"
  - "src/amoeba/hub/serve.py"
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "src/amoeba/client/call.py"
  - "docs/hub-setup.md"
  - "src/amoeba/operations/status_sessions.py"
  - "tests/hub_fixture.py"
  - "src/amoeba/hub/app.py"
  - "src/amoeba/mcp/server.py"
  - "src/amoeba/cli/exit_codes.py"
searches:
  - "grep def steps_for|def run_served|def machines_view|def live_sessions|class Refuser|def two_machine_hub|^STEP_CALLS|^STEP_MODELS|^STEP_FUNCTIONS|class RefusalCode|^REFUSAL_STATUS|class ListSubject|^SUBJECT_ALIASES|^ALL_NOT_ACCEPTED|^PROGRAM_NOT_ACCEPTED|ListOutcome\\b =|class ListOutcome|^_LIST_VIEWS|^STO\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep sweep|delete_expired|prune in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/calls.py"
  - "grep keeps_result|writes=|config= in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps"
  - "list_files src/amoeba/operations/steps/*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/{test_store_opened_only_by_openers.py,test_wheel_contents.py,answering/test_wheel_contents.py,test_ci_gates_load.py,test_contract_docs.py,store/test_store_tables.py,wire/test_protocol.py,operations/test_list_view.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep pytest tests/live|addopts|ignore=tests/live|override-ini in /Users/manta/source/repos/manta/amoeba"
  - "grep serving on in /Users/manta/source/repos/manta/amoeba/src"
  - "grep AMOEBA_HOME|hub_file|def state_layout|store_path in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep to_thread|CapacityLimiter|Route\\(|Mount\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep said_keep_days in /Users/manta/source/repos/manta/amoeba"
  - "grep said_keep_days in /Users/manta/source/repos/manta/amoeba"
  - "grep def (start|first_start|make_certificate|ensure_cert)|backup_dir|create=True in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep 380|browser door|Browser door in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/380-slices.hub-view.md"
  - "grep LIST|list_view|class ServedEdges|load_config|def run\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/served.py"
  - "grep def run_list|def gather_list in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/served_runners.py"
  - "grep len\\(|== \\d+|EXPECTED_SCHEMA|schema_version|== 1[0-9] in /Users/manta/source/repos/manta/amoeba/tests/wire/test_protocol.py"
  - "grep \\b(18|19)\\b|EXPECTED_SCHEMA_VERSION in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files src/amoeba/store/schema/01*.sql in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION|== 18|STORE_TABLES|len\\( in /Users/manta/source/repos/manta/amoeba/tests/store/test_store_tables.py"
  - "grep \\b2[0-9]\\b|tables in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep CREATE TRIGGER in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep NOT_SERVED in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep HubRefusedError|HubUnreachableError|HubCertificateError|EXIT_OPERATIONAL|= 3\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep OPERATIONAL_ERRORS|HubRefusedError|HubUnreachableError in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep OPERATIONAL_ERRORS\\b.*=|OPERATIONAL_ERRORS: Final in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep UNKNOWN_ADVICE|unknown outcome|may have in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \"update\"|\"restore\"|add_missing_keys in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep ^#+ .*(Go back|Restore|restore) in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep live_sessions\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files .claude/skills/**/*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep machines|ListSubject in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep subject|machines|choices in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep SUBJECT_ALIASES|ListSubject in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep SUBJECT_ALIASES|ListSubject in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/registration_arguments.py"
  - "grep 50|SESSIONS|def test_ in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep \"build\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep uv build|pip install|uv tool install in /Users/manta/source/repos/manta/amoeba/scripts"
  - "grep stale in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "grep added|missing in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/init.py"
  - "grep amoeba init|missing in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "grep TanStack|Tailwind|Zod|Vitest|typed baseline|strictTypeChecked in /Users/manta/source/repos/manta/amoeba/project-documents/ai-project-guide/project-guides/rules"
  - "grep list sessions|SessionsView|PAGE_CALLS|open_for_reading|ActingOwner|act_as_owner|session_id in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices"
  - "grep SUBJECT_ALIASES|ListSubject\\)|len\\( in /Users/manta/source/repos/manta/amoeba/tests/operations/test_list_view.py"
  - "grep ListSubject|_LIST_VIEWS|OperationResult\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \"view\"|'view' in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def render_result|^type OperationResult|^OperationResult|^type ServedResult|ServedResult = in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^def handle_join|^def handle_call in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep create_app\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep load_config\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ruff|pyright|pytest|check in /Users/manta/source/repos/manta/amoeba/.claude/skills/release/SKILL.md"
  - "grep def _hand_edited_without|HAND_EDITED|def _config_without in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^CONFIG_TEXT|prune_after_days: \\d in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep claims and starts|while it serves|amoeba view in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/380-slices.hub-view.md"
sectionsInDocument: 46
sectionsCovered: 46
turns: 90
promptTokens: 8345627
cachedTokens: 8170302
cacheWriteTokens: 175187
completionTokens: 52582
durationSeconds: 478.4
costUsd: 4.091626
costBasis: provider
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: pass
    category: alignment
    summary: "The sign-in, read-only reads and the owner as caller follow the architecture"
    location: "project-documents/user/slices/380-slice.browser-door.md:141-212"
  - id: F002
    severity: pass
    category: verification
    summary: "What the design says about existing code is correct"
    location: "project-documents/user/slices/380-slice.browser-door.md:69-72"
  - id: F003
    severity: pass
    category: integration
    summary: "A hub too old for `view_code` refuses it as `not_served`, and the unknown-outcome advice is correctly left out"
    location: "project-documents/user/slices/380-slice.browser-door.md:297-299"
  - id: F004
    severity: note
    category: consistency
    summary: "The sign-in exchange on loopback has a caller set, which D5 says it does not"
    location: "project-documents/user/slices/380-slice.browser-door.md:105"
  - id: F005
    severity: note
    category: under-specification
    summary: "`read_machines` for an `ActingOwner` needs two things the design does not name"
    location: "project-documents/user/slices/380-slice.browser-door.md:197-201"
  - id: F006
    severity: note
    category: verification
    summary: "Not every table has an owner trigger"
    location: "project-documents/user/slices/380-slice.browser-door.md:344"
  - id: F007
    severity: note
    category: test-cases
    summary: "`list sessions` from a newer machine against an older hub has no test-case line"
    location: "project-documents/user/slices/380-slice.browser-door.md:223"
  - id: F008
    severity: note
    category: dry
    summary: "`list_sessions` should reuse the existing `SessionEntry` builder"
    location: "project-documents/user/slices/380-slice.browser-door.md:219-221"
  - id: F009
    severity: note
    category: under-specification
    summary: "The hub app factory and its callers are not in the Component Structure table"
    location: "project-documents/user/slices/380-slice.browser-door.md:111"
  - id: F010
    severity: note
    category: test-cases
    summary: "A taken `--port` has no test-case line"
    location: "project-documents/user/slices/380-slice.browser-door.md:294"
  - id: F011
    severity: note
    category: operator-walkthrough
    summary: "Walkthrough step 7 cannot be run as written"
    location: "project-documents/user/slices/380-slice.browser-door.md:507"
  - id: F012
    severity: note
    category: ci
    summary: "The CI page job's set-up differs slightly from `check`"
    location: "project-documents/user/slices/380-slice.browser-door.md:403"
  - id: F013
    severity: note
    category: scope
    summary: "The release skill's text on the publish job also changes"
    location: "project-documents/user/slices/380-slice.browser-door.md:406"
  - id: F014
    severity: note
    category: wording
    summary: "\"The cookie is refused on `/join`\" overstates what happens"
    location: "project-documents/user/slices/380-slice.browser-door.md:439"
---

# Review: slice — slice 380

**Verdict:** PASS
**Model:** claude-opus-5-5

## Findings

### [PASS] The sign-in, read-only reads and the owner as caller follow the architecture

- **D1–D3** match the architecture (arch 105–111): a one-time code on a route of its own, an `HttpOnly` cookie, hashes only, a required `config.yaml` length checked against the hub's clock with no write, and `Origin` compared with `Host` rather than `hub.yaml`.
- **D4** matches arch 59 and 198: a `query_only` connection that never migrates, outside `CALL_ORDER`.
- **D5** matches arch 45 and 195: the owner is set in one place, beside `act_as`.
- **D6** keeps `/call/` unchanged, which satisfies the arch 63 rule that the machine door does not change.
- The design checks `Origin` on every `POST`, not only on writes. That is stricter than the architecture and fits it.

### [PASS] What the design says about existing code is correct

These all exist with the names, values and behaviour the design gives them:

- In `wire/protocol.py`: `STEP_CALLS`, `WRITING_STEPS`, `RefusalCode`/`REFUSAL_STATUS` and `MAX_CALL_BYTES`.
- In `list_view.py`: `ListSubject`, `SUBJECT_ALIASES`, `ALL_NOT_ACCEPTED`, `PROGRAM_NOT_ACCEPTED` and `ListOutcome`.
- `_LIST_VIEWS` in `served.py:257`.
- `STORE_TABLES` and `COPY_RUNTIME_TABLES` in `store/adoption.py`.
- `_session_cells` and `SESSION_HEADERS` in `cli/render/sessions.py`.
- `CALL_ORDER` in `hub/calls.py:375`.
- `MAX_TICK_SECONDS` and `MAX_GAP_SECONDS` in `tests/load/door_load_support.py`.

The pins the design says it changes are where it says:

- `test_protocol.py:81` and `:132`
- `test_store_tables.py:55`
- `test_contract_docs.py:125`
- `test_list_view.py:300`
- `test_ci_gates_load.py:71`
- both `test_wheel_contents.py` files

### [PASS] A hub too old for `view_code` refuses it as `not_served`, and the unknown-outcome advice is correctly left out

- `hub/calls.py:186-191` refuses any name outside `SERVED_OPERATIONS`/`STEP_CALLS` as `NOT_SERVED`, so the "upgrade the hub" message has something to key on.
- `client/call.py:236` adds the unknown-outcome advice only for `WRITING_CALLS`/`WRITING_STEPS`. Keeping `view_code` out of `WRITING_STEPS` (D8) therefore produces the "no advice" that Test Case 530 expects.
- `OPERATIONAL_ERRORS` (`wiring.py:108`) holds `HubUnreachableError`, `HubCertificateError` and `HubRefusedError`, so all three exit 3.

### [NOTE] The sign-in exchange on loopback has a caller set, which D5 says it does not

- D5 (line 199) says "The sign-in exchange has no caller set."
- The Component Structure table gives the loopback exchange `open_state_store`. That function always calls `act_as_local`, gives old rows a machine, and calls `name_members(store, subprocess.run, subprocess.run)` (`operations/local_store.py:117-121`).
- So on loopback the exchange acts as `local`. If the store is opened after `CALL_ORDER` is taken, a `cf`/`git` subprocess can run under the lock. The load test `test_no_cf_call_runs_while_the_write_lock_is_held` exists to stop exactly that pattern.
- In practice the open that `amoeba view` makes at start has already named the members.

**Fix:** state that the loopback exchange opens the store before taking `CALL_ORDER`, and reword D5 as "does not ask `Transaction.acting`".

### [NOTE] `read_machines` for an `ActingOwner` needs two things the design does not name

**1. A way to ask what kind of caller it has.** Today `read_machines` (`operations/status_machines.py:67-78`) finds its caller through `acting_machine_name` → `Transaction.acting("checkouts")`. D5 makes `acting` raise for an `ActingOwner`, so the function needs a separate accessor that does not raise. The design names none.

**2. A rule for "a machine with no hub".** The function lists `local` "on a machine with no hub", but it only receives a `Store`. Nothing says how it tells a loopback store from a hub store. One option is "a machine named `local` with no token".

Slice 385 relies on the same split for `_member_row`, so naming the accessor once here would serve both.

### [NOTE] Not every table has an owner trigger

"Each has the owner trigger every table has" is not accurate:

- `call_results`, `adoption`, `closed_mark` and `machines` have no `*_owner_required` trigger.
- The triggers are on the record tables plus `sessions`, `machine_runs`, `checkouts`, `memberships` and `said_records` (schema 011–018).

**Fix:** say "the `owner_id` NOT-NULL trigger, as `said_records` has (018)".

### [NOTE] `list sessions` from a newer machine against an older hub has no test-case line

- An older hub's `ListRequest` (`list_view.py:79-90`) rejects the subject `sessions` as `malformed` with a pydantic problem text.
- The design gives `view_code` an "upgrade the hub" message for this case, but not `list sessions`.
- The upgrade order is hub first, so this is unlikely in normal use.

**Fix:** add one Test Cases line with the expected result, either the plain rejection or an upgrade hint.

### [NOTE] `list_sessions` should reuse the existing `SessionEntry` builder

- `operations/status_sessions.py:40-51` (`_entry`) already builds a `SessionEntry` from a `Session` row and its machine name, using `differs_from_hub`.
- D7 builds rows that "extend `SessionEntry`" from `live_sessions` but does not say to reuse that builder.

**Fix:** name `_entry` (made public) alongside `_session_cells`, so `status` and `list sessions` cannot disagree on `behind`.

### [NOTE] The hub app factory and its callers are not in the Component Structure table

- The `/view/` routes are "mounted by the hub's app", but `hub/app.py:create_app` takes each handler as an argument (`handle`, `clock`, `upload`, `join`).
- Adding the page handlers, their store openers and the read limiter changes that signature.
- It has two callers: `cli/hub_commands.py` and `tests/hub/in_process_hub.py`.

**Fix:** list `hub/app.py` and these two callers.

### [NOTE] A taken `--port` has no test-case line

`--port N` "listens on that port", but nothing says what happens when the port is already in use. A second `amoeba view --port N` run while the first is still serving would hit this.

**Fix:** add one Test Cases line, e.g. "`--port` on a taken port: exit 3 naming the port, no link printed, and the code expires."

### [NOTE] Walkthrough step 7 cannot be run as written

"Start an `amoeba-mcp` session in a registered checkout of the joined home" does not say:

- how a checkout is registered under `$LAPTOP` (`amoeba add` in a Context Forge project, with `AMOEBA_HOME=$LAPTOP`), or
- how a session is started with that home (a client configured with `AMOEBA_HOME=$LAPTOP`).

The section is marked as a draft for Phase 6, so this is a note.

### [NOTE] The CI page job's set-up differs slightly from `check`

- The design says "set up `uv` and Python as `check` does, with `uv sync --dev`".
- `check` runs `uv sync --all-extras --dev` (`.github/workflows/ci.yml:28`).

The project has no extras today, so this has no effect. Use the same command so the two jobs do not drift.

### [NOTE] The release skill's text on the publish job also changes

- `.claude/skills/release/SKILL.md:66` says the publish job "needs `check` to pass".
- After this slice, `publish` needs both `check` and `page`.
- Technical Scope (line 73) lists only the skill's check list.

**Fix:** include that sentence too.

### [NOTE] "The cookie is refused on `/join`" overstates what happens

`/join` takes no credential (`hub/join_exchange.py`), so there is nothing for a cookie to be refused by. It is ignored, and a valid join code still works with one present.

**Fix:** reword to "grants nothing on `/call/`, `/adopt/store` and `/join`" so the test asserts the right thing.

### Run Digest

- Response length: 14927 chars
- Response is newline-free: no
- Tool calls made: 89
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: backend default
- Turns: 90
- Tokens — prompt / cached / cache write / completion / reasoning: 8345627 / 8170302 / 175187 / 52582 / not computed
- Duration: 478.4 s
- Cost: $4.09 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 14
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 14
- Finding-shaped matches — surviving validation: 14
