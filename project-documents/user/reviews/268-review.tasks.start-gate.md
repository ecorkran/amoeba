---
docType: review
layer: project
reviewType: tasks
slice: start-gate
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/268-tasks.start-gate.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261130
dateUpdated: 20261130
reviewedSha: 3c5e90d3868fc13f160082b4f382e0995d48ad65
reviewedBlob: 0655b6a77f2d90fdcadcce6164df61eff907067e
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 59
injected:
  - key: input
    path: "project-documents/user/tasks/268-tasks.start-gate.md"
    chars: 26948
    sha256: 3f713a4263614239ffe1dbf219fe61e8ea4607895da77cc0fa8424a0e7f5ecf8
    whole: true
  - key: against
    path: "project-documents/user/slices/268-slice.start-gate.md"
    chars: 10225
    sha256: d5643f20852128b4e31722f8b6564d9e3110ad78c8fab45b8f3cc9a9b539951c
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 24525
    sha256: 2387512002bb2a73aa247bc36bc98d7162c5b5110ded41f56319d098d282ddbc
    whole: true
filesRead:
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/wire/atomic_file.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/config/home.py"
  - "tests/transcript_entries.py"
  - "tests/operations/test_pm_requests.py"
  - "tests/cli/test_stand_in_command.py"
  - "tests/operations/test_stand_in.py"
  - "pyproject.toml"
  - "tests/test_wheel_contents.py"
  - "tests/test_import_boundaries.py"
  - "tests/process_containment.py"
  - "tests/live_environment.py"
  - "tests/live/stand_in/test_stand_in_live.py"
  - "tests/live/channels/harness.py"
  - "tests/operations/test_prune.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/wiring_steps.py"
  - "tests/test_contract_docs.py"
  - "src/amoeba/upstream/squadron/resume_argv.py"
  - "/Users/manta/.local/share/uv/tools/squadron-ai/lib/python3.14/site-packages/squadron/cli/commands/run.py"
  - "/Users/manta/.local/share/uv/tools/squadron-ai/lib/python3.14/site-packages/squadron/cli/commands/run_producer_only.py"
  - "tests/hub/test_door_operations.py"
  - "tests/hub/test_nothing_unserved.py"
searches:
  - "list_files src/amoeba/**/*.py in ."
  - "list_files tests/**/*.py in ."
  - "list_files {tests/transcript_entries.py,tests/test_wheel_contents.py,tests/test_import_boundaries.py,tests/live/stand_in/**/*.py,tests/live/channels/harness.py,tests/operations/test_pm_requests.py,tests/operations/test_stand_in.py,tests/cli/test_stand_in_command.py,tests/operations/test_prune.py,tests/cli/test\u2026 in ."
  - "grep ^(from|import) |^\\S.*=|^def |^class  in /Users/manta/source/repos/manta/amoeba/src/amoeba/__init__.py"
  - "grep ^(from|import)  in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep prune\\(|def main|sys\\.exit\\(|raise SystemExit in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^## |^### |Unreleased in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep Unreleased|^##  in /Users/manta/source/repos/manta/amoeba/CHANGELOG.md"
  - "grep purity|test_home_access|AMOEBA_HOME|os\\.environ|Path\\.home|stand.in|stand_in|PM decision|PRUNE|producer-only|--replay|--flagged in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep prune in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep pm_requests|_transcript_newest_first|_last_message_from_transcript|_text_blocks|transcript_lines|transcript_entries in /Users/manta/source/repos/manta/amoeba"
  - "grep producer|--replay|--flagged|--decision|--from\\b|--validate|--explain|--status|--dry-run in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream"
  - "grep AMOEBA_HOME|tmp_path|autouse in /Users/manta/source/repos/manta/amoeba/tests/conftest.py"
  - "grep console_scripts|project\\.scripts|amoeba-mcp|entry_points in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep producer.only|producer_only|--instructions|--item|--flagged|--from in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/run_producer_only*.py in /Users/manta/source/repos/manta/amoeba/.venv"
  - "list_files **/squadron*/**/run.py in /Users/manta/.local/share/uv/tools"
  - "grep resume in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/220-arch.program-tool.md"
  - "grep add_argument\\(|producer|resume in /Users/manta/.local/share/uv/tools/squadron-ai/lib/python3.14/site-packages/squadron/cli/commands/run.py"
  - "grep add_parser\\(\\s*\"review\"|\"review\"|add_argument\\(\\s*\"(list|--help|-h)\" in /Users/manta/.local/share/uv/tools/squadron-ai/lib/python3.14/site-packages/squadron/cli"
  - "grep def check_producer_only_flags|def apply_producer_only|resume|raise|Error|return in /Users/manta/.local/share/uv/tools/squadron-ai/lib/python3.14/site-packages/squadron/cli/commands/run_producer_only.py"
  - "grep replay|step_done|verdict|max_cost|--param|explain|validate_only|dry_run|next_step|add_typer|@review_app\\.command|@app\\.command|name=\"list\" in /Users/manta/.local/share/uv/tools/squadron-ai/lib/python3.14/site-packages/squadron/cli"
  - "grep \"--(replay|from|validate|explain|status|dry-run|max-cost|param|step-done|verdict|decision|item|flagged|instructions|help)\"|\"-r\"|\"-h\" in /Users/manta/.local/share/uv/tools/squadron-ai/lib/python3.14/site-packages/squadron/cli/commands/run.py"
  - "grep command\\(|@review_app|@app|name=\"|typer\\.Argument|add_typer in /Users/manta/.local/share/uv/tools/squadron-ai/lib/python3.14/site-packages/squadron/cli/commands/review.py"
  - "grep rglob\\(|\\.glob\\(|iterdir\\(|walk\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \"type\":\"image\" in /Users/manta/.claude/projects"
  - "grep \"queued_command\" in /Users/manta/.claude/projects"
  - "grep \"kind\":\"human\".*\"type\":\"image\"|\"type\":\"image\".*\"kind\":\"human\" in /Users/manta/.claude/projects"
  - "grep step_done|verdict_option|\\bverdict\\b in /Users/manta/.local/share/uv/tools/squadron-ai/lib/python3.14/site-packages/squadron/cli/commands/run.py"
sectionsInDocument: 3
sectionsCovered: 3
effort: xhigh
turns: 60
promptTokens: 3488450
cachedTokens: 3233234
cacheWriteTokens: 255176
completionTokens: 186053
durationSeconds: 779.5
costUsd: 0.762558
costBasis: provider
runId: run-20261130-p5-c08e8a17
squadronVersion: 0.24.43
findings:
  - id: F001
    severity: concern
    category: accuracy
    summary: "Task 1's `--producer-only` justification is wrong: the flag does nothing on a resume"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:66"
  - id: F002
    severity: concern
    category: design-conflict
    summary: "The free plain-resume carve-out contradicts squadron's definition of a plain resume"
    location: "project-documents/user/slices/268-slice.start-gate.md:67"
  - id: F003
    severity: concern
    category: spec-precision
    summary: "`last_agent_words` as specified changes what the closing-message fallback returns"
    location: "src/amoeba/cli/stand_in_command.py:99"
  - id: F004
    severity: concern
    category: test-quality
    summary: "The pronoun test can pass while the `answered=None` fallback still says \"he\""
    location: "src/amoeba/operations/stand_in.py:188"
  - id: F005
    severity: concern
    category: test-quality
    summary: "Two transcript fixtures can pass for the wrong reason"
    location: "tests/transcript_entries.py:120"
  - id: F006
    severity: concern
    category: sizing
    summary: "Task 12 bundles two independent live tests and a probe; split it"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:196"
  - id: F007
    severity: note
    category: error-handling
    summary: "Task 8's failure list misses two exceptions the gate can raise"
    location: "src/amoeba/config/home.py:73"
  - id: F008
    severity: note
    category: spec-precision
    summary: "Comment removal runs before the quote re-split"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:72"
  - id: F009
    severity: note
    category: accuracy
    summary: "`--replay` and `--from` are described on the wrong basis"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:66"
  - id: F010
    severity: note
    category: traceability
    summary: "Task 2's \"each from the design's Success Criteria\" is not accurate"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:82"
  - id: F011
    severity: note
    category: accuracy
    summary: "Prune is called from four modules, not from `wiring.py`"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:47"
  - id: F012
    severity: note
    category: spec-precision
    summary: "Session-id pattern and marker mode are under-specified"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:90"
  - id: F013
    severity: note
    category: coverage
    summary: "Two behaviours in Task 11 have no test"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:183"
  - id: F014
    severity: note
    category: walkthrough
    summary: "A reply typed while the stand-in judges is refused"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:182"
  - id: F015
    severity: note
    category: walkthrough
    summary: "Any later user message lifts the refusal, including a question"
    location: "project-documents/user/slices/268-slice.start-gate.md:48"
  - id: F016
    severity: note
    category: walkthrough
    summary: "Quoted text containing `sq run` is refused while a marker stands"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:73"
  - id: F017
    severity: note
    category: verification
    summary: "Claude Code hook behaviour is not verified here"
    location: "unverified"
  - id: F018
    severity: note
    category: coverage
    summary: "The design has no Test Cases section"
    location: "project-documents/user/slices/268-slice.start-gate.md:100"
  - id: F019
    severity: pass
    category: coverage
    summary: "Every success criterion has a task"
    location: "project-documents/user/slices/268-slice.start-gate.md:100"
  - id: F020
    severity: pass
    category: existing-code
    summary: "Existing tests are named by rules"
    location: "tests/cli/test_stand_in_command.py:68"
  - id: F021
    severity: pass
    category: existing-code
    summary: "Code facts in the Context Summary hold"
    location: "src/amoeba/operations/pm_requests.py:49"
  - id: F022
    severity: pass
    category: accuracy
    summary: "The D2 squadron flags exist"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:66"
  - id: F023
    severity: pass
    category: sequencing
    summary: "Sequencing and commit markers hold"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:86"
---

# Review: tasks — slice 268

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 1's `--producer-only` justification is wrong: the flag does nothing on a resume

Task 1 makes `--producer-only` start-forcing because it "reruns the producer step on a resume". In squadron the `--resume` branch never reads the flag. It reads the stored `state.producer_only` (`squadron/cli/commands/run.py:1567`), and a producer-only run "stays producer-only on every resume path" (`run.py:253`). `apply_producer_only` runs only on the new-run and dry-run paths (`run.py:917`, `1582`). `check_producer_only_flags` refuses the flag only beside `--from`, `--item` or `--flagged` (`run_producer_only.py:40-61`), so `sq run --resume id --producer-only` is accepted and the flag is ignored. By D2's own test ("picks new or redone work") it should stay free, like `--max-cost`, or the stated reason must change. The wrong premise also reaches the design's D2 row (design line 61) and Task 2's start case (line 82).

### [CONCERN] The free plain-resume carve-out contradicts squadron's definition of a plain resume

The design says `sq run --resume` stays free "for a plain resume", and that a resume naming "new or redone work" is a start. Squadron defines a plain resume as the retry: `_resume_params` says "`retry` is the default resume" (`run.py:313-316`), and this repo says the same at `src/amoeba/upstream/squadron/resume_argv.py:25` ("A plain `--resume` is Squadron's retry"). A retry reruns the stopped step, which is the redone work D2 names. Task 1 also treats `--producer-only` as a start because it reruns the producer step on a resume, so two reruns get different verdicts. Tasks 2 (line 83) and 9 (line 158) pin the free cases `sq run --resume id`, `--resume=id` and `-r id`. If the parent slice's decision is to keep resume free, the design should state that basis; the plan cannot settle it.

### [CONCERN] `last_agent_words` as specified changes what the closing-message fallback returns

Task 5 (line 107) defines `last_agent_words` as "the newest assistant entry's text" through `_agent_words`, which returns `None` for a tool-only entry. Read literally, it returns `None` when the newest assistant entry is a `tool_use`. Today's `_last_message_from_transcript` (lines 99-115) returns the newest assistant entry that has text. Claude Code writes each content block as its own entry (`tests/transcript_entries.py:3-4`), so a tool-only entry can be the newest. The fallback would then return "" where it returns "Here is the answer." today, and `judge` would find no hand-off and return no judgement. Task 6's test (line 127) checks only newest text and `None`, so nothing catches this. Fix: specify "the newest assistant entry that has text", as `agent_words_before_last_request` walks past tool-only entries, and add a test with [text, tool_use] newest.

### [CONCERN] The pronoun test can pass while the `answered=None` fallback still says "he"

Task 10 (line 175) asserts that `build_prompt` rendered with empty rules, memory and standing has no `\b(pm|he|his|him)\b`. The `answered=None` branch renders "(nothing: it was the first thing he said to this session)" (`stand_in.py:188-192`). A test that passes a non-empty `answered` never renders that text, so the assertion passes with "he" still in the prompt. The success criterion (design line 109) covers every stand-in text. Fix: render twice, once with `answered=None` and once with a real answer, with a non-empty `requests` list so the `[n of N]` headings render.

### [CONCERN] Two transcript fixtures can pass for the wrong reason

`transcript_lines` uses `json.dumps` with the default `ensure_ascii=True`, so an em dash is written as `\u2014`. Task 5 changes it to `ensure_ascii=False` for the U+2028 case (line 113), but `CUT_MID_CHARACTER` (line 114) is specified only as "UTF-8 JSON holding an em dash". Built the default way, the cut never splits a multi-byte character, so the `UnicodeDecodeError` path in `transcript_newest_first` is never exercised, and Task 6's test (line 124) passes through the JSON-error path instead. Likewise, "a sidechain user entry" (line 123) must have human origin (`{**pm_prompt(...), "isSidechain": True}`, as `tests/operations/test_pm_requests.py:62` does), or the `isSidechain` check goes untested. Fix: build both fixtures with `ensure_ascii=False`, and add a guard that `CUT_MID_CHARACTER` fails `.decode("utf-8")`, as the U+2028 guard (line 126) does for `splitlines`.

### [CONCERN] Task 12 bundles two independent live tests and a probe; split it

Task 12 holds the stand-in incident case (which needs only Task 10), a probe, a Stop-hook seeder, a fake `sq`, a settings file, a stream-json run, four assertions and a design edit. The two live tests have different dependencies (the stand-in case on Task 10; the gate case on Tasks 8 and 11) and fail in different ways. Split it into a stand-in live task (`tests/live/stand_in`) and a start-gate live task (probe plus `tests/live/start_gate`), each with its own commit marker. Task 13 then becomes 14.

### [NOTE] Task 8's failure list misses two exceptions the gate can raise

`_override_home` raises `AmoebaHomeError` for an empty or relative `AMOEBA_HOME`, and `state_home()` calls it. A non-UTF-8 marker raises `UnicodeDecodeError`, which `read_marker` does not turn into `MarkerError`. Task 8's failure list (line 147) names neither, so `main` would print a traceback instead of one stderr line. Exit 1 still lets the command run, as designed, and no data is lost. Add both to `main`'s handler, or state why they propagate.

### [NOTE] Comment removal runs before the quote re-split

Lines 72-73 order the steps: drop comments, strip quotes, then re-split quoted words. Re-split words never go through comment removal, so `bash -c "sq run x # --help"` counts `--help` as a free flag and the command runs. It is rare, but it is a bypass of "errs toward refusing". The fix must keep `git commit -m "# fix" && sq run x` a start (line 82): comment removal after the re-split must not drop the words after a `#` that came from a quoted word. State that rule explicitly.

### [NOTE] `--replay` and `--from` are described on the wrong basis

In squadron, `--replay` is a hidden flag that marks a run as a `sq replay` experiment for stats (`squadron/cli/commands/run.py:1263-1268`). It matters only where a run is already a start, so the D2 reason "picks new or redone work" is wrong for it. `--from` with `--resume` is refused outright by squadron (`run.py:1314-1316`). The gate's verdict for both is harmless over-refusal. Correct the reason, or drop `--replay` from the list.

### [NOTE] Task 2's "each from the design's Success Criteria" is not accurate

Several starts are not in the design's Success Criteria. `cf build`, `echo "sq run x"`, the broken-quoting case and `sq run --resume id --producer-only` trace to D2, not to the Success Criteria. Change the heading to "from the design's Success Criteria and D2" so each case is traceable.

### [NOTE] Prune is called from four modules, not from `wiring.py`

Line 47 says prune runs "from `wiring.py`". `wiring.py:141-149` only binds the layout (`_prune_in`). The calls are in `wiring_steps.py:255-263` (after each call), `wiring_pause.py:118` and `wiring_gather.py:155`. The conclusion holds, since all of them use the local layout, but the citation is wrong.

### [NOTE] Session-id pattern and marker mode are under-specified

A regex anchored with `$` accepts `"abc\n"`, because Python's `$` matches before a trailing newline. Line 90 needs `fullmatch`, and Task 4's tests should include that case. Line 93 also sets `PRIVATE_FILE_MODE` (0o600) on the marker, which the design never states. The marker holds no credential, so either the design should state the mode or it should be dropped.

### [NOTE] Two behaviours in Task 11 have no test

Task 11 lists "no user entry found" as a failure path, but its tests (lines 186-190) cover a missing session id, a bad one, a failed write and `for_pm`. The no-entry path is nearly unreachable, because `judge` returns early unless the PM made a request. D1's "the stand-in's next `settled` answer replaces it" (design line 49) has no test either. Add a replacement test; the no-entry path can stay untested with a stated reason.

### [NOTE] A reply typed while the stand-in judges is refused

Task 11 reads the newest user entry after the model replies, so a message the user typed during judging counts as already seen (design criterion line 106). If that message was the "yes" the agent needed, the start command is refused and the user must send it again. This is what the design asks for, but Task 13's docs should say so under how the marker ends, with the recovery step.

### [NOTE] Any later user message lifts the refusal, including a question

The gate cannot tell a start request from a remark. If the user asks "what's the status?", the agent's `sq run` in its reply to that question is allowed. D1 says "the user's next message", and the plan implements it. Task 13 should name this, so a user does not read the gate as a guarantee.

### [NOTE] Quoted text containing `sq run` is refused while a marker stands

Quoted words are re-split and matched, so `grep -rn "sq run p56" docs` and a commit message such as `git commit -m "note: sq run p56 264 is next"` are refused while a marker stands, though neither starts anything. The design accepts this ("errs toward refusing", design line 65), but read-only search and commit messages are normal use. Task 13's docs should say so and give the recovery: the user sends a message, or runs the command with `!`.

### [NOTE] Claude Code hook behaviour is not verified here

Task 13 (line 213) says a missing `amoeba-start-gate` exits 127 and shows as a non-blocking hook error. D3 relies on exit 1 letting the command run, and Task 12's probe checks only the Stop block and the `-p` origin. I could not run Claude Code from this review, so the exit-code and `stop_hook_active` behaviour is unverified. Confirm the 127 claim when Task 13 is written.

### [NOTE] The design has no Test Cases section

The coverage check ran against the eleven Success Criteria lines (102-112), since the design has no Test Cases list to check.

### [PASS] Every success criterion has a task

Lines 102-104 map to Task 2 and Task 9. Line 105 maps to Tasks 6 and 9 (typed, queued, image-only and U+2028 clear; notices do not). Line 106 maps to Task 11, and line 107 to Task 9 and Task 11. Line 108 maps to Tasks 10 and 12. Line 109 maps to Task 10. Line 110 maps to Task 7. Lines 111-112 map to Tasks 5, 6, 9 and 12.

### [PASS] Existing tests are named by rules

Every test in `tests/cli/test_stand_in_command.py`, `tests/operations/test_stand_in.py` and `tests/operations/test_pm_requests.py` either passes unchanged under the plan or is named by a rule. The settled test at line 68 is covered by Task 11's `session_id` rule. The wording assertions (`test_stand_in.py` lines 124-197, `test_stand_in_command.py` line 224) are covered by Task 10's rule. The `closing_message` test at line 147 still passes under Task 5. I found no unnamed breakage.

### [PASS] Code facts in the Context Summary hold

I checked the cited facts. `pm_requests.py` is 133 lines, and `_entries` skips undecodable and sidechain lines. `_pm_words` returns `None` for text-free entries. `stand_in_command.py` is 288 lines, with the three readers and the `StandInError`/`OSError`/`JSONDecodeError` handler. `write_through_rename` makes the directory and leaves `<path>.tmp`. `prune.py`'s `_entries` returns `[]` for a missing directory (`prune.py:125-133`). `config/home.py` imports only the standard library. The `__init__` files have no import lines. `tests/conftest.py` gives each test its own `AMOEBA_HOME`. All hold.

### [PASS] The D2 squadron flags exist

Every `sq run` flag that D2 names exists in the installed squadron-ai: `--resume/-r`, `--status`, `--dry-run`, `--validate`, `--explain`, `--instructions`, `--decision`, `--item`, `--flagged`, `--from`, `--replay`, `--producer-only`, `--max-cost`, `--param`, `--step-done` and `--verdict` (`squadron/cli/commands/run.py:1187-1290`). `sq review list` is a real subcommand (`squadron/cli/commands/review.py:1600`). The `cf build` flags could not be checked here. The problems are in the reasons, not the names (C1, C2, N3).

### [PASS] Sequencing and commit markers hold

Each test task follows its implementation task (1 to 2, 3 to 4, 5 to 6, 8 to 9). Each dependency comes earlier: 7 after 3; 11 after 3 and 5; 12 after 8 and 11; 13 last. Every commit marker (lines 86, 102, 130, 137, 168, 179, 194, 209, 218) sits after a group that its tests cover. There are no cycles.

### Run Digest

- Response length: 20891 chars
- Response is newline-free: no
- Tool calls made: 59
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 60
- Tokens — prompt / cached / cache write / completion / reasoning: 3488450 / 3233234 / 255176 / 186053 / not computed
- Duration: 779.5 s
- Cost: $0.76 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 23
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 23
- Finding-shaped matches — surviving validation: 23

## Resolution

- [CONCERN] `--producer-only` justification wrong: confirmed in squadron (`apply_producer_only` runs only on new-run and dry-run paths). Removed it from Task 1's start-forcing list and the instruction to add it to D2; Task 1 now lists it with the flags checked and left out; Task 2 moves `sq run --resume id --producer-only` from starts to free.
- [CONCERN] Plain-resume carve-out vs squadron's retry: decided in the design. D2 now states the basis: a plain resume is squadron's retry of the stopped step, continuing a run the user already started, and the user said on 20261129 "start work is not the same as resume work". Task 1 cites that basis. Free cases unchanged.
- [CONCERN] `last_agent_words` changes the fallback: Task 5 now specifies the newest assistant entry that has text, walking past tool-only entries; Task 6 adds the (`TEXT`, `TOOL_USE`) case.
- [CONCERN] Pronoun test misses the `answered=None` fallback: Task 10's test now renders twice (with `answered=None` and with a real answer) and with a two-item `requests` list.
- [CONCERN] Fixtures can pass for the wrong reason: `CUT_MID_CHARACTER` is built with `ensure_ascii=False`, with a guard that it fails `.decode("utf-8")`; the sidechain case is a human-origin entry with `isSidechain: True`.
- [CONCERN] Task 12 bundles two live tests: split into Task 12 (stand-in live case) and Task 13 (probe and start-gate live test), each with its own commit marker; docs task renumbered to 14 and its coverage list updated.
- [NOTE] Task 8 misses `AmoebaHomeError` and `UnicodeDecodeError`: no change. Either still exits 1 and the command runs, as D3 decides; only the stderr text is a traceback, and both come from misconfiguration or a damaged file.
- [NOTE] Comment removal before the quote re-split: no change. `bash -c "sq run x # --help"` is a rare form and the note asks for added material.
- [NOTE] `--replay` and `--from` basis: no change. The task file gives no basis for either; both over-refuse harmlessly, as the design accepts.
- [NOTE] Task 2 heading inaccurate: corrected to "from the design's Success Criteria and D2".
- [NOTE] Prune call sites: corrected the Context Summary to name `wiring_steps.py`, `wiring_pause.py` and `wiring_gather.py`, through the layout `wiring.py` binds.
- [NOTE] Session-id pattern and marker mode: Task 3 now says `fullmatch`. Mode kept: `write_through_rename` takes a mode, and `PRIVATE_FILE_MODE` suits per-user state.
- [NOTE] Two Task 11 behaviours untested: no change. The no-entry path is unreachable past `judge`'s early return; adding a replacement test is added material.
- [NOTE] A reply typed during judging is refused: no change. It is the design's stated criterion; the docs addition is added material.
- [NOTE] Any later user message lifts the refusal: no change. D1 decides it; the docs addition is added material.
- [NOTE] Quoted text containing `sq run` is refused: no change. D2 accepts it ("errs toward refusing"); the docs addition is added material.
- [NOTE] Hook behaviour unverified: no change. Claude Code's hooks documentation says an exit code other than 0 or 2 is a non-blocking error and the tool call proceeds, which covers both exit 1 and 127; Task 13's probe checks the Stop-block behaviour live.
- [NOTE] Design has no Test Cases section: no change. Success Criteria serve as the test list, and every line maps to a task.
- [PASS] Every success criterion has a task: no change.
- [PASS] Existing tests are named by rules: no change.
- [PASS] Code facts in the Context Summary hold: no change.
- [PASS] The D2 squadron flags exist: no change.
- [PASS] Sequencing and commit markers hold: no change; the split keeps a working tree at each marker.
