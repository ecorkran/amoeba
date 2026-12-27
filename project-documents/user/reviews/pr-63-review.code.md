---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: amoeba
  number: 63
  url: https://github.com/ecorkran/amoeba/pull/63
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/63
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: 9948c13676c305d40bf3b82b106d8969e2bfe203
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/cli/stand_in_command.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/operations/status.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/operations/list_view.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/store/standing.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/operations/stand_in_instructions.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/wiring.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/cli/stand_in_said.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/tests/cli/test_stand_in_standing.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/operations/list_registry.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/operations/status_models.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/operations/stand_in.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/operations/here.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/wiring_gather.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/upstream/context_forge/project_of.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/store/sql_standing.py"
searches:
  - "grep stand_in_instructions|standing answer|StandingReach|HereEntry|class DefaultListView|gather_standing in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src"
  - "grep OPERATIONAL_ERRORS|def invoke\\b|AmoebaHomeError in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba"
  - "grep _place|_reaching|reaches\\b|standing_reaching|list_standing in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba"
  - "grep standing in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/README.md"
  - "grep def find_caller|HereCaller\\b.*=|class HereCaller|class HereNotAProject|def place_served in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba"
  - "grep name_taken|UNIQUE.*name|name.*UNIQUE|CREATE UNIQUE INDEX|def names_in_use|def member_named in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba"
  - "grep standing in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/docs"
  - "grep stand-in|stand_in in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1"
  - "grep stand-in|stand_in in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/docs"
  - "grep def gather_values|OperationName\\.LIST|def project_of|not_a_project|def needs_here|needs_here\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba"
  - "grep TICK_TIMES\\b.*=|TICK_BOUND_SECONDS\\b.*=|class DoorTimes|timeout in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/wire/times.py"
  - "grep reach|standing in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/docs/cli-contract.md"
  - "grep ContextForgeError in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/src/amoeba/operations/errors.py"
  - "grep StandingRow|HereEntry|DefaultListView|_reaching|gather_standing in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/tests"
  - "grep standing answer in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/project-documents/user/slices"
  - "grep reach=\"everything\"|^STANDING =  in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-5f8e53c1/tests/live/stand_in/test_stand_in_live.py"
turns: 32
promptTokens: 773625
cachedTokens: 673832
cacheWriteTokens: 99775
completionTokens: 11200
durationSeconds: 75.0
costUsd: 0.580343
squadronVersion: 0.26.5
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "Narrower standing answers vanish silently when the member can't be determined"
    location: "src/amoeba/cli/stand_in_command.py:133-147"
  - id: F002
    severity: note
    category: performance-resource
    summary: "The new `cf get` call uses up the hook's time budget"
    location: "src/amoeba/cli/stand_in_command.py:108-116"
  - id: F003
    severity: note
    category: architectural-decay
    summary: "The reach rule now lives in two places, and the file is over the size guide"
    location: "src/amoeba/cli/stand_in_command.py:128-147"
  - id: F004
    severity: note
    category: test-debt
    summary: "The live fixture shows a reach label that production never emits"
    location: "tests/live/stand_in/test_stand_in_live.py:398"
---

# Review: code — PR #63

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $0.5803 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | tests/cli/test_stand_in_standing.py:125-147 | No test runs the real member lookup |

## Findings

### [CONCERN] Narrower standing answers vanish silently when the member can't be determined

`_place` returns `None` when `cf get` fails, the hub call fails or `list` is rejected (`stand_in_command.py:119-125`). `_reaching` then keeps only reach-`all` rows. The failure is logged, but the model is not told that anything was left out, and the day log doesn't record it.

- **A restriction can be lost while a permission stays.** Say a member-scoped answer reads "never push in this repo" and a reach-`all` answer reads "push main after a reviewed merge". If `cf get` fails, the model sees only the permission. The new instructions then treat the push as asked-for work.
- **The prompt can state something false.** If every answer is scoped, `standing_lines(())` is empty and `build_prompt` prints `(none)` under "The user's standing answers" (`operations/stand_in.py:216`).

When the place is unknown, tell the model so, as `gather_standing` already does for unreadable answers. The line could say that some program or member answers could not be checked, and that one of them may restrict the action. The simplest option is to return the "could not be read" string, so that no answer authorises anything. The `place-not-known` case at `tests/cli/test_stand_in_standing.py:161` would then assert that line.

Reviewer: sonnet-high

### [NOTE] The new `cf get` call uses up the hook's time budget

The default `list` view runs `cf get` on the calling machine, with a 30 s timeout (`upstream/context_forge/project_of.py:28`). The `list standing` read did not run it. The model call can take 90 s (`JUDGE_TIMEOUT_SECONDS`), and the hook's timeout is 120 s (`docs/cli-contract.md:122`).

With a stuck `cf` and a slow model, Claude Code would kill the hook before the day log line is written. This needs both calls near their limits, and it happens only when a scoped answer exists.

Reviewer: sonnet-high

### [NOTE] The reach rule now lives in two places, and the file is over the size guide

`reaches` restates in Python what `SELECT_STANDING_REACHING` says in SQL (`store/sql_standing.py:44-49`). The CLI can't call `standing_reaching` directly on a joined machine, so there is a reason for it. A comment naming the SQL as the rule it mirrors would help keep the two together.

`stand_in_command.py` is now 332 lines, against a guide of about 300. `_place`, `_reaching` and `gather_standing` would move cleanly into a `stand_in_standing.py`, next to `stand_in_said.py`.

Reviewer: sonnet-high

### [NOTE] The live fixture shows a reach label that production never emits

`STANDING` uses `reach="everything"` here and at line 406. `gather_standing` passes `row.reach.value`, so the real prompt says `[all]`. `everything` is the label `list standing` shows in its table. Use `StandingReach.ALL.value` so the live cases judge the same prompt as production.

Reviewer: sonnet-high

### Run Digest

- Response length: 3378 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 32
- Tokens — prompt / cached / cache write / completion / reasoning: 773625 / 673832 / 99775 / 11200 / not computed
- Duration: 75.0 s
- Cost: $0.58
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
