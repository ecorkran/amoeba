---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: amoeba
  number: 71
  url: https://github.com/ecorkran/amoeba/pull/71
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, shell.md, sql.md, testing.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/71
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: aec68b7d20fc412f5849d8fcdaa8cfe334e40f6e
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/src/amoeba/operations/steps/case_grants.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/src/amoeba/store/case_orders.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/src/amoeba/store/decisions.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/tests/load/case_load.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/tests/load/orders_load.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/tests/store/test_case_orders.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/tests/load/test_door_steps_load.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/src/amoeba/store/memberships.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/tests/load/session_load.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/project-documents/user/tasks/323-tasks.the-check-and-the-grants.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/project-documents/user/slices/323-slice.the-check-and-the-grants.md"
searches:
  - "grep uses_in|programs_of|_decision\\(|seed_ordering_session|next_orders|SETTLED_IN_SESSION|ORDERS_MAX|_decode\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925"
  - "grep case_body|seed_cases|hold_case_bounds|SESSION_LOAD_SECONDS|SESSIONS\\b|CASE_PERIOD|MAX_CALL_SECONDS in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/tests/load"
  - "grep load|tmpfs|TMPDIR|basetemp|shm in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/.github"
  - "grep SELECT_ORDERS in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/src/amoeba/store/sql_cases.py"
  - "grep as many (and as long )?as|orders_load|most orders|ORDERS_MAX|every five seconds|as they can be|most (a|the) decision in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/project-documents/user"
  - "grep programs in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/tests/store/test_decisions.py"
  - "grep answers_since|\\.programs\\b|\\[\"programs\"\\] in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/tests"
  - "grep load case|the load|tests/load in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/project-documents/user"
  - "grep requires-python|pydantic in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/pyproject.toml"
  - "grep (?i)load|MAX_CALL_SECONDS|2 seconds|2\\.0 s in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/project-documents/user/slices/323-slice.the-check-and-the-grants.md"
  - "grep uses_in|records if|if records in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/tests/operations"
  - "grep START_SPREAD_SECONDS|def wait_for_first_tick in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-71-467ae925/tests/load"
turns: 24
promptTokens: 610344
cachedTokens: 534543
cacheWriteTokens: 75785
completionTokens: 10248
durationSeconds: 71.4
costUsd: 0.461023
squadronVersion: 0.26.14
findings:
  - id: F001
    severity: pass
    category: performance-resource
    summary: "Reading only the used fields of stored orders keeps the behaviour"
    location: "src/amoeba/store/case_orders.py:91-113"
  - id: F002
    severity: pass
    category: performance-resource
    summary: "Program lookups are cached only within one read"
    location: "src/amoeba/store/decisions.py:141-144"
  - id: F003
    severity: note
    category: test-debt
    summary: "Orders at the limit are now under load in one session only"
    location: "tests/load/case_load.py:152"
  - id: F004
    severity: note
    category: consistency-rot
    summary: "`_decode` uses `orders` for the adapter"
    location: "src/amoeba/store/case_orders.py:116-120"
  - id: F005
    severity: note
    category: documentation-drift
    summary: "The cache comment is hard to follow"
    location: "src/amoeba/store/decisions.py:142"
---

# Review: code — PR #71

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $0.4610 |

## Findings

### [PASS] Reading only the used fields of stored orders keeps the behaviour

`uses_in` still keeps only grants from the user's words that have a number, and the earliest case still wins. A damaged list still raises `StoreRowError` without showing the stored text. `tests/store/test_case_orders.py` covers the earliest case, other sessions, declined cases and damaged rows.

The narrower `_USES` adapter no longer rejects a row that lacks only fields such as `on` or `words`, although `orders_of` still does.

Skipping the read when `records` is empty (`src/amoeba/operations/steps/case_grants.py:99`) is safe, because `Facts.uses` is built only by iterating `records`. One side effect is that a damaged stored list no longer fails a settlement in which no order rests on the user's words.

Reviewer: sonnet-high

### [PASS] Program lookups are cached only within one read

The cache is created on each `answers_since` call, and the tuple is built before the function returns, so nothing stale outlasts the transaction. `tests/store/test_decisions.py:94-99` checks that two answers get their own members' programs.

Reviewer: sonnet-high

### [NOTE] Orders at the limit are now under load in one session only

Only session 0 sends 20 orders, and the other 49 send two. Session 0 also has a start offset of zero and makes only about four cases in the 20-second run. The load therefore no longer shows how the hub behaves when many sessions settle orders at the limit at once.

The single-call case is still covered: `tests/load/test_door_steps_load.py:162` seeds with the default `ORDERS_MAX` and settles on the idle hub. Slice 323's load criterion (design line 412) is also still met by session 0. The PR description states the reduction openly.

Reviewer: sonnet-high

### [NOTE] `_decode` uses `orders` for the adapter

In this module `orders` otherwise means a list of orders or its stored JSON text, including in the calling loop at lines 106-108. Here it is a `TypeAdapter`, so `adapter` would be a clearer name.

Reviewer: sonnet-high

### [NOTE] The cache comment is hard to follow

"Each member's once: many answers, few members, and a statement for each" does not say what is done once or what the statement is for. Something like "Query each member's programs once, not once per answer" would be clearer.

Reviewer: sonnet-high

### Run Digest

- Response length: 2622 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 24
- Tokens — prompt / cached / cache write / completion / reasoning: 610344 / 534543 / 75785 / 10248 / not computed
- Duration: 71.4 s
- Cost: $0.46
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
