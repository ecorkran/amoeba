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
verdict: FAIL
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/63
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: 032068412c073078bd9a3da7559a0613773ea57f
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90/tests/live/stand_in/test_stand_in_live.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90/src/amoeba/operations/stand_in_instructions.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90/tests/operations/test_stand_in.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90/src/amoeba/operations/stand_in.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90/src/amoeba/cli/stand_in_command.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90/docs/cli-contract.md"
searches:
  - "grep standing|Standing in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90/src"
  - "list_files **/stand_in_instructions.md in ."
  - "grep stand_in_instructions|def instructions|def standing_lines|class StandingAnswer|standing_lines|StandingAnswer,|\\.standing\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90/src/amoeba"
  - "grep standing answer|Standing answer|own words|typed in|publish in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90"
  - "grep live in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90/pyproject.toml"
  - "grep stand-in|stand_in in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90"
  - "grep STANDING_MAX_CHARS|JUDGE_MODEL|JUDGE_TIMEOUT in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90/src/amoeba"
  - "grep class StandingRow|class StandingReach|class Reach|class StandingView in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90/src/amoeba"
  - "grep reach|standing in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90/src/amoeba/operations/list_registry.py"
  - "grep def standing_(for|reaching|answers)|def list_standing|def reaching|def active_standing in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-63-f837ca90/src/amoeba/store"
turns: 18
promptTokens: 405472
cachedTokens: 335005
cacheWriteTokens: 70453
completionTokens: 9138
durationSeconds: 62.9
costUsd: 0.408242
squadronVersion: 0.26.5
findings:
  - id: F001
    severity: fail
    category: security-hygiene
    summary: "A standing answer for one project can authorize actions in any other"
    location: "src/amoeba/operations/stand_in_instructions.md:16"
---

# Review: code — PR #63

**Verdict:** FAIL
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.4082 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | tests/live/stand_in/test_stand_in_live.py:418-466 | No test for the condition rules that guard a push |
| sonnet-high | test-debt | CONCERN | tests/live/stand_in/test_stand_in_live.py:398 | Live-test fixtures use a reach value production never sends |
| sonnet-high | documentation-drift | CONCERN | src/amoeba/operations/stand_in_instructions.md:16 | Other text still says asked-for work comes only from the user's messages |

## Findings

### [FAIL] A standing answer for one project can authorize actions in any other

Line 16 now makes any standing answer that plainly covers an action into asked-for work. Lines 25 and 33 rely on this to allow starting work and publishing. The stand-in is not limited to the answers that reach the current project:

- **No filtering:** `gather_standing` (`src/amoeba/cli/stand_in_command.py:112-134`) reads `list standing`, which returns every active answer on the store or hub (`list_standing`). It does not use `standing_reaching` (`src/amoeba/store/standing.py:112`).
- **Scope is lost:** `stand_in_command.py:130` passes only `row.reach.value`, which is `all`, `program` or `member`. It drops `program`, `member` and `member_name`. The prompt shows `[member]` without saying which one (`src/amoeba/operations/stand_in.py:97`).
- **No rule about scope:** the instructions never mention reach.
- **The agent is not told either:** `standing_quote` (`stand_in.py:108-112`) omits reach from the text sent to the agent.

For example, the user records "after a reviewed merge, push main" for member A only. A session in member B asks "Want me to push it?". The model has nothing to tell it that the answer does not apply there, and the agent is handed the quote as the user's ruling.

To fix this, filter in code to the answers that reach the member for `cwd`, as the answering path does. Then add a test with a member-scoped answer seen from a different member.

Reviewer: sonnet-high

### Run Digest

- Response length: 2323 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 18
- Tokens — prompt / cached / cache write / completion / reasoning: 405472 / 335005 / 70453 / 9138 / not computed
- Duration: 62.9 s
- Cost: $0.41
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
