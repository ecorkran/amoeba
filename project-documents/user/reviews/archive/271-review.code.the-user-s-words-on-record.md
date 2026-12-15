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
reviewedSha: c1e3b1ffa914daf9296d6c955eb3caeb6822ed65
reviewedBlob: 330f267ec2c18b0f198f014c72feeeef1b2cf1f3
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/cli/record_said_command.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/operations/pm_dialogs.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/cli/claude_hooks.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/config/starter_config.yaml"
  - "src/amoeba/wiring.py"
  - "src/amoeba/cli/stand_in_said.py"
  - "src/amoeba/operations/said.py"
  - "src/amoeba/cli/main.py"
searches:
  - "grep def (prune|_prune|prune_logs|sweep_logs)|prune_after_days|rglob|logs_dir\\(\\) in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def encode_timestamp|def decode_timestamp|def optional_integer in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep OperationName\\.SAID|SAID in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep said_keep_days|prune_after_days in /Users/manta/source/repos/manta/amoeba"
  - "grep record-said|record_said|UserPromptSubmit|said_record in /Users/manta/source/repos/manta/amoeba/project-documents"
  - "grep said_keep_days in /Users/manta/source/repos/manta/amoeba/src"
  - "grep (one attempt|each message|per message|fresh|retry|retries|no retry|drop|lost|one line) in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/271-slice.the-user-s-words-on-record.md"
  - "grep said|standing|\"verdict\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_instructions.md"
  - "grep OPERATIONAL_ERRORS\\s*(:|=)|class StepDocumentError|def stderr_text in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def (prose_line|indented|wrapped)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "list_files {CLAUDE.md,AGENTS.md} in /Users/manta/source/repos/manta/amoeba"
  - "grep Check a relayed decision's record in /Users/manta/source/repos/manta/amoeba"
  - "grep ^EXIT_\\w+ in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/exit_codes.py"
turns: 29
promptTokens: 3610719
cachedTokens: 3189847
cacheWriteTokens: 420840
completionTokens: 88759
durationSeconds: 401.9
costUsd: 0.937402
runId: run-20261214-p6-e118efff
squadronVersion: 0.25.13
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "Human entries with an unreadable uuid or timestamp are dropped without a trace"
    location: "src/amoeba/operations/pm_requests.py:305"
  - id: F002
    severity: note
    category: documentation-drift
    summary: "Module docstring says every failure exits 0; the code exits 1 for home and OS errors"
    location: "src/amoeba/cli/record_said_command.py:9-11"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "Exit-code constants are redefined here"
    location: "src/amoeba/cli/record_said_command.py:65-66"
  - id: F004
    severity: note
    category: architectural-decay
    summary: "`StatusResult` branch in `_session_records` cannot match"
    location: "src/amoeba/cli/stand_in_said.py:104"
  - id: F005
    severity: note
    category: error-handling-observability
    summary: "The swallowed read error has no inline justification"
    location: "src/amoeba/cli/stand_in_said.py:98-100"
  - id: F006
    severity: note
    category: correctness
    summary: "A typed message can lose its number to the 20-record window shared with dialog answers"
    location: "src/amoeba/cli/stand_in_said.py:64"
  - id: F007
    severity: note
    category: consistency-rot
    summary: "Subcommand name is recovered by splitting a string"
    location: "src/amoeba/cli/claude_hooks.py:74"
  - id: F008
    severity: note
    category: performance-resource
    summary: "Every prompt waits for a CLI that imports every command"
    location: "src/amoeba/cli/main.py:16-45"
  - id: F009
    severity: note
    category: architectural-decay
    summary: "`pm_requests.py` is 316 lines, past the guideline and the design's estimate"
    location: "src/amoeba/operations/pm_requests.py"
  - id: F010
    severity: pass
    category: correctness
    summary: "Reverse block reader reassembles lines across block boundaries"
    location: "src/amoeba/operations/pm_requests.py:81-107"
  - id: F011
    severity: pass
    category: performance-resource
    summary: "Child logs are bounded by the existing prune pass"
    location: "src/amoeba/operations/prune.py:83-112"
  - id: F012
    severity: note
    category: other
    summary: "Diff-only review: no line-level slips found in the changed hunks"
    location: "unverified"
---

# Review: code — slice 271

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.7209 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.2165 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/amoeba/operations/pm_requests.py:210 | Stop hook parses the whole transcript to collect message uuids |

## Findings

### [CONCERN] Human entries with an unreadable uuid or timestamp are dropped without a trace

`fresh_user_entries` skips an entry with `continue` when its `uuid` is not a string or its `timestamp` does not parse (`_written_at` returns `None` at line 274). Nothing is logged. The child writes a line only on failure (record_said_command.py:134-138), and `amoeba status` warns only on those lines. If Claude Code changes the timestamp shape for human entries, user messages stop being recorded and nothing warns. The live test `tests/live/said/test_record_live.py` would catch it, but only when run. The design accepts passing such entries over (`test_an_entry_with_no_uuid_or_time_is_passed_over` pins it), but the loss is total and silent. A single log line for a human-origin entry skipped on shape would give `status` something to show.

Reviewer: haiku-xhigh

### [NOTE] Module docstring says every failure exits 0; the code exits 1 for home and OS errors

The docstring says "Every failure is one line ... and exit 0." The outer handler at lines 139-141 writes to stderr and returns `EXIT_FAILED` for `AmoebaHomeError` and `OSError`, which the slice design also specifies (exit 1 when the state home is missing). The docstring of `run_record_said` (lines 111-112) is correct; the module docstring should match it.

Reviewer: haiku-xhigh

### [NOTE] Exit-code constants are redefined here

`cli/exit_codes.py` already defines `EXIT_OK = 0` (line 8). This module redefines it, and adds `EXIT_FAILED = 1`, which has the same value as `EXIT_REJECTED` but means "hook failure". `stand_in_command.py` has the same pair (pre-existing). Import `EXIT_OK` from `exit_codes` and decide once whether hook failures use `EXIT_ERROR` (3) or a name of their own.

Reviewer: haiku-xhigh

### [NOTE] `StatusResult` branch in `_session_records` cannot match

`invoke(OperationName.SAID, ...)` returns a `SaidResult` for every outcome. The `StatusResult` member of the `isinstance` check can never match, and it is the only use of the import at line 23. The `else` message, "said gave a SaidResult", is reached for a `SaidResult` that has no problems, such as a SHOWN outcome, which reads oddly. Remove the member and the import.

Reviewer: haiku-xhigh

### [NOTE] The swallowed read error has no inline justification

`except OPERATIONAL_ERRORS` logs with `logger.exception` and returns a line rather than re-raising. AGENTS.md rule (b) asks for a comment at the handler saying why swallowing is correct. The reason is in the module docstring (lines 4-7) but not at the handler. The `AmoebaHomeError` branch directly above has its comment, so add one here too. `gather_standing` (stand_in_command.py:130-132) has the same gap, pre-existing.

Reviewer: haiku-xhigh

### [NOTE] A typed message can lose its number to the 20-record window shared with dialog answers

The stand-in numbers the last three user messages from the session's newest 20 records (`SAID_LIST_LIMIT`). Dialog answers draw on the same window. If 18 or more dialog answers come after a typed message that is still among the last three, that message gets no `(said N)` and no quote, and nothing says so. The verdict is still made, just unquoted. The stand-in needs only the records of the last three messages plus the dialog answers, so it could use its own read limit.

Reviewer: haiku-xhigh

### [NOTE] Subcommand name is recovered by splitting a string

`wanted_commands()` takes `hook["command"].split()[-1]`. This works for the current strings. If an argument is ever added after the subcommand, `amoeba init` would name the wrong command in its hooks line. The name is already known when `_entry` is called, so store it or build the line from `STAND_IN_COMMAND` and `RECORD_SAID_COMMAND` directly.

Reviewer: haiku-xhigh

### [NOTE] Every prompt waits for a CLI that imports every command

`UserPromptSubmit` runs `amoeba record-said` before each prompt goes to the model, and Claude Code waits for it. `main.py` imports every command module at module top, including `record_said_command`, so each hook run pays Python start-up plus the full CLI import before `run_record_said` starts. The slice says the hook "cannot wait", which covers the model call but not this start-up cost, and the cost is not measured. The `pm_requests` docstring (lines 6-8) shows the project already cares about start-up for the stand-in. Measure `amoeba record-said` start-up and set a budget, or give the hook a lazier entry point.

Reviewer: haiku-xhigh

### [NOTE] `pm_requests.py` is 316 lines, past the guideline and the design's estimate

The slice design estimates this file at about 190 lines (271 slice, file-sizes note). The AGENTS.md guideline is about 300. The block reader `newest_lines` (lines 73-107) is separable and has its own tests, so moving it out would bring the file in line. Also, `_dict` at line 51 is a private alias of the public `pm_dialogs.as_dict`, so one helper has two names.

Reviewer: haiku-xhigh

### [PASS] Reverse block reader reassembles lines across block boundaries

I traced `newest_lines` by hand on `"AAA\nBB\nC"` with 3-byte blocks. Partial pieces are kept as bytes and joined before decoding, so a line split across blocks decodes whole, including a multi-byte character split at a block edge. The output order matches the old split-and-reverse. The parametrized `test_newest_lines_are_the_files_lines_backwards` covers the same cases. I did not run it.

Reviewer: haiku-xhigh

### [PASS] Child logs are bounded by the existing prune pass

The new `said/children/` stdout and stderr logs, and the day files, are removed by `_prune_logs`, which walks all of `logs/`. Anything not matched by a named rule is removed once older than `prune_after_days` (line 112). The unbounded-growth risk I checked for does not apply.

Reviewer: haiku-xhigh

### [NOTE] Diff-only review: no line-level slips found in the changed hunks

I read each changed hunk for wrong variables, inverted conditions, misnamed calls and test/body mismatches and found none that I could confirm from the text shown. Items I could not check without the surrounding files include whether `OperationName.SAID.cli_name`, `recent_lines`, `fresh_user_entries` and the `Transaction` helpers exist with the signatures used, and whether `DialogSection` and `AttachedSaid.shown` are referenced consistently across modules. A file-level read is needed before relying on this PASS.

Reviewer: haiku

### Run Digest

- Response length: 7105 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 29
- Tokens — prompt / cached / cache write / completion / reasoning: 3610719 / 3189847 / 420840 / 88759 / not computed
- Duration: 401.9 s
- Cost: $0.94
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
