---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: amoeba
  number: 79
  url: https://github.com/ecorkran/amoeba/pull/79
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/79
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20270102
dateUpdated: 20270102
reviewedSha: 7ffb688f65082329b2abfa975d18069d0f0c35ff
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba/hub/calls.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba/hub/view_calls.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/tests/load/door_load_support.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/tests/load/message_load.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/tests/load/session_load.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba/hub/store_open.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba/store/store.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba/operations/name_by_id.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba/store/migrations.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/tests/load/window_load.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba/operations/write_to_session.py"
searches:
  - "grep CALL_ORDER|def open_hub_store|open_write_store|open_store in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src"
  - "grep def __init__|def __enter__|def __exit__|def close|journal_mode|busy_timeout|PRAGMA|BEGIN|def call_scope|def write|def read\\b|executescript in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba/store"
  - "grep CALL_ORDER|with .*open_(write_|read_)?store\\(\\) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba"
  - "grep open_hub_store|def open_page|def done\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/tests/hub/page_rig.py"
  - "grep session_body\\(|writer_body\\(|TOLD_GRACE_SECONDS|until_told|wait_until_asked|def worker in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/tests"
  - "grep os\\.replace|\\.rename\\(|\\.unlink\\(|store_path in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba"
  - "grep class SessionTickReply|high_seq|count=|def session_tick in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba/operations/steps"
  - "grep run\\.told|\\.told\\b|deliver|def asking_bodies|def turn_bodies in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/tests/load"
  - "grep load\\.(message_load|door_load_support)|from load\\.session_load|hold_the_bounds in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/tests"
  - "grep READ_SESSION\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/tests/load"
  - "grep WRITE_TO_SESSION|def _write_to_session|def write_to_session|\"sent\"|SENT in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba/operations"
  - "grep def (get_)?live_session|def prune_stale_sessions|stale_seconds|def close_undelivered in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba"
  - "grep def session_to_write_to|def send_to_session in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba/operations/session_words.py"
  - "grep FIRST_ASKING|ASKING_SESSIONS\\b.*=|WAITING_CASES\\b.*= in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/tests/load"
  - "grep def live_session\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-79-be5c286d/src/amoeba/store"
turns: 27
promptTokens: 779880
cachedTokens: 669831
cacheWriteTokens: 110031
completionTokens: 11642
durationSeconds: 77.8
costUsd: 0.625202
squadronVersion: 0.26.19
findings:
  - id: F001
    severity: pass
    category: performance-resource
    summary: "Opening the store before taking `CALL_ORDER`"
    location: "src/amoeba/hub/calls.py:408"
  - id: F002
    severity: pass
    category: test-debt
    summary: "New tests pin the ordering"
    location: "tests/hub/test_open_before_turn.py:35-63"
  - id: F003
    severity: note
    category: documentation-drift
    summary: "\"Opening takes no write lock\" has one exception"
    location: "src/amoeba/hub/calls.py:377-378"
---

# Review: code — PR #79

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.6252 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | tests/load/message_load.py:58-63 | The late extra write can target a session that has stopped ticking |

## Findings

### [PASS] Opening the store before taking `CALL_ORDER`

The new order is correct in both places (`calls.py:408` and `src/amoeba/hub/view_calls.py:101`):
- **Locking:** opening a current store reads the schema stamp without the writer lock (`src/amoeba/store/migrations.py:136-137`).
- **Release order:** the lock is released before the connection closes, and an open that fails never takes the lock.
- **Other callers:** the join and sign-in paths already opened the store first, so all four users of `CALL_ORDER` now agree.

Reviewer: sonnet-high

### [PASS] New tests pin the ordering

Both changed paths are covered, the machine call and the page write. With the old order, each test would record `[True]` and fail.

Reviewer: sonnet-high

### [NOTE] "Opening takes no write lock" has one exception

`open_hub_store` calls `name_by_id`, which takes a write transaction when any member is unnamed (`src/amoeba/operations/name_by_id.py:40-44`). In that case the wait now happens on SQLite's busy handler, outside `CALL_ORDER`. The function re-reads under the lock, so the result is still correct. The case should be rare, since it applies to stores migrated from schema 11 and the first open names the members.

Reviewer: sonnet-high

### Run Digest

- Response length: 1755 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 27
- Tokens — prompt / cached / cache write / completion / reasoning: 779880 / 669831 / 110031 / 11642 / not computed
- Duration: 77.8 s
- Cost: $0.63
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
