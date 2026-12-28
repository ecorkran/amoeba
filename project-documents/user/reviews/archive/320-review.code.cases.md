---
docType: review
layer: project
reviewType: code
slice: cases
projectRules: [general.md, python.md, react.md, sql.md, testing.md, typescript.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/320-slice.cases.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: 7d9fcd7c6c4d076f53ab3d9fac1b0974dbc84109
reviewedBlob: d0ba877c41ec44da6b84d4a7924ddce3c5ea173e
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/cli/stand_in_case.py"
  - "src/amoeba/operations/steps/cases.py"
  - "src/amoeba/store/cases.py"
  - "src/amoeba/store/case_ends.py"
  - "src/amoeba/store/sql_cases.py"
  - "src/amoeba/operations/steps/models_cases.py"
  - "src/amoeba/operations/turn_decisions.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/cli/stand_in_input.py"
  - "src/amoeba/operations/stand_in.py"
  - "project-documents/user/slices/320-slice.cases.md"
  - "src/amoeba/operations/decisions.py"
  - "src/amoeba/cli/render/activity_record.py"
  - "src/amoeba/cli/stand_in_said.py"
  - "src/amoeba/cli/render/printable.py"
  - "src/amoeba/cli/render/simple.py"
  - "src/amoeba/store/sql_activity_cases.py"
  - "page/src/activity/UnreadPart.tsx"
  - "page/dev/fixture-activity.ts"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/store/schema/027_cases.sql"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/cli/stand_in_rules.py"
  - "src/amoeba/cli/stand_in_report.py"
  - "docs/cli-contract.md"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/operations/decisions_models.py"
searches:
  - "grep def is_entry_id|_ENTRY_ID|ENTRY_ID in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class (HereCaller|HereNotAProject)|def gather_caller in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep def project_of|def caller_of in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/here.py"
  - "grep OPERATIONAL_ERRORS in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep def clean_line in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/models_report.py"
  - "grep def is_session_directory in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/protocol.py"
  - "grep MAX_CALL_BYTES|MAX_REPLY_BYTES in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def encode_timestamp|def decode_timestamp in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/row_values.py"
  - "list_files project-documents/user/**/320* in ."
  - "grep judge_model|judge_turn_seconds|stand_in_decides|case_open_days|case_keep_days in ."
  - "grep STAND_IN_TIMEOUT|LOG_DIR_NAME.*stand|\"stand-in\"|append_day_line|JUDGE_MODEL|JUDGE_TIMEOUT|gather_standing|gather_said in ."
  - "grep stand-in/|cases_through|mark-read|day log|judg in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep stand-in|Stop hook|settles|mark-read|decisions in /Users/manta/source/repos/manta/amoeba/README.md"
  - "grep def prose_line|def indented|def wrapped in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/text.py"
  - "grep ActivityKind\\.(SAID|CASE|MESSAGE) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def steps_for|class LocalSteps|class DoorSteps|def run\\(|sweep in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_door.py"
  - "grep markReadResultSchema in /Users/manta/source/repos/manta/amoeba/page/src/data"
  - "grep def _with_optional in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/commands.py"
  - "grep mark_read|MarkRead|mark-read in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep decisions in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep hub/page in /Users/manta/source/repos/manta/amoeba/.gitignore"
  - "grep cases_through in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/page"
  - "grep judge_model|starter_values|missing.*keys|add_missing in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep \\bcases\\b|case_ in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep RECORD_TABLES|def record_counts|EMPTIED_TABLES in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep member_id|cases in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/relocate.py"
  - "grep UPDATE said_records SET|SET member_id|rename_member|change_member in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep pm_marker in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep numbers_beside|def dialog_section in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_said.py"
  - "grep SELECT_STANDING_REACHING in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_standing.py"
  - "grep def standing_reaching in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/standing.py"
  - "grep def find_caller in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/caller.py"
  - "grep class People in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/activity_lines.py"
  - "grep kind.*ActivityKind|Object\\.values\\(ActivityKind\\)|KIND_NAMES in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep stand-in|stand_in|case in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep keeps_result in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep retry_seconds|while |attempt in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/call.py"
  - "grep def project_of in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep stand_in_turn|STANDING_MAX|test_json_unchanged in /Users/manta/source/repos/manta/amoeba/tests/test_json_unchanged_269.py"
  - "grep answering[./](values|source_reads|import_follow|rule_dedup|rule_entries|rule_imports)|``source_reads``|answering\\.settings\\.(RulesChoice|RulesPath|ModelAlias) in /Users/manta/source/repos/manta/amoeba"
  - "grep settled|cases|case_ in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_instructions.md"
  - "grep record-said|UserPromptSubmit|RECORD_SAID in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/claude_hooks.py"
turns: 72
promptTokens: 9290079
cachedTokens: 8796242
cacheWriteTokens: 493795
completionTokens: 38083
durationSeconds: 251.3
costUsd: 3.382376
runId: run-20261228-p456-00571084
squadronVersion: 0.26.9
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "Some errors bypass the hook's failure handling"
    location: "src/amoeba/cli/stand_in_command.py:220-225"
  - id: F002
    severity: note
    category: other
    summary: "`decisions` cuts case texts without saying where the whole text is"
    location: "src/amoeba/cli/render/case.py:60-77"
  - id: F003
    severity: note
    category: performance-resource
    summary: "Listing decided cases reads each member again for every case"
    location: "src/amoeba/operations/decisions.py:171-179"
  - id: F004
    severity: pass
    category: correctness
    summary: "A decision is recorded before it is given"
    location: "src/amoeba/cli/stand_in_command.py:230-245"
---

# Review: code — slice 320

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $3.3824 |

## Findings

### [CONCERN] Some errors bypass the hook's failure handling

`_decide` records a failed judgement only for `StandInError` and `OSError`. `UnicodeDecodeError` is a `ValueError`, so it slips past that and also past `_JUDGING_FAILURES` (`src/amoeba/cli/stand_in_command.py:270-276`).

- **Trigger:** a `CLAUDE.md`, `AGENTS.md` or memory file that is not valid UTF-8 (`src/amoeba/cli/stand_in_rules.py:14` and `:42`). The `text=True` decode of the model's output in `ask_model` can raise the same error.
- **Effect:** the case is already open, so it stays `judging`. It is later listed as "no judgement came back" instead of `model_failed` with the cause. The session gets a traceback instead of the one-line message.
- **Recurrence:** with a bad rules file, this happens on every hand-off in that directory.

The same class of gap is at `src/amoeba/cli/stand_in_case.py:125-132`. `_opening` builds `ShownRequest` outside the `ValidationError` handler in `_run`. A transcript `uuid` that does not match `[A-Za-z0-9-]{1,64}` therefore raises a raw pydantic traceback, not `NothingDecidedError`. `ShownRequest` also does not set `hide_input_in_errors`. This contradicts the module's statement that any failure is one `NothingDecidedError`.

To fix it:
- Catch `ValueError` around `_prompt` and `ask_model`, so it settles the case as `FAILED`.
- Make that path end in the one-line stderr message.
- Pass plain dicts for `requests`, so `_run` validates them inside its handler.
- Add a test with a non-UTF-8 rules file.

Reviewer: sonnet-high

### [NOTE] `decisions` cuts case texts without saying where the whole text is

`asked`, the decision, each "rests on" quote and the decline message all go through `prose_line`, which cuts them to the terminal width. The output then offers `mark-read`.

The heading reads `case 12`, while the command that shows it whole is `amoeba activity case:12`. The `activity` listing prints a `CUT_NOTE` for this situation (`src/amoeba/cli/render/activity.py:46-48`). A similar line, or `case:12` in the heading, would let the reader check what a decision rested on before marking it read.

Reviewer: sonnet-high

### [NOTE] Listing decided cases reads each member again for every case

`_decided_case` calls `_member_name` and `programs_of` once per case. The list holds every unread case, so it can grow to thousands. `People` in `src/amoeba/operations/activity_lines.py:42-65` already reads each member once per call and returns both values. `_case` in `activity_record.py` uses it, and it could replace this code too.

Reviewer: sonnet-high

### [PASS] A decision is recorded before it is given

- `_decide` returns a `Decision` only when `case_settle` answers `SETTLED`.
- `SETTLE_CASE` matches case, conversation, machine, `judging` state and an unexpired `judge_by` in one statement.
- The three calls use `TICK_TIMES`, which the client's retry loop turns into a single attempt, so `case_open` is not repeated.

Reviewer: sonnet-high

### Run Digest

- Response length: 3255 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 72
- Tokens — prompt / cached / cache write / completion / reasoning: 9290079 / 8796242 / 493795 / 38083 / not computed
- Duration: 251.3 s
- Cost: $3.38
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
