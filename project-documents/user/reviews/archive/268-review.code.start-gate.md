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
reviewedSha: 4ee83549d6534f63eeef50b60b6af876f72acd61
reviewedBlob: d06f4024bda7ded342d46ca22507faa4eade4e71
reviewedBlobCurrent: false
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 24525
    sha256: 2387512002bb2a73aa247bc36bc98d7162c5b5110ded41f56319d098d282ddbc
    whole: true
filesRead:
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/cli/start_gate_command.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/operations/start_gate.py"
  - "src/amoeba/operations/start_marker.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/wire/atomic_file.py"
  - "tests/conftest.py"
  - "src/amoeba/cli/__init__.py"
  - "src/amoeba/operations/__init__.py"
  - "src/amoeba/config/__init__.py"
  - "src/amoeba/wire/__init__.py"
  - "src/amoeba/__init__.py"
  - "tests/transcript_entries.py"
searches:
  - "grep amoeba-start-gate|amoeba-stand-in|\\[project\\.scripts\\] in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/{__init__.py,cli/__init__.py,config/__init__.py,wire/__init__.py,operations/__init__.py} in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/**/conftest.py in /Users/manta/source/repos/manta/amoeba"
  - "grep \\b(PM|pm|PMs|his|him|he)\\b|\\bPM's\\b|pms_|the_pm|pm_ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\b(PM|pm|PM's|his|him|he)\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep PLAN_THEN_QUESTION|^from transcript_entries|TOOL_RESULT,|SUMMARY_RESTORE,|TASK_NOTIFICATION, in /Users/manta/source/repos/manta/amoeba/tests/operations/test_pm_requests.py"
  - "grep def process_environment|^AUTOUPDATER_OFF|def contained_popen|def reap_orphans in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^.{89,}$ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^.{89,}$ in /Users/manta/source/repos/manta/amoeba/tests"
turns: 27
promptTokens: 835313
cachedTokens: 642565
cacheWriteTokens: 192732
completionTokens: 115481
durationSeconds: 486.0
costUsd: 0.318178
runId: run-20261130-p6-a6f92228
squadronVersion: 0.24.43
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The matcher misses shell escapes and quotes inside a program word"
    location: "src/amoeba/operations/start_gate.py:153-158"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "Two process boundaries let common failures escape as tracebacks"
    location: "src/amoeba/cli/stand_in_command.py:275"
  - id: F003
    severity: note
    category: performance-resource
    summary: "The transcript is read whole, and home resolution runs on every Bash call"
    location: "src/amoeba/operations/pm_requests.py:58-75"
  - id: F004
    severity: note
    category: error-handling-observability
    summary: "The gate fails open on every error"
    location: "src/amoeba/cli/start_gate_command.py:156"
  - id: F005
    severity: note
    category: correctness
    summary: "A message that opens with a tag is not counted as the user's"
    location: "src/amoeba/operations/pm_requests.py:119-125"
  - id: F006
    severity: note
    category: consistency-rot
    summary: "The PM-to-user rename is partial"
    location: "src/amoeba/cli/stand_in_command.py:84"
  - id: F007
    severity: note
    category: architectural-decay
    summary: "Constants that must stay in step are defined twice"
    location: "src/amoeba/operations/start_gate.py:18-19"
  - id: F008
    severity: pass
    category: security-hygiene
    summary: "The marker path cannot escape the state directory"
    location: "src/amoeba/operations/start_marker.py:38-46"
  - id: F009
    severity: pass
    category: security-hygiene
    summary: "Marker writes are atomic and private"
    location: "src/amoeba/operations/start_marker.py:49-60"
  - id: F010
    severity: pass
    category: test-debt
    summary: "Tests cannot reach the real state home"
    location: "tests/conftest.py:19-30"
  - id: F011
    severity: note
    category: consistency-rot
    summary: "Test names still say \"pm\" after the assertions moved to \"user\" wording"
    location: "tests/operations/test_stand_in.py#test_the_judge_is_told_it_never_starts_work_the_pm_did_not_ask_for"
  - id: F012
    severity: note
    category: performance-resource
    summary: "Whole transcript is read and decoded on each start-command check"
    location: "src/amoeba/operations/pm_requests.py#transcript_newest_first"
  - id: F013
    severity: note
    category: consistency-rot
    summary: "Tests hard-code the home variable name instead of the constant"
    location: "tests/cli/test_start_gate_command.py#test_the_gate_imports_no_heavy_module"
---

# Review: code — slice 268

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.2937 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0245 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku | dependency-config-debt | CONCERN | tests/test_wheel_contents.py | New `amoeba-start-gate` entry point is asserted but not declared in the diff |
| haiku | test-debt | CONCERN | tests/operations/test_pm_requests.py\#test_an_entry_that_is_not_his_does_not_count | Sidechain case depends on filtering that is not in the hunk |

## Findings

### [CONCERN] The matcher misses shell escapes and quotes inside a program word

`_line_starts_work` compares `PurePosixPath(word).name` with the rule's program name. Words come from `_split` (start_gate.py:72-80), which runs shlex in non-POSIX mode, so a backslash or an inner quote stays in the word. `_unquoted` (lines 109-112) strips only quotes that wrap the whole word. So `\sq run p56 264`, `s\q run p56 264`, and `s""q run p56 264` each produce a program name other than `sq`, and the gate lets them through. The module docstring says the list "errs toward refusing." I traced this by reading shlex and the helpers; I did not execute it. Realistic forms (`"sq" run`, `./sq run`, `env sq run`, `bash -c "sq run"`) are caught. Fix by unescaping the program word before comparing, and add these three strings to `STARTS` in `tests/operations/test_start_gate.py`.

Reviewer: haiku-xhigh

### [CONCERN] Two process boundaries let common failures escape as tracebacks

The stand-in's boundary catches `StandInError, MarkerError, OSError, json.JSONDecodeError`. It does not catch `AmoebaHomeError` (config/home.py:69), which `_override_home` raises for a relative or empty `AMOEBA_HOME`. `judge()` reaches that through `gather_standing()` → `state_layout()` (stand_in_command.py:143) before any marker code runs. Also, `is_dev_build()` (config/home.py:107) can raise `PackageNotFoundError` when `AMOEBA_HOME` is unset and the package is not installed. The module docstring (lines 10-12) promises one stderr line and exit 1. The except tuple is the one this diff edited, so the gap is on changed code even though the path predates it.

The gate has the same problem. `main()` catches `AmoebaHomeError` (start_gate_command.py:156), but `state_home()` at line 149 can also raise `PackageNotFoundError`, which that handler does not catch. Both cases still exit 1, so the impact is the message format rather than the gate's outcome. Fix by catching `AmoebaHomeError` in the stand-in and handling the metadata lookup at both boundaries.

Reviewer: haiku-xhigh

### [NOTE] The transcript is read whole, and home resolution runs on every Bash call

`transcript_newest_first` reads and decodes every line to find the newest user entry, which is near the end. The stand-in can call it up to three times per settled turn (stand_in_command.py:212, 104, 257). The gate calls it only for start commands while a marker stands, which is acceptable. `main()` resolves `state_home()` before it knows whether a marker exists (start_gate_command.py:149). With `AMOEBA_HOME` unset, that runs an `importlib.metadata` lookup on every Bash call. The cost per call is small, but the module docstring says the gate "must start fast." Reading backward from the end of the file would cut the transcript cost.

Reviewer: haiku-xhigh

### [NOTE] The gate fails open on every error

As designed (D3), any failure exits 1 and Claude Code runs the command. That covers bad input, an unreadable marker or transcript, a failed `delete_marker`, and a missing `amoeba-start-gate` on PATH (exit 127). The failure reaches stderr, so it is not silent. It is the one case where a standing marker does not stop a start. The design relies on Claude Code treating exit 1 as non-blocking, which I did not verify. This is recorded so the PM can decide whether an unreadable transcript should refuse instead.

Reviewer: haiku-xhigh

### [NOTE] A message that opens with a tag is not counted as the user's

`HARNESS_BLOCK` (line 50) treats any text block that opens with a tag such as `<config>` as harness output. The gate now uses that same filter to decide whether the user has typed since the marker. A user who pastes `<config>…</config> run it` is not counted, so the marker holds and start commands stay refused until the user types something that does not open with a tag. The failure is closed, and the user can clear it. The filter was written for the stand-in's view of requests, so it is worth a gate-specific test or a separate rule.

Reviewer: haiku-xhigh

### [NOTE] The PM-to-user rename is partial

The model prompt and reason text now say "the user," and `test_stand_in.py` asserts it. Other places still say PM: the CLI help text at line 84, which `amoeba --help` shows; the comment at line 218 ("nothing of his to settle"); and the `pm_requests` module and function docstrings (lines 1-4, 49, 136, 141, 191-197). Some test names also still say "pm" or "his" while asserting "user" text. Either finish the rename or state that "PM" stays in code and only the agent-facing text changes.

Reviewer: haiku-xhigh

### [NOTE] Constants that must stay in step are defined twice

`SEPARATOR_CHARACTERS` is `PUNCTUATION` minus `<` and `>`, written out a second time. `EXIT_OK` and `EXIT_FAILED` are defined in both `start_gate_command.py:35-37` and `stand_in_command.py:73-74`. Derive the first from the second, and move the exit codes to one shared place. These are small, but the project rules say such values should be defined once.

Reviewer: haiku-xhigh

### [PASS] The marker path cannot escape the state directory

`marker_path` accepts only `[A-Za-z0-9-]{1,64}`, checked with `fullmatch` (lines 21 and 44), so a `../` session id or a trailing newline fails before any path is built. `tests/operations/test_start_marker.py` covers `../x`, `a/b`, `a.json`, and `a\n`, and asserts that no directory is created.

Reviewer: haiku-xhigh

### [PASS] Marker writes are atomic and private

`write_marker` goes through `write_through_rename` (wire/atomic_file.py:22-35), which sets mode 0600 before writing and then renames into place. A killed write leaves `<id>.json.tmp`, which prune removes by age, as the module docstring says.

Reviewer: haiku-xhigh

### [PASS] Tests cannot reach the real state home

The autouse `amoeba_home` fixture points `AMOEBA_HOME` at a fresh temporary directory for every test. The marker tests, including the one that puts a file where the `start-gate` directory should be, therefore cannot touch `~/.local/state/amoeba`. The `__init__.py` files on the gate's import path (for example src/amoeba/cli/__init__.py) are docstring-only, so the import-weight test reflects the real import graph.

Reviewer: haiku-xhigh

### [NOTE] Test names still say "pm" after the assertions moved to "user" wording

Related: `tests/operations/test_stand_in.py#test_the_reason_is_the_stand_ins_own_word_and_never_the_pms` and `tests/cli/test_stand_in_command.py#test_the_judge_is_shown_what_the_pms_yes_answered`. The prompt and reason wording was changed from PM/he/his to user/they/their, but these test names were not updated. Either the names or the vocabulary should be made consistent.

Reviewer: haiku

### [NOTE] Whole transcript is read and decoded on each start-command check

`last_pm_entry_id` calls `transcript_newest_first`, which reads and decodes the entire transcript before the generator can stop early. The gate reads it only after `is_start_command` matches, so the cost is bounded to start commands. Still, the module docstring promises that the PreToolUse path "must start fast", and long sessions make this a full-file read on each such call. Consider reading from the end.

Reviewer: haiku

### [NOTE] Tests hard-code the home variable name instead of the constant

This test and `tests/live/start_gate/test_start_gate_live.py` pass `AMOEBA_HOME=` as a literal, while `test_an_unusable_home_is_reported_and_the_command_runs` uses `HOME_VARIABLE`. Using the constant in all three places keeps the name defined once. I could not confirm that `HOME_VARIABLE` equals `"AMOEBA_HOME"` from the diff (unverified).

Reviewer: haiku

### Run Digest

- Response length: 8415 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 27
- Tokens — prompt / cached / cache write / completion / reasoning: 835313 / 642565 / 192732 / 115481 / not computed
- Duration: 486.0 s
- Cost: $0.32
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
