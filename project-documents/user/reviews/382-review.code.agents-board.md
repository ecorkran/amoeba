---
docType: review
layer: project
reviewType: code
slice: agents-board
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/382-slice.agents-board.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: 947fd376fbc64b4adeb9e2fb13d4b958a24b3e2a
reviewedBlob: e8d8d54b0b50b2a12b3ccf33943b9a6661e7486c
reviewedBlobCurrent: true
revision_number: 2
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/cli/report_turn_command.py"
  - "tests/test_page_vocabulary.py"
  - "page/src/data/constants.ts"
searches:
  - "grep class (SessionState|ReportSource)\\b|SessionState|ReportSource in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep class (SessionState|ReportSource)\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep log_unrecorded|report-turn|REPORT_FAILED|REPORT_LOG_NAME|HookError|not recorded in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class SessionReportOutcome in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep NOT_MEMBER|not_member in /Users/manta/source/repos/manta/amoeba"
  - "grep not_member|not member|no member's|report that (failed|found) in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices"
turns: 10
promptTokens: 162106
cachedTokens: 119028
cacheWriteTokens: 43070
completionTokens: 3042
durationSeconds: 20.7
costUsd: 0.216006
runId: run-20261225-p6-5ef27c36
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "The page copies hub vocabulary and the answer command with nothing comparing them"
    location: "page/src/data/constants.ts:44-68"
  - id: F002
    severity: pass
    category: test-debt
    summary: "Page session states and report sources are now compared with the hub's"
    location: "tests/test_page_vocabulary.py:41-45"
  - id: F003
    severity: pass
    category: documentation-drift
    summary: "Docstring matches what gets logged"
    location: "src/amoeba/cli/report_turn_command.py:11-15"
  - id: F004
    severity: note
    category: documentation-drift
    summary: "\"Found no session\" does not include `not_member`"
    location: "src/amoeba/cli/report_turn_command.py:11"
---

# Review: code — slice 382

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 3, closed 0

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.2160 |

## Earlier findings

Round diff: f69e4e21e646563c8c85598bc64d11b2e63c1d3b..947fd376fbc64b4adeb9e2fb13d4b958a24b3e2a.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | page/src/data/constants.ts:44-68 | The page copies hub vocabulary and the answer command with nothing comparing them | open | judge | claimed addressed over untouched page/src/data/constants.ts:44-68 |

## Findings

### [CONCERN] The page copies hub vocabulary and the answer command with nothing comparing them
carried-from: 0

The slice adds a parity test for `BoardState` only (`test_the_page_has_the_boards_states_in_the_hubs_order`). These other copies have none:

- `SessionOutcome`, `NO_SUCH_SESSION`, `QuestionState` and `AnsweredBy` in `constants.ts`.
- `QUESTION_WORDS` in `page/src/session/ThisCheckout.tsx:11`, a copy of the one in `cli/render/session.py`.
- `page/src/session/answer-command.ts`, a second implementation of `answer_command` and `shlex.quote`. Its test compares against hand-written strings, not against Python's output.

They match today. If Python gains a `QuestionState`, the page's `z.enum` rejects the whole session page as "not what this page expects". If the `answer` command's flags change, the page shows a command that does not work.

Extend the parity test to these enums. Check the answer command against cases produced by Python, or send the command string in `SessionQuestion`.

Reviewer: sonnet-high

### [PASS] Page session states and report sources are now compared with the hub's

The two added parameters resolve to real objects at `page/src/data/constants.ts:21` and `:29`, so `_page_enum` can extract both. The values match `store/vocabulary.py:143-158`: `working`, `waiting` and `idle` for `SessionState`, and `agent` and `hook` for `ReportSource`. The imports on line 19 are correct.

Reviewer: sonnet-high

### [PASS] Docstring matches what gets logged

The old text said any unrecorded report was logged. The new text names the cases the code logs: failures (lines 198 and 256), no session (lines 212 and 248), and a missing or malformed conversation id (line 251).

Reviewer: sonnet-high

### [NOTE] "Found no session" does not include `not_member`

"Found no session" means the `no_session` outcome only. `not_member` is also described as "No session, and the hook's checkout is no member's" (`src/amoeba/operations/steps/models_report.py:95`), but it deliberately logs nothing, as slice 381's design specifies. The sentence is accurate if read as the outcome name, so no change is required.

Reviewer: sonnet-high

### Run Digest

- Response length: 1410 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 10
- Tokens — prompt / cached / cache write / completion / reasoning: 162106 / 119028 / 43070 / 3042 / not computed
- Duration: 20.7 s
- Cost: $0.22
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
