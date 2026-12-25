---
docType: review
layer: project
reviewType: code
slice: session-report
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/381-slice.session-report.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: d14e40f4406447303a6a460ee0f0d140355bb845
reviewedBlob: 975b169d925fd815839444f74e93d108ac522a9b
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "tests/cli/test_claude_hooks.py"
  - "tests/operations/test_list_sessions.py"
  - "tests/operations/test_client_process.py"
  - "src/amoeba/operations/steps/session.py"
  - "project-documents/user/tasks/381-tasks.session-report.md"
  - "tests/operations/test_status_sessions.py"
  - "src/amoeba/operations/client_process.py"
  - "tests/store/test_session_reports.py"
searches:
  - "grep RETIRED_START_GATE|MONITOR_PRE|def apply_hooks|def stale_events|starter|STARTER|def add_report|session_stale_seconds in /Users/manta/source/repos/manta/amoeba"
  - "grep prune_stale_sessions|session_reports?\\b|DELETE FROM session|def upsert_session|back from sleep|woke|asleep|sleep in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep (?i)sleep|last report|prune in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep sleep|slept|woke|wakes_again|after_stale|back in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep after_the_session|row_is_gone|delete_session|prune_stale_sessions in /Users/manta/source/repos/manta/amoeba/tests/store/test_session_reports.py"
  - "grep start.gate|PreToolUse|-bash|PostToolUse in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/381-tasks.session-report.md"
turns: 15
promptTokens: 405590
cachedTokens: 339565
cacheWriteTokens: 66011
completionTokens: 4751
durationSeconds: 31.8
costUsd: 0.346956
runId: run-20261224-p6-7892d745
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The `Stop` hook overwrites the agent's own `waiting` report"
    location: "src/amoeba/cli/turn_events.py:101"
  - id: F002
    severity: pass
    category: other
    summary: "The added cases match the code and the slice tasks"
    location: "tests/cli/test_claude_hooks.py:220-230"
  - id: F003
    severity: note
    category: test-debt
    summary: "The sleep test never removes the session row"
    location: "tests/operations/test_list_sessions.py:137-158"
---

# Review: code — slice 381

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 2, closed 0

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.3470 |

## Earlier findings

Round diff: 5d04f279b3c814e2ccc4650f104973467dd828e9..d14e40f4406447303a6a460ee0f0d140355bb845.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/amoeba/cli/turn_events.py:101 | The `Stop` hook overwrites the agent's own `waiting` report | open | judge | — |

## Findings

### [CONCERN] The `Stop` hook overwrites the agent's own `waiting` report
carried-from: 0

The server instructions tell the agent to report `waiting`, with what it needs, before ending a turn that hands something to the user. In Claude Code, the stand-in then reports the turn's end a few seconds later, and that report replaces the agent's:

- **No pattern match:** if the closing message doesn't match `HANDOFF_PATTERN` (`src/amoeba/operations/stand_in.py:36`), `turn_end` returns `idle`. For example, "Paste the token into `.env` and tell me when that's done." has no `?` and no listed phrase.
- **Recorded anyway:** `_superseded` (`src/amoeba/operations/steps/report.py:78-94`) only drops older hook reports and line-less `waiting` reports. An `idle` hook report therefore always replaces an agent's `waiting`.
- **Result:** the list shows `idle` for a session that is waiting on the user, which is the case this slice exists to show.
- **When the pattern does match:** the agent's "what I need" line is still replaced by the last matching line of the closing message.

The same lack of ranking between sources allows a narrower race. A delayed `UserPromptSubmit` child, for instance one retrying after `no_session`, can land after the agent's `working` report and clear its line.

The code follows D5's table, so a fix needs a design update too. One option: a `Stop` report of `idle` does not replace an agent's `waiting` made since the turn's last prompt. Add a test for that sequence.

Reviewer: sonnet-high

### [PASS] The added cases match the code and the slice tasks

- **Start gate:** the new test matches the case the task file names at `project-documents/user/tasks/381-tasks.session-report.md:251`. It puts the retired gate ahead of the other tool's entry. The existing test at `tests/cli/test_claude_hooks.py:109-131` has them the other way round.
- **`-bash`:** the new case at `tests/operations/test_client_process.py:43` is handled by the code. `parse_ps` strips the leading `-` (`src/amoeba/operations/client_process.py:49`), and `bash` is in `STARTER_PROGRAMS`.

Reviewer: sonnet-high

### [NOTE] The sleep test never removes the session row

The test makes the heartbeat stale and then refreshes it with `upsert_session`, so the row exists throughout. `asleep == ()` therefore tests only the liveness filter.

In production, a tick runs `prune_stale_sessions` before it upserts (`src/amoeba/operations/steps/session.py:64`), so a stale row is deleted and then recreated.

A report surviving that deletion is already covered at store level (`tests/store/test_session_reports.py:137-152`), so no change is needed.

Reviewer: sonnet-high

### Run Digest

- Response length: 1425 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 15
- Tokens — prompt / cached / cache write / completion / reasoning: 405590 / 339565 / 66011 / 4751 / not computed
- Duration: 31.8 s
- Cost: $0.35
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
