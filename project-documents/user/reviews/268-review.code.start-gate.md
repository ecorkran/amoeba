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
reviewedSha: 4f4d9bd897f86859eecf1f91e5fdb1e5c4ba01a3
reviewedBlob: 15b1905b5225156fc4a3aadef4c540881b3c21cf
reviewedBlobCurrent: false
revision_number: 2
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 24525
    sha256: 2387512002bb2a73aa247bc36bc98d7162c5b5110ded41f56319d098d282ddbc
    whole: true
filesRead:
  - "src/amoeba/cli/start_gate_command.py"
  - "src/amoeba/operations/start_marker.py"
  - "src/amoeba/operations/start_gate.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/wire/atomic_file.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/operations/prune.py"
  - "docs/cli-contract.md"
  - "src/amoeba/cli/__init__.py"
  - "src/amoeba/operations/__init__.py"
  - "src/amoeba/config/__init__.py"
  - "tests/conftest.py"
  - "tests/operations/test_prune.py"
  - "project-documents/user/slices/268-slice.start-gate.md"
  - "tests/operations/test_pm_requests.py"
  - "tests/transcript_entries.py"
searches:
  - "grep start-gate|start_gate|amoeba-start-gate in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/{conftest.py,live_environment.py,process_containment.py,transcript_entries.py,harness.py,__init__.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep PLAN_THEN_QUESTION|^TOOL_RESULT|^SUMMARY_RESTORE|^TOOL_USE|^def pm_mid_turn in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^(from|import) |AUTOUPDATER_OFF\\s*=|def process_environment|def contained_popen|AMOEBA_HOME|def state_home|monkeypatch.setenv in /Users/manta/source/repos/manta/amoeba/src/amoeba/__init__.py"
  - "grep AUTOUPDATER_OFF\\s*[:=]|def process_environment|def contained_popen|HOME_VARIABLE|AMOEBA_HOME in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def process_environment|def contained_popen|AUTOUPDATER_OFF in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^.{89,}$ in /Users/manta/source/repos/manta/amoeba"
  - "grep \\b(PM|his|him|he)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep stand-in|stand_in|marker in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep stand-in in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep D1|D5|fail open|fail-open|exit 1|baseline|while the stand-in|typed while|judg(ing|ed) in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/268-slice.start-gate.md"
  - "grep allow_abbrev|prefix_chars|\"--replay\"|\"--flagged\" in /Users/manta/source/repos/manta/amoeba"
  - "grep run_stand_in|_run\\(monkeypatch|last_assistant_message|def _asked|def _run|def _stub_model in /Users/manta/source/repos/manta/amoeba/tests/cli/test_stand_in_command.py"
turns: 33
promptTokens: 1737284
cachedTokens: 1504477
cacheWriteTokens: 232781
completionTokens: 128972
durationSeconds: 565.3
costUsd: 0.445091
runId: run-20261130-p6-a6f92228
squadronVersion: 0.24.43
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Image-only user messages end the marker but never reach the stand-in"
    location: "src/amoeba/operations/pm_requests.py:135"
  - id: F002
    severity: note
    category: correctness
    summary: "`sq run --resume` with an abbreviated flag may be a missed start"
    location: "src/amoeba/operations/start_gate.py:146"
  - id: F003
    severity: note
    category: correctness
    summary: "A message typed during judging cannot lift the gate, but the refusal text implies it should"
    location: "src/amoeba/cli/stand_in_command.py:245"
  - id: F004
    severity: note
    category: error-handling-observability
    summary: "Gate failures and matcher limits are real dead ends"
    location: "src/amoeba/cli/start_gate_command.py:146"
  - id: F005
    severity: note
    category: correctness
    summary: "Quoted text that mentions `sq run` is refused"
    location: "src/amoeba/operations/start_gate.py:167"
  - id: F006
    severity: note
    category: performance-resource
    summary: "The transcript is read whole on each marker decision"
    location: "src/amoeba/operations/pm_requests.py:58"
  - id: F007
    severity: note
    category: consistency-rot
    summary: "\"PM\" and \"his\" remain in the code that feeds the stand-in"
    location: "src/amoeba/operations/pm_requests.py:1"
  - id: F008
    severity: note
    category: test-debt
    summary: "Two test gaps on the new marker path"
    location: "tests/cli/test_stand_in_command.py#test_a_marker_that_cannot_be_written_ends_the_turn"
  - id: F009
    severity: note
    category: correctness
    summary: "Any lowercase leading tag hides a user message from both readers"
    location: "src/amoeba/operations/pm_requests.py:119"
  - id: F010
    severity: pass
    category: security-hygiene
    summary: "Session ids are validated before they name a file"
    location: "src/amoeba/operations/start_marker.py:21"
  - id: F011
    severity: pass
    category: correctness
    summary: "The marker is written before the block, and a failed write ends the turn"
    location: "src/amoeba/cli/stand_in_command.py:276"
  - id: F012
    severity: pass
    category: correctness
    summary: "A bypass I checked is closed"
    location: "src/amoeba/operations/start_gate.py:167"
  - id: F013
    severity: note
    category: performance-resource
    summary: "Transcript is read up to three times per settled turn, and each read loads the whole file"
    location: "src/amoeba/cli/stand_in_command.py#judge"
  - id: F014
    severity: note
    category: consistency-rot
    summary: "The `session_id` key is named in two modules as separate constants"
    location: "src/amoeba/cli/start_gate_command.py (SESSION_ID_INPUT) and src/amoeba/operations/start_marker.py (SESSION_ID_FIELD)"
---

# Review: code — slice 268

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.4247 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0204 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku | dependency-config-debt | CONCERN | tests/test_wheel_contents.py:41 | Start-gate entry point is asserted by the wheel test but not declared in the diff |

## Findings

### [CONCERN] Image-only user messages end the marker but never reach the stand-in

`_pm_words` keeps only text blocks, so an entry holding only an image returns `None`. `recent_pm_requests` (157–167) and `agent_words_before_last_request` (190–198) both build on `_pm_words`, so the judge never sees that message. `last_pm_entry_id` (140–154) does count it through `_holds_image` (128–132), and the gate and the marker use that function. After an image-only message, the gate treats it as the newest user word, but the judge still treats the older typed request as the user's last one, and it takes "what the agent said before the last message" from before that older text. The judge can therefore settle on a request the user has since changed. D1 says the stand-in, `recent_pm_requests` and the gate "all read the same way", and the success criteria list image-only as a clearing message, so this contradicts the design. Fix: have `_pm_words` return a plain description for an image-only entry so the judge knows a message arrived, and add a `recent_pm_requests` test with an image-only newest entry. The existing image-only test covers `last_pm_entry_id` only.

Reviewer: haiku-xhigh

### [NOTE] `sq run --resume` with an abbreviated flag may be a missed start

`_starts_work` returns "not a start" as soon as a free flag appears and no forcing flag matches exactly. So `sq run --resume id --it 3` counts as free. If `sq` accepts unique-prefix abbreviations (argparse does by default), that command starts work with `--item`. D2 says "`sq` rejects abbreviated flags". I could not check that here. Verify it with a harmless invocation. If prefixes are accepted, match forcing flags by prefix as well: an over-match only over-refuses, which is the safe direction.

Reviewer: haiku-xhigh

### [NOTE] A message typed during judging cannot lift the gate, but the refusal text implies it should

`_mark_continued_turn` takes the baseline after the model replies. A message typed while the judge ran (up to 90 s, `JUDGE_TIMEOUT_SECONDS`) is in the baseline, so it does not lift the gate. D1 and `test_a_message_sent_while_judging_is_in_the_marker` accept this. But the refusal says the turn is "not on the user's own words" right after the user has typed. Either keep the behavior and have the refusal say "send another message", or take the baseline before judging so the newest words always lift the gate. That is a product decision for the PM.

Reviewer: haiku-xhigh

### [NOTE] Gate failures and matcher limits are real dead ends

Every gate failure exits 1, and Claude Code then runs the command (documented in `docs/cli-contract.md:555–556`). So a standing marker whose transcript is missing or unreadable lets `sq run` through. The matcher is textual: `python -c` with list arguments, `$'sq'`, and a program name held in a variable are not seen. The contract's "not a security boundary" is the right framing. This is recorded so the PM knows the gate guards against an agent continuing, nothing more.

Reviewer: haiku-xhigh

### [NOTE] Quoted text that mentions `sq run` is refused

`is_start_command` re-splits quoted words that contain spaces, so `git commit -m "docs: sq run gate"` and `grep -rn "sq run" src` are refused while a marker stands. D2 accepts this ("errs toward refusing"). It will come up: this slice's own docs and commit messages contain `sq run`. The refusal also tells the agent not to reach the command another way, so it may get stuck rewording a commit message. Decide whether that is acceptable, and if it is, have the refusal say how the user can proceed (for example, by running it with `!`).

Reviewer: haiku-xhigh

### [NOTE] The transcript is read whole on each marker decision

`transcript_newest_first` reads the whole file and decodes every line before any reader starts. `last_pm_entry_id` needs only the newest entry, but the gate calls it on every start command while a marker stands. A judged stop reads the file in `judge` (`stand_in_command.py:214`), again in `_mark_continued_turn` (259), and a third time in `closing_message` (106) when the hook sends no closing message. Each Bash call also resolves the state home (`start_gate_command.py:150`), which calls `is_dev_build()` and reads the install record through `importlib.metadata` unless `AMOEBA_HOME` is set. Measure on a long transcript before accepting this. A reverse scan that stops at the newest user entry would avoid most of it.

Reviewer: haiku-xhigh

### [NOTE] "PM" and "his" remain in the code that feeds the stand-in

This diff rewrote the stand-in's prose to "the user" and "they", and the D4 test checks only the rendered texts. The modules that feed it still say "the PM" and "his" in docstrings and comments: `pm_requests.py` lines 1–4, 27, 49, 136 and 191–197, and `stand_in_command.py` lines 86 (CLI help), 143 and 220. Either finish the rename or settle on "PM" as the code term and stop using "his" in comments. `pm_entry_id` is written into marker files, so renaming it is a format change, not a cosmetic one.

Reviewer: haiku-xhigh

### [NOTE] Two test gaps on the new marker path

This test checks only that stderr has one line, so any failure (a broken hook, an unrelated `OSError`) passes it. It should check that the message names the marker or the write error. Also untested: a settled verdict whose newest user message has no `uuid`. `_mark_continued_turn` raises `StandInError` there (`stand_in_command.py:258–263`), and the contract lists that as a no-marker case (`docs/cli-contract.md:535–536`). The gate side of that case is tested.

Reviewer: haiku-xhigh

### [NOTE] Any lowercase leading tag hides a user message from both readers

`_typed_texts` drops any text block that matches `HARNESS_BLOCK` (line 50). That pattern matches any lowercase tag at the start of the text, so a user message that begins `<config>` or `<div>` is missed by the judge and by the gate. The gate then keeps refusing until the user sends something else. The rule predates this slice, but the gate now depends on it. Consider matching only the tags the harness actually writes.

Reviewer: haiku-xhigh

### [PASS] Session ids are validated before they name a file

`marker_path` (38–46) requires a full match of `[A-Za-z0-9-]{1,64}`, so `../x` cannot leave the state home. `write_marker` goes through `write_through_rename` (`atomic_file.py:22–35`), which creates the directory, sets mode 0600 before any data is written, and renames `<id>.json.tmp` into place. The regex edges are tested in `tests/operations/test_start_marker.py`.

Reviewer: haiku-xhigh

### [PASS] The marker is written before the block, and a failed write ends the turn

`run_stand_in` calls `_mark_continued_turn` (line 276) before it builds and prints the `block` (lines 288–289). A `MarkerError`, `StandInError` or `OSError` from the write goes to the top-level handler, which exits 1 with no block, so the agent cannot continue ungated. I traced both branches.

Reviewer: haiku-xhigh

### [PASS] A bypass I checked is closed

I traced `bash -c "sq run x # --help"`. The first reading keeps `# --help` inside the quoted word, so `--help` makes the start look free. The quote-stripped reading (`joined.translate(WITHOUT_QUOTING)`) turns `#` into a comment, so `sq run x` is seen. `is_start_command` returns True if any reading does.

Reviewer: haiku-xhigh

### [NOTE] Transcript is read up to three times per settled turn, and each read loads the whole file

On a settled turn, `judge` reads the transcript through `transcript_newest_first` for the prompt. `closing_message` reads it again when the hook gives no direct message. `_mark_continued_turn` reads it a third time through `last_pm_entry_id`. Each read calls `read_bytes()` on the whole file and splits all of it. Long sessions make this wasteful. The start gate's per-command path also reads the whole transcript, but only when a marker stands and the command is a start command. One read shared by these callers would avoid the repeated work.

Reviewer: haiku

### [NOTE] The `session_id` key is named in two modules as separate constants

Both constants hold the value `"session_id"`. The hook input field and the marker file field are the same concept but are defined in two places. A change to one would silently leave the other behind. Defining the name once would follow the "one value, one source" rule. The same applies to the `"hookSpecificOutput"`-style literals, though those are only used in one module.

Reviewer: haiku

### Run Digest

- Response length: 9094 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 33
- Tokens — prompt / cached / cache write / completion / reasoning: 1737284 / 1504477 / 232781 / 128972 / not computed
- Duration: 565.3 s
- Cost: $0.45
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
