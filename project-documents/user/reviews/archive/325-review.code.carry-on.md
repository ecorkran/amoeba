---
docType: review
layer: project
reviewType: code
slice: carry-on
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/325-slice.carry-on.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: f06f0e9d6834627c2a2b41accc24933b44e3ed7a
reviewedTree: 29a43ea7ba24f56a50aa73ed402a997b79aca97a
reviewedBlob: 8b9c7be621ee6c37da8f4bd82e4347c001ce5a87
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/operations/mandate_next.py"
  - "src/amoeba/operations/mandate_runs.py"
  - "src/amoeba/operations/carry_on.py"
  - "src/amoeba/operations/steps/mandate_steps.py"
  - "src/amoeba/store/mandate_ends.py"
  - "tests/operations/test_mandate_next_step.py"
  - "src/amoeba/store/mandate_waits.py"
  - "src/amoeba/operations/mandate_questions.py"
  - "project-documents/user/slices/325-slice.carry-on.md"
searches:
  - "grep hold_run|hold_also|forget_hold_run|SET_HOLD_RUN|RunWentOn|OthersWentOn|\\.also\\b|also= in /Users/manta/source/repos/manta/amoeba"
  - "grep hold_also|hold_run|named|went on|passed over|passes over|lifted in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/325-slice.carry-on.md"
  - "grep SAID_TEXT_MAX_CHARS|text_cut in /Users/manta/source/repos/manta/amoeba/src"
  - "grep TypedWords|\\.cut\\b|read_order\\(|cut=|[^_]cut\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep too long|cut|4000|4,000|part of|check_failed|recorded in part in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/325-slice.carry-on.md"
  - "grep check_failed|CHECK_FAILED in /Users/manta/source/repos/manta/amoeba"
  - "grep live store|amoeba\\.sqlite3|schema_version|user_version|version 31|031 in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/325-tasks.carry-on.md"
  - "grep named beside|went on|hold_also|RunWentOn in /Users/manta/source/repos/manta/amoeba/tests/operations/test_mandate_lifts.py"
turns: 19
promptTokens: 363985
cachedTokens: 275499
cacheWriteTokens: 88476
completionTokens: 8721
durationSeconds: 56.9
costUsd: 0.471061
runId: run-20261231-p456-60cda060
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Forgetting `hold_run` also forgets the other runs the question named"
    location: "src/amoeba/store/sql_mandates.py:65-67"
  - id: F002
    severity: note
    category: architectural-decay
    summary: "The cut-record check comes after the words are built"
    location: "src/amoeba/operations/carry_on.py:261-273"
---

# Review: code — slice 325

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 2, closed 2

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.4711 |

## Earlier findings

Round diff: b2696ca56af40b9a2e1306bf82fb85ff03d907db..f06f0e9d6834627c2a2b41accc24933b44e3ed7a.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | FAIL | src/amoeba/operations/mandate_next.py:221-223 | One lifted run hold stops later paused runs from holding the mandate | closed | judge | — |
| F002 | CONCERN | src/amoeba/operations/carry_on.py:275-282 | A long user message makes `carry_on` fail forever, paying for a model call each time | closed | judge | — |

## Findings

### [CONCERN] Forgetting `hold_run` also forgets the other runs the question named

`FORGET_HOLD_RUN` clears `hold_run` and `hold_also` together. It runs when the one run in `hold_run` changes, even though the runs in `hold_also` have not. That contradicts the new line in `docs/store-contract.md:511`: none of them holds the mandate again "until it was seen in another state".

The most common path is a hold about the mandate's own run:
1. The claimed run R is paused, and an unrelated run B is paused too. The question names R and says "Not going either: B".
2. The user says to go on. The attempt is given up and the step is claimed again with R.
3. `_Answering._claim` (`src/amoeba/operations/steps/mandate_steps.py:258-260`) sees `claim.run_id == mandate.hold_run` and calls `forget_hold_run`. This removes B from the list as well.
4. Once R finishes, `not_asked_about` returns B. The mandate is held for B, although the user answered with B in front of them and B has not changed.

The `RunWentOn` path (`src/amoeba/operations/steps/mandate_steps.py:168-169`) does the same. If the run in `hold_run` goes on or completes after the user's answer, every unchanged run in `hold_also` can hold the mandate again.

The effect is an extra hold that stops unattended work.

**Fix:** forget only the run that went on or was claimed again, and keep the others that are still stuck. This means `hold_also` must be able to outlive `hold_run`, so the `CHECK (hold_also = '[]' OR hold_run IS NOT NULL)` in `031_mandates.sql:233` would need to change, or the list would need to be stored differently.

**Missing test:** no test covers the run in `hold_run` changing while a run in `hold_also` stays stuck. `test_a_run_named_beside_it_that_went_on_can_hold_it_again` covers only the reverse case. `test_a_paused_run_is_resumed_on_his_word_and_can_hold_it_again` has no second run.

Reviewer: sonnet-high

### [NOTE] The cut-record check comes after the words are built

`typed` is built from every record before the new early return for cut records. After that return, `cut=record.text_cut` can only be `False` by the time it reaches `read_order`. Moving the `cut` check to the top of `_not_as_said` would make this clear and skip the unused work.

Reviewer: sonnet-high

### Run Digest

- Response length: 2551 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 363985 / 275499 / 88476 / 8721 / not computed
- Duration: 56.9 s
- Cost: $0.47
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
