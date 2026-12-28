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
reviewedSha: b62b3bcce91bb27344556150f741153d1aebd1f0
reviewedBlob: 03ee3b077f7b888d64e02d6ba6286ce1e3b80c29
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "pyproject.toml"
  - "src/replay/calls.py"
  - "src/replay/build.py"
  - "src/replay/run.py"
  - "project-documents/user/slices/321-slice.replay.md"
  - "src/amoeba/cli/stand_in_case.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/replay/installed.py"
  - "src/replay/commands.py"
  - "src/replay/label.py"
  - "src/replay/report.py"
  - "src/replay/files.py"
  - "src/amoeba/operations/stand_in_reply.py"
  - "src/replay/label_instructions.md"
  - "src/replay/grade_instructions.md"
  - "docs/hub-setup.md"
  - "docs/store-contract.md"
  - "src/amoeba/store/case_values.py"
  - "src/amoeba/operations/steps/cases.py"
searches:
  - "grep StandInError|ask_model|session_said|choose_quote|OLD_STAND_IN|SessionSaid|_written_at|_agent_words in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/replay/** in ."
  - "list_files project-documents/user/**/321* in ."
  - "grep message_cut|CASE_MESSAGE|MESSAGE_MAX_CHARS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep replay|stand-in/|old (stand-in )?logs|OLD_STAND_IN in /Users/manta/source/repos/manta/amoeba"
  - "grep surrogate|\\\\ud8 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def git_root in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/here.py"
  - "grep def write_through_rename in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/atomic_file.py"
  - "grep def standing_reaching in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class SaidRecordView in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/said_models.py"
  - "grep process_group|start_new_session in /Users/manta/source/repos/manta/amoeba/src"
  - "grep not_judged|MEMBER_UNKNOWN|STAND_IN_OFF|NOT_DECIDING in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep SAID_TEXT_MAX_CHARS|SAID_QUESTION_MAX_CHARS|given_at:%Y-%m-%d in /Users/manta/source/repos/manta/amoeba/src"
  - "grep _UNJUDGED|except GitFailed|print\\(entry_text|def _newest_other_baseline|return \"git failed\"|\"git failed\" in /Users/manta/source/repos/manta/amoeba/src/replay"
turns: 37
promptTokens: 2605469
cachedTokens: 2337404
cacheWriteTokens: 268043
completionTokens: 23731
durationSeconds: 163.0
costUsd: 1.614236
runId: run-20261228-p456-75a0f271
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Ctrl-C kills the calls the replay says it lets finish"
    location: "src/replay/calls.py:103-116"
  - id: F002
    severity: concern
    category: correctness
    summary: "Cases that no model judged enter the replay set"
    location: "src/replay/installed.py:43"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "A run killed while being created breaks every later report"
    location: "src/replay/report.py:74-78"
  - id: F004
    severity: concern
    category: error-handling-observability
    summary: "The reason for a git failure is thrown away"
    location: "src/replay/build.py:124-125"
  - id: F005
    severity: concern
    category: correctness
    summary: "`show` crashes on text with half a character"
    location: "src/replay/commands.py:167"
  - id: F006
    severity: pass
    category: other
    summary: "The hook and the replay judge through one path"
    location: "src/amoeba/operations/stand_in_judge.py:80-106"
---

# Review: code — slice 321

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 7 findings | $1.6142 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | architectural-decay | CONCERN | src/replay/known_then.py:254-273 | Hook and hub rules are copied into the replay |

## Findings

### [CONCERN] Ctrl-C kills the calls the replay says it lets finish

`_interrupts` says the calls under way "end by their own limits, so nothing that was paid for is lost". A terminal Ctrl-C sends SIGINT to the whole foreground process group, not only to Python.

`call_claude` (`src/amoeba/operations/claude_call.py:60`) starts `claude` with `subprocess.run` and no `process_group` or `start_new_session`. The Python handler is not inherited across exec, so up to six in-flight `claude` children get the signal too. They will normally die, their results are dropped as post-interrupt failures, and the money is spent. The `git` calls at `src/replay/git_calls.py:42` are in the same group.

`test_an_interrupt_starts_no_new_call_and_keeps_what_there_is` signals only its own PID and uses plain functions as jobs, so it cannot show this.

To fix it, let the replay's callers start `claude` in its own process group, and leave the hook's call as it is. Add a test that signals the group with the stub `claude` under way.

Reviewer: sonnet-high

### [CONCERN] Cases that no model judged enter the replay set

`_UNJUDGED` excludes only `turn_limit` and `other_hook`. The hook also asks no model in two other situations:
- `member_unknown`: `src/amoeba/cli/stand_in_command.py:143` opens the case unjudged.
- `decisions_stopped`: `src/amoeba/operations/steps/cases.py:70-82` returns `terms=None`.

Such cases would be added, labelled and replayed at real cost, and counted as hand-offs the judge handles. This contradicts `_case_record`'s docstring, "`None` for one the hook asked no model about". The design lists only the two reasons, but its stated ground ("the hook asks no model then") covers all four.

`decisions_stopped` can also be set at settle time, after a model was asked (`steps/cases.py:152-153`). Decide which of those to keep; the record's `model` field is set only when judging was opened. `test_cases_the_judge_never_saw_here_are_not_used` covers neither reason.

Reviewer: sonnet-high

### [CONCERN] A run killed while being created breaks every later report

`write_run` makes `runs/<id>/` and then writes `run.json`. A kill between the two leaves an empty directory, because `open_set` removes only the `.tmp` file. `run_ids()` lists every directory, and `_newest_other_baseline` calls `read_run` on each one until it finds a baseline.

If the empty directory is newer than the newest baseline, or there is no baseline, every later `run` raises `ReplayError`. That happens after the judgements have been paid for.

The error text (`src/replay/kept.py`, `_read`) recommends `clear --yes`. That deletes the whole set, including the labels and entries whose transcripts are gone. `clear --run <id> --yes` would be enough. Skip directories without `run.json` in `run_ids()` or in the baseline search, and name `clear --run` for run files.

Reviewer: sonnet-high

### [CONCERN] The reason for a git failure is thrown away

`GitFailed` carries the command, the exit code and git's stderr. `build` only counts it and prints "not added, because git failed: N; run build again". `label` replaces it with the fixed string `"git failed"` (`src/replay/label.py:119-120`).

A failure that repeats, such as an ownership refusal or a damaged repo, then has no visible cause. Running `build` again never helps. Keep the message of the last failure and print it, as `run_calls` does with `last_failure`.

Reviewer: sonnet-high

### [CONCERN] `show` crashes on text with half a character

The code and tests expect lone surrogates in transcript text (`kept._bytes_of`, and `test_records.py` uses `\ud83d`). `entry_text` returns that text raw, including JSON dumped with `ensure_ascii=False` (`src/replay/show.py:50`).

`print` to a UTF-8 stdout then raises `UnicodeEncodeError`. `main` catches only `ReplayError`, `OSError` and `KeyboardInterrupt`, so the user gets a traceback. Encode with `errors="backslashreplace"` or similar before writing.

The same text also makes `call_claude` fail when it is in a label prompt (`text=True` cannot encode it). After three tries that entry becomes `label_failed`.

Reviewer: sonnet-high

### [PASS] The hook and the replay judge through one path

`_decide` and `run` both call `judge_hand_off`, and every `claude -p` start goes through `call_claude`. The hook's arguments are unchanged: no tools, no cost limit, not isolated, and a temporary empty directory. A file that cannot be read still settles the case as failed. The required updates to `README.md`, `docs/store-contract.md` and `docs/hub-setup.md` are present.

Reviewer: sonnet-high

### Run Digest

- Response length: 5094 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 37
- Tokens — prompt / cached / cache write / completion / reasoning: 2605469 / 2337404 / 268043 / 23731 / not computed
- Duration: 163.0 s
- Cost: $1.61
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
