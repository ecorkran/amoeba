---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: amoeba
  number: 77
  url: https://github.com/ecorkran/amoeba/pull/77
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/77
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 8cd76b48dfc89c8143494c0d640dd4fdfb727b23
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/src/amoeba/store/sql_cases.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/src/amoeba/store/case_ends.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/tests/load/window_load.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/tests/load/session_load.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/tests/load/door_load_support.py"
searches:
  - "grep SELECT_AGING_QUESTIONS|AGE_CASES|cases_closing|wait_until_asked|asking_bodies|seen\\.calls|\\.calls\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897"
  - "grep cases_closing|cases_judging|cases_expires in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/src"
  - "grep def test_every_statement|def test_.*sweep|def test_.*index|EXPLAIN in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/tests/store/test_cases_ends.py"
  - "grep def asking_bodies|ASKING_SESSIONS|FIRST_TICK_POLL_SECONDS|SESSION_LOAD_SECONDS|MAX_CALL_SECONDS\\b|FIRST_ASKING in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/tests/load"
  - "grep closes_at in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/src"
  - "grep _tell_of_age|NoticeEvent\\.AGED|SELECT_NOTICES|FROM notices|ORDER BY notice in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/src"
  - "grep def session_body|def worker|def writer_body|def load_timings|STALE_TICKS\\b|def client_of|daemon|stop_at in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/tests/load"
  - "grep ORDER BY [a-z_.]*case_id in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/src/amoeba/store"
  - "grep case_id\\s+INTEGER in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/src/amoeba/store/schema"
  - "grep session_end|live_session_of|def _session_of|stale_seconds in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/src/amoeba/operations/needs_you.py"
  - "grep wait_until_asked|SessionRun\\b.*told|\\.told\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/tests/load"
  - "grep def read_with_every_window|def time_looked_at|session_stale_seconds|def live_session_of|def needs_you in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/src/amoeba"
  - "grep stop_at in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-77-d29c2897/tests/load/case_load.py"
turns: 19
promptTokens: 405945
cachedTokens: 341445
cacheWriteTokens: 64486
completionTokens: 10156
durationSeconds: 68.9
costUsd: 0.395249
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: pass
    category: performance-resource
    summary: "The aging-question query now follows its index"
    location: "src/amoeba/store/sql_cases.py:158-162"
  - id: F002
    severity: pass
    category: test-debt
    summary: "The query-plan test covers the fixed statement"
    location: "tests/store/test_cases_ends.py:521"
  - id: F003
    severity: pass
    category: test-debt
    summary: "Asking reports are timed separately under the same limit"
    location: "tests/load/session_load.py:298"
  - id: F004
    severity: note
    category: consistency-rot
    summary: "`missing` also holds unexpected sessions"
    location: "tests/load/window_load.py:298"
---

# Review: code — PR #77

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $0.3952 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | tests/load/session_load.py:253 | The new wait can move the `needs_you` measurement past the end of the load |

## Findings

### [PASS] The aging-question query now follows its index

- **Index match:** `cases_closing` is a partial index on `(closes_at) WHERE state = 'for_pm'` (`030_case_answers.sql:149`). `case_id` is the `INTEGER PRIMARY KEY`, so `ORDER BY closes_at, case_id` matches the index's own order.
- **Callers:** the only user is `_tell_of_age` (`src/amoeba/store/case_ends.py:240-260`). It handles each row on its own, so the new order only changes which notice is written first, now the one that fell due first.
- **Comment:** it explains why the order is there.

Reviewer: sonnet-high

### [PASS] The query-plan test covers the fixed statement

The new parameter runs `SELECT_AGING_QUESTIONS` through `EXPLAIN QUERY PLAN`. It requires `cases_closing` and rejects a plain `SCAN cases` step, which guards against this regression returning.

Reviewer: sonnet-high

### [PASS] Asking reports are timed separately under the same limit

The asking reports moved from `seen.calls` to `seen.asked` and are still held to `MAX_CALL_SECONDS`. No limit was loosened. The wait also stops early if any thread has recorded an error.

Reviewer: sonnet-high

### [NOTE] `missing` also holds unexpected sessions

`missing` is a symmetric difference, so it contains both sessions that were expected and absent and sessions that appeared but weren't expected. A name such as `mismatched` would keep a failure message from misleading.

Reviewer: sonnet-high

### Run Digest

- Response length: 1954 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 19
- Tokens — prompt / cached / cache write / completion / reasoning: 405945 / 341445 / 64486 / 10156 / not computed
- Duration: 68.9 s
- Cost: $0.40
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
