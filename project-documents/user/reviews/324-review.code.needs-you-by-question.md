---
docType: review
layer: project
reviewType: code
slice: needs-you-by-question
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/324-slice.needs-you-by-question.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: b5ee6d1bf13a4dd1b152a36068838119e5d48dcd
reviewedTree: 973cc1e17d6b8d06e38bb980b90f749ad54c40ad
reviewedBlob: 4cda5605b5fdd39f2e9d5c0932612bd7ae125efb
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "tests/live/channels/test_reports_live.py"
  - "tests/live/channels/signed_in_page.py"
  - "tests/live/channels/world.py"
  - "tests/live/claude_sessions.py"
  - "src/amoeba/store/case_list.py"
  - "src/amoeba/store/sql_case_list.py"
  - "src/amoeba/cli/turn_events.py"
  - "tests/live/channels/harness.py"
  - "project-documents/user/slices/324-slice.needs-you-by-question.md"
searches:
  - "grep _listed|_waiting|LISTED_COLUMNS|LIST_CASES|sql_case_list in /Users/manta/source/repos/manta/amoeba"
  - "grep def confirm_push|def hook_reports|class HookReport|def session_in|def sessions_of|def wait_until|def _started|PROMPTED_CALL_WAIT_SECONDS\\s*[:=] in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep _waiting|_listed|_LISTED|LIST_CASES|sql_case_list in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep channel_world|confirm_push|PROMPTED_CALL_WAIT_SECONDS|def session_of|test_reports_live in /Users/manta/source/repos/manta/amoeba/tests/live/channels"
  - "grep channel event|a_turn_that_a_channel|UserPromptSubmit in /Users/manta/source/repos/manta/amoeba"
  - "grep event that the session reports|channel event|reports that it works|live test|test_reports_live|D2 in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep woken|channel.event|channel event|UserPromptSubmit in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/324-slice.needs-you-by-question.md"
  - "grep says it works|reports that it works|until it (reports|says)|reports working|`working` in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/324-slice.needs-you-by-question.md"
  - "grep as_channel|channel_world|live/channels|AMOEBA_LIVE_CHANNEL_MODEL|waiting session|left out in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/324-slice.needs-you-by-question.md"
  - "grep ^(from|import) |^def code_of in /Users/manta/source/repos/manta/amoeba/tests/browser/page_support.py"
  - "grep signed_in_page|confirm_push in /Users/manta/source/repos/manta/amoeba/tests"
turns: 21
promptTokens: 408407
cachedTokens: 346406
cacheWriteTokens: 61985
completionTokens: 5722
durationSeconds: 40.1
costUsd: 0.341217
runId: run-20261231-p456-3b21308a
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "An earlier answered, dismissed or aged case can hide a later wait"
    location: "src/amoeba/operations/needs_you_cases.py:237-240"
  - id: F002
    severity: pass
    category: documentation-drift
    summary: "Comment now names the function that reads the columns"
    location: "src/amoeba/store/sql_case_list.py:14"
  - id: F003
    severity: pass
    category: test-debt
    summary: "The new live test can tell the two outcomes apart"
    location: "tests/live/channels/test_reports_live.py:140-157"
---

# Review: code — slice 324

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 2, closed 0

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.3412 |

## Earlier findings

Round diff: 95a65f0d9e334ad5a2d55b9ab9b03833dd974bbc..b5ee6d1bf13a4dd1b152a36068838119e5d48dcd.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/amoeba/operations/needs_you_cases.py:237-240 | An earlier answered, dismissed or aged case can hide a later wait | open | judge | claimed addressed over untouched src/amoeba/operations/needs_you_cases.py:237-240 |

## Findings

### [CONCERN] An earlier answered, dismissed or aged case can hide a later wait
carried-from: 0

`_part_of_session` returns `None` when any case of the conversation was dealt with after the session's last report that was not `waiting` (`SELECT_LAST_WORKED`, `src/amoeba/store/sql_case_list.py:49-52`). It does this even if the session has started a new wait since that case closed.

The hooks report `working` only on `UserPromptSubmit` and after a question dialog (`src/amoeba/cli/turn_events.py:65-67`). A turn started by the pushed answer itself may report no `working` at all. I did not verify whether Claude Code fires `UserPromptSubmit` for a turn woken by a channel event; `pr-60-review.code.md:128` records the same open question.

If it does not fire, after case A is answered and the session is told:

- **Nothing asked:** the next turn's case B has `needs: nothing`. B is not listed, and A hides the session. D3 says such a session stays listed.
- **Settled but reply lost:** B is `settled`, and A hides the session. D2 says it stays listed.
- **Question dialog:** the new `waiting` report does not undo the hiding.
- **Permission prompt:** `_superseded` (`src/amoeba/operations/steps/report.py:93-97`) drops the line-less `waiting`, because the newest report is already `waiting`. The session is blocked on the user and appears nowhere in the list.

A possible fix is to let an ended case hide only the wait it closed. `_session_entries` already holds `report.reported_at`, so require the case to have closed at or after it. That does not cover the permission prompt, which needs its own handling, for example by not superseding it once a case has closed since the last `waiting`.

`tests/operations/test_needs_you_case_sessions.py` covers a second wait only with a `working` report in between. Add one without it for each of the situations above, and check the channel-turn hook behaviour in the live tier.

Reviewer: sonnet-high

### [PASS] Comment now names the function that reads the columns

The comment now points to `store.case_list._waiting`, which does read the columns by position (`src/amoeba/store/case_list.py:149-175`). The column order matches indices 0–14 there. The old name `_listed` no longer exists under `src/amoeba/store`.

Reviewer: sonnet-high

### [PASS] The new live test can tell the two outcomes apart

The test asserts that the first hook report is `working` with no line. In `src/amoeba/cli/turn_events.py:62-70`, `UserPromptSubmit` produces exactly that report. If a channel event did not fire it, I would expect the first report to be the turn-end one instead, and the assertion would fail.

The other parts also hold up:
- `_started` waits for a live session before the note is sent.
- `confirm_push` (`tests/live/channels/signed_in_page.py:78-99`) sends the note without typing a prompt.
- The session is terminated in `finally`.

Reviewer: sonnet-high

### Run Digest

- Response length: 1240 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 21
- Tokens — prompt / cached / cache write / completion / reasoning: 408407 / 346406 / 61985 / 5722 / not computed
- Duration: 40.1 s
- Cost: $0.34
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
