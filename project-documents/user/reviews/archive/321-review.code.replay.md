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
reviewedSha: f84343c22952db3f022e3a6d4621bf926ebf7db0
reviewedBlob: 03ee3b077f7b888d64e02d6ba6286ce1e3b80c29
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/operations/claude_call.py"
  - "src/replay/calls.py"
  - "src/replay/files.py"
  - "src/replay/label.py"
  - "src/replay/run.py"
  - "src/replay/commands.py"
  - "src/replay/git_calls.py"
  - "src/replay/installed.py"
  - "src/amoeba/operations/case_models.py"
  - "src/amoeba/operations/stand_in_judge.py"
  - "src/replay/strong_model.py"
  - "src/replay/settings.py"
  - "src/replay/grade.py"
  - "src/replay/past_repo.py"
  - "tests/operations/test_stand_in_judge.py"
  - "tests/replay_tool/test_run.py"
searches:
  - "grep run_ids|read_run\\(|model=None|model: str \\| None|CaseReason\\.|apart_from_the_terminal|call_claude|run_calls|ask_strong_model|SIGINT|EXIT_STOPPED in /Users/manta/source/repos/manta/amoeba/src"
  - "grep model in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/cases.py"
  - "grep runs|run_info|results\\( in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep surrogate|half a character|\\\\ud8|errors=\"replace\"|errors=\"backslashreplace\"|errors=\"surrogate in /Users/manta/source/repos/manta/amoeba"
  - "grep def build_prompt in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in.py"
  - "grep def open_judging|def open_left|def open_for_pm|def open_unjudged|model=|None, *# model|\\.model\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/cases.py"
  - "grep TEMPORARY_SUFFIX|def write_through_rename in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/atomic_file.py"
  - "grep def contained_popen in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep SIGHUP|SIGTERM|SIGQUIT|killpg|start_new_session in /Users/manta/source/repos/manta/amoeba/src"
  - "grep interrupt|Ctrl-C|SIGINT|killed|half a character in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/321-slice.replay.md"
turns: 27
promptTokens: 505483
cachedTokens: 430207
cacheWriteTokens: 75262
completionTokens: 11423
durationSeconds: 80.2
costUsd: 0.460361
runId: run-20261228-p456-75a0f271
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "A run killed while being created breaks every later report"
    location: "src/replay/report.py:74-78"
  - id: F002
    severity: concern
    category: correctness
    summary: "Entries with half a character can now be labelled but never judged"
    location: "src/replay/strong_model.py:39-40"
---

# Review: code — slice 321

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 1, closed 4

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.4604 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | performance-resource | CONCERN | src/amoeba/operations/claude_call.py:85 | Calls in their own session outlive a killed replay with no time limit |

## Earlier findings

Round diff: b62b3bcce91bb27344556150f741153d1aebd1f0..f84343c22952db3f022e3a6d4621bf926ebf7db0.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/replay/calls.py:103-116 | Ctrl-C kills the calls the replay says it lets finish | closed | judge | — |
| F002 | CONCERN | src/replay/installed.py:43 | Cases that no model judged enter the replay set | closed | judge | — |
| F003 | CONCERN | src/replay/report.py:74-78 | A run killed while being created breaks every later report | open | judge | claimed addressed over untouched src/replay/report.py:74-78 |
| F004 | CONCERN | src/replay/build.py:124-125 | The reason for a git failure is thrown away | closed | judge | — |
| F005 | CONCERN | src/replay/commands.py:167 | `show` crashes on text with half a character | closed | judge | — |

## Findings

### [CONCERN] A run killed while being created breaks every later report
carried-from: 0

`write_run` makes `runs/<id>/` and then writes `run.json`. A kill between the two leaves an empty directory, because `open_set` removes only the `.tmp` file. `run_ids()` lists every directory, and `_newest_other_baseline` calls `read_run` on each one until it finds a baseline.

If the empty directory is newer than the newest baseline, or there is no baseline, every later `run` raises `ReplayError`. That happens after the judgements have been paid for.

The error text (`src/replay/kept.py`, `_read`) recommends `clear --yes`. That deletes the whole set, including the labels and entries whose transcripts are gone. `clear --run <id> --yes` would be enough. Skip directories without `run.json` in `run_ids()` or in the baseline search, and name `clear --run` for run files.

Reviewer: sonnet-high

### [CONCERN] Entries with half a character can now be labelled but never judged

The replacement of lone surrogates was added only to `ask_strong_model`, which labels and grades. `run` judges through `judge_hand_off` and then `ask_model` (`src/replay/run.py:145-146`, `src/amoeba/operations/stand_in_judge.py:49`), which passes the raw prompt to `call_claude`. Encoding that prompt raises `UnicodeError`, which becomes `StandInError`.

Before this change, such an entry failed labelling and was left out after `LABEL_ATTEMPTS`. Now it gets a paid label and becomes usable, with these results:
- Every judgement of it fails, in every run.
- Each failure is counted against the cost cap at `JUDGE_COST_USD`, because no cost is reported.
- `run --continue` can never finish it.
- With `FAILURES_IN_A_ROW` or more such judgements left, the run can stop on them.

The fix is to do the replacement once in `call_claude`, which both paths share. That would also let the hook judge such a message, which `tests/operations/test_stand_in_judge.py:68` treats as realistic input. Add a `run` test with `\ud83d` in the message; the new test in `test_label.py` covers labelling only.

Reviewer: sonnet-high

### Run Digest

- Response length: 1738 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 505483 / 430207 / 75262 / 11423 / not computed
- Duration: 80.2 s
- Cost: $0.46
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
