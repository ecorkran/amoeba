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
reviewedSha: e0fe1886ea74c201586dd819b3404107953e3d10
reviewedBlob: 330f267ec2c18b0f198f014c72feeeef1b2cf1f3
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/cli/record_said_command.py"
  - "src/amoeba/cli/claude_hooks.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/operations/send_write.py"
  - "src/amoeba/operations/send_note.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/wiring_gather.py"
  - "src/amoeba/mcp/in_process.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/stand_in_said.py"
  - "src/amoeba/operations/stand_in.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/operations/processes.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/store/messages.py"
  - "src/amoeba/store/notes.py"
  - "src/amoeba/cli/stand_in_said.py"
  - "src/amoeba/operations/said_models.py"
  - "src/amoeba/operations/message_results.py"
searches:
  - "grep LOG_KEEP_DAYS|RULE_FILE_NAMES|write_log|gather_rules|gather_memory|from amoeba.cli.stand_in_command import|_standing_number in /Users/manta/source/repos/manta/amoeba"
  - "grep \\bjson\\.|\\bPath\\b|\\bdatetime\\b|\\bUTC\\b|\\bsubprocess\\b|\\btempfile\\b|\\bshutil\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_command.py"
  - "grep def place_served|directory is required|requires a directory|needs a directory|DIRECTORY_REQUIRED|directory: Path \\| None in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def gather_needed|SAID|said in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/served.py"
  - "grep takes_directory in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep read_verdict\\(|except|VerdictError in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_command.py"
  - "grep ^def (optional_integer|_with_optional|indented|prose_line|wrapped|rejected_text|stderr_text|acting_machine_name|is_session_directory|attached_said|named_record|gather_caller)\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ENTRY_USER|_dict\\(|DeliveryEvent\\.SENT in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/pm_requests.py"
  - "grep message_from_row\\(|MESSAGE_COLUMN_COUNT|row\\[1[89]:|row\\[2[0-9]:|messages\\.(message_id|kind|expires_at) FROM|_MESSAGE_COLUMNS in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep INSTRUCTIONS_FILE_NAME|said|\"standing\"|standing number in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep INSTRUCTIONS_FILE_NAME in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in.py"
  - "grep def steps_for|def start_child|start_new_session|DETACHED|setsid in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def prune|logs_dir\\(\\)|rglob|glob\\(\\\"\\*\\.(log|jsonl)|STDOUT_LOG_SUFFIX|children in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep said_keep_days in /Users/manta/source/repos/manta/amoeba"
  - "grep RequestView\\.from_message\\(|NoteView\\.from_message\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep OPERATIONAL_ERRORS(: [^=]*)? = |OPERATIONAL_ERRORS: Final|^OPERATIONAL_ERRORS|ConfigError in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep OPERATIONAL_ERRORS(: Final)? ?=|OPERATIONAL_ERRORS:  in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep ^OPERATION_ERRORS|ConfigError|StoreError in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep OPERATION_ERRORS in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/errors.py"
  - "grep owners?\\b.*(tenant|user|person|owner is|who owns)|owner_id.*(means|is the|identif) in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep owners in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep TODO|FIXME|XXX|HACK|print\\(|pdb|breakpoint\\(|later slice|for now in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/__init__.py"
  - "grep said_id|said_entry_uuid in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep StatusResult|SaidResult|problems in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_said.py"
turns: 51
promptTokens: 9308964
cachedTokens: 8815956
cacheWriteTokens: 492936
completionTokens: 113864
durationSeconds: 534.1
costUsd: 1.35133
runId: run-20261214-p6-e118efff
squadronVersion: 0.25.13
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A non-ASCII digit in the model's reply escapes the stand-in as an uncaught `ValueError`"
    location: "src/amoeba/operations/stand_in.py:227"
  - id: F002
    severity: concern
    category: correctness
    summary: "`_AMOEBA_COMMAND` regex: `\\b` after `record-said` in the alternation is inside the same group, so `amoeba record-saidX` still matches"
    location: "src/amoeba/cli/claude_hooks.py#_AMOEBA_COMMAND"
  - id: F003
    severity: concern
    category: type-contract-debt
    summary: "`said` parser: `_session_has_its_shape` allows a `session` of 1 to 64 characters, but `SaidRequest.session` is validated only with `is_entry_id`, which uses `fullmatch` with `{1,64}`"
    location: "src/amoeba/operations/said_models.py#SaidRequest._session_has_its_shape"
  - id: F004
    severity: concern
    category: correctness
    summary: "`fresh_user_entries` loop: `found[index] = replace(...)` uses an index captured before later appends, which remains valid because `found` is only appended to, but the `asking` list is cleared on every agent message"
    location: "src/amoeba/operations/pm_requests.py#fresh_user_entries"
  - id: F005
    severity: concern
    category: correctness
    summary: "`_request` in `record_said_command.py` cuts question with `question[-SAID_QUESTION_MAX_CHARS:]`, which keeps the end. The `question_cut` flag is computed from the original length, which is right, but the cut text is then passed to `SaidEntry` whose `question` field has `max_length=SAID_QUESTION_MAX_CHARS`"
    location: "src/amoeba/cli/record_said_command.py#_request"
  - id: F006
    severity: note
    category: error-handling-observability
    summary: "`_session_records` swallows operational errors without the inline justification the rule asks for"
    location: "src/amoeba/cli/stand_in_said.py:98-100"
  - id: F007
    severity: note
    category: architectural-decay
    summary: "The `StatusResult` branch in `_session_records` can never run"
    location: "src/amoeba/cli/stand_in_said.py:104"
  - id: F008
    severity: note
    category: documentation-drift
    summary: "The judgement-log comment says the log never holds the user's words, but it does"
    location: "src/amoeba/cli/stand_in_command.py:243"
  - id: F009
    severity: note
    category: type-contract-debt
    summary: "`said=None` defaults on the view constructors would hide a missed attach"
    location: "src/amoeba/operations/message_results.py#RequestView.from_message"
  - id: F010
    severity: note
    category: architectural-decay
    summary: "`pm_requests.py` is 316 lines and now does three jobs"
    location: "src/amoeba/operations/pm_requests.py"
  - id: F011
    severity: note
    category: performance-resource
    summary: "Each judgement that passes the hands-off gate parses the whole transcript one more time"
    location: "src/amoeba/cli/stand_in_said.py#gather_said"
  - id: F012
    severity: pass
    category: correctness
    summary: "`newest_lines` yields every line newest-first across block boundaries"
    location: "src/amoeba/operations/pm_requests.py:81-107"
  - id: F013
    severity: pass
    category: correctness
    summary: "A retry of a send after its record expires returns UNCHANGED"
    location: "src/amoeba/operations/send_write.py:74-91"
  - id: F014
    severity: pass
    category: performance-resource
    summary: "The record-said children's stdout and stderr logs are pruned"
    location: "src/amoeba/operations/prune.py:83-91"
  - id: F015
    severity: note
    category: test-debt
    summary: "`warn_stale_hooks` test expects a joined message that depends on `wanted_commands()` order"
    location: "tests/cli/test_claude_hooks.py#test_status_warns_when_the_hooks_are_missing"
  - id: F016
    severity: note
    category: error-handling-observability
    summary: "`warn_unrecorded_said` logs `failures[-1].get(\"reason\")`, which can be `None` and is then rendered as the string `\"None\"`"
    location: "src/amoeba/cli/commands.py#warn_unrecorded_said"
  - id: F017
    severity: note
    category: correctness
    summary: "`DialogAnswer` numbering uses `len(questions) > 1`, computed over all questions, but `asked` is built only for questions whose `key` is a string"
    location: "src/amoeba/operations/pm_dialogs.py#dialog_answer_of"
---

# Review: code — slice 271

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $1.1198 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.2308 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 5 findings | $0.0008 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/amoeba/cli/record_said_command.py:9-11 | `record-said` docstring promises a silent exit 0; the code prints and exits 1 |

## Findings

### [CONCERN] A non-ASCII digit in the model's reply escapes the stand-in as an uncaught `ValueError`

`_named_number` guards with `str.isdigit()`, which is true for characters such as `"²"`, but `int()` rejects them. `read_verdict` reaches this for both the `standing` and the new `said` fields. `ask_model` wraps only `VerdictError` (src/amoeba/cli/stand_in_command.py:190-193), and `run_stand_in`'s except tuple (lines 256-262) has no `ValueError`. The hook then prints a traceback and exits 1, and the verdict is lost. The function's own docstring says a slip "loses the quote, never the verdict", which this breaks. The `said` field is new, so it now takes this path. Fix: use `isdecimal()`, or catch `ValueError` inside `_named_number`. Add a `"²"` case to the parametrized tests in tests/operations/test_stand_in.py.

Reviewer: haiku-xhigh

### [CONCERN] `_AMOEBA_COMMAND` regex: `\b` after `record-said` in the alternation is inside the same group, so `amoeba record-saidX` still matches

The new pattern is `rf'amoeba"?\s+(?:{STAND_IN_COMMAND}|{RECORD_SAID_COMMAND})\b|amoeba-start-gate\b'`. The `\b` after the group applies to both alternatives, which is the intended behavior. However, `RECORD_SAID_COMMAND` contains a hyphen, and `re.escape` is not applied to either constant. The hyphen is literal outside a character class, so this is only a latent issue if the constants ever gain regex metacharacters. Consider `re.escape` for robustness.

Reviewer: haiku

### [CONCERN] `said` parser: `_session_has_its_shape` allows a `session` of 1 to 64 characters, but `SaidRequest.session` is validated only with `is_entry_id`, which uses `fullmatch` with `{1,64}`

The validator checks the shape of `session`, so it is consistent with `is_entry_id`. Session ids produced by Claude Code are UUIDs, which fit. No defect is visible in this line. This is recorded as a NOTE-level observation only, see below.

Reviewer: haiku

### [CONCERN] `fresh_user_entries` loop: `found[index] = replace(...)` uses an index captured before later appends, which remains valid because `found` is only appended to, but the `asking` list is cleared on every agent message

Reading the loop: when an agent message is seen, every pending index in `asking` receives that text as its question, then `asking` is cleared. Pending indexes are always positions in `found`, which is not reordered during the scan, so the indexes remain valid. The logic is correct as written. This is recorded to make the reviewer aware that the correctness rests on the append-only invariant of `found`.

Reviewer: haiku

### [CONCERN] `_request` in `record_said_command.py` cuts question with `question[-SAID_QUESTION_MAX_CHARS:]`, which keeps the end. The `question_cut` flag is computed from the original length, which is right, but the cut text is then passed to `SaidEntry` whose `question` field has `max_length=SAID_QUESTION_MAX_CHARS`

The slice keeps at most `SAID_QUESTION_MAX_CHARS` characters, and the validator bounds it to the same constant, so the value passes. The flag logic `question is not None and len(question) > SAID_QUESTION_MAX_CHARS` is consistent with the slice. No slip is visible.

Reviewer: haiku

### [NOTE] `_session_records` swallows operational errors without the inline justification the rule asks for

The handler logs with `logger.exception` and returns a line for the prompt. That is a deliberate swallow, and the reason is stated only in the module docstring. The project rule wants a comment beside the `except`. The same shape already exists in `gather_standing` (src/amoeba/cli/stand_in_command.py:130-132), so one comment at each site closes it.

Reviewer: haiku-xhigh

### [NOTE] The `StatusResult` branch in `_session_records` can never run

`invoke(OperationName.SAID, ...)` only ever returns a `SaidResult`, so `StatusResult` in the `isinstance` union is dead code that reads as copy-paste. Remove it.

Reviewer: haiku-xhigh

### [NOTE] The judgement-log comment says the log never holds the user's words, but it does

The comment says "the log gets the number, never the user's words". The line written at lines 233-239 already includes `request` (the user's last message, cut to 2000 characters) and `text`. The code does keep the recorded quote out of the log, which is the point of the ordering. The comment should say that, not imply the log holds no user words.

Reviewer: haiku-xhigh

### [NOTE] `said=None` defaults on the view constructors would hide a missed attach

Every production caller passes `said` (`inbox`, `cancel`, `reply`, `send_write.sent_result`). A future caller that omits it would silently show no record, which is the silent-fallback pattern the project rules forbid. Make the parameter required, and update the test constructors. `NoteView.from_message` has the same default.

Reviewer: haiku-xhigh

### [NOTE] `pm_requests.py` is 316 lines and now does three jobs

The file is over the ~300-line guideline. It holds the block reader, the PM-message parser, and the fresh-entry collector that only `record-said` uses (`fresh_user_entries`, `UserEntry`, `_written_at`). Its docstring still says it "imports only the standard library", but line 50 now imports `amoeba.operations.pm_dialogs`. The import is still light, since `pm_dialogs` is stdlib-only and the `operations` package `__init__` is docstring-only, so only the docstring is stale. Moving the collector to its own module would fix both.

Reviewer: haiku-xhigh

### [NOTE] Each judgement that passes the hands-off gate parses the whole transcript one more time

`gather_said` calls `pm_message_uuids`, which runs `json.loads` on every transcript line. The file is already in memory, so this is CPU, not I/O, and it sits well inside the 120-second hook timeout. It is worth knowing about if long sessions make the stop hook slow.

Reviewer: haiku-xhigh

### [PASS] `newest_lines` yields every line newest-first across block boundaries

I walked the carry logic: pieces are joined in file order, multi-byte characters are decoded only after joining, and the file start is flushed last. The parametrized test in tests/operations/test_fresh_user_entries.py covers block sizes of 1, 2, 3, 7 and 64 bytes, a line split mid-character, and an empty file.

Reviewer: haiku-xhigh

### [PASS] A retry of a send after its record expires returns UNCHANGED

`write_send` checks the existing id before `said_of_send`, and `write_note` does the same (src/amoeba/operations/send_note.py:64-72). A same-content retry therefore never reaches the expiry check.

Reviewer: haiku-xhigh

### [PASS] The record-said children's stdout and stderr logs are pruned

`_prune_logs` walks the whole logs tree, so `said/children/*.log` gets the same age rule as every other log. The `said/*.jsonl` day files have their own 30-day cut in `day_log`. Nothing grows without bound.

Reviewer: haiku-xhigh

### [NOTE] `warn_stale_hooks` test expects a joined message that depends on `wanted_commands()` order

The assertion `"Stop, UserPromptSubmit, PostToolUse hook missing or out of date"` depends on the insertion order of `WANTED_ENTRIES`. This is deterministic in Python 3.7+, so it is acceptable. It couples a message to dict ordering and is worth knowing about when reordering entries.

Reviewer: haiku

### [NOTE] `warn_unrecorded_said` logs `failures[-1].get("reason")`, which can be `None` and is then rendered as the string `"None"`

`str(failures[-1].get("reason"))` converts a missing key to the text `None`. Every line written by `record-said` has a `reason`, so this is unlikely in practice. A default string would be clearer than the literal `None`.

Reviewer: haiku

### [NOTE] `DialogAnswer` numbering uses `len(questions) > 1`, computed over all questions, but `asked` is built only for questions whose `key` is a string

When a question has a non-string `question` key, it is skipped with `continue` before `asked` is appended, yet `len(questions)` still counts it. The numbering for remaining questions can then start at 2 with no question 1 shown. This is a narrow, malformed-input edge case. Worth tightening if the transcript shape can vary.

Reviewer: haiku

### Run Digest

- Response length: 8854 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 51
- Tokens — prompt / cached / cache write / completion / reasoning: 9308964 / 8815956 / 492936 / 113864 / not computed
- Duration: 534.1 s
- Cost: $1.35
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
