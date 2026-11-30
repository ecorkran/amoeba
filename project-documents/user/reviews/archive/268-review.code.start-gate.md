---
docType: review
layer: project
reviewType: code
slice: start-gate
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/268-slice.start-gate.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261130
dateUpdated: 20261130
reviewedSha: 87650d4800419cbbae46f4e1eb7de698f948e374
reviewedBlob: c4ac0f25b4c4609f39f57ea951b77147d883dc62
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 24525
    sha256: 2387512002bb2a73aa247bc36bc98d7162c5b5110ded41f56319d098d282ddbc
    whole: true
filesRead:
  - "src/amoeba/operations/start_gate.py"
  - "src/amoeba/cli/start_gate_command.py"
  - "src/amoeba/operations/start_marker.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/wire/atomic_file.py"
  - "src/amoeba/config/home.py"
  - "docs/cli-contract.md"
  - "pyproject.toml"
  - "project-documents/user/slices/268-slice.start-gate.md"
  - "CHANGELOG.md"
  - "tests/cli/test_stand_in_command.py"
  - "tests/cli/test_start_gate_command.py"
searches:
  - "grep def write_through_rename|PRIVATE_FILE_MODE|def state_home|class AmoebaHomeError|HOME_VARIABLE\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep start-gate|start_gate|amoeba-start-gate in /Users/manta/source/repos/manta/amoeba"
  - "grep ^(import|from)  in /Users/manta/source/repos/manta/amoeba/src/amoeba/__init__.py"
  - "grep \\[project\\.scripts\\]|amoeba\\s*=\\s*\"amoeba\\.cli|amoeba-start|start_gate_command in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/**/{process_containment,live_environment,conftest,transcript_entries}.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/**/__init__.py in /Users/manta/source/repos/manta/amoeba"
  - "grep HOME_VARIABLE|AMOEBA_HOME|def state_home|def layout|mkdir in /Users/manta/source/repos/manta/amoeba/tests/conftest.py"
  - "grep ^from live\\.|AUTOUPDATER_OFF\\s*[:=]|^from live in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \\b(pm|PM|his|him|he)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in.py"
  - "grep \\b(PM|his|him|he)\\b|PM's|pm_|_pm in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_command.py"
  - "grep .{89,} in /Users/manta/source/repos/manta/amoeba"
  - "grep line-length|E501|\\[tool\\.ruff|extend-select|ignore\\s*= in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep start.gate|start_gate|stand-in|stand_in in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices"
  - "grep ^#{1,4} |^\\*\\*D\\d|^- \\*\\*D\\d|^### D\\d|^## D\\d in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/268-slice.start-gate.md"
  - "grep ^(import|from) |^    from  in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep prune_after_days.*default|default.*prune_after_days|prune_after_days:\\s*\\d+ in /Users/manta/source/repos/manta/amoeba/src"
  - "grep sq run[^\\n]{0,60}--[a-z-]+ in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep def process_environment|def contained_popen in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep . in /Users/manta/.claude/projects/-Users-manta-source-repos-manta-amoeba"
  - "list_files **/python3.12/shlex.py in /Users/manta/.local/share/uv/python"
  - "list_files **/lib/python3.1[2-4]/shlex.py in /Library/Frameworks/Python.framework"
  - "grep elif self\\.whitespace_split:|elif nextchar in self\\.quotes:|if not self\\.posix:|elif self\\.posix and nextchar in self\\.escape|No closing quotation in /Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/shlex.py"
  - "grep whitespace_split and|nextchar not in self\\.punctuation_chars in /Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/shlex.py"
  - "grep .{80,} in /Users/manta/source/repos/manta/amoeba/src/amoeba"
turns: 41
promptTokens: 2501629
cachedTokens: 2227874
cacheWriteTokens: 273721
completionTokens: 121892
durationSeconds: 538.7
costUsd: 0.486235
runId: run-20261130-p6-a6f92228
squadronVersion: 0.24.43
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "Cleanup-and-re-raise in the gate skips the required ERROR log"
    location: "src/amoeba/cli/start_gate_command.py:108-112"
  - id: F002
    severity: concern
    category: correctness
    summary: "A go-ahead typed while the judge runs can be refused, depending on write timing"
    location: "src/amoeba/cli/stand_in_command.py:243-258"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "`_refuses` deletes a bad marker file before re-raising, which hides the bad state from the next read"
    location: "src/amoeba/cli/start_gate_command.py#_refuses"
  - id: F004
    severity: concern
    category: correctness
    summary: "Start-gate refusal depends on `last_pm_entry_id` returning `None` as \"nothing newer\""
    location: "src/amoeba/cli/start_gate_command.py#_refuses"
  - id: F005
    severity: concern
    category: consistency-rot
    summary: "Stand-in prompt text was rewritten from \"PM\" to \"user\" across a large surface, with a test that enforces absence by regex"
    location: "tests/operations/test_stand_in.py#test_the_stand_ins_texts_say_the_user"
  - id: F006
    severity: note
    category: documentation-drift
    summary: "Bad-marker stderr line does not say the file was deleted"
    location: "docs/cli-contract.md:544"
  - id: F007
    severity: note
    category: correctness
    summary: "Forcing flags are a denylist next to `--resume`"
    location: "src/amoeba/operations/start_gate.py:144-150"
  - id: F008
    severity: note
    category: correctness
    summary: "A backslash on the program word hides the command"
    location: "src/amoeba/operations/start_gate.py:153-162"
  - id: F009
    severity: note
    category: error-handling-observability
    summary: "A newest user message with no uuid is treated as \"nothing newer\""
    location: "src/amoeba/operations/pm_requests.py:140-154"
  - id: F010
    severity: note
    category: error-handling-observability
    summary: "Hook failures fail open; a start command runs ungated"
    location: "src/amoeba/cli/start_gate_command.py:136-142"
  - id: F011
    severity: note
    category: performance-resource
    summary: "Transcript reads repeat, and `state_home()` runs on every Bash call"
    location: "src/amoeba/operations/pm_requests.py:58-75"
  - id: F012
    severity: note
    category: architectural-decay
    summary: "Duplicated constants and validators across the two hook CLIs"
    location: "src/amoeba/cli/stand_in_command.py:73-74"
  - id: F013
    severity: note
    category: consistency-rot
    summary: "The PM → user rename is partial outside model-facing text"
    location: "src/amoeba/cli/stand_in_command.py:84"
  - id: F014
    severity: note
    category: correctness
    summary: "A heuristic can refuse the user's own typed words"
    location: "src/amoeba/operations/pm_requests.py:119-125"
  - id: F015
    severity: pass
    category: dependency-config-debt
    summary: "The entry point and the wheel test agree"
    location: "pyproject.toml:21"
  - id: F016
    severity: pass
    category: correctness
    summary: "The marker write is atomic, private, and precedes the block"
    location: "src/amoeba/operations/start_marker.py:49-60"
  - id: F017
    severity: note
    category: correctness
    summary: "Marker is written before the block decision is emitted, and the write failure path is covered"
    location: "src/amoeba/cli/stand_in_command.py#run_stand_in"
  - id: F018
    severity: note
    category: test-debt
    summary: "Live test for the start gate depends on a real `claude` CLI and a pre-authorized spend"
    location: "tests/live/start_gate/test_start_gate_live.py#test_the_gate_refuses_a_start_command_and_the_refusal_reaches_the_model"
---

# Review: code — slice 268

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.4690 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.0172 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku | architectural-decay | CONCERN | tests/live/start_gate/seed_marker_hook.py\#start_command | Hardcoded session-start command list duplicates `start_gate.py` knowledge in test and live fixtures |
| haiku | performance-resource | CONCERN | src/amoeba/operations/pm_requests.py\#transcript_newest_first | `transcript_newest_first` reads the whole transcript into memory on every gate invocation |

## Findings

### [CONCERN] Cleanup-and-re-raise in the gate skips the required ERROR log

`_refuses` catches `MarkerError`, deletes the bad marker, and re-raises. The module has no logger, and nothing is logged at ERROR. Project rule (a) for try/except requires `logger.exception` before a re-raise. This block is not a logged re-raise, a justified swallow, or a process-boundary handler. `main()` (lines 139-142) prints the parse error once but never says a marker was deleted. Fix: log the deletion with `logger.exception` here, or move the deletion into `main()`. Translation re-raises such as `start_marker.py:76-77` and the existing `ask_model` pattern raise the same question, so the PM may want to settle it project-wide.

Reviewer: haiku-xhigh

### [CONCERN] A go-ahead typed while the judge runs can be refused, depending on write timing

`_mark_continued_turn` reads the transcript after the model replies and stores the newest user entry as the marker's baseline. The comment says a message typed during judging "does not end the marker". That holds only if Claude Code has already written the message to the transcript when the marker is written. If the entry lands later, it is newer than the baseline, and the next start command lifts the gate. Whether the user's message is honored therefore depends on flush timing. `test_a_message_sent_while_judging_is_in_the_marker` (tests/cli/test_stand_in_command.py:270) writes the message synchronously inside the stubbed judge, so it covers only the in-time ordering. Make the baseline timing-independent or document the race, and add a test for the late-write ordering.

Reviewer: haiku-xhigh

### [CONCERN] `_refuses` deletes a bad marker file before re-raising, which hides the bad state from the next read

The `except MarkerError:` branch calls `delete_marker(path)` and then re-raises. The re-raise is correct under the exception-handling rule. The concern is that the deletion itself can raise `OSError` inside the handler, which would replace the `MarkerError` with an unrelated `OSError` and lose the original cause. Chaining is not visible in the diff. Consider `raise ... from` or a comment explaining the ordering.

Reviewer: haiku

### [CONCERN] Start-gate refusal depends on `last_pm_entry_id` returning `None` as "nothing newer"

`_refuses` treats `newest is None` as "no newer message, so the marker holds." `last_pm_entry_id` also returns `None` when the newest PM message has no `uuid`. In that case the gate keeps refusing even though the user may have typed something after the marker. The code comment acknowledges the first case, but the second case silently collapses into it. This is a fail-open-to-refuse decision that should be stated explicitly, or the `uuid`-less case should be distinguished.

Reviewer: haiku

### [CONCERN] Stand-in prompt text was rewritten from "PM" to "user" across a large surface, with a test that enforces absence by regex

The change renames the persona terminology throughout `INSTRUCTIONS`, reason text and prompt headers. The new test scans for `pm|he|his|him` and fails on any match, with the exception of the literal phrase "PM decision". The word "PM" appears in other places in the rest of the codebase, and the regex will also match a legitimate pronoun in future prose. This is a brittle guard. It is not wrong today, but it will generate false failures when the instructions are edited.

Reviewer: haiku

### [NOTE] Bad-marker stderr line does not say the file was deleted

The docs say a bad marker is deleted and the gate "says so on stderr". `_refuses` deletes it and re-raises, and `main()` prints only the parse error. `test_a_bad_marker_file_is_removed_and_reported` (tests/cli/test_start_gate_command.py:209) checks that the file is gone and that stderr is one prefixed line. It does not check that the line reports the deletion. Add the fact to the message, or correct the doc.

Reviewer: haiku-xhigh

### [NOTE] Forcing flags are a denylist next to `--resume`

`_starts_work` treats a command as free when a free flag such as `--resume` is present and no listed forcing flag is. Any `sq run --resume` flag missing from `forcing_flags` runs ungated, for example a future `--force` or `--rerun`. That cuts against D2's "errs toward refusing". I could not check sq's flag list from this repo. If the list is complete, say so in a comment. Otherwise, allow only known-free flag combinations after `--resume`.

Reviewer: haiku-xhigh

### [NOTE] A backslash on the program word hides the command

In the stdlib `shlex.py` for Python 3.12, backslash is an escape only when `self.posix` is true. With `whitespace_split` set, a leading `\` stays in the token. So `\sq run p56 264` yields the word `\sq`. `PurePosixPath('\\sq').name` is `\sq`, which does not match `sq`, so the command is not refused. Bash runs `sq` here, since a backslash suppresses alias expansion. `s""q run x` has the same gap. Strip a leading backslash and empty quote pairs before the program comparison, and add `\sq run x` to `STARTS`.

Reviewer: haiku-xhigh

### [NOTE] A newest user message with no uuid is treated as "nothing newer"

`last_pm_entry_id` returns `None` both when no user message exists and when the newest one has no `uuid`. The gate reads `None` as "nothing newer" and keeps refusing. No later message can lift the marker. The stand-in then reports "no message of the user's" (`stand_in_command.py:256-257`), which names the wrong cause. The docs' dead-end paragraph covers only the case where user entries are not found. Return a distinct result, or fail explicitly on a message without a uuid, and document the choice.

Reviewer: haiku-xhigh

### [NOTE] Hook failures fail open; a start command runs ungated

Any gate failure exits 1, and Claude Code then runs the command. The causes include bad input, an unreadable transcript, and a missing `amoeba-start-gate` on the hook's PATH. This is the documented choice (design D3; docs/cli-contract.md:550 and 562-564). I record it so the residual case is visible: a start command is not refused when the gate cannot read its transcript.

Reviewer: haiku-xhigh

### [NOTE] Transcript reads repeat, and `state_home()` runs on every Bash call

`transcript_newest_first` reads and decodes every line eagerly. Each judged Stop reads the transcript in `judge`. `closing_message` reads it again when the hook omits `last_assistant_message` (`stand_in_command.py:104`). A settled turn adds a third read in `_mark_continued_turn` (`:255`). The gate reads it on each start command while a marker stands. One session file here has 1,955 lines, so this matters for long sessions. Separately, `_refuses` calls `state_home()` (`start_gate_command.py:107`) before any cheap check. When `AMOEBA_HOME` is unset, `is_dev_build()` reads the install record through `importlib.metadata` (`config/home.py:104-108`) on every Bash call. I could not measure timings. Read the transcript once per turn and pass the lines along. Checking `is_start_command` before `state_home()` would also change when a bad marker is removed, so decide which behavior you want.

Reviewer: haiku-xhigh

### [NOTE] Duplicated constants and validators across the two hook CLIs

`EXIT_OK` and `EXIT_FAILED` are defined here and again in `start_gate_command.py:35-37`. Hook field names are literals in `stand_in_command.py` (`_transcript_path`, line 92) but named constants in `start_gate_command.py:40-41`. The `_object`/`_string` validators (`start_gate_command.py:70-80`) overlap `_dict` in `pm_requests.py:53-55`. Move the exit codes and hook field names into one small module that both CLIs import.

Reviewer: haiku-xhigh

### [NOTE] The PM → user rename is partial outside model-facing text

Design D4 renamed the model-facing texts. This file still says "the PM" in the argparse help (line 84), a docstring (line 141), and a comment (line 218). A test name in `tests/operations/test_pm_requests.py` still uses the old pronoun form. Pick one term for the non-model-facing text. If identifiers such as `last_pm_entry_id` and `pm_entry_id` keep the PM name on purpose, say so.

Reviewer: haiku-xhigh

### [NOTE] A heuristic can refuse the user's own typed words

`_typed_texts` drops any text block that opens with a lowercase tag (`HARNESS_BLOCK`). That rule was written to keep harness text out of the stand-in's prompt. `last_pm_entry_id` now uses it too. A typed message whose first block is `<b>…` or `<div …>` therefore does not count as the user's newest message. The gate does not lift, and a start command is refused right after the user spoke. Messages that open with other text are unaffected. Give the gate its own check, or add a test for a typed message that opens with a lowercase tag.

Reviewer: haiku-xhigh

### [PASS] The entry point and the wheel test agree

`amoeba-start-gate = "amoeba.cli.start_gate_command:main"` matches what `tests/test_wheel_contents.py` expects, and the docs' set-up entry names the same script.

Reviewer: haiku-xhigh

### [PASS] The marker write is atomic, private, and precedes the block

`write_marker` writes through `<name>.tmp` and renames it into place with mode 0600 (`wire/atomic_file.py:22-35`). `run_stand_in` writes the marker before it prints the `block` (`stand_in_command.py:270`), so a failed write ends the turn. Prune removes old markers and leftover `.tmp` files (`prune.py:128-133`).

Reviewer: haiku-xhigh

### [NOTE] Marker is written before the block decision is emitted, and the write failure path is covered

The ordering (marker write before the `block` output) is intentional and tested by `test_a_marker_that_cannot_be_written_ends_the_turn`. The stand-in returns `EXIT_FAILED` when the marker write fails, so the turn ends ungated. This matches the stated design. No action required.

Reviewer: haiku

### [NOTE] Live test for the start gate depends on a real `claude` CLI and a pre-authorized spend

The live test is gated by the project's live-test convention, which pre-authorizes this spend. It asserts on the refusal reaching the model and on the marker count. It does not assert on latency or resource bounds, which the load-tier rule applies only to simulation, network, concurrency or environment paths. Informational only.

Reviewer: haiku

### Run Digest

- Response length: 11088 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 41
- Tokens — prompt / cached / cache write / completion / reasoning: 2501629 / 2227874 / 273721 / 121892 / not computed
- Duration: 538.7 s
- Cost: $0.49
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
