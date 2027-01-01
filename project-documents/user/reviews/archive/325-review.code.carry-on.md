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
reviewedSha: 4cf4ffdedf3de9a5262cc1e5158044579237abbe
reviewedTree: 29a43ea7ba24f56a50aa73ed402a997b79aca97a
reviewedBlob: 8b9c7be621ee6c37da8f4bd82e4347c001ce5a87
reviewedBlobCurrent: true
revision_number: 2
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/operations/mandate_next.py"
  - "src/amoeba/operations/mandate_runs.py"
  - "src/amoeba/operations/mandate_outcomes.py"
  - "src/amoeba/store/mandate_ends.py"
  - "src/amoeba/operations/steps/mandate_steps.py"
  - "src/amoeba/store/mandate_waits.py"
  - "src/amoeba/store/sql_mandates.py"
  - "project-documents/user/slices/325-slice.carry-on.md"
  - "tests/operations/test_mandate_next_step.py"
  - "docs/store-contract.md"
searches:
  - "grep hold_also|hold_run|forget_hold_run|set_hold_also|OthersWentOn|RunWentOn|holds_yet|others_yet|not_asked_about in /Users/manta/source/repos/manta/amoeba"
  - "grep hold_also|hold_run|other runs|named beside|went on|passed over|passes over in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/325-slice.carry-on.md"
  - "grep 031_mandates|0?31_ in /Users/manta/source/repos/manta/amoeba/src"
  - "grep live store|amoeba\\.sqlite3|031|schema version|user_version|backup|walkthrough in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/325-tasks.carry-on.md"
  - "grep run_paused|Right after a lift|hold_ in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/325-slice.carry-on.md"
  - "grep (named|stuck|hold_also|other runs).{0,200} in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/325-slice.carry-on.md"
turns: 18
promptTokens: 310079
cachedTokens: 250494
cacheWriteTokens: 59575
completionTokens: 13059
durationSeconds: 86.9
costUsd: 0.395747
runId: run-20261231-p456-60cda060
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A hold that lifts by itself now passes over runs the user never answered about"
    location: "src/amoeba/store/sql_mandates.py:65"
  - id: F002
    severity: note
    category: documentation-drift
    summary: "The slice design does not describe how long the other runs are passed over"
    location: "src/amoeba/store/mandate_ends.py:83-92"
---

# Review: code — slice 325

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 2, closed 1

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.3957 |

## Earlier findings

Round diff: f06f0e9d6834627c2a2b41accc24933b44e3ed7a..4cf4ffdedf3de9a5262cc1e5158044579237abbe.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/amoeba/store/sql_mandates.py:65-67 | Forgetting `hold_run` also forgets the other runs the question named | closed | judge | — |

## Findings

### [CONCERN] A hold that lifts by itself now passes over runs the user never answered about

`FORGET_HOLD_RUN` now always keeps `hold_also`, whether or not the user ever replied to the question that named those runs.

1. Runs A and B are both paused, so the mandate is held with `hold_run=A` and `hold_also=(B)`.
2. A goes on and finishes by itself, and the user says nothing.
3. `_lifted` returns `Lifted()` with no words (`src/amoeba/operations/mandate_next.py:120-121`). `lift` closes the case as `MOVED_ON`.
4. `_before` returns `RunWentOn`, which clears only `hold_run`.
5. `not_asked_about` leaves B out, so `_by_runs` returns `None` and the next step is claimed.

The mandate carries on past a paused run, and the question naming it was closed unanswered. Before this revision, step 4 also cleared `hold_also`, so B held the mandate and the user was asked about it.

The same happens when A is the mandate's own run and it completes its step. It applies to `review_failed` holds that lift through `_run_went_on` too.

The reason given for passing runs over is the user's answer: `mandate_next.py:232` says "The user lifted the last hold with the others before them", and `docs/store-contract.md:511` says the same. Neither holds on this path.

**Fix:** when a hold lifts because its run went on, with no words from the user, drop the runs that only that unanswered question named. Runs from earlier answered questions should stay. If telling the two apart needs too much state, clearing `hold_also` on this path only asks once more, which is the safer error.

**Missing test:** both cases of `test_a_run_named_beside_it_is_passed_over_though_that_one_went_on` answer with `GO_ON` first. Add one where the run in `hold_run` goes on with no reading while the other stays paused.

Reviewer: sonnet-high

### [NOTE] The slice design does not describe how long the other runs are passed over

`_runs_asked_about` now carries runs over from earlier holds. `project-documents/user/slices/325-slice.carry-on.md:233` still limits the passed-over runs to those "which the question named". The `mandates` column list at line 395 of that file does not mention `hold_also` at all. `docs/store-contract.md:511` has the full rule, so the design can be brought in line with it once the finding above is settled.

Reviewer: sonnet-high

### Run Digest

- Response length: 2615 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 18
- Tokens — prompt / cached / cache write / completion / reasoning: 310079 / 250494 / 59575 / 13059 / not computed
- Duration: 86.9 s
- Cost: $0.40
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
