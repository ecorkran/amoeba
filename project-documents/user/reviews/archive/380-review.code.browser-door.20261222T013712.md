---
docType: review
layer: project
reviewType: code
slice: browser-door
projectRules: [general.md, python.md, react.md, shell.md, sql.md, testing.md, typescript.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/380-slice.browser-door.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261221
dateUpdated: 20261221
reviewedSha: 7269d69b1e4b6c5921591e6f20edb37e929f89bd
reviewedBlob: b4de1474e2c0721d35b03be053b36ab19fa5a131
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/operations/page_calls.py"
  - "src/amoeba/hub/view_calls.py"
  - "src/amoeba/cli/view_local.py"
  - "pyproject.toml"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/hub/view_routes.py"
  - "page/src/panels/MachinesPanel.tsx"
  - "tests/load/page_readers.py"
  - "page/package.json"
  - ".github/workflows/ci.yml"
  - "tests/hub/test_view_reads_under_load.py"
  - "tests/browser/page_support.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/operations/list_sessions.py"
  - "src/amoeba/store/callers.py"
searches:
  - "grep LOCAL_MACHINE_NAME|wiring_presence in /Users/manta/source/repos/manta/amoeba"
  - "grep create_app\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep def for_exception|logger\\.exception|class Refuser in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/call_refusals.py"
  - "grep webkit in /Users/manta/source/repos/manta/amoeba/tests/browser"
  - "grep LOCAL_MACHINE_NAME|\"local\" in /Users/manta/source/repos/manta/amoeba/src"
  - "grep MACHINE_NAME|def valid_machine|reserved|MACHINE_NAME_PATTERN|machine name in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def is_machine_name|MACHINE_NAME_PATTERN|MACHINE_NAME_RE|_MACHINE_NAME in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/protocol.py"
  - "grep class CapacityLimiter in /Users/manta/source/repos/manta/amoeba/.venv/lib/python3.12/site-packages/anyio"
  - "list_files page/fixtures/*.json in /Users/manta/source/repos/manta/amoeba"
  - "list_files .github/workflows/*.yml in /Users/manta/source/repos/manta/amoeba"
  - "grep user-event|userEvent in /Users/manta/source/repos/manta/amoeba/page"
  - "grep \"subject\": \\[|\"subject\": \\{|subject=\\[|subject\\\": 1|unhashable in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep execute\\(f\"|fetchall\\(\\)\\s*$|\\(f\"SELECT|f\"SELECT|f\"INSERT|f\"DELETE in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep pnpm --dir page (install &&|build)|BUILD_COMMAND\\s*(:|=)|pnpm build in /Users/manta/source/repos/manta/amoeba"
  - "grep \\bminutes\\(|import .*\\bminutes\\b in /Users/manta/source/repos/manta/amoeba/tests"
turns: 35
promptTokens: 3893595
cachedTokens: 3400043
cacheWriteTokens: 493520
completionTokens: 81766
durationSeconds: 357.2
costUsd: 1.034544
runId: run-20261221-p6-bfd43f86
squadronVersion: 0.25.18
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Page read with a non-string subject crashes instead of being refused"
    location: "src/amoeba/operations/page_calls.py:41"
  - id: F002
    severity: concern
    category: correctness
    summary: "A hub machine named `local` is shown as \"this machine\""
    location: "page/src/panels/MachinesPanel.tsx:15"
  - id: F003
    severity: concern
    category: correctness
    summary: "The loopback link is printed before the socket accepts connections"
    location: "src/amoeba/cli/view_local.py:112-120"
  - id: F004
    severity: concern
    category: consistency-rot
    summary: "The hub's \"not built\" message names a command that fails on a clean checkout"
    location: "src/amoeba/hub/view_page.py:22"
  - id: F005
    severity: concern
    category: correctness
    summary: "Early-return condition in `takeCodeFromFragment` deletes the code before checking it is non-empty"
    location: "page/src/session/take-code.ts:15"
  - id: F006
    severity: concern
    category: error-handling-observability
    summary: "Hub-time header parsing silently drops an invalid stamp"
    location: "page/src/data/post.ts:9"
  - id: F007
    severity: note
    category: consistency-rot
    summary: "Second WebKit launch in one test; the session fixture goes unused"
    location: "tests/browser/test_hub_page.py:265"
  - id: F008
    severity: note
    category: correctness
    summary: "Silent fallback to port 0 in the load-test reader"
    location: "tests/load/page_readers.py:46"
  - id: F009
    severity: note
    category: dependency-config-debt
    summary: "Unused test dependency"
    location: "page/package.json:31"
  - id: F010
    severity: note
    category: architectural-decay
    summary: "Dead test helper"
    location: "tests/hub/view_support.py:95"
  - id: F011
    severity: note
    category: documentation-drift
    summary: "`callers.py` docstring says `store.machines` re-exports both classes"
    location: "src/amoeba/store/callers.py:3-4"
  - id: F012
    severity: note
    category: performance-resource
    summary: "Two extra queries per live session in `list sessions`"
    location: "src/amoeba/operations/list_sessions.py:61-75"
  - id: F013
    severity: note
    category: test-debt
    summary: "Browser test helpers block on pipe reads with no timeout"
    location: "tests/browser/page_support.py:157"
  - id: F014
    severity: note
    category: test-debt
    summary: "The adoption-load read test accepts either outcome"
    location: "tests/hub/test_view_reads_under_load.py:179"
  - id: F015
    severity: note
    category: security-hygiene
    summary: "Test helpers build SQL from a table-name parameter"
    location: "tests/store/test_view_sign_ins.py:135"
  - id: F016
    severity: note
    category: test-debt
    summary: "`pytest.raises(Exception, match=\"older\")` is too broad"
    location: "tests/cli/test_view_cli.py:177"
---

# Review: code — slice 380

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.7469 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.2871 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 6 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku | test-debt | CONCERN | tests/store/test_open_for_reading.py:23 | Test asserts a readonly error message that depends on SQLite wording |

## Findings

### [CONCERN] Page read with a non-string subject crashes instead of being refused

`_is_page_list` runs `document[SUBJECT_KEY] in PAGE_LIST_SUBJECTS`, and `PAGE_LIST_SUBJECTS` is a frozenset. A list or dict subject (`{"document": {"subject": ["machines"]}}`) is unhashable, so `in` raises `TypeError`. `is_page_call` runs at `src/amoeba/hub/view_calls.py:88`, before the `try` at line 92, so the error escapes `handle_page_call`. `page_read` in `src/amoeba/hub/view_routes.py` has no `except`, so the client gets a bare 500 with no `Amoeba-Hub-Time` header. The check runs before the cookie check, so any client can trigger it. No test sends a non-string subject. Fix: check `isinstance(subject, str)` before the set lookup, and add a test that a list or dict subject is refused as `not_served`.

Reviewer: haiku-xhigh

### [CONCERN] A hub machine named `local` is shown as "this machine"

The page branches on the machine's name: `machine.name === LOCAL_MACHINE_NAME`. Users choose machine names, and `is_machine_name` (`src/amoeba/wire/protocol.py:344-354`) accepts `local`. A hub machine joined as `local` therefore renders as "this machine", with no version and no last call. The server has the same name-keyed logic: `src/amoeba/operations/status_machines.py:87` keeps any row named `LOCAL_MACHINE_NAME` for owner reads, with or without a token. The value is also defined three times: `src/amoeba/store/machines.py:35`, `src/amoeba/wiring_presence.py:91`, and `MachinesPanel.tsx:12`. The project rule says a user-accessible label must not carry logical structure. Fix: have `read_machines` send an explicit local flag in `MachineLine` and branch on that. Add a test with a hub machine named `local`.

Reviewer: haiku-xhigh

### [CONCERN] The loopback link is printed before the socket accepts connections

`_bind` (lines 58-69) binds but never calls `listen()`. The link is printed at line 112 and the browser is opened at line 115. uvicorn calls `listen()` only when `server.serve(sockets=[listener])` starts at line 120. A browser that connects in that window gets connection refused. Its sign-in code is not spent, so the user sees an error on the first click. The docstring says the socket is "bound before anything is printed", which implies it is accepting. `tests/cli/test_view_local.py` has the same window: it posts as soon as it reads the printed line. Fix: call `listener.listen()` in `_bind`, so connections queue in the backlog until uvicorn starts.

Reviewer: haiku-xhigh

### [CONCERN] The hub's "not built" message names a command that fails on a clean checkout

`BUILD_COMMAND` is `pnpm --dir page build`. Three other places use `pnpm --dir page install && pnpm --dir page build`: `hatch_build.py`, `tests/browser/page_support.py:33`, and `tests/wheel_copy.py:20`. A checkout with no `node_modules` is the one that is unbuilt, so following the hub's message there fails. `tests/hub/test_view_routes.py:211` asserts the drifted text. Fix: one constant that includes the install step, used everywhere.

Reviewer: haiku-xhigh

### [CONCERN] Early-return condition in `takeCodeFromFragment` deletes the code before checking it is non-empty

The function returns `null` for an empty code only after `history.replaceState` has already removed the `code=` key from the address. That matches the test "an empty code is no code, and is still taken out", so it is probably intended. The concern is the ordering: a valid-looking but empty fragment still rewrites history, which is correct, but the check `code === ""` is evaluated after the URL is changed, so the returned value and the address change are decoupled. Worth confirming this is the intended contract rather than a slip.

Reviewer: haiku

### [CONCERN] Hub-time header parsing silently drops an invalid stamp

`hubTimeOf` returns `null` for an unparsable `Amoeba-Hub-Time` header. `readList` then throws a `hub_error` saying the hub did not say what time it is, which is explicit, so this is not a silent fallback. However the parse failure itself is not logged, so a malformed header from a proxy is hard to diagnose. Low severity.

Reviewer: haiku

### [NOTE] Second WebKit launch in one test; the session fixture goes unused

`tests/browser/conftest.py:45-47` provides a session `webkit` fixture. `test_a_tablet_in_webkit_shows_both_lists_without_scrolling_sideways` calls `playwright_driver.webkit.launch()` itself and closes the browser in `finally`, while `make_context` still tracks contexts on it. Take the fixture instead.

Reviewer: haiku-xhigh

### [NOTE] Silent fallback to port 0 in the load-test reader

`int(urlsplit(...).port or 0)` falls back to port 0 instead of failing, which the project rules forbid. `hub.address` always carries a port, so raise when it is missing. `_post` (lines 52-66) also never closes its `HTTPSConnection`, so each request's socket is left to garbage collection.

Reviewer: haiku-xhigh

### [NOTE] Unused test dependency

`@testing-library/user-event` is in devDependencies, but nothing under `page/` imports it. Only `package.json` and `pnpm-lock.yaml` mention it. Remove it.

Reviewer: haiku-xhigh

### [NOTE] Dead test helper

`minutes()` has no callers. Remove it.

Reviewer: haiku-xhigh

### [NOTE] `callers.py` docstring says `store.machines` re-exports both classes

`src/amoeba/store/machines.py:16` imports only `ActingMachine`. `ActingOwner` is not re-exported, so the docstring is wrong. Fix the docstring, or add the re-export if it is wanted.

Reviewer: haiku-xhigh

### [NOTE] Two extra queries per live session in `list sessions`

`get_member` and `programs_of` run inside the loop, once per live session, in the same read transaction. The cost is bounded by the session count, and the 50-session load case passes. Every page read still repeats the N+1. A batched read would remove it if session counts grow.

Reviewer: haiku-xhigh

### [NOTE] Browser test helpers block on pipe reads with no timeout

`running_view` calls `child.stdout.readline()` with no timeout, so a process that hangs before printing the link hangs the test and the CI job. `_dev_server` in `tests/browser/test_live_look.py` iterates `child.stdout` the same way. `tests/cli/test_view_local.py` `_first_lines` already reads on a thread with `WAIT_SECONDS`; use that pattern.

Reviewer: haiku-xhigh

### [NOTE] The adoption-load read test accepts either outcome

`assert during.status == 200 or (during.refusal().code is RefusalCode.HUB_ERROR)` passes for any `hub_error`. The test therefore does not show that a read during an adoption load succeeds, or is refused for the right reason. Pin the expected outcome for that state.

Reviewer: haiku-xhigh

### [NOTE] Test helpers build SQL from a table-name parameter

`_count(transaction, table)` builds `f"SELECT COUNT(*) FROM {table}"`, and the same pattern appears at line 166. Every call site passes a literal, so there is no injection risk. AGENTS.md still allows f-strings only from module-level constants. Use a constant mapping, as `tests/operations/test_view_steps.py` does.

Reviewer: haiku-xhigh

### [NOTE] `pytest.raises(Exception, match="older")` is too broad

Catching bare `Exception` in a test can hide an unrelated failure that happens to contain the word "older". Use the specific exception class raised for the hub-older refusal.

Reviewer: haiku

### Run Digest

- Response length: 8006 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 35
- Tokens — prompt / cached / cache write / completion / reasoning: 3893595 / 3400043 / 493520 / 81766 / not computed
- Duration: 357.2 s
- Cost: $1.03
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
