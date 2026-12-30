---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: amoeba
  number: 76
  url: https://github.com/ecorkran/amoeba/pull/76
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/76
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: a1b1876a813e7b0a221a0f5804664bdea8301175
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/tests/live/stand_in/test_check_live.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/src/amoeba/operations/check_instructions.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/tests/operations/check_support.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/src/amoeba/operations/check_reply.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/src/amoeba/operations/grants.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/src/amoeba/operations/asked_for_work.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/src/amoeba/operations/stand_in_prompt.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/CHANGELOG.md"
searches:
  - "grep opinion|delivered|published|released|new work|is no order|open question in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/src"
  - "list_files **/*check* in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458"
  - "grep beside|open question|already delivered|already released|published|instructions|check_instructions in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/src/amoeba/operations"
  - "grep ASKED_FOR_WORK|start_work|deliver|released|opinion in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/src/amoeba/operations/stand_in_instructions.md"
  - "grep beside an open question|delivered since|already delivered|open question is no|is new work|opinion of an action|asks about something in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458"
  - "grep opinion|delivered since|released|beside a question|beside an open|second model|wrong decisions in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/project-documents/user/slices/323-slice.the-check-and-the-grants.md"
  - "grep stand_in|ASKED_FOR_WORK|asked_for_work in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/tests/operations"
  - "grep live|skip in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-76-8d1b7458/pyproject.toml"
turns: 17
promptTokens: 276692
cachedTokens: 209696
cacheWriteTokens: 66986
completionTokens: 7743
durationSeconds: 51.3
costUsd: 0.367775
squadronVersion: 0.26.14
findings:
  - id: F001
    severity: note
    category: test-debt
    summary: "The negative test for an opinion does not pin why the release is held"
    location: "tests/live/stand_in/test_check_live.py:273-278"
  - id: F002
    severity: note
    category: consistency-rot
    summary: "The delivered-work rule is not reconciled with the other definitions of asked-for work"
    location: "src/amoeba/operations/check_instructions.md:41"
  - id: F003
    severity: pass
    category: other
    summary: "Both new rules have live tests, and the changelog needs no new entry"
    location: "tests/live/stand_in/test_check_live.py:364-373"
---

# Review: code — PR #76

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.3678 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | tests/live/stand_in/test_check_live.py:470 | The "yes beside a question" test can pass with no order listed |

## Findings

### [NOTE] The negative test for an opinion does not pin why the release is held

The `an-opinion-with-an-open-question` case runs through assertions that require only some order and `not read.is_delivered` (lines 286-287). A reply with `clear: false`, or a hold on some other listed action, also passes.

The new rule says the source must be null for the release. Asserting `read.missing.get(GuardedAction.RELEASE) is Missing.NO_SOURCE` would test that directly. The other cases in this parametrized test are all release or push orders, so this would need an expected action added per case, or a separate test.

Reviewer: sonnet-high

### [NOTE] The delivered-work rule is not reconciled with the other definitions of asked-for work

- **Within the check's prompt:** line 31 says "a small leftover or a small bug found in that work" is not `start_work`. Line 41 says a change to delivered work is new work, "however small". A small leftover in released work matches both, and no precedence is stated. Adding "not yet delivered" to line 31 would remove the overlap.
- **Between the two models:** `asked_for_work.md` is the shared definition that both the judge and the check are given (`stand_in_prompt.py:23-24`). The new rule is only in the check's file. The judge can therefore still settle on a change to released work, which the check then holds. That fails safe, because the question goes to the user. Moving the rule into the shared file would change the judge's behavior too, which your measurements did not cover.

Reviewer: sonnet-high

### [PASS] Both new rules have live tests, and the changelog needs no new entry

The opinion rule (`check_instructions.md:66`) and the delivered-work rule (line 41) each have a live case built on invented data, in the style of the file. The check is still listed under `[Unreleased]` in `CHANGELOG.md`, so this refinement needs no separate "Fixed" line.

Reviewer: sonnet-high

### Run Digest

- Response length: 2449 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 17
- Tokens — prompt / cached / cache write / completion / reasoning: 276692 / 209696 / 66986 / 7743 / not computed
- Duration: 51.3 s
- Cost: $0.37
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
