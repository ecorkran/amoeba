---
docType: review
layer: project
reviewType: code
slice: browser-door
projectRules: [general.md, python.md, sql.md, testing.md, typescript.md]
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
reviewedSha: fc47bc4a707ffb8de2c52039c7ee0d9232c95551
reviewedBlob: b4de1474e2c0721d35b03be053b36ab19fa5a131
reviewedBlobCurrent: true
revision_number: 2
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "page/src/data/post.ts"
  - "page/src/session/take-code.ts"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/operations/status_machine_models.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/cli/view_local.py"
  - "page/src/data/data.test.ts"
  - "tests/operations/test_read_as_owner.py"
  - "tests/cli/test_view_local.py"
  - "src/amoeba/hub/calls.py"
  - "tests/fixtures/before_269/status.json"
  - "src/amoeba/operations/status.py"
  - "page/src/testing/fake-hub.ts"
  - "page/src/data/schemas.ts"
  - "page/src/data/reads.ts"
  - "page/src/data/sign-in.ts"
  - "page/src/session/page-state.ts"
  - "page/src/panels/Header.tsx"
searches:
  - "grep \\.local\\b|\\blocal=|is_local_machine|read_machine_rows|read_machines\\(|machines_view|MachineEntry|MachineLine in /Users/manta/source/repos/manta/amoeba"
  - "grep \\.local\\b|local=|is_local_machine|read_machine_rows|read_machines\\(|machines_view|MachineEntry|MachineLine in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\.local\\b|local=|is_local_machine|read_machine_rows|read_machines\\(|machines_view|MachineEntry|MachineLine in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep printWidth|max-len|max_line_length|\"prettier\" in /Users/manta/source/repos/manta/amoeba/page"
  - "list_files page/{.prettierrc*,prettier.config.*,biome.json*,eslint.config.*,package.json,tsconfig.json} in /Users/manta/source/repos/manta/amoeba"
  - "grep baseline|byte.for.byte|status.*-j|\"local\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files .venv/bin/{pytest,pyright,ruff} in /Users/manta/source/repos/manta/amoeba"
  - "grep before_269|status\\.json in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files page/node_modules/{vitest,.bin/vitest,.bin/eslint} in /Users/manta/source/repos/manta/amoeba"
  - "grep has_token|LOCAL_MACHINE_NAME\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/machines.py"
  - "grep class FrozenModel|model_config in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/set_up_models.py"
  - "grep \\blocal\\b in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep \\blocal\\b in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep \\blocal\\b|runs_problem|calling in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep no_answer|cannot reach|Cannot reach in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep cannot reach|no_answer|kind === \"refused\"|failure\\.kind in /Users/manta/source/repos/manta/amoeba/page/src"
  - "list_files {.prettierrc,.prettierrc.json,.prettierrc.js,.prettierrc.yaml,.editorconfig,biome.json,biome.jsonc} in /Users/manta/source/repos/manta/amoeba"
  - "grep max-len|printWidth|max_line_length|line-width|lineWidth|max-line in /Users/manta/source/repos/manta/amoeba/page"
  - "grep isSignedOut|signed_out|SignedOut in /Users/manta/source/repos/manta/amoeba/page/src"
turns: 44
promptTokens: 1272107
cachedTokens: 1124956
cacheWriteTokens: 147119
completionTokens: 38425
durationSeconds: 172.5
costUsd: 0.128843
runId: run-20261221-p6-bfd43f86
squadronVersion: 0.25.18
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A malformed hub-time header is reported as \"cannot reach the hub\" and hides the hub's refusal"
    location: "page/src/data/post.ts:71"
  - id: F002
    severity: concern
    category: correctness
    summary: "`is_local_machine` is computed from the store row, but `read_machine_rows` only filters rows that pass the token-or-caller check"
    location: "src/amoeba/operations/list_registry.py:306"
  - id: F003
    severity: note
    category: architectural-decay
    summary: "The `- {\"local\"}` subtraction in `machines_view` has no effect"
    location: "src/amoeba/operations/list_registry.py:301"
  - id: F004
    severity: note
    category: test-debt
    summary: "`view_local._bind` is imported into a test as a private symbol"
    location: "tests/cli/test_view_local.py:24"
---

# Review: code — slice 380

**Verdict:** CONCERNS
**Model:** haiku-line-pass
**Earlier findings:** carried 0, new 4, closed 3

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 2 findings | $0.1204 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0081 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 2 → 2 findings | $0.0004 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku | test-debt | CONCERN | page/src/data/data.test.ts:84 | `hubTimeOf` rejection is reported as no_answer, but the test asserts only the header name |

## Earlier findings

Round diff: 63f13285d1904c03fa1389d8def8e58ca3c1d028..fc47bc4a707ffb8de2c52039c7ee0d9232c95551.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | page/src/session/take-code.ts:15 | Early-return condition in `takeCodeFromFragment` deletes the code before checking it is non-empty | closed | judge | — |
| F002 | CONCERN | page/src/data/post.ts:9 | Hub-time header parsing silently drops an invalid stamp | closed | judge | — |
| F003 | FAIL | src/amoeba/operations/status_machine_models.py:46 | `status -j` gains a `local` key that its byte-for-byte baseline does not have | closed | judge | — |

## Findings

### [CONCERN] A malformed hub-time header is reported as "cannot reach the hub" and hides the hub's refusal

`outcomeOf` now returns `no_answer` for a header that is not a time, whatever the reply's outcome. For a `refused` reply this loses the hub's code and words. The consequences, from reading the callers:

- The page header shows "cannot reach the hub" (`page/src/panels/Header.tsx:14-15`), because `no_answer` becomes the `unreachable` trouble (`page/src/session/page-state.ts:48`). The hub did answer.
- A `signed_out` refusal with a malformed header does not trigger the sign-in flow. `isSignedOut` matches only `refused` (`page-state.ts:39-40`), and `use-page.ts:25` gates on it, so the page neither posts the code nor stops the reads.
- A sign-in refused with a malformed header shows `sign_in_no_answer` (`use-page.ts:10`) instead of the refusal.

The same defect is classified two ways. A `done` reply with no header becomes a `refused` / `HubError` that the page shows as "hub error" (`page/src/data/reads.ts:53-54`, `Header.tsx:16`). A malformed header becomes `no_answer`. The new test (`page/src/data/data.test.ts:84-92`) covers only a `done` reply, so the refused path is untested.

Suggested fix: classify a malformed time the same way as a missing one, and keep the refusal's code and message when the reply is refused. Add a test for a refused reply with a malformed header.

Reviewer: haiku-xhigh

### [CONCERN] `is_local_machine` is computed from the store row, but `read_machine_rows` only filters rows that pass the token-or-caller check

`machines_view` now maps `read_machine_rows` results and computes `local` from `row` for each entry. The row list is the same one `read_machines` filtered, so `row` and `entry` stay aligned. The alignment holds only because `read_machine_rows` pairs each entry with its own row inside one comprehension. This is correct today, but any future change that reorders or filters entries after pairing would silently mismatch `local` against the wrong machine. No test asserts that `view.machines[i].local` matches `view.machines[i].name` for a mixed set of machines.

Reviewer: haiku

### [NOTE] The `- {"local"}` subtraction in `machines_view` has no effect

This revision removed `local` from `MachineEntry`, so `entry.model_dump(include=kept)` cannot select `local` in the first place. The subtraction is dead code. Dropping it leaves the output unchanged, and the next line already adds `local` explicitly.

Reviewer: haiku-xhigh

### [NOTE] `view_local._bind` is imported into a test as a private symbol

The new socket test imports `_bind` with a pyright ignore. Testing a private helper directly ties the test to an implementation detail. The behavior under test (accepting connections before the server starts) could instead be exercised through the public startup path, which would also cover the ordering the comment describes.

Reviewer: haiku

### Run Digest

- Response length: 3611 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 44
- Tokens — prompt / cached / cache write / completion / reasoning: 1272107 / 1124956 / 147119 / 38425 / not computed
- Duration: 172.5 s
- Cost: $0.13
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
