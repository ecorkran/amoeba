---
docType: review
layer: project
reviewType: code
slice: replay
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/321-slice.replay.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: fa2471c779fe48ff1bad828a32d8bdaacfb3a868
reviewedBlob: 03ee3b077f7b888d64e02d6ba6286ce1e3b80c29
reviewedBlobCurrent: true
revision_number: 2
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/operations/claude_call.py"
  - "tests/replay_tool/test_run.py"
  - "src/replay/report.py"
  - "tests/operations/test_claude_call.py"
  - "tests/replay_tool/test_label_prompt.py"
  - "src/amoeba/operations/stand_in_judge.py"
  - "src/replay/strong_model.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "tests/operations/test_stand_in_judge.py"
  - "src/replay/run.py"
searches:
  - "grep call_claude|ask_strong_model|errors=\"replace\"|UnicodeError in /Users/manta/source/repos/manta/amoeba"
  - "grep def run_ids|TEMPORARY_SUFFIX|def read_run|def write_run|run_ids\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep judge_hand_off|ask_model\\(|\\\\ud[89a-f]|surrogate|half a character in /Users/manta/source/repos/manta/amoeba"
  - "grep \\\\ud83d|ud800|surrogate|half a char|UnicodeError|UnicodeEncodeError|errors=\"replace\"|ensure_ascii in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/tests/replay_tool/test_run.py"
  - "grep half a character|half_a_character|\\\\ud83d in /Users/manta/source/repos/manta/amoeba/project-documents/user"
turns: 17
promptTokens: 323976
cachedTokens: 271482
cacheWriteTokens: 52482
completionTokens: 5163
durationSeconds: 39.8
costUsd: 0.290194
runId: run-20261228-p456-75a0f271
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "A run killed while being created breaks every later report"
    location: "src/replay/report.py:74-78"
  - id: F002
    severity: pass
    category: correctness
    summary: "Half-character replacement now covers every model call"
    location: "src/amoeba/operations/claude_call.py:76"
  - id: F003
    severity: pass
    category: test-debt
    summary: "Both added tests exercise the behaviour they name"
    location: "tests/replay_tool/test_run.py:238-263"
---

# Review: code — slice 321

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 2, closed 1

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.2902 |

## Earlier findings

Round diff: f84343c22952db3f022e3a6d4621bf926ebf7db0..fa2471c779fe48ff1bad828a32d8bdaacfb3a868.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/replay/report.py:74-78 | A run killed while being created breaks every later report | open | judge | claimed addressed over untouched src/replay/report.py:74-78 |
| F002 | CONCERN | src/replay/strong_model.py:39-40 | Entries with half a character can now be labelled but never judged | closed | judge | — |

## Findings

### [CONCERN] A run killed while being created breaks every later report
carried-from: 0

`write_run` makes `runs/<id>/` and then writes `run.json`. A kill between the two leaves an empty directory, because `open_set` removes only the `.tmp` file. `run_ids()` lists every directory, and `_newest_other_baseline` calls `read_run` on each one until it finds a baseline.

If the empty directory is newer than the newest baseline, or there is no baseline, every later `run` raises `ReplayError`. That happens after the judgements have been paid for.

The error text (`src/replay/kept.py`, `_read`) recommends `clear --yes`. That deletes the whole set, including the labels and entries whose transcripts are gone. `clear --run <id> --yes` would be enough. Skip directories without `run.json` in `run_ids()` or in the baseline search, and name `clear --run` for run files.

Reviewer: sonnet-high

### [PASS] Half-character replacement now covers every model call

The replacement moved from `ask_strong_model` into `call_claude`, so there is one copy of it. The label model and grader still get it, through `src/replay/strong_model.py:40`. The judge now gets it through `ask_model` (`src/amoeba/operations/stand_in_judge.py:49`), which both the hook (`src/amoeba/cli/stand_in_command.py:180`) and `run` (`src/replay/run.py:146`) use.

The `call_claude` docstring and the narrowed `UnicodeError` comment describe the new behaviour. No existing test in the searches I ran expects a half character to fail a call.

Reviewer: sonnet-high

### [PASS] Both added tests exercise the behaviour they name

- **Half a character:** the test goes through `run` end to end. It checks that the judgement did not fail and that the judge's prompt holds `?` where the half character was.
- **Killed run:** the test makes a run directory holding only `run.json.tmp`, with a name that sorts after any real run. The leftover-file and empty-run cleanup in `src/replay/files.py:148-163` should remove it before the report reads any run.

I did not run the tests; this review comes from reading the code.

Reviewer: sonnet-high

### Run Digest

- Response length: 1492 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 323976 / 271482 / 52482 / 5163 / not computed
- Duration: 39.8 s
- Cost: $0.29
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
