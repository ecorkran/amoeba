---
docType: review
layer: project
reviewType: code
slice: carry-on
projectRules: [general.md, python.md, react.md, shell.md, sql.md, testing.md, typescript.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/325-slice.carry-on.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: b2696ca56af40b9a2e1306bf82fb85ff03d907db
reviewedTree: 29a43ea7ba24f56a50aa73ed402a997b79aca97a
reviewedBlob: 8b9c7be621ee6c37da8f4bd82e4347c001ce5a87
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "project-documents/user/slices/325-slice.carry-on.md"
  - "src/amoeba/operations/carry_on.py"
  - "src/amoeba/cli/stand_in_carry.py"
  - "src/amoeba/operations/carry_stop.py"
  - "src/amoeba/wiring_carry.py"
  - "src/amoeba/operations/mandate_next.py"
  - "src/amoeba/operations/mandate_plan.py"
  - "src/amoeba/operations/mandate_outcomes.py"
  - "src/amoeba/operations/mandate_runs.py"
  - "src/amoeba/operations/mandate_since.py"
  - "src/amoeba/operations/mandate_words.py"
  - "src/amoeba/operations/mandate_compare.py"
  - "src/amoeba/operations/steps/mandates.py"
  - "src/amoeba/store/mandates.py"
  - "src/amoeba/store/mandate_steps.py"
  - "src/amoeba/store/mandate_ends.py"
  - "src/amoeba/store/mandate_sweep.py"
  - "src/amoeba/store/mandate_rows.py"
  - "src/amoeba/store/sql_mandates.py"
  - "src/amoeba/store/schema/031_mandates.sql"
  - "src/amoeba/operations/steps/mandate_steps.py"
  - "src/amoeba/operations/steps/models_mandates.py"
  - "src/amoeba/operations/plan_gather.py"
  - "src/amoeba/operations/plan_reads.py"
  - "src/amoeba/operations/plan_look.py"
  - "src/amoeba/operations/plan_runs.py"
  - "src/amoeba/upstream/context_forge/gate_read.py"
  - "src/amoeba/operations/step_command.py"
  - "src/amoeba/operations/stoppable_run.py"
  - "src/amoeba/operations/mandate_texts.py"
  - "src/amoeba/operations/mandate_questions.py"
  - "src/amoeba/operations/page_mandate.py"
  - "src/amoeba/operations/page_mandate_models.py"
  - "src/amoeba/operations/mandate_view.py"
  - "src/amoeba/store/mandate_waits.py"
  - "src/amoeba/operations/mandate_models.py"
  - "src/amoeba/operations/mandate_parts.py"
  - "src/amoeba/operations/answer_mandate.py"
  - "src/amoeba/operations/answer_case.py"
  - "src/amoeba/operations/turn_decisions.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/cli/stand_in_case.py"
  - "src/amoeba/store/sql_cases.py"
  - "src/amoeba/store/case_sweep.py"
  - "src/amoeba/store/case_ends.py"
  - "src/amoeba/operations/set_up_remove.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/upstream/squadron/run_list.py"
  - "src/amoeba/operations/claude_call.py"
  - "src/amoeba/store/sql_said.py"
  - "src/amoeba/store/said.py"
  - "src/amoeba/operations/session_words.py"
  - "src/amoeba/store/case_sessions.py"
  - "src/amoeba/mcp/mandate_tools.py"
  - "src/amoeba/cli/registration_mandates.py"
  - "src/amoeba/mcp/in_process.py"
  - "page/src/mandates/GiveMandate.tsx"
  - "page/src/mandates/mandate-drafts.tsx"
  - "page/src/mandates/words.ts"
  - "page/src/mandates/CarryingOn.tsx"
  - "page/src/mandates/StopCarrying.tsx"
  - "page/src/data/mandate-writes.ts"
  - "page/src/data/mandate-schemas.ts"
  - "src/amoeba/operations/list_mandates.py"
  - "src/amoeba/cli/render/mandates.py"
  - "src/amoeba/operations/needs_you_mandates.py"
  - "src/amoeba/upstream/git_read.py"
  - "src/amoeba/operations/steps/case_grants.py"
  - "src/amoeba/operations/shown_mandate.py"
  - "src/amoeba/operations/mandate_instructions.md"
  - "src/amoeba/operations/mandate_read.md"
  - "tests/carry_fixture/make.sh"
  - "tests/carry_fixture/advance.py"
searches:
  - "list_files project-documents/user/**/*325* in ."
  - "list_files src/amoeba/**/*mandate* in ."
  - "list_files src/amoeba/**/*carry* in ."
  - "grep def newest_entry_up_to in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def fresh_user_entries|def session_entries|def newest_lines|def _user_entry|class UserEntry|EVER in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/pm_requests.py"
  - "grep def holds_words in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/grants.py"
  - "grep run\\(|capture_output|check= in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream"
  - "grep SELECT_ENTRY_UP_TO|SELECT_PAGE_WORDS|SELECT_NEWEST_PAGE in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_said.py"
  - "grep def within_bound|def words_on_page|def shown_text in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/check_input.py"
  - "grep capture_output|run\\(|check=|input= in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/git_read.py"
  - "grep def ask_plain in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_check.py"
  - "list_files page/src/mandates/* in ."
  - "grep IN_PROCESS|to_thread|run_in_executor|def _run_in_process|run_sync|CARRY_ON in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep CARRY_ON|place_carry_on|carry_on_bound_seconds in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep carry_on_bound_seconds|MCP_CALL_DEADLINE_SECONDS in /Users/manta/source/repos/manta/amoeba"
  - "grep carry_on_bound_seconds|PLAN_SECONDS in /Users/manta/source/repos/manta/amoeba"
  - "grep judge_turn_seconds|CF_GET_TIMEOUT_SECONDS: |MCP_CALL_DEADLINE_SECONDS: |CALL_BOUND_SECONDS:  in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep hold_run|also|passed over|def test.*stuck|def test.*pass in /Users/manta/source/repos/manta/amoeba/tests/operations/test_mandate_next.py"
  - "grep ABOUT_A_RUN|TIMES_GIVEN|class HoldReason|class MandateEnd in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/mandate_values.py"
  - "grep (?i)mandate in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/grants.py"
  - "grep (?i)mandate in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/guarded_actions.py"
  - "grep (?i)mandate in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/case_basis.py"
  - "grep (?i)mandate in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/cases.py"
  - "grep (?i)mandate in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/needs_you_runs.py"
  - "grep (?i)mandate in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep def carry_on_again_command|def carry_stop_command in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/shown_commands.py"
  - "grep carry|mandate|page_only|stays_open in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep mandate in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep mandate|machine in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/adoption_load.py"
  - "grep def read_slice_list in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/context_forge/plan_read.py"
  - "grep def test_.*(cut|long|part).*|text_cut|only a part in /Users/manta/source/repos/manta/amoeba/tests/operations"
turns: 105
promptTokens: 4640309
cachedTokens: 4300349
cacheWriteTokens: 339920
completionTokens: 45356
durationSeconds: 289.3
costUsd: 2.245335
runId: run-20261231-p456-60cda060
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "One lifted run hold stops later paused runs from holding the mandate"
    location: "src/amoeba/operations/mandate_next.py:221-223"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "A long user message makes `carry_on` fail forever, paying for a model call each time"
    location: "src/amoeba/operations/carry_on.py:275-282"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "Giving a mandate promises a step while decisions are off"
    location: "src/amoeba/operations/carry_on.py:148-150"
  - id: F004
    severity: pass
    category: other
    summary: "A hold and its case are written together, and a step is claimed once"
    location: "src/amoeba/store/mandate_ends.py:81-123"
---

# Review: code — slice 325

**Verdict:** FAIL
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $2.2453 |

## Findings

### [FAIL] One lifted run hold stops later paused runs from holding the mandate

`_by_runs` returns `None` when the claimed step's own run is not stuck and `holds_yet(look, mandate)` is true. `holds_yet` (`src/amoeba/operations/mandate_runs.py:35-37`) only asks whether the one stored `hold_run` is still stuck. It does not check which runs are stuck now, so every other stuck run is passed over, including runs that appeared after the question was asked.

- **How long it lasts:** `hold_run` survives the lift and later holds about no run (`src/amoeba/store/mandate_ends.py:102`). It is cleared only when that run changes state or is claimed again.
- **Trigger:** an abandoned paused run X holds the mandate and the user says to go on. X stays paused. Later a different run Y of the initiative pauses or loses its process.
- **Result:** nothing asks about Y. The mandate claims the next step, which can start a second run on the same slice beside Y. If the session started Y itself under another id, `GiveAgain` tells it to start the step again.

The design (D5, row 7) passes over only the runs "which the question named". The named runs (`Held.also`) are never stored, so the code cannot tell them apart from new ones. Store the set of run ids the question named and pass over only those.

`tests/operations/test_mandate_next.py:257` covers only runs that were all present at the lift. Add a case where a new stuck run appears while the held one is still stuck.

Reviewer: sonnet-high

### [CONCERN] A long user message makes `carry_on` fail forever, paying for a model call each time

When a record is cut (`text_cut`), `order_in` raises `only a part of the user's words is known` (`src/amoeba/operations/mandate_words.py:118-119`). That check runs on the reply, after `ask_plain` has already made the paid call. `_not_as_said` then reports `check_failed` and tells the agent "Call again".

The same record is cut every time, so each retry costs another model call and fails the same way. The agent is never told the way out, which is to get a shorter message from the user. This also breaks D2's rule that what needs no model is refused before one is asked.

Check `record.text_cut` before `read_order`, and return a rejection that says to ask the user to repeat the instruction in a short message. The existing test (`tests/operations/test_mandate_words.py:176`) checks only the parser, not that no call is made.

Reviewer: sonnet-high

### [NOTE] Giving a mandate promises a step while decisions are off

With `stand_in_decides` false, `carry_on` still returns "End your turn now: Amoeba gives the first step then." The page form likewise says the first step follows (`page/src/mandates/GiveMandate.tsx:14`). No step is given, because `carried_mandate` returns `None` (`src/amoeba/operations/steps/mandate_steps.py:85-86`). Only `list mandates` and the page's "Carrying on" section say why.

Reviewer: sonnet-high

### [PASS] A hold and its case are written together, and a step is claimed once

`hold` updates the mandate and opens its case in the caller's transaction, and `lift` and `end` close that case the same way. The case sweep and the close-by-words statements both exclude holds (`src/amoeba/store/sql_cases.py:154-188`). Claiming is guarded in code and by a partial unique index (`src/amoeba/store/schema/031_mandates.sql:279-280`).

Reviewer: sonnet-high

### Run Digest

- Response length: 3659 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 105
- Tokens — prompt / cached / cache write / completion / reasoning: 4640309 / 4300349 / 339920 / 45356 / not computed
- Duration: 289.3 s
- Cost: $2.25
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
