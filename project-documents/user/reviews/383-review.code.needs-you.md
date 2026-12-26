---
docType: review
layer: project
reviewType: code
slice: needs-you
projectRules: [general.md, python.md, react.md, sql.md, testing.md, typescript.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/383-slice.needs-you.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: 20d197fe06390ce3749c4567c7d81320c7dfc0c1
reviewedBlob: 24510732f4541d6c19e34e5381e56ffedebff217
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "page/src/answer/drafts.tsx"
  - "page/src/answer/AnswerForm.tsx"
  - "src/amoeba/operations/runs_document.py"
  - "src/amoeba/operations/needs_you_runs.py"
  - "page/src/answer/KeptQuestions.tsx"
  - "page/src/needs-you/NeedsYouPage.tsx"
  - "page/src/session/ThisCheckout.tsx"
  - "src/amoeba/operations/needs_you.py"
  - "page/src/needs-you/rows.ts"
  - "src/amoeba/cli/render/needs_you.py"
  - "page/src/needs-you/ReportedMachines.tsx"
  - "src/amoeba/operations/session_work.py"
  - "project-documents/user/slices/383-slice.needs-you.md"
searches:
  - "grep useDrafts|isSettled|isKept|AnswerForm|blankDraft|sentSince in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep left_out_text|class LeftOut|listing_problem|runs_problem in /Users/manta/source/repos/manta/amoeba/src"
  - "grep refused_resume|RefusedResume|REFUSED_RESUME|resume_refused_at|resume_detail in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep runs_problem|RUNS_UNREADABLE|runsProblem in /Users/manta/source/repos/manta/amoeba"
  - "grep read_reports|MachineReport\\b|\\.problem\\b|report_problem in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def refused|resume_refused|since=|resume_at in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep questionEntryBody|function done|function openNeedsYou|nextRead|countOf|function type\\b|function button|function box|function form in /Users/manta/source/repos/manta/amoeba/page/src/answer/answer.test.tsx"
  - "grep runs not read|cannot be read|runs_problem|left_out|cut at in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/383-slice.needs-you.md"
  - "grep runs not read in /Users/manta/source/repos/manta/amoeba"
  - "grep def reported_run_lines in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/status_machines.py"
  - "grep refused|again in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/383-slice.needs-you.md"
turns: 25
promptTokens: 453215
cachedTokens: 391434
cacheWriteTokens: 61767
completionTokens: 7988
durationSeconds: 51.1
costUsd: 0.367878
runId: run-20261225-p6-9f17c9df
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A cut report is labelled \"runs not read\", though its runs were read"
    location: "src/amoeba/operations/needs_you_runs.py:147-149"
  - id: F002
    severity: concern
    category: correctness
    summary: "The first refusal after answering a question is reported as \"refused again\""
    location: "page/src/answer/AnswerForm.tsx:94-96"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "The new warning is not announced to screen readers"
    location: "page/src/answer/AnswerForm.tsx:95"
---

# Review: code — slice 383

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 3, closed 2

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.3679 |

## Earlier findings

Round diff: 35b78dcb8b7818901e26ce5fe4defdfe4f4699cf..20d197fe06390ce3749c4567c7d81320c7dfc0c1.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/amoeba/operations/needs_you_runs.py:139-147 | A cut runs report silently drops paused runs from "Needs you" | closed | judge | — |
| F002 | CONCERN | page/src/answer/AnswerForm.tsx:86 | An old "Recorded" outcome hides the form when a resume is refused again | closed | judge | — |

## Findings

### [CONCERN] A cut report is labelled "runs not read", though its runs were read

`MachineReport.problem` now carries the `left_out_text` sentence for a report that was read and cut at its size limit. It reaches `runs_problem` through `needs_you.py:232-239`, and both consumers still assume that field means the report gave no runs:

- `src/amoeba/cli/render/needs_you.py:204` prints `beta: runs not read: the runs document was cut at … bytes: 2 paused runs are not shown`.
- `page/src/needs-you/ReportedMachines.tsx:36` shows the same `runs not read:` prefix.

The message contradicts itself, because the machine's other paused runs are listed above it. A reader may conclude that none of that machine's runs can be trusted.

The design has the same gap. `project-documents/user/slices/383-slice.needs-you.md:281` still defines `runs_problem` as an unreadable stored report, or why the last report gave no runs.

Use a prefix that fits both cases, or keep the cut notice in its own field. Then update line 281, and assert the rendered line in a test. The new tests check only the `runs_problem` value.

Reviewer: sonnet-high

### [CONCERN] The first refusal after answering a question is reported as "refused again"

`isRefusedAgain` (`page/src/answer/drafts.tsx:53-60`) is true for any `refused_resume` entry whose `since` differs from `sentSince`. That includes a draft that was sent while the entry was still a plain `question`:

1. The user answers a question on Needs you, so `sentSince` is the question's `claimed_at`.
2. The user leaves the "Recorded" outcome open.
3. The resume is refused for the first time. The entry comes back under the same pause key, with `since` set to `answer.resume_at`.
4. The page says "The run has refused its resume again since. You can answer it again."

Nothing had been refused before, so "again since" is false. Reopening the form is right here; only the wording is wrong. Use text that is true for a first refusal too, such as "The run has refused to resume. You can answer it again." The `isRefusedAgain` doc comment ("once more") needs the same correction.

The new test starts from a `refused_resume` entry, so it does not cover the path from `question` to `refused_resume`. Add a test for it.

Reviewer: sonnet-high

### [NOTE] The new warning is not announced to screen readers

The "refused its resume" paragraph appears after a background read, and has no `role="status"`. The neighbouring "no longer waits on you" warning at line 98 has it.

Reviewer: sonnet-high

### Run Digest

- Response length: 2805 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 25
- Tokens — prompt / cached / cache write / completion / reasoning: 453215 / 391434 / 61767 / 7988 / not computed
- Duration: 51.1 s
- Cost: $0.37
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
