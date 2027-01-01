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
reviewedSha: 31190736fbb37168e173343c475581c9908b0f44
reviewedTree: 9af9d58c464898f313342f0082bbdd4d61d08a5e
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
  - "src/amoeba/operations/steps/mandate_steps.py"
  - "src/amoeba/store/mandate_ends.py"
  - "src/amoeba/operations/carry_on.py"
  - "src/amoeba/operations/mandate_words.py"
  - "src/amoeba/operations/plan_gather.py"
  - "src/amoeba/operations/mandate_questions.py"
  - "project-documents/user/reviews/325-review.code.carry-on.md"
  - "project-documents/user/slices/325-slice.carry-on.md"
searches:
  - "grep Held\\(|\\.also\\b|also=|hold_also|SET_HOLD_RUN|set_hold_run|forget_hold_run|HOLD_MANDATE|text_cut in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\.cut\\b|cut=|_cut in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep hold_also|031_mandates|also the other|named beside|run.*was asked|asked about in /Users/manta/source/repos/manta/amoeba"
  - "grep named|hold_also|hold_run|cut|check_failed|lift in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/325-slice.carry-on.md"
  - "grep check_failed|CHECK_FAILED|Call again|call again in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep 031 in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/migrations.py"
  - "grep 031|live store|amoeba\\.sqlite3|schema version in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/325-tasks.carry-on.md"
  - "grep read_order\\(|order_in\\(|only a part of the user in /Users/manta/source/repos/manta/amoeba"
  - "grep mandates in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/325-slice.carry-on.md"
  - "grep hold_run|hold_also in /Users/manta/source/repos/manta/amoeba/tests"
turns: 21
promptTokens: 404692
cachedTokens: 315274
cacheWriteTokens: 89408
completionTokens: 11465
durationSeconds: 75.4
costUsd: 0.506509
runId: run-20261231-p456-60cda060
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A hold that lifts by itself now passes over runs the user never answered about"
    location: "src/amoeba/store/sql_mandates.py:65"
  - id: F002
    severity: concern
    category: correctness
    summary: "A look with no plan forgets every run the user was asked about"
    location: "src/amoeba/operations/mandate_next.py:95-104"
  - id: F003
    severity: pass
    category: correctness
    summary: "A cut message is refused before a model is asked"
    location: "src/amoeba/operations/carry_on.py:271-303"
  - id: F004
    severity: pass
    category: correctness
    summary: "Runs from earlier holds are carried over and cleared one by one"
    location: "src/amoeba/store/mandate_ends.py:83-92"
---

# Review: code — slice 325

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 3, closed 0

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.5065 |

## Earlier findings

Round diff: da2159aa697ee84ecf130c9c09ee0396ffb6b37a..9af9d58c464898f313342f0082bbdd4d61d08a5e.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/amoeba/store/sql_mandates.py:65 | A hold that lifts by itself now passes over runs the user never answered about | open | judge | — |

## Findings

### [CONCERN] A hold that lifts by itself now passes over runs the user never answered about
carried-from: 0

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

### [CONCERN] A look with no plan forgets every run the user was asked about

`_before` treats `not plan.unread` as proof that the runs were read, but that doesn't hold when there is no plan. `gather_plan` (`src/amoeba/operations/plan_gather.py:75-77`) then returns a `PlanReport` with `no_plan` set, `unread` empty and no runs.

For a standing mandate, the sequence is:

1. `stuck_runs` is empty.
2. `RunWentOn` clears `hold_run` (`mandate_next.py:100-101`).
3. `others_yet` returns `()`, so `OthersWentOn(())` clears `hold_also` (`mandate_next.py:102-104`).
4. Only then does row 5 hold the mandate as `not_in_plan`.

When the plan is back, that hold lifts by itself. Runs that are still paused, and that the user already answered about, hold the mandate again.

This contradicts the new rule in `docs/store-contract.md:511` and the comment in `mandate_rows.py`: a run is kept until it was seen in another state itself. These runs were never looked at.

A missing plan need not be a lasting one. `_no_plan` reports `NO_SLICE_PLAN` for any Context Forge error document on the slice list when the initiative exists.

**Fix:** forget runs only when they were actually read, by also requiring `plan.no_plan is None` for the `stands` block. Add a case to `test_mandate_next.py` with `hold_run` and `hold_also` set and a report with no plan.

`_run_went_on` (`mandate_next.py:147-148`, unchanged) makes the same assumption, so a `run_paused` hold can also lift on a look that read no runs.

Reviewer: sonnet-high

### [PASS] A cut message is refused before a model is asked

A record with `text_cut` now gets `check_failed` with a way out (a shorter message), instead of a "call again" that would fail the same way every time. `docs/cli-contract.md:905` matches. The test checks that no model is asked, that the user's words aren't quoted, and that a shorter message then works.

Reviewer: sonnet-high

### [PASS] Runs from earlier holds are carried over and cleared one by one

`_runs_asked_about` keeps earlier runs across later holds and removes the duplicate of the current `hold_run`. `forget_hold_run` leaves `hold_also` alone, and `END_MANDATE` resets both. The new column is in `MANDATE_COLUMNS` in the position `mandate_from_row` reads it from. The added store, hub and pure-function tests cover these paths when the plan is present.

Reviewer: sonnet-high

### Run Digest

- Response length: 2650 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 404692 / 315274 / 89408 / 11465 / not computed
- Duration: 75.4 s
- Cost: $0.51
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
