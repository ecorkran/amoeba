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
reviewedSha: 35b78dcb8b7818901e26ce5fe4defdfe4f4699cf
reviewedBlob: 24510732f4541d6c19e34e5381e56ffedebff217
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/operations/steps/work.py"
  - "src/amoeba/operations/work_start.py"
  - "src/amoeba/operations/needs_you_runs.py"
  - "src/amoeba/operations/needs_you.py"
  - "src/amoeba/operations/page_calls.py"
  - "src/amoeba/hub/view_calls.py"
  - "src/amoeba/cli/view_work.py"
  - "src/amoeba/cli/view_local.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/operations/status.py"
  - "src/amoeba/operations/status_runs.py"
  - "src/amoeba/operations/answer.py"
  - "src/amoeba/store/question_closing.py"
  - "src/amoeba/store/sql_local_work.py"
  - "src/amoeba/store/work.py"
  - "src/amoeba/operations/steps/report_machine.py"
  - "src/amoeba/operations/question_sweep_scope.py"
  - "src/amoeba/store/machine_runs.py"
  - "src/amoeba/store/sql_machine_runs.py"
  - "page/src/data/post.ts"
  - "page/src/data/reads.ts"
  - "page/src/session/use-page.ts"
  - "page/src/session/page-state.ts"
  - "page/src/data/use-reads.ts"
  - "src/amoeba/operations/status_needs_you.py"
  - "src/amoeba/operations/status_placement.py"
  - "src/amoeba/operations/runs_document.py"
  - "src/amoeba/upstream/squadron/run_file.py"
  - "src/amoeba/cli/render/needs_you.py"
  - "CHANGELOG.md"
  - "docs/cli-contract.md"
  - "project-documents/user/slices/383-slice.needs-you.md"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/mcp/after_runner.py"
searches:
  - "grep def dismiss|dismiss_question|resume_outcome|not_delivered|state in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/dismiss.py"
  - "grep def judge_in|def apply_sweep in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/question_judge.py"
  - "grep answers in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep answers in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep def read_machines|def machines_called|runs_problem|def _runs_of|machine_runs|MachineRunLine in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep result\\.machines|machine\\.runs|def other_machines in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep waiting_on_pm|waiting_entries|PauseClass|answer_command|dismiss_command|handle_pause_command in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def cut_to_bound in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/bounded_text.py"
  - "grep def prose_line|def command_line|def was_cut|def section_title|def indented in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/text.py"
  - "grep def call_scope|def write\\(|def read\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "grep def for_exception in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/call_refusals.py"
  - "grep def one_line|def cut\\b|def cut\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep notify_poll_seconds|machine_report_seconds in /Users/manta/source/repos/manta/amoeba"
  - "grep not_waiting|NOT_WAITING|needs_you|amoeba view in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep is_unhandled|HANDLED_BY_HANDLE_PAUSE|answer-command|answerCommand|readRouteOf|UNPLACED_RUNS|unplaced_section|PAUSE_MEANING|is_page_call in /Users/manta/source/repos/manta/amoeba"
  - "grep NOT_SERVED|NOT_WAITING|MALFORMED_CALL in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep needs_you|needs-you|383|not_waiting in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "list_files project-documents/user/slices/383*.md in ."
  - "grep def claim_resume|def attempt|def _resume_judged|record_resume|answered.*refused|ANSWERED_UNRESUMED in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/handle_pause.py"
  - "grep def run_report_machine|report_machine|OPERATIONAL_ERRORS in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep refused again|comes back|recorded.*refused|isSettled in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep _run\\(|def _scoped|unplaced in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/scope.py"
  - "grep RUNS_DOCUMENT_MAX_BYTES|STDERR_TAIL_LIMIT_BYTES|left_out in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep RUNS_DOCUMENT_MAX|left_out|cut at|size limit in /Users/manta/source/repos/manta/amoeba/tests/operations"
turns: 59
promptTokens: 5790507
cachedTokens: 5354016
cacheWriteTokens: 436461
completionTokens: 26752
durationSeconds: 173.7
costUsd: 2.676009
runId: run-20261225-p6-9f17c9df
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A cut runs report silently drops paused runs from \"Needs you\""
    location: "src/amoeba/operations/needs_you_runs.py:139-147"
  - id: F002
    severity: concern
    category: correctness
    summary: "An old \"Recorded\" outcome hides the form when a resume is refused again"
    location: "page/src/answer/AnswerForm.tsx:86"
  - id: F003
    severity: note
    category: error-handling-observability
    summary: "An unexpected error in `amoeba view`'s work thread logs a traceback every pass"
    location: "src/amoeba/cli/view_work.py:82-84"
  - id: F004
    severity: pass
    category: security-hygiene
    summary: "Page writes are gated and checked against the question's state"
    location: "src/amoeba/operations/page_calls.py:141-171"
  - id: F005
    severity: pass
    category: correctness
    summary: "The `answers` rebuild keeps numbering, references and the owner trigger"
    location: "src/amoeba/store/schema/022_page_answers_and_reports.sql"
---

# Review: code — slice 383

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $2.6760 |

## Findings

### [CONCERN] A cut runs report silently drops paused runs from "Needs you"

`build_runs_document` stops adding runs at `RUNS_DOCUMENT_MAX_BYTES` (768 KiB) and only counts the rest in `left_out` (`src/amoeba/operations/runs_document.py:209-239`). `read_reports` takes `problem` from `listing_problem` alone and never looks at `left_out.paused`.

The only other consumer of `left_out` is `left_out_text` in `operations/status_local.py:13`, which covers the machine that ran `status`. So `needs-you`, the MCP tool, the page and other machines' entries can omit paused runs with no `runs_problem`. They can even say "Nothing needs you."

This matters more after this slice:
- The background report is now how paused runs are found, with nobody running `status`.
- Each run can now carry up to 4 KB of `stopped_because`, and question text is not cut.
- Old paused runs stay listed until they are pruned.

**Fix:** when `document.left_out.paused` is non-zero, set the machine's `problem` to say how many paused runs are not shown. Add a test with a cut document.

Reviewer: sonnet-high

### [CONCERN] An old "Recorded" outcome hides the form when a resume is refused again

Drafts are keyed by run and pause, and a recorded outcome stays until Close is pressed. Suppose the PM answers a refused resume, leaves the page open, and the new resume is also refused. The entry comes back with the same key.

`isSettled(draft)` is still true, so the card shows the new "refused: …" fact beside "Recorded as answer N … hands it to the run at its next call". There is no answer box and no Dismiss button until the old outcome is closed.

The test at `page/src/answer/answer.test.tsx:249` presses Close before the second refusal, so this path is untested.

**Fix:** clearing on `kind === "refused_resume"` alone would be wrong, because the last read still shows the old refusal just after sending. A refused entry's `since` is the refusal time, so compare it with the `since` held in the draft. When it differs, drop the settled outcome. Add a test that skips Close.

Reviewer: sonnet-high

### [NOTE] An unexpected error in `amoeba view`'s work thread logs a traceback every pass

The module docstring says a run of the same failure is one line. That holds for `PASS_ERRORS`, but the `except Exception` branch calls `logger.exception` on every pass, every `notify_poll_seconds`. It matches `mcp/after_runner.py`, so it follows existing practice. Only the docstring overstates it.

Reviewer: sonnet-high

### [PASS] Page writes are gated and checked against the question's state

The gate holds in this order:
- Origin and the allowed-call list are checked before any store is opened.
- The cookie is checked before the write.
- The state check and the write share one `call_scope`.
- A write must name `paused_at`.

On the machine side, `_parse_via` now refuses `page`, so that value can only come from a sign-in.

Reviewer: sonnet-high

### [PASS] The `answers` rebuild keeps numbering, references and the owner trigger

The new table carries every column added by earlier migrations. It restores the `sqlite_sequence` high-water mark and recreates `answers_owner_required` after the copy. I found no index on `answers` that would be lost. `tests/store/test_migration_022.py` covers number reuse, including after the store is emptied.

Reviewer: sonnet-high

### Run Digest

- Response length: 3633 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 59
- Tokens — prompt / cached / cache write / completion / reasoning: 5790507 / 5354016 / 436461 / 26752 / not computed
- Duration: 173.7 s
- Cost: $2.68
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
