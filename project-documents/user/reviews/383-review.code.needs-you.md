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
reviewedSha: 928c4746634fe410e6520d3fe38e37187fe95789
reviewedBlob: 24510732f4541d6c19e34e5381e56ffedebff217
reviewedBlobCurrent: true
revision_number: 2
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "page/src/answer/drafts.tsx"
  - "page/src/answer/AnswerForm.tsx"
  - "page/src/answer/answer.test.tsx"
  - "src/amoeba/operations/needs_you_runs.py"
  - "src/amoeba/operations/needs_you.py"
  - "src/amoeba/cli/render/needs_you.py"
searches:
  - "grep runs not read|runs may be missing|refused its resume again|refused again|isRefusedAgain|refusedAgain|RefusedAgain|runs_problem|runsProblem in ."
  - "grep runs not read|refused its resume again|refused again|isRefusedAgain|refusedAgain|runs unreadable|not read: in ."
  - "grep runs_problem in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def reports_text|def reports\\(|def paused_run in /Users/manta/source/repos/manta/amoeba/tests/operations/needs_you_rig.py"
  - "grep sentSince|RefusedResume|refused_resume in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep refused_resume|REFUSED_RESUME|RefusedResume in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep runs not read|cannot be read|runs may|not read|refus\\w+ .*(again|since) in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/383-slice.needs-you.md"
  - "grep runs may be missing|runs not read|has since refused to resume|refused its resume again in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/page"
  - "grep hub/page|outDir in /Users/manta/source/repos/manta/amoeba"
  - "grep def prose_line|def left_out_text in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^COLUMNS|^RUNS_DOCUMENT_MAX_BYTES|^ELLIPSIS|^def cut|^def one_line in /Users/manta/source/repos/manta/amoeba/src/amoeba"
turns: 18
promptTokens: 327415
cachedTokens: 282586
cacheWriteTokens: 44817
completionTokens: 6312
durationSeconds: 41.2
costUsd: 0.272375
runId: run-20261225-p6-9f17c9df
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A cut report is labelled \"runs not read\", though its runs were read"
    location: "src/amoeba/operations/needs_you_runs.py:147-149"
  - id: F002
    severity: note
    category: correctness
    summary: "The longer label leaves less room for the cut-report sentence in the CLI"
    location: "src/amoeba/cli/render/needs_you.py:204-206"
  - id: F003
    severity: pass
    category: correctness
    summary: "\"runs may be missing\" is accurate for every source of `runs_problem`"
    location: "src/amoeba/cli/render/needs_you.py:202-207"
  - id: F004
    severity: pass
    category: consistency-rot
    summary: "The refusal wording and rename cover both a first and a repeat refusal"
    location: "page/src/answer/drafts.tsx:49-60"
---

# Review: code — slice 383

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 3, closed 1

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.2724 |

## Earlier findings

Round diff: 20d197fe06390ce3749c4567c7d81320c7dfc0c1..928c4746634fe410e6520d3fe38e37187fe95789.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/amoeba/operations/needs_you_runs.py:147-149 | A cut report is labelled "runs not read", though its runs were read | open | judge | claimed addressed over untouched src/amoeba/operations/needs_you_runs.py:147-149 |
| F002 | CONCERN | page/src/answer/AnswerForm.tsx:94-96 | The first refusal after answering a question is reported as "refused again" | closed | judge | — |

## Findings

### [CONCERN] A cut report is labelled "runs not read", though its runs were read
carried-from: 1

`MachineReport.problem` now carries the `left_out_text` sentence for a report that was read and cut at its size limit. It reaches `runs_problem` through `needs_you.py:232-239`, and both consumers still assume that field means the report gave no runs:

- `src/amoeba/cli/render/needs_you.py:204` prints `beta: runs not read: the runs document was cut at … bytes: 2 paused runs are not shown`.
- `page/src/needs-you/ReportedMachines.tsx:36` shows the same `runs not read:` prefix.

The message contradicts itself, because the machine's other paused runs are listed above it. A reader may conclude that none of that machine's runs can be trusted.

The design has the same gap. `project-documents/user/slices/383-slice.needs-you.md:281` still defines `runs_problem` as an unreadable stored report, or why the last report gave no runs.

Use a prefix that fits both cases, or keep the cut notice in its own field. Then update line 281, and assert the rendered line in a test. The new tests check only the `runs_problem` value.

Reviewer: sonnet-high

### [NOTE] The longer label leaves less room for the cut-report sentence in the CLI

`prose_line` limits the whole line to 100 columns (`src/amoeba/cli/render/text.py:16`, `:46-48`). The new label `runs may be missing: ` is six characters longer than `runs not read: `.

The cut-report sentence with a one-digit count is 70 characters (`src/amoeba/operations/runs_document.py:194-197`). It now prints whole only when the machine name is at most 7 characters, compared with 13 before. Longer names lose the end of the sentence ("are not shown") to `…`. The count itself survives for ordinary name lengths, and "may be missing" still carries the meaning, so no change is required.

The new test uses `beta` (`tests/cli/test_needs_you_cli.py:295-297`), which fits, so its `endswith` assertion does not exercise the shortened case.

Reviewer: sonnet-high

### [PASS] "runs may be missing" is accurate for every source of `runs_problem`

`runs_problem` can come from the machine's report problem, a listing problem, a cut document or a stored report that fails validation (`src/amoeba/operations/needs_you.py:232-234`, `src/amoeba/operations/needs_you_runs.py:145-152`). The wording holds for a partial list and for an empty one. It also agrees with the `_report_lines` docstring, and `page/src/needs-you/ReportedMachines.tsx:36` uses the same text. My search found no remaining `runs not read` outside review files.

Reviewer: sonnet-high

### [PASS] The refusal wording and rename cover both a first and a repeat refusal

`isRefusedSince` has the same logic as before. Its new name, its doc comment, the `AnswerForm` comment and the message shown now describe both cases. No references to the old name remain.

The new test at `page/src/answer/answer.test.tsx:304-318` covers the first-refusal path: the textarea is hidden after sending, then comes back empty beside the recorded outcome. The existing test at `:271-302` still covers a repeat refusal and what Close does.

Reviewer: sonnet-high

### Run Digest

- Response length: 2276 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 327415 / 282586 / 44817 / 6312 / not computed
- Duration: 41.2 s
- Cost: $0.27
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
