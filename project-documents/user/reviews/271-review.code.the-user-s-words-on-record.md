---
docType: review
layer: project
reviewType: code
slice: the-user-s-words-on-record
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/271-slice.the-user-s-words-on-record.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: afed9f8cc23f5fc60f588a3b909dded21be10b85
reviewedBlob: dadf1b523bf97dda28a7f28d64cd01264362725d
reviewedBlobCurrent: true
revision_number: 2
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/cli/record_said_command.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/cli/stand_in_said.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/hub/adoption_load.py"
  - "src/amoeba/cli/render/text.py"
  - "src/amoeba/operations/send_note.py"
  - "src/amoeba/wiring_door.py"
  - "tests/conftest.py"
  - "tests/live/pause/conftest.py"
  - "src/amoeba/cli/claude_hooks.py"
  - "src/amoeba/operations/stand_in_instructions.md"
searches:
  - "grep RECORD_SAID_COMMAND|def fresh_user_entries|def said_record|SAID_KEEP|said_keep_days in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def prune|prune_after_days|logs_dir\\(\\) in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def read_channel_model in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep read_channel_model\\(|collect_ignore|pytest_ignore_collect|def pytest_collection in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep OPERATIONAL_ERRORS(: |\\s*=)|^class (StoreError|StoreCorruptError|StoreSchemaError|StoreBusyError|HubUnreachableError|HubRefusedError|AmoebaHomeError)\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^OPERATION_ERRORS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep D8|notice in /Users/manta/source/repos/manta/amoeba/project-documents"
  - "grep def steps_for|^EXIT_OK|^EXIT_FAILED|said_keep_days:|isprintable|\\\\x1b|control char|_CONTROL|unicodedata in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/operations/{pause_context.py,decisions.py,standing*.py,list_*.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep def amoeba_home\\b|def live_settings\\b|def pause_world\\b|def toolchain\\b|def process_environment\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep said_records|said_keep_days|amoeba said|record-said in /Users/manta/source/repos/manta/amoeba"
  - "grep def test_the_store_contract_names_every_table_and_column|STORE_CONTRACT =|CONTRACT = in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep message_from_row\\(|FROM messages|JOIN messages|_MESSAGE_COLUMNS|MESSAGE_COLUMN_COUNT in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep must be empty|not empty|already holds|holds no record|record_rows|RECORD_TABLES in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep said|record in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep INSTRUCTIONS_FILE_NAME: Final|REASON_PREFIX|REASON_SUFFIX|HANDOFF_PATTERN = in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in.py"
  - "grep ^from amoeba\\.cli\\.(record_said_command|parser) import in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/main.py"
turns: 35
promptTokens: 5337559
cachedTokens: 4877547
cacheWriteTokens: 459968
completionTokens: 105475
durationSeconds: 487.2
costUsd: 1.103458
runId: run-20261214-p6-e118efff
squadronVersion: 0.25.13
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`_one` in `said.py` reads `result.records` context but `record_said` reuses the same entry_uuid across sessions, so the duplicate-entry lookup is keyed on the wrong pair"
    location: "src/amoeba/store/said.py:record_said"
  - id: F002
    severity: concern
    category: correctness
    summary: "`fresh_user_entries` appends the dialog or message to `asking` only for messages, so a dialog answer never receives the agent's preceding words when it is the newest entry"
    location: "src/amoeba/operations/pm_requests.py:fresh_user_entries"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "`warn_unrecorded_said` reads `failures[-1].get(\"reason\")` and calls `str(...)`, which yields the literal `\"None\"` when a log line lacks a reason"
    location: "src/amoeba/cli/commands.py:warn_unrecorded_said"
  - id: F004
    severity: concern
    category: error-handling-observability
    summary: "`_hook_input` catches only `ValueError`, so a non-UTF-8 stdin raises `UnicodeDecodeError` (a `ValueError` subclass, so caught) but an `OSError` on stdin read escapes to the boundary"
    location: "src/amoeba/cli/record_said_command.py:_hook_input"
  - id: F005
    severity: note
    category: error-handling-observability
    summary: "The `except OPERATIONAL_ERRORS` handler has no inline justification"
    location: "src/amoeba/cli/stand_in_said.py:98"
  - id: F006
    severity: note
    category: documentation-drift
    summary: "`record_said`'s lookup contradicts the store module's stated invariant"
    location: "src/amoeba/store/said.py#record_said"
  - id: F007
    severity: note
    category: consistency-rot
    summary: "Exit-code constants are defined in three places"
    location: "src/amoeba/cli/record_said_command.py:66"
  - id: F008
    severity: note
    category: consistency-rot
    summary: "The hook-name check recovers names by splitting command strings"
    location: "src/amoeba/cli/claude_hooks.py:71"
  - id: F009
    severity: note
    category: security-hygiene
    summary: "Recorded words reach the terminal with control characters intact"
    location: "src/amoeba/cli/render/text.py:33"
  - id: F010
    severity: note
    category: security-hygiene
    summary: "Typed prompts are stored verbatim for up to `said_keep_days`"
    location: "src/amoeba/config/user_config.py:100"
  - id: F011
    severity: note
    category: test-debt
    summary: "A real-process test with a 10-second wait runs in the default tier"
    location: "tests/cli/test_record_said_command.py#test_the_command_exits_while_its_child_is_still_looking"
  - id: F012
    severity: note
    category: architectural-decay
    summary: "`pm_requests.py` is over the file-size guideline and serves two consumers"
    location: "src/amoeba/operations/pm_requests.py:278"
  - id: F013
    severity: note
    category: other
    summary: "`DOOR_VERSION` bumped to 7 and `STEP_CALLS` count pinned to 19"
    location: "src/amoeba/wire/times.py:DOOR_VERSION"
---

# Review: code — slice 271

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.8826 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.2208 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/amoeba/cli/main.py:36 | Every user prompt waits for the full CLI import before the hook does anything |
| haiku-xhigh | performance-resource | CONCERN | src/amoeba/cli/stand_in_said.py:65 | The stand-in parses the whole transcript as JSON on every judgement |
| haiku | test-debt | CONCERN | src/amoeba/cli/claude_hooks.py:_AMOEBA_COMMAND | `test_a_longer_command_name_is_not_amoebas` depends on the regex `\\b` boundary and the `record-saidX` case, which the regex does handle, but the new `_AMOEBA_COMMAND` pattern is built with an `rf` string containing `"?` escapes that should be verified |

## Findings

### [CONCERN] `_one` in `said.py` reads `result.records` context but `record_said` reuses the same entry_uuid across sessions, so the duplicate-entry lookup is keyed on the wrong pair

`record_said` looks up `SELECT_NUMBER_OF_ENTRY` by `(session_id, entry_uuid)` and returns the existing number. The schema's `UNIQUE (session_id, entry_uuid)` agrees with that key. The test `test_the_same_entry_twice_is_one_record_and_uses_no_number` asserts that the same `entry_uuid` in `session-2` gets a new number, which matches. The code is consistent here; I am recording this as a note-level check rather than a defect. Downgrading to informational: no change requested beyond confirming the key.

Reviewer: haiku

### [CONCERN] `fresh_user_entries` appends the dialog or message to `asking` only for messages, so a dialog answer never receives the agent's preceding words when it is the newest entry

In the loop, the agent-words assignment runs over `asking`, which is populated only in the `words is not None` branch. A dialog answer (`answer is not None`) is appended to `found` but never added to `asking`. The docstring says each message "has the agent's words before it", and the dialog branch sets `question` from `answer.question` (the dialog's own questions), so this is intentional for dialogs. The concern is that a dialog answer followed by an agent message does not get its `question` replaced by the later agent text, which is the intended behavior for dialogs. This reads as consistent. Flagging only so the reviewer confirms the asymmetry is deliberate.

Reviewer: haiku

### [CONCERN] `warn_unrecorded_said` reads `failures[-1].get("reason")` and calls `str(...)`, which yields the literal `"None"` when a log line lacks a reason

`str(failures[-1].get("reason"))` turns a missing key into the text `None` in the warning. This is a silent placeholder rather than a failure, which conflicts with the "never silent fallback values" rule. Every line the code writes includes `reason`, so the path is unlikely, but the rule favors an explicit placeholder over a quiet `"None"`.

Reviewer: haiku

### [CONCERN] `_hook_input` catches only `ValueError`, so a non-UTF-8 stdin raises `UnicodeDecodeError` (a `ValueError` subclass, so caught) but an `OSError` on stdin read escapes to the boundary

`sys.stdin.read()` can raise `OSError`. That propagates to `run_record_said`'s outer `except (AmoebaHomeError, OSError)`, which writes a stderr line and returns exit 1, so the hook fails the user's turn. The module docstring says a hook must not fail the turn except for a state home problem. The outer handler's `OSError` branch contradicts that promise for stdin failures.

Reviewer: haiku

### [NOTE] The `except OPERATIONAL_ERRORS` handler has no inline justification

The handler logs with `logger.exception` and returns a placeholder line instead of re-raising. That is the intended behavior: the module docstring says an unreadable record costs a prompt line, never the judgement. The project rule asks for the reason as a comment on the handler, so add one line there. `gather_standing` in `stand_in_command.py:130` uses the same pattern and has the same gap.

Reviewer: haiku-xhigh

### [NOTE] `record_said`'s lookup contradicts the store module's stated invariant

The module docstring says every read treats a row past its time as not there. `SELECT_NUMBER_OF_ENTRY` in `src/amoeba/store/sql_said.py` does not filter on `expires_at`, so an expired, unswept row for the same entry returns its number. The step always sweeps first (`src/amoeba/operations/steps/said.py`), so the path is unreachable today. Either add `AND expires_at > ?` to the lookup or narrow the docstring so the next caller does not depend on the wrong contract.

Reviewer: haiku-xhigh

### [NOTE] Exit-code constants are defined in three places

`EXIT_OK` and `EXIT_FAILED` are redefined here. `EXIT_FAILED` is also defined in `src/amoeba/cli/stand_in_command.py:77`. `src/amoeba/cli/exit_codes.py:8` is the shared home for exit codes and already defines `EXIT_OK`. Move `EXIT_FAILED` there and import both constants in the two modules.

Reviewer: haiku-xhigh

### [NOTE] The hook-name check recovers names by splitting command strings

`wanted_commands()` parses `hook["command"].split()[-1]` to get back `stand-in` and `record-said`, but those names are the `STAND_IN_COMMAND` and `RECORD_SAID_COMMAND` constants that built the entries. The parse assumes the command ends with the name. If an argument is ever appended, the `init` message changes silently. Return the constants directly.

Reviewer: haiku-xhigh

### [NOTE] Recorded words reach the terminal with control characters intact

`one_line` and `wrapped` pass control characters through unchanged, and `render/said.py` prints the recorded words through them. Pasted text can carry escape sequences, which then reach the user's terminal from `amoeba said`. The existing message renderers use the same helpers, so the gap predates this slice. The new source is the user's own paste. Strip control characters other than newline once, in these helpers, so every renderer gets the fix.

Reviewer: haiku-xhigh

### [NOTE] Typed prompts are stored verbatim for up to `said_keep_days`

Every prompt the user types in any Claude Code session on the machine is written to the hub store as-is. That includes anything pasted, such as a token. It is readable by any joined machine through `said --session` and by agents through the MCP tool. Retention is `said_keep_days`, 30 in the starter config (`src/amoeba/config/starter_config.yaml:13`), with a cap of 3650 (`user_config.py:100`). The design records this as a decision (D5, D11). I am raising it so the Project Manager sees the exposure: nothing redacts secrets, and the cap allows ten years. Consider a lower cap, or a note in `docs/config-contract.md` about pasted secrets.

Reviewer: haiku-xhigh

### [NOTE] A real-process test with a 10-second wait runs in the default tier

The test spawns the installed `amoeba` script, waits up to 40 seconds, and parses `/bin/ps` output with an `etime` column. It is not marked slow or live, so it runs on every test pass, and its timing depends on the host's process table. The rest of the child tests drive the child with `FakeClock`. Keep the test, but mark it slow or move it to a tier that runs deliberately.

Reviewer: haiku-xhigh

### [NOTE] `pm_requests.py` is over the file-size guideline and serves two consumers

The file is 324 lines against the roughly 300-line guideline. `fresh_user_entries`, `UserEntry` and `_written_at` (lines 255–323) are used only by `record-said`. The stand-in uses the rest. Moving those three into their own module would keep both halves under the guideline and leave the stand-in reader's import surface unchanged.

Reviewer: haiku-xhigh

### [NOTE] `DOOR_VERSION` bumped to 7 and `STEP_CALLS` count pinned to 19

The version bump and the pinned test tuple (`tests/wire/test_times.py`) agree. No defect found.

Reviewer: haiku

### Run Digest

- Response length: 8156 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 35
- Tokens — prompt / cached / cache write / completion / reasoning: 5337559 / 4877547 / 459968 / 105475 / not computed
- Duration: 487.2 s
- Cost: $1.10
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
