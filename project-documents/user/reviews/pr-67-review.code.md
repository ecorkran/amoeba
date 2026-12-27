---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: amoeba
  number: 67
  url: https://github.com/ecorkran/amoeba/pull/67
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/67
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: 0f12539865a697c1034cbd5fd7dba1d2c85c8ac6
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/config/user_config.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/store/sql_local_work.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/store/work.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/store/question_closing.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/store/sql.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/store/answers.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/operations/question_judge.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/operations/answer.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/store/machine_removal.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/hub/call_work.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/operations/steps/work.py"
searches:
  - "grep user_config_from_text|load_user_config|SELECT_RESUME_WORK|answers_without_outcome in ."
  - "grep \\banswers\\b.*(ALTER|DROP|RENAME|CREATE)|(ALTER|DROP|CREATE) (TABLE|INDEX|UNIQUE INDEX).*answers|resume_outcome in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/store"
  - "grep ModelAlias|RulesPath|def _?check_rules_path|def _?check_alias in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/answering/settings.py"
  - "grep migration_files\\(\\)\\[|schema_version|EXPECTED_SCHEMA_VERSION|\\b25\\b.*schema|schema 25 in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b"
  - "grep deps\\.config|load_config\\(|\\.config\\(\\)|user_config\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba"
  - "grep answers_without_outcome|migration 0?2[456]|Schema 2[456]|schema 2[456]|02[456]_|parsed (once|again) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b"
  - "grep def build_schema_24_store|INSERT INTO answers|def dump_tables in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/tests/store"
  - "grep resume_work\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/tests"
  - "grep RECORD_RESUME|SET_RESUME|RETRACT|record_resume_outcome|def retract|def record_answer in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/store"
  - "grep close_question|mark_not_delivered|retract_answer|record_answer\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba"
  - "grep open_rows_of_machine|sweep_candidates_on_machine|open_rows_of_run_on_machine|unread|SELECT_UNREAD_ANSWERS in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba"
  - "grep CREATE (UNIQUE )?INDEX \\w+ ON (questions|wakes|messages|answers)|CREATE TABLE questions|PRIMARY KEY \\(run_id, paused_at\\)|WHERE state|ON questions in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/store/schema"
  - "grep answers_of_question|questions_machine_state|messages_sent|Migration 02[345]|Schema version|schema version in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/docs"
  - "grep latest|superseded|record_resume|mark_not_delivered in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba/operations/steps/resume.py"
  - "grep def param_problem in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-67-c0dc3c1b/src/amoeba"
turns: 27
promptTokens: 991528
cachedTokens: 887000
cacheWriteTokens: 104504
completionTokens: 10151
durationSeconds: 74.5
costUsd: 0.609929
squadronVersion: 0.26.8
findings:
  - id: F001
    severity: note
    category: performance-resource
    summary: "Replaced answers stay in the \"no outcome\" index for good"
    location: "src/amoeba/store/schema/026_answers_without_outcome.sql:4-9"
  - id: F002
    severity: pass
    category: performance-resource
    summary: "The resume-work query returns the same rows and no longer starts from every question"
    location: "src/amoeba/store/sql_local_work.py:75-89"
  - id: F003
    severity: pass
    category: performance-resource
    summary: "Keeping the last parsed config is safe"
    location: "src/amoeba/config/user_config.py:262-276"
---

# Review: code — PR #67

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.6099 |

## Findings

### [NOTE] Replaced answers stay in the "no outcome" index for good

The migration comment says almost every stored answer has its outcome, so the index holds a few rows however many answers there are. One kind of answer never gets an outcome:

- `add_pm_answer` (`src/amoeba/store/answers.py:129-161`) inserts a new answer without touching the earlier one.
- The paths I read that set `not_delivered` act only on the latest answer: dismiss, the close sweep and `hub rm` (`src/amoeba/store/machine_removal.py:34-37`).
- So if the PM answers again before the first answer's resume is claimed, the first row keeps `resume_outcome IS NULL` permanently.

Each such row is then read on every machine call: an index entry, a `questions` lookup and the `MAX(seq)` subquery, which discards it. The count grows only when someone re-answers by hand, so the cost stays small and no change is needed now. The comment is slightly stronger than the code guarantees. The same "few" wording is at `src/amoeba/store/sql_local_work.py:71`.

Reviewer: sonnet-high

### [PASS] The resume-work query returns the same rows and no longer starts from every question

- **Results:** `CROSS JOIN ... ON` only fixes the join order, so the rows returned are the same as before.
- **Partial index:** the `WHERE` clause still includes `answers.resume_outcome IS NULL`, so `INDEXED BY answers_without_outcome` is usable.
- **Lookups and order:** `questions` is found by its primary key and the subquery can use `answers_of_question`. Ordering by `seq` matches the index.
- **Rest of the work flag:** the held-question and dead-claim queries filter on `(machine_id, state)`, which `questions_machine_state` indexes.

The plan test in `tests/store/test_migration_026.py` guards the join order, and the migration test checks that only the index is added and no row changes.

Reviewer: sonnet-high

### [PASS] Keeping the last parsed config is safe

- **Key:** the cache is keyed on the path and the full text, and the file is still read on every call, so an edit takes effect at once.
- **Shared object:** `UserConfig` and `NotAuthorizedItem` are frozen and their collections are tuples, so callers can share one instance.
- **Errors:** `lru_cache` does not store raised exceptions, so a bad file is parsed again each time.
- **Other caller:** adoption validates the laptop's text through the same function (`src/amoeba/hub/adoption.py:131`). That only evicts the single entry, costing one re-parse.

The new test covers both an unchanged file (parsed once) and a changed one (parsed again).

Reviewer: sonnet-high

### Run Digest

- Response length: 2865 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 991528 / 887000 / 104504 / 10151 / not computed
- Duration: 74.5 s
- Cost: $0.61
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
