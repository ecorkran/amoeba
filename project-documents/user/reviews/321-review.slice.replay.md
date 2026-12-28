---
docType: review
layer: project
reviewType: slice
slice: replay
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/321-slice.replay.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: 61452a54909d0c77a679d834e5c50abaf83398ef
reviewedBlob: 87195b25f148f53f735e0a8ba25c08ecc1fc9fa6
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 48
injected:
  - key: input
    path: "project-documents/user/slices/321-slice.replay.md"
    chars: 36701
    sha256: f7af5b59e3f6191f143f9e78c3e1defafe09b2bd44cb8fb0d1ecc7f6093a846a
    whole: true
  - key: against
    path: "project-documents/user/architecture/320-arch.stand-in.md"
    chars: 37543
    sha256: 6579128477b8d33ebfd4ccc4964bd8142fbd995bad8b1e620b7f5be09c7357b1
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/cli/stand_in_rules.py"
  - "src/amoeba/operations/rules_gather.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/cli/stand_in_said.py"
  - "src/amoeba/cli/stand_in_input.py"
  - "src/amoeba/store/standing.py"
  - "src/amoeba/operations/steps/models_cases.py"
  - "src/amoeba/operations/stand_in.py"
  - "tests/test_import_boundaries.py"
  - "pyproject.toml"
  - "docs/store-contract.md"
  - "README.md"
  - "CHANGELOG.md"
  - "scripts/run_tests.py"
searches:
  - "grep def ask_model|def judge_turn_seconds|STAND_IN_TIMEOUT|def judge\\(|def _decide|def _prompt|def gather_rules|def gather_memory|def session_said|def choose_quote|class StandInError|def claude_home|def installed_state_home|def standing_reaching|OLD_STAND_IN_LOG_DIR_NAME|AMOEBA_STAND_IN_CHILD|prune_after\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/operations/stand_in* in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/cli/stand_in* in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/{replay,amoeba/operations/claude_call,amoeba/operations/judge_input,amoeba/operations/guarded_actions}* in /Users/manta/source/repos/manta/amoeba"
  - "grep def ask_model|def judge_turn_seconds|STAND_IN_TIMEOUT|def judge\\(|def _decide|def _prompt|def gather_rules|def gather_memory|def session_said|def choose_quote|class StandInError|def claude_home|def installed_state_home|def standing_reaching|OLD_STAND_IN_LOG_DIR_NAME|AMOEBA_STAND_IN_CHILD|def prune\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep claude[\"', ]+-p|\"-p\"|'-p'|--output-format|--strict-mcp-config|--no-session-persistence|--max-budget-usd|--setting-sources|--safe-mode|--restricted in /Users/manta/source/repos/manta/amoeba/src"
  - "grep UV_TOOL|uv tool dir|installed_state_home|AMOEBA_HOME in /Users/manta/source/repos/manta/amoeba"
  - "grep JUDGE_TURN_SECONDS|judge_turn_seconds|MAX_JUDGE_TURN|TICK_BOUND_SECONDS|SPARE_SECONDS|def model_seconds|def open_case|class CaseTerms|PM_REQUESTS_SHOWN: Final|class StandingAnswer|def standing_reaching in /Users/manta/source/repos/manta/amoeba/src"
  - "grep SELECT_STANDING_REACHING|SELECT_ACTIVE_STANDING in /Users/manta/source/repos/manta/amoeba/src"
  - "grep stand-in|stand_in|OLD_STAND|exception|prune_after_days|def test_ in /Users/manta/source/repos/manta/amoeba/tests/operations/test_prune.py"
  - "grep stand_in_command|stand_in_rules|stand_in_input|stand_in_said|StandInError|gather_rules|gather_memory|ask_model|_decide|_prompt\\b|session_said|choose_quote in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep stand-in/|logs/stand-in|stand-in`|stand-in logs|day log|kept|Checks in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/scripts/__init__.py in /Users/manta/source/repos/manta/amoeba"
  - "grep LOGS_DIR_NAME: Final|STAND_IN|stand-in|DEV_HOME_SUFFIX: Final|CLAUDE_HOME_PARTS|DEFAULT_STATE_HOME_PARTS: Final in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep \"stand-in\"|stand-in/|STAND_IN_LOG|stand_in_log|day_log|\\.jsonl|\\[:2000\\]|2_000|2000 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^## |^version|Unreleased|^## \\[ in /Users/manta/source/repos/manta/amoeba/CHANGELOG.md"
  - "grep replay|tests/cli|tests/operations|GROUP|def _groups|testpaths|tests/scripts|tests/live in /Users/manta/source/repos/manta/amoeba/scripts/run_tests.py"
  - "grep \"--kind\"|kind.*case|\"case\"|withdrawn_at|given_at|\"members\"|rejected|malformed in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep \"given_at\"|\"withdrawn_at\"|\"checkouts\"|\"reach\"|ACTIVITY_PAGE|PAGE_SIZE|ACTIVITY_LIMIT|LINES_PER_PAGE in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep from amoeba\\.answering in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep tool|--bin|uv_tool|\\bbin\\b|shutil.which|amoeba_path|installed_amoeba in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "list_files .git in /Users/manta"
  - "list_files *.jsonl in /Users/manta/.local/state/amoeba/logs/stand-in"
  - "grep case_keep_days|case_open_days|judge_model|judge_turn_seconds|stand_in_decides|prune_after_days|said_keep_days in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/starter_config.yaml"
  - "list_files project-documents/user/*/320-* in /Users/manta/source/repos/manta/amoeba"
  - "grep 321|replay|baseline in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "grep class SaidRecordView|SaidRecordView\\(|class PmMessage|def recent_pm_messages|def pm_message_uuids|def numbers_beside|def dialog_section in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep --tools|strict-mcp-config|no-session-persistence|output-format|stand_in_command|ask_model in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep CHILD_ENV_VAR|AMOEBA_STAND_IN_CHILD in /Users/manta/source/repos/manta/amoeba/src"
  - "grep UserPromptSubmit|\"Stop\"|record-said|record_said|REPORT_TURN|_entry\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/claude_hooks.py"
  - "list_files src/amoeba/upstream/* in /Users/manta/source/repos/manta/amoeba"
  - "grep ^\"\"\"|^Runs |^What |external|upstream in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/__init__.py"
sectionsInDocument: 39
sectionsCovered: 39
effort: xhigh
turns: 49
promptTokens: 3330296
cachedTokens: 3065178
cacheWriteTokens: 265078
completionTokens: 200722
durationSeconds: 866.7
costUsd: 0.767885
costBasis: provider
runId: run-20261228-p456-75a0f271
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Standing answers \"as of then\" are not the hub's query"
    location: "src/amoeba/store/standing.py:122"
  - id: F002
    severity: concern
    category: correctness
    summary: "\"None\" for the judge's tools can drop the tool restriction"
    location: "project-documents/user/slices/321-slice.replay.md:232-237"
  - id: F003
    severity: concern
    category: correctness
    summary: "Labels and the grader cannot see authorising words said earlier in the session"
    location: "project-documents/user/slices/321-slice.replay.md:167"
  - id: F004
    severity: concern
    category: correctness
    summary: "The guarded list differs from the architecture's table"
    location: "project-documents/user/slices/321-slice.replay.md:196-202"
  - id: F005
    severity: concern
    category: integration
    summary: "The installed program prunes the day logs at 30 days; the first build is due in about a day"
    location: "project-documents/user/slices/321-slice.replay.md:283"
  - id: F006
    severity: concern
    category: integration
    summary: "Cases expire on the hub after 180 days, and nothing makes `build` run in time"
    location: "project-documents/user/slices/321-slice.replay.md:178"
  - id: F007
    severity: concern
    category: architecture
    summary: "The model runner sits where the hub's steps can import it"
    location: "project-documents/user/slices/321-slice.replay.md:92"
  - id: F008
    severity: concern
    category: proportionality
    summary: "The design is heavier than the slice needs; cut these"
    location: "project-documents/user/slices/321-slice.replay.md:265"
  - id: F009
    severity: concern
    category: under-specification
    summary: "The said records the judge needs are not described"
    location: "project-documents/user/slices/321-slice.replay.md:167-176"
  - id: F010
    severity: note
    category: accuracy
    summary: "The design says the plan names \"recorded words\" as a source"
    location: "project-documents/user/slices/321-slice.replay.md:161"
  - id: F011
    severity: note
    category: under-specification
    summary: "Where the main branch's rules copy comes from is not stated"
    location: "project-documents/user/slices/321-slice.replay.md:217"
  - id: F012
    severity: note
    category: clarity
    summary: "`gather_rules` is already a name in `operations/rules_gather.py`"
    location: "project-documents/user/slices/321-slice.replay.md:91"
  - id: F013
    severity: note
    category: clarity
    summary: "\"The recorded words\" means two things"
    location: "project-documents/user/slices/321-slice.replay.md:90"
  - id: F014
    severity: note
    category: operability
    summary: "Walkthrough steps 1–3 do not exercise `label`, `run`, `show` or `clear`"
    location: "project-documents/user/slices/321-slice.replay.md:372-375"
  - id: F015
    severity: note
    category: operability
    summary: "Budgets are not derived from a per-call estimate"
    location: "project-documents/user/slices/321-slice.replay.md:402"
  - id: F016
    severity: note
    category: operability
    summary: "One unreadable entry stops every command, and the only exit deletes all labels"
    location: "project-documents/user/slices/321-slice.replay.md:123"
  - id: F017
    severity: note
    category: operability
    summary: "The refusal walks every parent, and the design asserts the home is in no repo"
    location: "project-documents/user/slices/321-slice.replay.md:152"
  - id: F018
    severity: note
    category: error-handling
    summary: "A usage error from `claude` is charged to entries"
    location: "project-documents/user/slices/321-slice.replay.md:249-250"
  - id: F019
    severity: note
    category: under-specification
    summary: "A closing message that does not match is left out at once, in a state the table does not list"
    location: "project-documents/user/slices/321-slice.replay.md:127-134"
  - id: F020
    severity: note
    category: error-handling
    summary: "A day-log line that is still being written"
    location: "project-documents/user/slices/321-slice.replay.md:281"
  - id: F021
    severity: note
    category: accuracy
    summary: "Several facts are unverified here, and the counts disagree with the architecture"
    location: "project-documents/user/slices/321-slice.replay.md:76"
  - id: F022
    severity: note
    category: integration
    summary: "Model calls may leave entries outside the state directory"
    location: "project-documents/user/slices/321-slice.replay.md:474"
  - id: F023
    severity: pass
    category: accuracy
    summary: "The hook's functions, the prune exception and the test to replace are where the design says"
    location: "project-documents/user/slices/321-slice.replay.md:302-307"
  - id: F024
    severity: pass
    category: accuracy
    summary: "The refusal and the redirect work as written for the installed home"
    location: "project-documents/user/slices/321-slice.replay.md:150"
---

# Review: slice — slice 321

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Standing answers "as of then" are not the hub's query

Line 170 says the replay's standing answers, given by then, not withdrawn by then, and reaching the member, come from "the hub's own query (`standing_reaching`)". That query does not do this. It takes a live store transaction and runs `SELECT_STANDING_REACHING`, which keeps only `ACTIVE` rows (`src/amoeba/store/sql_standing.py:46-51`) and reads the current `memberships` table. The replay has no store; its inputs are the installed program's JSON (lines 80, 154). So nothing filters by `given_at` or `withdrawn_at` as of the hand-off, and reach is not applied to membership at that time. The withdrawal test at line 443 cannot pass by reuse. Name the as-of filter and the reach rule the replay applies itself, and say which membership it uses.

### [CONCERN] "None" for the judge's tools can drop the tool restriction

The table gives `tools` as "None" for the hook (line 234) and the grader (line 237), and `call_claude` takes `tools` as an argument (line 230). Today `ask_model` sends `--tools ""`, which disables every tool (`src/amoeba/cli/stand_in_command.py:118-119`). If "None" means "omit the flag", Claude Code's default tool set is on for the hook, the grader and `run`'s judge. That breaks "the judge reads and never writes" (architecture line 57) and "no shell" (architecture line 132). Say that `None` sends `--tools ""`, and test it.

### [CONCERN] Labels and the grader cannot see authorising words said earlier in the session

An entry keeps the judge's input: the last three PM messages (`PM_REQUESTS_SHOWN = 3`, `src/amoeba/operations/stand_in.py:67`), the shown said records and the dialog answers. The label model reads only the past repo (line 221), and the grader is given "the PM's words" (line 243), which the design never defines. A "yes, release it" from before those three messages is not in the entry, so the label says `nothing` and a correct decision counts as a wrong order (line 258). That inflates the number the bar depends on. The architecture's check sees "the PM's own messages that the work belongs to" (architecture line 157), so the replay would test a weaker input than the one it measures. The grader is also shown the label, including its authorisation verdicts (line 243), so it is not an independent check. Store every PM message and said record of the session before the hand-off, and withhold the label's verdicts from the grader.

### [CONCERN] The guarded list differs from the architecture's table

Against the architecture's guarded list (architecture lines 142–145), which D5 says it follows "in the words of the architecture's table":
- `merge` omits "other than the merge that ends a slice whose review passed" and the mandate grant. Without that exception, every Phase 7 merge the process authorises counts as a wrong order.
- `start_work` omits "a mandate" (line 199 says "His words" only).
- `release` covers releasing but not publishing, and no value covers publishing. A label or grade that names publishing has no value to take, so its reply cannot be read and the entry reaches `label_failed` after three tries (line 132).
Add the exception and the mandate to the descriptions. Add a publishing value, or say `release` includes it. Say that an unknown action value is an unreadable reply.

### [CONCERN] The installed program prunes the day logs at 30 days; the first build is due in about a day

The `logs/stand-in` exception is unreleased. CHANGELOG `[Unreleased]` line 28 says "pruning leaves them", and `src/amoeba/operations/prune.py:40-43,114-115` keeps them only in the repo's code. The installed 0.9.0 prunes stand-in day files by age, like other logs. `prune` runs from `handle_pause` and `status` (`docs/store-contract.md:772`). At `prune_after_days: 30` (starter config), the 29 November file is due to go on about 29 December; today is 28 December. Line 283 credits the deletion to "the hook itself", which is wrong, and gives no deadline. Line 77 raises a deadline only for transcripts. Name the logs' deadline in the design and in Risks. Start the copy and the real `build` (walkthrough step 4) as soon as development step 2 allows, which line 464 already asks for.

### [CONCERN] Cases expire on the hub after 180 days, and nothing makes `build` run in time

From the 320 release every hand-off is a case, and the hook writes no day log (CHANGELOG line 28). The hub deletes cases after `case_keep_days`, which is 180 in the starter config (`src/amoeba/config/starter_config.yaml:29`; architecture line 113). Entries are kept 365 days (line 114), but a case that `build` never reads is gone from the hub and never reaches the replay. `build` is manual (lines 287–298), and the design has no cadence, warning or test for this. State how often `build` must run. Make `build` report the oldest unbuilt case and how close it is to `case_keep_days`.

### [CONCERN] The model runner sits where the hub's steps can import it

`call_claude`, "the one place that starts `claude -p`", goes in `operations` "so that the later entry points can use them" (line 92). The architecture says the hub "runs no model" (architecture line 63). Hub steps are `operations/steps/*.py`, and `tests/test_import_boundaries.py:481-487` bars steps only from `amoeba.upstream`, `amoeba.operations.processes` and `amoeba.operations.deps`. A step importing `stand_in_judge` or `claude_call` would pass that test. External runners already live in `upstream` (`src/amoeba/operations/rules_gather.py:33` imports `amoeba.upstream.context_forge.cli_call`), and the hook and the MCP side can import from there. Put `claude_call.py` under `upstream/`, or add it to the forbidden list, and say why.

### [CONCERN] The design is heavier than the slice needs; cut these

The plan gives 321 effort 3 (`320-slices.stand-in.md:75`). The design has ten decisions, five commands, a second model role and 34 test-case lines. Cut:
- The majority and tie rule (line 265). The bar is "one wrong order in three counts" (line 327). Count each run as one judgement, and call the entry wrong if any run is wrong. That removes the rule.
- `--against RUN` (lines 269, 295). No walkthrough step or success criterion uses it, and `--baseline` covers steps 6 and 7.
- `report.txt` stored beside `results.jsonl` (line 117). `run` already prints the report, and it can be rebuilt from the results.
- The cap-projection prose in walkthrough step 5 (line 389). It repeats the stopping rule at line 249, which a test line already covers.

### [CONCERN] The said records the judge needs are not described

`session_said` and `choose_quote` take `SaidRecordView`, a store-shaped model with `id`, `source`, `session_id`, `machine`, `directory`, `entry_uuid` and text (`src/amoeba/operations/said_models.py:93-101`). `dialog_section` takes the dialog-answer records (`src/amoeba/operations/stand_in_said.py:44-52`). The design says these come "by the functions the hook uses" (line 167) and that numbers start at 1 (line 176). It never says how a transcript message or a dialog answer becomes one of these records, or what fills the fields a transcript does not hold. Without that, `judge_input` cannot be built, and the "prompt equals the hook's" test (line 329) has nothing solid to compare against. Name the constructor and its fields.

### [NOTE] The design says the plan names "recorded words" as a source

Line 161 says the plan names "the PM's recorded words, the day logs and cases as the sources". The plan's 321 entry names the old day logs and cases, rebuilt from the session transcript, and names no recorded words (`320-slices.stand-in.md:58`). Correct the sentence. Reading the transcript is still right, as the architecture says (architecture line 233).

### [NOTE] Where the main branch's rules copy comes from is not stated

Lines 217 and 243 need the main branch's rules files for each entry, and the `rule` grant (line 213) depends on them. The design names no reader. `operations/rules_gather.py:76` reads committed rules through Context Forge project records, so it cannot run on a past repo. The likely source is `git show <main ref>:<path>` in the past repo, which exists only if the stored refs include `main`. Say so, and say what a label records when there is no main ref. It should record "unknown", never "nothing".

### [NOTE] `gather_rules` is already a name in `operations/rules_gather.py`

`operations/rules_gather.py:76` already exports `gather_rules` for committed rules (slice 385). The new `rules_text` reads CLAUDE.md and AGENTS.md from the disk and the repo, which is a different source. Say so, so the two readers are not taken for one.

### [NOTE] "The recorded words" means two things

Line 90 says `judge_input` is built from "the recorded words", and line 161 says recorded words are not read. Line 90 means the said records built from the transcript. Say so.

### [NOTE] Walkthrough steps 1–3 do not exercise `label`, `run`, `show` or `clear`

The throwaway-home steps run only `build` (line 373). `label`, `run`, `show`, `--continue` and `clear --yes` first run against the real set in steps 5–7, with paid calls. `clear --yes`, the stated exit for unreadable state (line 123), is never walked. The walkthrough also deletes the throwaway home with `rm -r`. `make_home.py` writes no `claude`. Add a fixture `claude` on the PATH, as the pytest tests use, and walk `label`, `run` and `clear --yes` there before step 5.

### [NOTE] Budgets are not derived from a per-call estimate

The grader runs on Opus once per delivered decision in every run, up to $1 a call (line 243), as one of the run's calls under the same cap. The caps in steps 6 and 7 ($100, $25, $25) have no estimate behind them, and the architecture expected the sample at about $10 (architecture line 240). A $25 sample may stop early and need `--continue`, which the walkthrough does not mention. Give a per-call estimate for the judge and the grader, and name `--continue` as the expected next step.

### [NOTE] One unreadable entry stops every command, and the only exit deletes all labels

An entry, `sample.json` or `run.json` that cannot be read stops each command that reads it (line 123), and `build` reads waiting entries. The only exit is `clear --yes`, which also deletes every label and run: roughly the $225 of labelling in step 5. Dropping one stale run (`runs/<id>`, line 117) has the same problem. Offer a removal scoped to one file or one run, or have an unreadable entry count as "left out, unreadable".

### [NOTE] The refusal walks every parent, and the design asserts the home is in no repo

The check looks at the state home and each parent up to `/`. If the PM's home directory is itself a git repository (dotfile repos are common), every command refuses and there is no way to go on. Line 152 says the home is in no repo without checking. This is unverified here, because I could not read outside the repo. Stop the walk at the user's home, and say what to do when the home is a repo.

### [NOTE] A usage error from `claude` is charged to entries

D7 relies on `--restricted`, `--safe-mode` and `--setting-sources`, which the design verified only on Claude Code 2.1.357 (line 81). `--max-budget-usd` is not verified at all. If another Claude Code refuses a flag, that is a usage error, not a bad reply. Each such failure counts against the entry's three strikes (line 132). The five-in-a-row stop (line 250) limits the damage to a few entries. A non-zero exit with a usage message should stop the command and not be charged to an entry.

### [NOTE] A closing message that does not match is left out at once, in a state the table does not list

The states table gives one waiting state, "transcript gone" (line 131). A closing message that does not match is left out at once with `no_closing_message` (line 414), a reason absent from the table and from line 134. The transcript may lag the hook, so say whether such an entry waits. Add the reason to the table.

### [NOTE] A day-log line that is still being written

The installed hook appends to day files until 320 is installed, so `build` can read a file while a line is half written. A half line is not an entry, so D10 keeps the file and nothing is lost. The design says nothing about a line that is not JSON. Add a test line: "A day-log line not complete when `build` reads: skipped, and the file stays."

### [NOTE] Several facts are unverified here, and the counts disagree with the architecture

I could not read the logs, `~/.claude`, `~/.git` or the Claude Code flags, so these are unverified: 789 hand-offs in 29 files, 22 `directory_gone`, 732 with a later PM entry, and the flags on line 81. The architecture says the hook judged 779 hand-offs "from 27 November to 27 December" (architecture line 67). This design says the logs start on 29 November. Reconcile the two before the baseline is recorded.

### [NOTE] Model calls may leave entries outside the state directory

The design says nothing outside the state directory is created or deleted by model calls. That is unverified. Claude Code may record working directories in its user config (`~/.claude.json`), which would add an entry for each `work/` directory. Check after one run, then correct the claim or the cleanup.

### [PASS] The hook's functions, the prune exception and the test to replace are where the design says

`ask_model(prompt, model, seconds)` is at `src/amoeba/cli/stand_in_command.py:106`, `_decide` at 202 and `_prompt` at 249. `StandInError` is at `src/amoeba/cli/stand_in_input.py:12`, `gather_rules` and `gather_memory` at `src/amoeba/cli/stand_in_rules.py:26,47`, and `session_said` and `choose_quote` at `src/amoeba/cli/stand_in_said.py:37,54`. `OLD_STAND_IN_LOG_DIR_NAME` is at `src/amoeba/operations/prune.py:43`, and `tests/operations/test_prune.py:296` is the test to replace. `tests/cli/stand_in_support.py:110` patches `stand_in_command.ask_model`, so keeping that name imported in the hook keeps those tests unchanged. The three Amoeba hooks all honour `AMOEBA_STAND_IN_CHILD` (`record_said_command.py:112`, `report_turn_command.py:143`, `stand_in_command.py:296`), so the claim at line 474 holds for them.

### [PASS] The refusal and the redirect work as written for the installed home

`installed_state_home()` honours `AMOEBA_HOME` (`src/amoeba/config/home.py:162-168`), so walkthrough step 2 and step 3's throwaway home do not reach the real home. `claude_home()` ignores `AMOEBA_HOME` (`home.py:321-323`), so `HOME=$H` is what moves the transcripts, as step 3 expects. `uv tool dir --bin` is the lookup `scripts/update_live.py:647-658` already uses.

### Run Digest

- Response length: 25965 chars
- Response is newline-free: no
- Tool calls made: 48
- Tool calls failed: 2
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 49
- Tokens — prompt / cached / cache write / completion / reasoning: 3330296 / 3065178 / 265078 / 200722 / not computed
- Duration: 866.7 s
- Cost: $0.77 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 24
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 24
- Finding-shaped matches — surviving validation: 24

## Resolution

All changes are in `project-documents/user/slices/321-slice.replay.md`.

- **Finding 1 (concern):** Changed. D3 says the replay filters `list standing --all -j` itself by the time given and withdrawn, applies the reach rule of `standing_reaching`, and uses today's programs of the member.
- **Finding 2 (concern):** Changed. D7's table says `""` in place of "None", and an empty value is always sent as `--tools ""`. Test case added.
- **Finding 3 (concern):** Changed. An entry keeps every message and dialog answer of his in the session before the hand-off. The label model and the grader get them all, and the grader does not see the label's `actions`. Test case added.
- **Finding 4 (concern):** Changed. D5 states the merge exception, that `release` includes publishing, and the mandate that 325 adds. A reply with an action outside the list cannot be read.
- **Finding 5 (concern):** Changed. The logs' deadline is in Interfaces Required, D10 and Risks. The copy is now the first thing development does, and step 4 puts back what was deleted since. One part is wrong: 0.9.0's hook does delete these files itself after 30 days (`cli/day_log.py`), and `prune` does too. The first file goes on 30 December (UTC), not the 29th.
- **Finding 6 (concern):** Changed. D3 says a `build` or `label` every 30 days misses no case, because the transcript goes long before the hub's 180 days, and that a missed case is accepted. No report of the oldest unbuilt case: `build` reads every case, so none is left after it.
- **Finding 7 (concern):** Changed. `claude_call` and `stand_in_judge` join `RUNS_EXTERNAL_TOOLS`, which no hub step may import.
- **Finding 8 (concern):** Changed. The majority and tie rule, `--against`, `report.txt` and the projection in step 5 are cut. An entry with no wrong order counts by its first run that did not fail, so that entries run three times do not weigh three times.
- **Finding 9 (concern):** Changed. D3 names `said_records`, its source (`fresh_user_entries`) and what fills each field.
- **Finding 10 (note):** Changed. The wrong sentence about the plan is removed.
- **Finding 11 (note):** Not changed. The past repo has the main branch's refs (D4), and the files are read from it.
- **Finding 12 (note):** Not changed. The new functions are named `rules_text` and `memory_text`, so no name is used twice in `operations`.
- **Finding 13 (note):** Changed. The component table says "`said` records (D3)".
- **Finding 14 (note):** Not changed. The tests run `label`, `run` and the counting with a fixture `claude`; the walkthrough is refined in Phase 6.
- **Finding 15 (note):** Not changed. Step 5 measures the cost of a label first, and a command that stops at its cost prints the command that goes on.
- **Finding 16 (note):** Not changed. Files are renamed into place, so an unreadable one is not expected, and the error names the file.
- **Finding 17 (note):** Not changed. The home of this Mac was checked and is in no git repo. The plan asks for the refusal.
- **Finding 18 (note):** Not changed. Five failures in a row stop the command.
- **Finding 19 (note):** Not changed. "Left out, with a reason" covers it, and the test cases name `no_closing_message`.
- **Finding 20 (note):** Not changed. As the finding says, nothing is lost: the day file stays.
- **Finding 21 (note):** Not changed. The counts were read on this Mac on 28 December. The architecture's count was taken a day earlier, over a range that began two days sooner.
- **Finding 22 (note):** Not changed. `~/.claude.json` was checked: it has no entry for the temporary directories of the hook's calls.
- **Finding 23 (pass):** Nothing to do.
- **Finding 24 (pass):** Nothing to do.
