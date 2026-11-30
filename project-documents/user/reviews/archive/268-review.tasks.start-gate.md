---
docType: review
layer: project
reviewType: tasks
slice: start-gate
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/tasks/268-tasks.start-gate.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261130
dateUpdated: 20261130
reviewedSha: a09fe16451467e3fd85a78f85419cf327f794737
reviewedBlob: 4e6717b4006dddf39e239631bf8c580b67733173
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/268-tasks.start-gate.md"
    chars: 23587
    sha256: 9f69d091a360871db636263338990b33e12dcc02dcda896f73151d505c7350b0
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
  - "src/amoeba/config/home.py"
  - "tests/transcript_entries.py"
  - "tests/operations/test_prune.py"
  - "tests/cli/test_stand_in_command.py"
  - "src/amoeba/operations/stand_in.py"
  - "tests/test_wheel_contents.py"
  - "tests/test_import_boundaries.py"
  - "tests/live/stand_in/test_stand_in_live.py"
  - "tests/operations/test_pm_requests.py"
  - "tests/operations/test_stand_in.py"
  - "tests/live_environment.py"
  - "src/amoeba/cli/__init__.py"
  - "src/amoeba/operations/__init__.py"
  - "/Users/manta/.local/share/uv/python/cpython-3.13.17-macos-aarch64-none/lib/python3.13/shlex.py"
  - "tests/test_home_access.py"
  - "tests/hub/test_door_operations.py"
  - "tests/test_contract_docs.py"
  - "pyproject.toml"
  - "tests/process_containment.py"
  - "tests/live/channels/harness.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/operations/steps/open_runs.py"
  - "src/amoeba/wiring_gather.py"
  - "CHANGELOG.md"
  - "/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/shlex.py"
  - "/Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
searches:
  - "list_files src/amoeba/**/*.py in ."
  - "list_files tests/**/*.py in ."
  - "grep scripts|entry_points|project\\.scripts|amoeba- in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep _transcript_newest_first|_last_message_from_transcript|splitlines|ensure_ascii|transcript_lines|newest_first\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep NOT_ASKED|^ASKED|continue-the-asked-work|asked-to-start|def test_|^[A-Z_]+ *[:=] in /Users/manta/source/repos/manta/amoeba/tests/live/stand_in"
  - "grep def contained_popen|def process_environment|def main\\b|setting-sources|setting_sources in /Users/manta/source/repos/manta/amoeba"
  - "grep AMOEBA_HOME|def _|autouse|live|markers|addopts in /Users/manta/source/repos/manta/amoeba/tests/conftest.py"
  - "grep live|addopts|markers|testpaths|collect_ignore in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep ^#+ |PreToolUse|Stop|hooks|stand-in|settings\\.json in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep ^## |Unreleased in /Users/manta/source/repos/manta/amoeba/CHANGELOG.md"
  - "grep stand-in|stand_in|Stop in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/main.py"
  - "grep run_stand_in|stand_in_command|stand-in|stand_in import|reason_for|build_prompt|INSTRUCTIONS in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^(from|import)  in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files tests/live/{stand_in,start_gate,pause}/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep \"Stop\"|'Stop'|PreToolUse|claude\", \"-p\"|\\[\"claude\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep hooks|--settings|settings-file|PreToolUse|\"Stop|Stop\" in /Users/manta/source/repos/manta/amoeba/tests/live"
  - "grep PM decision|the PM|\\bhe\\b|\\bhis\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep shlex in /Users/manta/source/repos/manta/amoeba"
  - "list_files /Users/manta/.local/share/uv/python/*/lib/python3.*/shlex.py in ."
  - "list_files /Users/manta/source/repos/manta/amoeba/.venv/**/shlex.py in ."
  - "grep ^def test_|FORBIDDEN|ALLOWED|PURE|forbid|allow in /Users/manta/source/repos/manta/amoeba/tests/purity.py"
  - "grep project\\.scripts|project-scripts|console|amoeba-mcp|entry_points|\\bcli-contract\\b|operations/\\*|src/amoeba/operations|rglob|glob\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep SOURCE|SRC|def test_|assert in /Users/manta/source/repos/manta/amoeba/tests/hub/test_nothing_unserved.py"
  - "grep prune\\(|prune import|from amoeba.operations.prune in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep integration_branch in /Users/manta/source/repos/manta/amoeba"
  - "grep cli-contract|CHANGELOG|Unreleased in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^def test_|^    assert .*(heading|\\^## |## ) in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep prune_after_days|def prune\\(|prune\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\b(the PM|PM's|\\bhe\\b|\\bhis\\b|\\bhim\\b) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep stand-in|stand_in|start-gate|PreToolUse|Unreleased in /Users/manta/source/repos/manta/amoeba"
  - "grep ensure_ascii|write_transcript|CUT_SHORT|pm_image_only|last_pm_entry_id|transcript_newest_first|_transcript_newest_first|_last_message_from_transcript|_text_blocks in /Users/manta/source/repos/manta/amoeba"
  - "grep process_environment|contained_popen|subprocess|Popen in /Users/manta/source/repos/manta/amoeba/tests/test_process_containment.py"
  - "grep ^## |^###  in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep AMOEBA_HOME|def main|^import |^from  in /Users/manta/source/repos/manta/amoeba/tests/conftest.py"
  - "grep ^(import |from |[A-Za-z_]+ = ) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def main\\(\\)|^def main|-> int in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/main.py"
  - "list_files tests/live/**/__init__.py in /Users/manta/source/repos/manta/amoeba"
  - "grep def test_|env=|process_environment|setting in /Users/manta/source/repos/manta/amoeba/tests/test_environment_passing.py"
  - "list_files **/python3.12/shlex.py in /Users/manta/.local/share/uv/python"
  - "list_files **/shlex.py in /Library/Frameworks/Python.framework/Versions"
  - "list_files lib/python3*/shlex.py in /Users/manta/source/repos/manta/amoeba/.venv"
  - "list_files **/lib/python3.1*/shlex.py in /opt/homebrew/opt"
  - "grep whitespace_split|def read_token|elif self.state in \\('a', 'c'\\)|if self.punctuation_chars:|self.wordchars \\+=|self.pushback.appendleft\\(nextchar\\)|_pushback_chars.append|elif nextchar in self.wordchars|if self.whitespace_split|nextchar in self.commenters in /Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/shlex.py"
  - "grep --resume|--instructions|--replay|--flagged|--dry-run|--validate|--explain|--decision|--item|--status|allow_abbrev|\"review\"|\"build\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream"
  - "grep sq run|cf build|sq review in /Users/manta/source/repos/manta/amoeba/docs"
  - "list_files **/*.py in /Users/manta/.local/share/uv/tools/squadron/lib"
  - "list_files /Users/manta/.local/bin/{sq,cf}* in ."
  - "list_files **/squadron/**/cli*.py in /Users/manta/source/repos"
  - "list_files {/opt/homebrew/bin,/usr/local/bin,/Users/manta/.local/bin,/Users/manta/.cargo/bin}/{sq,cf} in ."
  - "grep add_argument\\(\\s*\"--(resume|instructions|decision|item|flagged|from|replay|status|dry-run|validate|explain|help)\"|add_parser\\(\\s*\"(review|run)\"|allow_abbrev|\"-r\" in /Users/manta/source/repos/manta/squadron/src"
  - "grep typer.Option\\(|def run\\(|@app\\.command|app\\.command\\(|add_typer|review in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep \"(review|build)\"|name=\"(review|build)\"|command\\(\"(review|build)\"|\\\"list\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep producer_only in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def check_producer_only_flags|resume|raise|Error in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run_producer_only.py"
  - "list_files * in /Users/manta/source/repos/manta"
  - "list_files {context*,*forge*,cf*} in /Users/manta/source/repos/manta"
  - "grep (add_parser|command|subcommand|\\.command)\\(\\s*[\"']build[\"']|name:\\s*[\"']build[\"']|[\"']build[\"']\\s*: in /Users/manta/source/repos/manta/context-forge"
  - "grep amoeba-mcp|project\\.scripts|cli-contract|CHANGELOG|Unreleased|not a message from the PM|stand-in's own judgement|REASON_PREFIX|INSTRUCTIONS|build_prompt|first thing he said in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep start-gate|start_gate|start_marker|write_marker|prune_after_days|PRUNE_MARKER|state_home\\(\\)\\.iterdir|iterdir\\(\\) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep PruneReport\\(|removed ==|removed=|\\.removed|problems ==|state_home|iterdir in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep run_stand_in|Verdict\\.SETTLED|Judgement\\(|stand_in_command|\"settled\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep run_stand_in|stand_in_command|Verdict\\.SETTLED|\"settled\" in /Users/manta/source/repos/manta/amoeba/tests"
turns: 116
promptTokens: 8078873
cachedTokens: 7576793
cacheWriteTokens: 501986
completionTokens: 304815
durationSeconds: 1343.4
costUsd: 1.341472
runId: run-20261130-p5-c08e8a17
squadronVersion: 0.24.43
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Task 1's tokenizer splits `fix#12`, so `git commit -m fix#12 && sq run x` is allowed"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:70-71"
  - id: F002
    severity: concern
    category: correctness
    summary: "The cut-short-line guarantee fails for a line cut inside a multi-byte character"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:104"
  - id: F003
    severity: concern
    category: correctness
    summary: "`last_pm_entry_id` counts entries whose only text is harness text"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:105"
  - id: F004
    severity: concern
    category: docs
    summary: "The \"Rule for existing tests\" points at the wrong tasks"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:53"
  - id: F005
    severity: concern
    category: consistency
    summary: "The CLI keeps a second JSON reader for assistant text"
    location: "src/amoeba/cli/stand_in_command.py:78"
  - id: F006
    severity: concern
    category: test-coverage
    summary: "The live test depends on unverified Claude Code behaviour, and a None is unhandled"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:193"
  - id: F007
    severity: concern
    category: operability
    summary: "The operator walkthrough misses the silent-off path"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:204"
  - id: F008
    severity: concern
    category: correctness
    summary: "`--producer-only` is not a start-forcing flag, so a resume can start new work"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:65"
  - id: F009
    severity: concern
    category: format
    summary: "Numbered steps lack checkboxes"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:69"
  - id: F010
    severity: note
    category: error-handling
    summary: "`AmoebaHomeError` escapes the gate's and the stand-in's failure handling"
    location: "src/amoeba/config/home.py:69"
  - id: F011
    severity: note
    category: test-coverage
    summary: "The stand-in's no-user-entry branch has no test"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:180"
  - id: F012
    severity: note
    category: test-coverage
    summary: "No fixture for a sidechain user entry"
    location: "tests/transcript_entries.py"
  - id: F013
    severity: note
    category: correctness
    summary: "Precedence between start flags and free flags is undefined"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:65"
  - id: F014
    severity: note
    category: correctness
    summary: "A message typed during judging is baked into the marker"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:177"
  - id: F015
    severity: note
    category: operability
    summary: "The gate and the stand-in can resolve different state homes"
    location: "src/amoeba/config/home.py:105"
  - id: F016
    severity: note
    category: docs
    summary: "The integration-branch fact is unverified"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:38"
  - id: F017
    severity: note
    category: sequencing
    summary: "Task order differs from the design's Implementation Order"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:128"
  - id: F018
    severity: note
    category: coverage
    summary: "The design has no Test Cases section"
    location: "project-documents/user/slices/268-slice.start-gate.md:100"
  - id: F019
    severity: note
    category: scope
    summary: "Task 12 bundles two live tests"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:191"
  - id: F020
    severity: pass
    category: coverage
    summary: "Success Criteria map to tasks, except the case the tokenizer breaks"
    location: "project-documents/user/slices/268-slice.start-gate.md:100"
  - id: F021
    severity: pass
    category: existing-code
    summary: "The existing-test rule covers the stand-in tests I checked"
    location: "tests/cli/test_stand_in_command.py:33"
  - id: F022
    severity: note
    category: tests
    summary: "Several D2 rows have no test"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:81"
  - id: F023
    severity: note
    category: tests
    summary: "`write_transcript`'s tail separator is unspecified"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:112"
  - id: F024
    severity: note
    category: error-handling
    summary: "`MarkerError` covers two cases with different outcomes"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:143"
  - id: F025
    severity: note
    category: scope
    summary: "Task 5 bundles separable changes"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:103"
  - id: F026
    severity: note
    category: DRY
    summary: "A user-entry helper already exists"
    location: "src/amoeba/operations/pm_requests.py:59"
  - id: F027
    severity: note
    category: lifecycle
    summary: "Marker expiry depends on the hub on joined machines"
    location: "src/amoeba/operations/prune.py:216"
  - id: F028
    severity: note
    category: error-handling
    summary: "`AmoebaHomeError` is outside both failure lists"
    location: "src/amoeba/config/home.py:131"
  - id: F029
    severity: note
    category: operations
    summary: "The gate and the stand-in must resolve the same state home"
    location: "src/amoeba/config/home.py:15"
  - id: F030
    severity: note
    category: verification
    summary: "Subagent gating is claimed, not checked"
    location: "project-documents/user/slices/268-slice.start-gate.md:81"
  - id: F031
    severity: note
    category: tests
    summary: "Two test inputs are under-specified"
    location: "project-documents/user/tasks/268-tasks.start-gate.md:81"
---

# Review: tasks — slice 268

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 19 findings | $0.5856 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 16 findings | $0.7538 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 13 → 9 findings | $0.0021 |

## Findings

### [FAIL] Task 1's tokenizer splits `fix#12`, so `git commit -m fix#12 && sq run x` is allowed

Task 1 step 2 says to split with `shlex` (`punctuation_chars=True`, `commenters=''`). It never sets `whitespace_split`, and shlex's default is `False` (`shlex.py:43`). In word state, any character outside `wordchars` ends the word (`shlex.py:252-267`). `#` is not a word character, so `fix#12` becomes `fix`, `#`, `12` (`#` is emitted alone at `shlex.py:179-184`). Step 3 then treats that `#` as a comment and drops `12 && sq run x`, leaving `git commit -m fix`, which is not a start. This breaks design Success Criteria line 102 and Task 2's start case on line 81. The `echo fix#12` free case passes only by accident. The slice's earlier review flagged the same `#` problem (`project-documents/user/reviews/268-review.slice.start-gate.md:197`). `commenters=''` fixes the comment half, not the splitting.

Fix: build the lexer as `shlex.shlex(line, posix=False, punctuation_chars=True)` and set `lex.whitespace_split = True`. Then only whitespace and separators split words, and `#` stays inside `fix#12`. With `whitespace_split` on, a backtick no longer splits, so `` echo `sq run x` `` would pass. Add `` ` `` to the separator set and add a Task 2 case. Make posix=False mandatory in step 2, not an "for example" in step 3.

Also raised in run 2: "Task 1's shlex settings keep `fix#12` split, so a named start command is allowed" (project-documents/user/tasks/268-tasks.start-gate.md:70)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The cut-short-line guarantee fails for a line cut inside a multi-byte character

Task 5 says a cut-short last line is skipped by "the existing `_entries` decode guard". That guard catches only `json.JSONDecodeError` (`src/amoeba/operations/pm_requests.py:53`). `transcript_newest_first` decodes the whole file first with `read_text(encoding="utf-8")`, as today's reader does (`src/amoeba/cli/stand_in_command.py:234`). A cut inside a multi-byte character (an em dash or curly quote in agent text) raises `UnicodeDecodeError` before any line is split. Nothing catches it: `run_stand_in` catches only StandInError, OSError and JSONDecodeError (`stand_in_command.py:281`), and Task 8's failure list (line 143) names the same three. The gate would print a traceback and let the command run, and the stand-in would end the turn with a traceback. The gate reads while Claude Code is still appending, so this can happen in normal use. Fix: read bytes, split on `b"\n"`, decode each line inside the skip guard, and add a fixture cut inside a multi-byte character. Task 6 tests only an ASCII cut.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `last_pm_entry_id` counts entries whose only text is harness text

The task says the helper counts any entry with no text, so it does not use `_pm_words`. But the module says harness-written text blocks are not the user's (`pm_requests.py:21-23`, `HARNESS_BLOCK` at line 41), and `_pm_words` drops them (line 94). Under the task's rule, a human-origin `user` or `queued_command` entry whose only content is a harness block (an opened file, a reminder) would clear the marker without anything typed. I could not verify from the repo whether Claude Code writes such entries with `origin: human`. Fix: state the rule as "an image block or a non-harness text block", and add a fixture for a harness-only human entry.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The "Rule for existing tests" points at the wrong tasks

"(D4, Task 5)" should be Task 10: the pronoun change is in Task 10, and Task 5 is the reader. "(D1, Task 6)" should be Task 11: the session_id change is in Task 11, and Task 6 is reader tests. The work itself is in Task 10 bullet 4 and Task 11, so nothing is missing, but the rule that governs which existing tests change points a reader at the wrong task.

Also raised in run 2: "The rule for existing tests names the wrong tasks" (project-documents/user/tasks/268-tasks.start-gate.md:53)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The CLI keeps a second JSON reader for assistant text

`_text_blocks` (`stand_in_command.py:78-96`) and `_last_message_from_transcript` (`:99-115`) repeat the extraction that `pm_requests._text_blocks` (`pm_requests.py:63`) and `_agent_words` (`:112`) already do. Task 5 keeps the CLI copy and only swaps its line source, so the transcript still has two JSON readers. The design says "one transcript reader", and AGENTS.md says not to duplicate logic. Fix: export one assistant-text helper from `pm_requests` and use it in the closing-message path. Also state the behaviour change: `_agent_words` strips text and skips sidechain entries, and the current closing-message reader does neither.

Also raised in run 2: "The stand-in keeps its own copies of the transcript text readers" (src/amoeba/cli/stand_in_command.py:78)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The live test depends on unverified Claude Code behaviour, and a None is unhandled

The seed hook calls `write_marker(state_home(), session_id, last_pm_entry_id(transcript_path))`. `last_pm_entry_id` returns `str | None`, and the task says nothing about the None case. The seed works only if a headless `claude -p` prompt carries `origin: {"kind": "human"}`. The repo's `pm_prompt` fixture has that origin (`tests/transcript_entries.py:15-22`), but no live test in `tests/live` runs a Stop or PreToolUse hook through `--settings`. The channels harness passes only `--setting-sources` (`tests/live/channels/harness.py:116`). Three behaviours are therefore unverified: origin on `-p` prompts, a Stop `block` continuing a `-p` session, and a PreToolUse deny holding under `bypassPermissions`. Fix: add a first step that runs one headless session with the seed hook and records the first user entry and the hook events. Also say what the seed does on None (fail the test with a message).

Also raised in run 2: "The live seed hook assumes an origin on `claude -p` entries and leaves a missing id unspecified" (project-documents/user/tasks/268-tasks.start-gate.md:193)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The operator walkthrough misses the silent-off path

Task 13 documents the entry and the failure behaviour, but gives no way to confirm the gate is live. If `amoeba-start-gate` is not on the PATH Claude Code runs under, the hook fails with "command not found" (exit 127, a non-blocking hook error). The start command then runs, and nothing in amoeba reports it, because the gate's own exit-1 contract never runs. Under the Amoeba rule that the walkthrough covers each failure and how to clear it, Task 13 needs a check step (for example `command -v amoeba-start-gate`, and a deny test) and a line naming this failure.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `--producer-only` is not a start-forcing flag, so a resume can start new work

Task 1 rule 1 copies D2's flag list (design line 61), which says any option that picks new or redone work is a start. Squadron's `sq run` defines `--producer-only`, "Run only the pipeline's producer step, without its review" (`/Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py:1288-1291`). Its validator rejects only `--from`, `--item` and `--flagged` (`squadron/src/squadron/cli/commands/run_producer_only.py:40-61`). The resume path applies it and makes the resumed run repeat the producer (`apply_producer_only`, lines 64–76). So `sq run --resume <id> --producer-only` is free under this table, though it starts work. Add `--producer-only` to rule 1 and to Task 2's start list. I did not trace the other run-changing options on a resume (`--max-cost`, `--param`, `--step-done`, `--verdict`); check them against the same rule.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Numbered steps lack checkboxes

The project rule requires a `[ ]` on each item and subitem. These numbered lists have none: lines 65–67 (D2 rules), 69–76 (matching steps), 109–112 (Task 5 fixtures), 116–122 (Task 6 cases), 138–142 (gate steps), 152–159 (gate cases) and 195–198 (live steps). The task-checker cannot tick them, so their completion cannot be recorded. Give each a `[ ]`.

Reviewer: haiku-xhigh, run 2

### [NOTE] `AmoebaHomeError` escapes the gate's and the stand-in's failure handling

`state_home()` raises `AmoebaHomeError`, which is an `Exception` and not OSError or ValueError (`home.py:131-140`). Task 8's failure list and Task 11's extended except do not cover it, so a bad `AMOEBA_HOME` gives a traceback rather than one stderr line. This is misconfiguration, not normal use, so NOTE. Add it to both lists.

Reviewer: haiku-xhigh, run 1

### [NOTE] The stand-in's no-user-entry branch has no test

D1 says a settled verdict with no user entry gives no block, one stderr line and exit 1. Task 11 implements it (bullet 2), but none of its five tests (lines 181-185) covers it. The branch is close to unreachable, because `judge` needs a text-bearing human entry before it settles, so this is a NOTE. One test with a transcript that has no human entry would cover it.

Reviewer: haiku-xhigh, run 1

### [NOTE] No fixture for a sidechain user entry

Task 6 case 5 requires a sidechain user entry, and `transcript_entries.py` has none. Task 5's list of fixtures to add does not include one. The implementer can build it inline, as `test_pm_requests.py:62` does, but the list should name it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Precedence between start flags and free flags is undefined

Rule 1 says a start flag makes the command a start "even with `--resume`". It does not say whether `--help`, `--dry-run` or `--status` also yield to a start flag. `sq run p56 264 --dry-run --instructions x` is therefore ambiguous. The design's "even with --resume" reads as start flags winning. State that and add one Task 2 case.

Reviewer: haiku-xhigh, run 1

### [NOTE] A message typed during judging is baked into the marker

Task 11 reads the newest user entry after the model replies, so a message typed during the up-to-90-second judgement sits in the marker and does not clear it. Design line 106 names this on purpose. A "yes, run it" typed while the stand-in judges is then ignored, and the user must retype. Confirm that this is intended.

Reviewer: haiku-xhigh, run 1

### [NOTE] The gate and the stand-in can resolve different state homes

With `AMOEBA_HOME` unset, `state_home()` is `amoeba-dev` for an editable install and `amoeba` otherwise. If the stand-in and the gate come from different installs, the gate finds no marker and allows every command, silently. Task 13 should state that both hook entries must come from one install.

Reviewer: haiku-xhigh, run 1

### [NOTE] The integration-branch fact is unverified

"`git.integration_branch` is empty" is a fact about `cf`. I had no shell to run `cf config get git.integration_branch`. Check it before branching.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task order differs from the design's Implementation Order

The design orders the gate before the stand-in and puts prune last. The tasks run prune (7) before the gate (8) and the stand-in (10-11) after it. The dependencies hold: 7 needs 3; 8 needs 1, 3 and 5; 9 needs 5 and 8; 11 needs 3 and 5; 12 needs 3, 5, 8 and 11. This is harmless, but say so if it is intended.

Reviewer: haiku-xhigh, run 1

### [NOTE] The design has no Test Cases section

The coverage check was run against the Success Criteria. The design has no "Test Cases" section.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 12 bundles two live tests

Task 12 combines a one-line stand-in case with a new live package that has a hook script, a settings builder and a `claude -p` run. If the gate test fails, the stand-in case's commit is blocked too. Consider splitting it.

Reviewer: haiku-xhigh, run 1

### [PASS] Success Criteria map to tasks, except the case the tokenizer breaks

Each Success Criteria line (design lines 102-112) maps to a task: 102-103 to Task 2, 104 to Tasks 2 and 9, 105 to Task 9, 106 to Task 11, 107 to Tasks 9 and 11, 108 to Task 12, 109 to Task 10, 110 to Task 7, 111 to Tasks 6 and 9, and 112 to Task 12. Line 102's `git commit -m fix#12` case cannot pass as specified (see the FAIL).

Reviewer: haiku-xhigh, run 1

### [PASS] The existing-test rule covers the stand-in tests I checked

The wording asserts in `tests/operations/test_stand_in.py` (lines 124, 144, 173, 180-183, 197) and `tests/cli/test_stand_in_command.py:224` are covered by Task 10 bullet 4. The settled-verdict tests all build their input through `_session` (`:33`), which Task 11 names for the session_id change.

Reviewer: haiku-xhigh, run 1

### [NOTE] Several D2 rows have no test

Task 2 covers the success-criteria items. It does not cover `--decision`, `--flagged`, `--from` and `--replay` (starts), or `--validate` and `--explain` (free). Each is a D2 rule with no test. One parametrized row each is cheap. `--producer-only` (above) should get one too.

Reviewer: haiku-xhigh, run 2

### [NOTE] `write_transcript`'s tail separator is unspecified

"Writes the lines joined by `\n`, plus an optional raw tail" does not say the tail goes on its own line. Written as `"\n".join(lines) + tail`, the cut-short fragment joins the last complete entry and makes it unreadable, so case 6 (line 121) would test a different transcript than it names. State that the tail starts a new line.

Reviewer: haiku-xhigh, run 2

### [NOTE] `MarkerError` covers two cases with different outcomes

`marker_path` raises `MarkerError` for a bad session id, and the gate then keeps the marker and exits 1. `read_marker` raises it for a bad file, and the gate deletes the file and exits 1. Both are the same class, and line 143 says to handle them "at the process boundary in main". Say how the two are told apart, for example by catching around `read_marker` alone.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 5 bundles separable changes

Task 5 changes the reader, adds `last_pm_entry_id`, rewires two stand-in readers, and adds four fixtures plus mechanical test updates across three files. Effort 3 is fair, but splitting at "reader swap" versus "`last_pm_entry_id` and fixtures" would keep each commit smaller. Optional.

Reviewer: haiku-xhigh, run 2

### [NOTE] A user-entry helper already exists

`_from_human` (lines 59–60) already checks `origin.kind == "human"`, and `_pm_words` calls it for both entry kinds (lines 85 and 87). Task 5 line 105 asks for a new helper. Make `_from_human` the shared check instead of adding a second one.

Reviewer: haiku-xhigh, run 2

### [NOTE] Marker expiry depends on the hub on joined machines

`prune()` takes `prune_after_days` from the hub's `open_runs` reply (line 216; `steps/open_runs.py:28`). On a joined machine that is a hub call (`wiring_steps.py:258-259`). If the hub is unreachable, `prune()` raises before it walks (pinned by `tests/operations/test_prune.py:374-387`), so markers and the existing scratch and logs are not pruned. Markers are small and the gate ignores them, so this delays the exit rather than dead-ending it, but the design should say so. Also, Task 7's claim that prune runs "from `wiring.py`" is loose: the calls come from `wiring_steps`, `wiring_gather` and `wiring_pause` through `deps.prune`, and `wiring.py` only binds the layout (`_prune_in`, lines 141–149).

Reviewer: haiku-xhigh, run 2

### [NOTE] `AmoebaHomeError` is outside both failure lists

`state_home()` raises `AmoebaHomeError` when `AMOEBA_HOME` is set empty or relative. Task 8's failure list (line 143) covers bad input and `OSError` only. `run_stand_in` catches `StandInError`, `OSError` and `JSONDecodeError` (`src/amoeba/cli/stand_in_command.py:281`). A bad `AMOEBA_HOME` therefore gives a traceback where the contract promises one stderr line. Add it to both boundaries. This is not normal use, so it is a NOTE.

Reviewer: haiku-xhigh, run 2

### [NOTE] The gate and the stand-in must resolve the same state home

Dev builds use `…/amoeba-dev` homes (`home.py` lines 15–19). The gate and the stand-in read the same environment, but they are two entries in `settings.json`, and each can name a different install (the dev venv on `PATH` versus the installed tool). Then the stand-in writes the marker to one home and the gate reads another, and the gate exits 0 with no marker. That is silent and inert. D5 and Task 13 do not say both entries must name the same install.

Reviewer: haiku-xhigh, run 2

### [NOTE] Subagent gating is claimed, not checked

Design line 81 says a subagent's command "carries the parent's session_id and transcript, so it is gated the same way." Nothing in the plan checks this, and no test covers it. The `isSidechain` skip in `_entries` suggests subagent turns sit in the main transcript, which would make the claim true. If a subagent's hook named its own transcript, `last_pm_entry_id` would find no human entry and refuse every start command in that subagent until prune. Verify it in the live test, or record it as unverified.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two test inputs are under-specified

Task 2's `"sq run x\nls --help"` must contain a real newline; a raw string would instead test a single line, and the case would fail for the wrong reason. Task 6 case 5 names a sidechain user entry, but Task 5's fixture list does not include one, so the implementer has to build it inline (`{**pm_prompt(...), "isSidechain": True}`, as `test_pm_requests.py` already does). Say both in the task.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 17904 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 116
- Tokens — prompt / cached / cache write / completion / reasoning: 8078873 / 7576793 / 501986 / 304815 / not computed
- Duration: 1343.4 s
- Cost: $1.34
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
