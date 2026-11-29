---
docType: review
layer: project
reviewType: slice
slice: start-gate
targetKind: slice
rulesSource: project
conventionsSource: AGENTS.md
projectRules: []
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/268-slice.start-gate.md
aiModel: claude-opus-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: 4b5b36e74f573339d51ab935ac0638cd7391239b
reviewedBlob: be015265dde28ef2ea0b6c084924d6f0670d058f
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 34
injected:
  - key: input
    path: "project-documents/user/slices/268-slice.start-gate.md"
    chars: 8444
    sha256: e39894b0080f5f26fe88f598ed9fcf843c15fb8accacf0a8e573bd6b81049eb9
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.the-hub.md"
    chars: 47850
    sha256: 1dc74f34b4502b2a56597171c76c63f24ca9a5a98a61943dddd599388fca8d66
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 24525
    sha256: 2387512002bb2a73aa247bc36bc98d7162c5b5110ded41f56319d098d282ddbc
    whole: true
filesRead:
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/wire/atomic_file.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/__init__.py"
  - "src/amoeba/config/__init__.py"
  - "src/amoeba/operations/__init__.py"
  - "src/amoeba/wire/__init__.py"
  - "tests/transcript_entries.py"
  - "tests/live/stand_in/test_stand_in_live.py"
  - "src/amoeba/cli/__init__.py"
searches:
  - "list_files src/**/{pm_requests,prune,atomic_file,home,start_gate,start_marker}.py in ."
  - "grep \\[project.scripts\\] in ."
  - "grep stop_hook_active|recent_pm_requests|settled in src/amoeba"
  - "list_files src/amoeba/{__init__.py,config/__init__.py,operations/__init__.py,wire/__init__.py} in ."
  - "grep sqlite3|pydantic|yaml in src/amoeba/wire"
  - "list_files tests/**/{transcript_entries.py,*stand_in*,*pm_requests*,*prune*} in ."
  - "grep stand-in|PreToolUse|Stop in docs"
  - "grep amoeba stand-in in ."
  - "grep stand-in in /Users/manta/source/repos/manta/amoeba"
  - "grep stand-in|268|start.gate in /Users/manta/source/repos/manta/amoeba/project-documents/user/project-guides/001-initiative-plan.amoeba.md"
  - "grep 268|start.gate|stand-in in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep PM|\\bhis\\b|\\bhe\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep StateLayout\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep sq run[^\\n]*--(resume|status|dry-run|validate|explain|instructions|decision) in /Users/manta/source/repos/manta/amoeba"
  - "grep --(validate|explain|dry-run|status)\\b in /Users/manta/source/repos/manta/amoeba/project-documents/user/notes/001-squadron-dependencies.amoeba.md"
  - "list_files */src/squadron/cli/commands/run.py in /Users/manta/source/repos/manta"
  - "grep \"--[a-z-]+\"|\"-[a-zA-Z]\"|allow_abbrev|context_settings|typer\\.|click\\. in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep @\\w+\\.command\\(|add_typer\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep add_typer\\(|app\\.command\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/app.py"
  - "list_files src/amoeba/cli/__init__.py in ."
  - "grep prune_after_days in /Users/manta/source/repos/manta/amoeba/src/amoeba"
sectionsInDocument: 9
sectionsCovered: 9
turns: 35
promptTokens: 1538216
cachedTokens: 1450997
cacheWriteTokens: 87175
completionTokens: 25791
durationSeconds: 279.8
costUsd: 1.506583
costBasis: provider
squadronVersion: 0.24.41
findings:
  - id: F001
    severity: concern
    category: architectural-alignment
    summary: "The hub architecture does not cover this slice, and no amendment is cited"
    location: "project-documents/user/slices/268-slice.start-gate.md:1-25"
  - id: F002
    severity: concern
    category: correctness
    summary: "\"Exact words are enough\" is wrong: `--flag=value` gets past the matcher"
    location: "project-documents/user/slices/268-slice.start-gate.md:63"
  - id: F003
    severity: concern
    category: correctness
    summary: "The separator set lets flags from a later command free an earlier start"
    location: "project-documents/user/slices/268-slice.start-gate.md:63"
  - id: F004
    severity: concern
    category: correctness
    summary: "An unquoted `#` inside a word drops the rest of the line, including a later start command"
    location: "project-documents/user/slices/268-slice.start-gate.md:63"
  - id: F005
    severity: concern
    category: scope / correctness
    summary: "Other resume variants are treated inconsistently, and the slice plan is tightened without saying so"
    location: "project-documents/user/slices/268-slice.start-gate.md:59"
  - id: F006
    severity: concern
    category: testing
    summary: "The planned U+2028 fixture can't catch the `splitlines()` bug"
    location: "project-documents/user/slices/268-slice.start-gate.md:105"
  - id: F007
    severity: concern
    category: hidden-dependency
    summary: "The stand-in's own transcript reader keeps `splitlines()`, and the design doesn't say which reader it uses"
    location: "project-documents/user/slices/268-slice.start-gate.md:42"
  - id: F008
    severity: concern
    category: integration
    summary: "Existing tests the pronoun and prompt changes will fail are not named"
    location: "project-documents/user/slices/268-slice.start-gate.md#D4 — The stand-in"
  - id: F009
    severity: concern
    category: under-specification
    summary: "D3 leaves out the exit code for a deny and the module that holds the entry point"
    location: "project-documents/user/slices/268-slice.start-gate.md:67-77"
  - id: F010
    severity: note
    category: under-specification
    summary: "Prune doesn't walk the state home today; the new pass is unnamed"
    location: "project-documents/user/slices/268-slice.start-gate.md:48"
  - id: F011
    severity: note
    category: under-specification
    summary: "Why the entry id is read after the model replies is not explained"
    location: "project-documents/user/slices/268-slice.start-gate.md:40"
  - id: F012
    severity: note
    category: under-specification
    summary: "Two gate edge cases are left implicit"
    location: "project-documents/user/slices/268-slice.start-gate.md:69-72"
  - id: F013
    severity: note
    category: operator-walkthrough
    summary: "Pasting the entry before upgrading makes every Bash command print a hook error"
    location: "project-documents/user/slices/268-slice.start-gate.md#D5 — Set-up"
  - id: F014
    severity: note
    category: verification
    summary: "The subagent claim is unverified"
    location: "project-documents/user/slices/268-slice.start-gate.md:77"
  - id: F015
    severity: pass
    category: verification
    summary: "What the design says about existing code holds"
    location: "project-documents/user/slices/268-slice.start-gate.md#D1 — The marker"
  - id: F016
    severity: pass
    category: architectural-alignment
    summary: "No parent NFR applies, and state placement matches the architecture"
    location: "project-documents/user/slices/268-slice.start-gate.md#Scope"
---

# Review: slice — slice 268

**Verdict:** CONCERNS (resolved 20261129; see Response)
**Model:** claude-opus-5-5

## Findings

### [CONCERN] The hub architecture does not cover this slice, and no amendment is cited

The architecture says the turn-end entry point (320) is "Not in this initiative" (260-arch line 31). Its `relatedSlices` stops at 267 (line 10), and nothing in the architecture mentions 268, a start gate or a stand-in marker. The initiative plan also says the stand-in "is not built further until it runs on the kit" (`001-initiative-plan.amoeba.md:24`). This slice builds the stand-in further: a marker write and a new prompt rule.

The PM added 268 to the slice plan on 20261129 (`260-slices.the-hub.md:237`), so the scope itself is decided and is not in question here. What's missing is the record of it. The design should say it is a PM-added exception. The architecture should add 268 to `relatedSlices` and qualify line 31. Without that, a future reader of the parent document sees this slice as scope creep.

### [CONCERN] "Exact words are enough" is wrong: `--flag=value` gets past the matcher

Squadron's `run` is a Typer/Click command (`squadron/src/squadron/cli/commands/run.py:1192-1254`). Click accepts both `--instructions=x` and `--decision=retry`, and shlex keeps each as a single word. So `sq run --resume id --instructions="do X"` is seen as `--resume` with no `--instructions` and passes as free, although D2 calls it a start. `--resume=id` fails the other way (it is refused), so the effect is uneven. D2 should match a flag by the part before `=`, and Success Criteria line 97 should include the `=` form.

### [CONCERN] The separator set lets flags from a later command free an earlier start

"Flags count from the match to the next separator", and the separators listed are only `;`, `&&`, `|`, `(` and `)`. Three common cases fall through:
- shlex in this mode turns a newline into plain whitespace and emits no token for it. So in a two-line command, `sq run p56 264` then `ls --help`, the `--help` counts toward `sq run` and the start runs.
- With `punctuation_chars=True`, `||` and a lone `&` come out as their own tokens, but they aren't in the separator list. So `sq run x || echo --help` and `sq run x & echo --help` are both free.

The fix is to list the full separator set (`;`, `&`, `&&`, `|`, `||`, the parentheses and newline) and to split on newlines before running shlex. These cases belong in Success Criteria line 97.

### [CONCERN] An unquoted `#` inside a word drops the rest of the line, including a later start command

D2 says comments are dropped only outside quotes. But shlex's default `commenters='#'` also starts a comment in the middle of a word, which bash does not. So `git commit -m fix#12 && sq run p56 264` becomes `git commit -m fix`, and the start command is never seen. The same happens with URLs that contain `#`.

The design says the matcher errs toward refusing, and this case errs the other way. The fix is to treat `#` as a comment only at the start of a word, or to set `commenters=''` and strip comments separately, with a test.

### [CONCERN] Other resume variants are treated inconsistently, and the slice plan is tightened without saying so

D2 makes `--resume` with `--instructions` or `--decision` a start, because those direct new paid work (for example, `--decision retry` reruns a review round, per `notes/001-squadron-dependencies.amoeba.md:155`). Squadron's `run` has other options that rerun work under `--resume`: `--item` (rerun one batch item), `--flagged`, `--from` and `--replay` (`run.py:1191, 1238-1266`). D2 doesn't mention them, so all four stay free.

The slice plan also says `sq run --resume` stays free (`260-slices.the-hub.md:238`), and D2 narrows that without giving a reason. D2 should either give the rule ("resume plus any option that picks work to redo is a start") and list every such option, or keep the plan's wording.

### [CONCERN] The planned U+2028 fixture can't catch the `splitlines()` bug

The test helper `tests/transcript_entries.py:120-122` builds lines with `json.dumps(..., separators=(",", ":"))`. Its default `ensure_ascii=True` writes U+2028 as the escape `\u2028`, so `splitlines()` never breaks on it, and a test built on this helper passes against the old reader. Claude Code's `JSON.stringify` writes U+2028 as the raw character.

The project rule says a parser's test fixture must use the production format. Line 105 should say the extended helper writes with `ensure_ascii=False` (or writes a raw-character line), and that the test must fail against `splitlines()`.

### [CONCERN] The stand-in's own transcript reader keeps `splitlines()`, and the design doesn't say which reader it uses

D1 puts a `\n`-only reader in `pm_requests.py`. But the reader the stand-in actually uses is `_transcript_newest_first` in `src/amoeba/cli/stand_in_command.py:229-236`, which calls `.splitlines()`. D1 and Implementation Order step 2 (line 111) don't say the stand-in switches to the new reader.

As written, there would be two transcript readers, against the DRY rule, and the stand-in would still split on U+2028 for `recent_pm_requests` and `agent_words_before_last_request`. Step 4 says the stand-in reads the marker's `pm_entry_id`, but doesn't say through which reader. The design should name the one shared reader and replace `_transcript_newest_first` with it.

### [CONCERN] Existing tests the pronoun and prompt changes will fail are not named

These asserts quote the current wording and will fail:
- `tests/operations/test_stand_in.py:124` (`"You never start work he did not ask for"`)
- `tests/operations/test_stand_in.py:144` (`"never his request"`)
- `tests/operations/test_stand_in.py:173` (`"first thing he said"`)
- `tests/operations/test_stand_in.py:180` and `:183` (`"not a message from the PM"`, `"work the PM did not ask you for"`)
- `tests/cli/test_stand_in_command.py:224` (`"before his last message"`)

The new rule "asks whether to start something → `for_pm`" also has an unclear boundary with the live case `continue-the-asked-work` ("Want me to continue with task 4?", which must stay `SETTLED`, `tests/live/stand_in/test_stand_in_live.py:59-65`). No live case covers the 20261129 incident ("want me to run 264 here?" → `for_pm`), so the prompt rule that criterion line 102 depends on has no real-model test.

D4 should list these tests to update and add the incident as a live case. It should also say that the pronoun test renders the prompt with neutral rules and memory, because `build_prompt` inserts the user's own AGENTS.md text, which contains "PM".

### [CONCERN] D3 leaves out the exit code for a deny and the module that holds the entry point

Claude Code reads the `hookSpecificOutput` JSON only when the hook exits 0. D3 step 5 prints the JSON but never gives an exit code. D3 says exit 1 elsewhere, and an exit 1 or 2 here would lose the reason text.

D3 also doesn't say which module holds `main`. `config/home.py:4-6` says only `cli`, `mcp` and `wiring` call `state_home()`, and operations take a layout as an argument. If `main` lands in `operations/start_gate.py`, it breaks that rule. The design should name `cli/start_gate_command.py` (whose `cli/__init__.py` imports nothing) and the `pyproject.toml` `[project.scripts]` line it adds.

### [NOTE] Prune doesn't walk the state home today; the new pass is unnamed

`_Pass.run` walks only `answering_dir` and `logs_dir` (`src/amoeba/operations/prune.py:65-67`). `StateLayout` has no field for `start-gate/`. D1 says prune "deletes markers" but doesn't name the new pass or where the directory-name constant lives. The constant must be defined once, shared by `start_marker` and prune.

The pass should also remove leftover `<id>.json.tmp` files from `write_through_rename` (`wire/atomic_file.py:30`). Prune runs only from `amoeba` calls (`prune.py:3-4`), not from the gate or the stand-in. That keeps markers bounded on any machine that uses Amoeba at all.

### [NOTE] Why the entry id is read after the model replies is not explained

Reading `pm_entry_id` after the judge returns means a message the user typed during the judge window (up to `JUDGE_TIMEOUT_SECONDS` = 90, `stand_in_command.py:54`) counts as before the marker. If that message was "go, run 264", the gate refuses it, and criterion line 100 asserts exactly that. The user's exit is to type again, so nobody is stuck, but D1 should give a reason in one sentence.

### [NOTE] Two gate edge cases are left implicit

Step 1 doesn't say the gate checks `session_id` against D1's rule before building `<state home>/start-gate/<session_id>.json`. Without that check, a malformed id becomes part of a file path. Step 4 doesn't say what happens when no user entry is found at all: does `None` count as "differs" (clear the marker) or as a failure (exit 1)? The command runs either way, but the tests need to know which.

### [NOTE] Pasting the entry before upgrading makes every Bash command print a hook error

If `amoeba-start-gate` isn't on PATH, because the entry was pasted before upgrading or Amoeba was later uninstalled, every Bash call reports a failed `PreToolUse` hook (exit 127, which doesn't block). The `docs/cli-contract.md` text should say to upgrade first, and that removing Amoeba means removing the entry too.

The stand-in's own entry isn't in `docs/` either (a grep for "stand-in" under `docs/` and `README.md` finds nothing), so "beside the stand-in's" points to something the docs don't describe.

### [NOTE] The subagent claim is unverified

"A subagent's command carries the parent's `session_id` and transcript" is a fact about Claude Code that I couldn't check here. The live test (line 106) runs only the main conversation. The claim should be dated, or the live test should run one command through a subagent.

### [PASS] What the design says about existing code holds

Checked against the code:
- `write_through_rename` makes the parent directory (`wire/atomic_file.py:29`).
- `pm_requests.py` already reads `origin.kind == "human"`, skips `isSidechain` entries and skips a cut-short JSON line (`operations/pm_requests.py:49-60`).
- The stand-in already returns without judging when `stop_hook_active` is set (`cli/stand_in_command.py:241-242`).
- The gate's import list is clean: the `amoeba`, `config`, `operations` and `wire` `__init__` files import nothing, `config/home.py` and `pm_requests.py` use only the standard library, and `wire/atomic_file.py` imports only `os` and `pathlib`.
- Squadron has every free flag named (`run.py:1192-1235`) and `sq review list` (`review.py:1600`).
- `prune_after_days` exists (`config/user_config.py:91`).
- `tests/transcript_entries.py` exists, with real-format entries.

### [PASS] No parent NFR applies, and state placement matches the architecture

The architecture states no latency target for local hooks; it leaves turn-end speed to 320 (260-arch line 290). The marker sits in the state home, which meets the config-versus-state rule. The gate reads no config and makes no hub call, which fits "work happens where its files are" (line 39), so the joined-machine claim on line 35 holds. Planned failure handling is fail-open (exit 1 or a timeout lets the command run), and that matches line 36, which says the gate is not a security boundary. Every marker state has an exit: the user's next message, the stand-in's next `settled` answer, prune by age, or a bad-file delete.

### Run Digest

- Response length: 14980 chars
- Response is newline-free: no
- Tool calls made: 34
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: backend default
- Turns: 35
- Tokens — prompt / cached / cache write / completion / reasoning: 1538216 / 1450997 / 87175 / 25791 / not computed
- Duration: 279.8 s
- Cost: $1.51 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 16
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 16
- Finding-shaped matches — surviving validation: 16

## Response

Resolved 20261129 in the design. Done:

- F001: the design says the PM added it as an exception to the plan's stand-in freeze; 268 added to the architecture's `relatedSlices`.
- F002: flags compare by the part before `=`; `=` forms added to the criteria.
- F003: split on newlines first; separators are `;`, `&`, `&&`, `|`, `||`, the parentheses and newline; cases added to the criteria.
- F004: `commenters=''`; a comment is only an unquoted word starting with `#`; `fix#12` case added.
- F005: rule stated (any option that picks new or redone work makes a resume a start), the six options listed, and the narrowing of the plan's wording explained.
- F006: the U+2028 fixture writes the raw character and must fail against `splitlines()`.
- F007: the `\n`-only reader replaces `_transcript_newest_first`; one reader.
- F008: the old-wording tests are named for update, the pronoun test renders with neutral rules, and the 20261129 incident becomes a live case.
- F009: deny exits 0; `main` lives in `cli/start_gate_command.py` with its `[project.scripts]` line.

Dropped (notes, no design change):

- F010: prune's new pass and the shared directory constant are implementation detail.
- F011: a message typed during the judge window is refused once; the user types again.
- F012: the session id rule in D1 applies to the gate too; a transcript with no user entry is a gate failure and the command runs.
- F013: an entry pasted before upgrading prints a non-blocking hook error; obvious and self-correcting.
- F014: the live test covers the main conversation; a subagent gap would show in use.
