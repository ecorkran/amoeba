---
docType: review
layer: project
reviewType: code
slice: browser-door
projectRules: [general.md, python.md, react.md, sql.md, testing.md, typescript.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/380-slice.browser-door.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261221
dateUpdated: 20261221
reviewedSha: 63f13285d1904c03fa1389d8def8e58ca3c1d028
reviewedBlob: b4de1474e2c0721d35b03be053b36ab19fa5a131
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/cli/view_local.py"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/operations/status_machine_models.py"
  - "src/amoeba/operations/page_calls.py"
  - "src/amoeba/hub/view_page.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/store/callers.py"
  - "hatch_build.py"
  - "tests/update_live_support.py"
  - "tests/cli/render/test_status_sessions.py"
  - "tests/cli/render/test_waiting.py"
  - "tests/test_wheel_contents.py"
  - "tests/operations/test_read_as_owner.py"
  - "page/src/panels/MachinesPanel.tsx"
  - "project-documents/user/tasks/380-tasks.browser-door.md"
  - "docs/cli-contract.md"
  - "README.md"
  - "tests/test_json_unchanged_269.py"
  - "tests/fixtures/before_269/status.json"
  - "tests/readable_baseline.py"
  - "tests/hub/test_view_joined.py"
searches:
  - "grep LOCAL_MACHINE_NAME|BUILD_COMMAND|pnpm --dir page build|minutes\\(|from (tests\\.)?(hub\\.)?view_support import|from browser\\.page_support import|from wheel_copy import in /Users/manta/source/repos/manta/amoeba"
  - "grep MachineEntry\\(|MachineLine\\(|MachineLine\\.model|machines_view\\(|read_machines\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep calling:|LOCAL_MACHINE_NAME|\\blocal\\b.*machine in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep \"local\"|'local'|this machine in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ViewServeError|serve_loopback|_bind\\(|has no page|hatch_build|BUILD_COMMAND in /Users/manta/source/repos/manta/amoeba"
  - "grep \"local\" in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep view_local|serve_loopback|_bind|LOCAL_MACHINE_NAME|local in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \\.local\\b|local=|\\blocal\\b.*has_token|name=\"local\"|\"local\",|listen|ECONNREFUSED|connect\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^def |^async def |_bind|socket in /Users/manta/source/repos/manta/amoeba/tests/cli/test_view_local.py"
  - "grep timedelta|minutes in /Users/manta/source/repos/manta/amoeba/tests/hub/view_support.py"
  - "grep pnpm --dir page|door_version.*behind|calling.*behind in /Users/manta/source/repos/manta/amoeba"
  - "grep pnpm in /Users/manta/source/repos/manta/amoeba/README.md"
  - "grep not been built|answers 503|503 naming in /Users/manta/source/repos/manta/amoeba"
  - "grep before_269 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep BASELINE_DIR|readable_baseline in /Users/manta/source/repos/manta/amoeba"
  - "grep def render_document|def capture|json\\.dumps|model_dump|BASELINE_CALLS|OperationName\\.STATUS|\"status\" in /Users/manta/source/repos/manta/amoeba/tests/readable_baseline.py"
  - "grep def result_document|def _seed_machines in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def result_document in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/fixtures/before_269/*.json in /Users/manta/source/repos/manta/amoeba"
  - "grep \"machines\"|\"calling\" in /Users/manta/source/repos/manta/amoeba/tests/fixtures/before_269"
  - "grep \"machines\"|\"calling\" in /Users/manta/source/repos/manta/amoeba/tests/fixtures/before_269/list-rejected.json"
  - "grep \"behind\"|\"runs_problem\"|\"calling\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep machines:|model_serializer|exclude|class StatusResult in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status_models.py"
turns: 49
promptTokens: 2853994
cachedTokens: 2674888
cacheWriteTokens: 179056
completionTokens: 61110
durationSeconds: 280.1
costUsd: 0.301283
runId: run-20261221-p6-bfd43f86
squadronVersion: 0.25.18
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Early-return condition in `takeCodeFromFragment` deletes the code before checking it is non-empty"
    location: "page/src/session/take-code.ts:15"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "Hub-time header parsing silently drops an invalid stamp"
    location: "page/src/data/post.ts:9"
  - id: F003
    severity: fail
    category: correctness
    summary: "`status -j` gains a `local` key that its byte-for-byte baseline does not have"
    location: "src/amoeba/operations/status_machine_models.py:46"
  - id: F004
    severity: note
    category: test-debt
    summary: "No test would fail if the `listen()` call were removed"
    location: "src/amoeba/cli/view_local.py:71"
---

# Review: code — slice 380

**Verdict:** FAIL
**Model:** haiku-line-pass
**Earlier findings:** carried 2, new 2, closed 4

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 5 findings | $0.2912 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0100 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | src/amoeba/operations/status_machines.py:101 | No Python test covers the token-holding `local` branch of the new flag |
| haiku-xhigh | architectural-decay | CONCERN | src/amoeba/hub/view_page.py:24 | The build command is still hard-coded in one test after the constant was centralised |
| haiku-xhigh | documentation-drift | CONCERN | docs/cli-contract.md:936 | The contract doc lists the `status` machine fields without `local` |
| haiku | dependency-config-debt | CONCERN | page/src/panels/MachinesPanel.tsx:8 | Removed `LOCAL_MACHINE_NAME` export may break existing importers |
| haiku | dependency-config-debt | CONCERN | tests/hub/view_support.py:8 | Removed `minutes` helper and `timedelta` import may break test modules |

## Earlier findings

Round diff: 7269d69b1e4b6c5921591e6f20edb37e929f89bd..63f13285d1904c03fa1389d8def8e58ca3c1d028.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/amoeba/operations/page_calls.py:41 | Page read with a non-string subject crashes instead of being refused | closed | judge | — |
| F002 | CONCERN | page/src/panels/MachinesPanel.tsx:15 | A hub machine named `local` is shown as "this machine" | closed | judge | — |
| F003 | CONCERN | src/amoeba/cli/view_local.py:112-120 | The loopback link is printed before the socket accepts connections | closed | judge | — |
| F004 | CONCERN | src/amoeba/hub/view_page.py:22 | The hub's "not built" message names a command that fails on a clean checkout | closed | judge | — |
| F005 | CONCERN | page/src/session/take-code.ts:15 | Early-return condition in `takeCodeFromFragment` deletes the code before checking it is non-empty | open | judge | — |
| F006 | CONCERN | page/src/data/post.ts:9 | Hub-time header parsing silently drops an invalid stamp | open | judge | — |

## Findings

### [CONCERN] Early-return condition in `takeCodeFromFragment` deletes the code before checking it is non-empty
carried-from: 0

The function returns `null` for an empty code only after `history.replaceState` has already removed the `code=` key from the address. That matches the test "an empty code is no code, and is still taken out", so it is probably intended. The concern is the ordering: a valid-looking but empty fragment still rewrites history, which is correct, but the check `code === ""` is evaluated after the URL is changed, so the returned value and the address change are decoupled. Worth confirming this is the intended contract rather than a slip.

Reviewer: haiku

### [CONCERN] Hub-time header parsing silently drops an invalid stamp
carried-from: 0

`hubTimeOf` returns `null` for an unparsable `Amoeba-Hub-Time` header. `readList` then throws a `hub_error` saying the hub did not say what time it is, which is explicit, so this is not a silent fallback. However the parse failure itself is not logged, so a malformed header from a proxy is hard to diagnose. Low severity.

Reviewer: haiku

### [FAIL] `status -j` gains a `local` key that its byte-for-byte baseline does not have

`MachineEntry` now has `local`, and `StatusResult.machines` (`status_models.py:317`) has no serializer that drops it, so `result_document` (`served.py:303`) emits `"local": …` for every machine in `status -j`. `tests/test_json_unchanged_269.py:63-64` rebuilds each captured document through `readable_baseline.capture` and compares it byte for byte with `_expected("status")`, which re-renders `tests/fixtures/before_269/status.json`. That fixture's machine entries (lines 189-199 for `local`, and the `beta` entry above it) have no `local` key, and `render_document` does no key filtering. Both rebuilt entries therefore differ, so `test_the_document_is_what_it_was[status]` fails. The diff does not touch the fixture. Slice 267 handled a change to this baseline by re-capturing it and recording the reason in the test docstring (`test_json_unchanged_269.py`, `CAPTURED_DOOR_VERSION`). This change needs the same: re-capture `before_269/status.json` and record in the docstring that `local` was added in slice 380.

Reviewer: haiku-xhigh

### [NOTE] No test would fail if the `listen()` call were removed

The added `listener.listen()` is the fix for the connection race. `tests/cli/test_view_local.py` connects only after it has read the link and the child is serving, so nothing targets the window between printing the link and uvicorn starting. A direct test would pin the call: `_bind(None)` followed by `socket.create_connection` to the bound port should succeed with no `accept`, and would be refused without `listen()`.

Reviewer: haiku-xhigh

### Run Digest

- Response length: 2918 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 49
- Tokens — prompt / cached / cache write / completion / reasoning: 2853994 / 2674888 / 179056 / 61110 / not computed
- Duration: 280.1 s
- Cost: $0.30
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
