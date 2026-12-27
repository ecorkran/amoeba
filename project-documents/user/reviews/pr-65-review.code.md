---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: amoeba
  number: 65
  url: https://github.com/ecorkran/amoeba/pull/65
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/65
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: bea24a442d8c49282cd92c0bac2ce89047186f1b
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-65-067496bd/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-65-067496bd/tests/store/test_activity_plans.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-65-067496bd/src/amoeba/store/sql_activity_filters.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-65-067496bd/src/amoeba/store/sql_activity.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-65-067496bd/src/amoeba/store/sql_activity_sources.py"
searches:
  - "grep memberships_by_program|held\\b|AS held|EXISTS in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-65-067496bd/src"
  - "grep memberships|held|EXISTS|Source\\(|_clause|index= in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-65-067496bd/src/amoeba/store"
  - "grep memberships_by_program|CREATE TABLE memberships in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-65-067496bd"
turns: 8
promptTokens: 153408
cachedTokens: 108841
cacheWriteTokens: 44559
completionTokens: 3470
durationSeconds: 27.1
costUsd: 0.225207
squadronVersion: 0.26.6
findings:
  - id: F001
    severity: pass
    category: test-debt
    summary: "The extra step is matched exactly and the other checks still apply"
    location: "tests/store/test_activity_plans.py:75-86"
  - id: F002
    severity: note
    category: test-debt
    summary: "The allowance covers every statement, not only member-plus-program ones"
    location: "tests/store/test_activity_plans.py:76-77"
---

# Review: code — PR #65

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.2252 |

## Findings

### [PASS] The extra step is matched exactly and the other checks still apply

- **Exact match:** only the whole `MEMBERSHIP_FIRST` string is dropped, and only when it is the first step.
- **Remaining checks:** the next step must still be `SEARCH r USING` the source's index, bounded at both ends. Every later step must still be in `ALLOWED_STEPS` with no `AUTOMATIC` index, so a scan or a temp B-tree sort still fails.
- **"Single row" comment:** `memberships_by_program` is a unique index on `(program_id, member_id)` (`src/amoeba/store/schema/017_memberships.sql:21`), so the comment at lines 34-36 is right that a lookup by the whole key returns at most one row.
- **Where the step can come from:** it needs both keys of a `memberships` lookup to be fixed before the search. In `in_program` (`src/amoeba/store/sql_activity_filters.py:20-28`), that can happen when a single-column member filter fixes the column the `EXISTS` refers to. This fits the PR's explanation.

Reviewer: sonnet-high

### [NOTE] The allowance covers every statement, not only member-plus-program ones

The comment ties the leading lookup to the case where both a member and a program are given. The code accepts it for any statement, including bound statements and unfiltered ones. I saw no current clause that would produce it there, and the rest of the plan is checked either way, so no change is needed.

Reviewer: sonnet-high

### Run Digest

- Response length: 1691 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 8
- Tokens — prompt / cached / cache write / completion / reasoning: 153408 / 108841 / 44559 / 3470 / not computed
- Duration: 27.1 s
- Cost: $0.23
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
