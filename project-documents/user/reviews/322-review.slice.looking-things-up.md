---
docType: review
layer: project
reviewType: slice
slice: looking-things-up
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/322-slice.looking-things-up.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: a8ffae13015a6e1c34285f8b1144ccc1ce8640d8
reviewedBlob: d52d3d9c819ac4b3e2b66bbcc41de5fbe9b9b0df
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 60
injected:
  - key: input
    path: "project-documents/user/slices/322-slice.looking-things-up.md"
    chars: 41191
    sha256: e67e445e3c95cbad80afe6f758d0c662187d3ca565e5cfe62f97da6444667a7e
    whole: true
  - key: against
    path: "project-documents/user/architecture/320-arch.stand-in.md"
    chars: 37614
    sha256: 8c946ab5c08187d19c86619ad941d00067430b2e1c14c6ca3e159d8d8dca5940
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "project-documents/user/architecture/320-slices.stand-in.md"
  - "src/amoeba/operations/claude_call.py"
  - "src/amoeba/operations/stand_in_judge.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/operations/stand_in_reply.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/upstream/git_read.py"
  - "src/amoeba/operations/here.py"
  - "src/replay/run.py"
  - "tests/live/stand_in/test_replay_live.py"
  - "tests/operations/test_claude_call.py"
  - "tests/test_import_boundaries.py"
  - "src/replay/past_repo.py"
  - "src/amoeba/store/schema/027_cases.sql"
  - "src/amoeba/store/case_values.py"
  - "src/amoeba/operations/steps/models_cases.py"
  - "src/amoeba/cli/stand_in_case.py"
  - "tests/upstream/test_git_read.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "tests/user_configs.py"
  - "tests/replay_tool/test_run.py"
  - "src/amoeba/operations/origin.py"
  - "src/amoeba/upstream/context_forge/plan_read.py"
  - "src/amoeba/operations/stand_in_instructions.md"
searches:
  - "grep def call_claude|isolated|safe.mode|CHILD_ENV_VAR|STAND_IN_TIMEOUT|judge_turn_seconds|def ask_model|def judge_hand_off|class AskModel|AskModel\\b in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/**/look_ups/** in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/operations/{claude_call,stand_in_judge,stand_in,stand_in_reply,stand_in_instructions,here,case_models,stand_in_command}.* in /Users/manta/source/repos/manta/amoeba"
  - "grep isolated|safe_mode|safe-mode|--restricted|setting-sources|CHILD_ENV_VAR|STAND_IN_TIMEOUT in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def ask_model|def judge_hand_off|class AskModel|AskModel|class StandInError|def _decide|def settle_case in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def git_root|def gather_caller|def git_read|GIT_SUBCOMMANDS|def open_past_repo|def past_repo|refs/remotes|origin/HEAD|def main_branch|def default_branch|judge.cost|JUDGE_COST|max_cost|1\\.0\\b|--seconds|ask_model|partial\\(|run_claude|safe_mode in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/{replay,amoeba/upstream}/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep ask_model|isolated|call_claude|GIT_SUBCOMMANDS|RUNS_EXTERNAL_TOOLS|UPSTREAM_ALLOWED_TO_STEPS|DOOR_VERSION|stand_in_turn|_BASIS_WORDS|BasisKind in /Users/manta/source/repos/manta/amoeba"
  - "grep ask_model|isolated=|call_claude|GIT_SUBCOMMANDS|RUNS_EXTERNAL_TOOLS|UPSTREAM_ALLOWED_TO_STEPS|DOOR_VERSION *[:=]|_BASIS_WORDS in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/stand_in_turn.py,tests/live/stand_in/*.py,tests/cli/stand_in_support.py,tests/cli/test_stand_in_decides_nothing.py,tests/cli/test_stand_in_report_door.py,tests/hub/test_cases_across_machines.py,tests/operations/test_stand_in_judge.py,tests/operations/test_claude_call.py,tests/upstream/test_gi\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep def (read_slice_list|read_initiatives|list_runs|read_run_facts|open_past_repo|work_directory|reduce_origin|reduced|project_of|read_status)\\b|_ORIGIN_HEAD|_MAIN_BRANCHES|\"main\"|\"master\"|def _main|def main_branch|def default_branch in /Users/manta/source/repos/manta/amoeba/src"
  - "grep project_path|checkout|local_path|directory_of|machine_path in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep def (judge_input|open_case|conversation_of)\\b|cwd|repos|programs? of|members_of|program_members in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/judge_input.py"
  - "grep judge_model|judge_turn_seconds|stand_in_decides|judge_runtime|judge_max in /Users/manta/source/repos/manta/amoeba"
  - "list_files docs/{cli-contract,mcp-server,store-contract,config-contract,hub-setup}.md in /Users/manta/source/repos/manta/amoeba"
  - "grep AMOEBA_HOME|XDG_STATE_HOME|XDG_CONFIG_HOME|def state_home|def config_home|def default_home in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep class RunInfo|class RunResult|class LabelReply|prompts_hash|seconds:|model:|judge_cost|class Entry\\b in /Users/manta/source/repos/manta/amoeba/src/replay/records.py"
  - "grep def prompts_hash|instructions|def _|build_prompt|tool|hash in /Users/manta/source/repos/manta/amoeba/src/replay/prompts_hash.py"
  - "grep CaseTerms\\(|judge_model|judge_turn_seconds|stand_in_decides|ReachingStanding\\(|BasisKind\\.|based_on|RunInfo\\(|StandInError\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep JUDGE_COST|judge_cost|RunInfo\\(|RunResult\\(|StandInError|ask_model|partial|run\\.run|--seconds|prompts_hash|_BASIS|based_on in /Users/manta/source/repos/manta/amoeba/tests/replay_tool"
  - "grep from amoeba\\.cli|import amoeba\\.cli in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep ^\\s*\"?mcp|\\\"mcp|'mcp|mcp\\s*[>=<~] in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep review.*show|\"show\"|review_file|review show in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^def (list_sessions|list_standing|read_standing|list_said|read_said|list_releases|read_releases|activity|list_releases|read_activity|said_list|recent_said)\\w*\\(|OperationName\\.(LIST_SESSIONS|ACTIVITY|LIST_STANDING|SAID|LIST_SAID|RELEASES)|\"list sessions\"|\"activity\"|\"list standing\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep max_cost_usd|--max-budget|cost cap|cost limit in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_command.py"
  - "grep class ActivityKind|SAID\\s*=|RELEASE|STANDING\\s*=|SESSION\\s*=|CASE\\s*=|^    [A-Z_]+ = \"[a-z_]+\"$ in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class ActivityKind in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep stand_in|MODULE_FORBIDDEN = |\"amoeba\\.store|\"amoeba\\.upstream|\"amoeba\\.look_ups\" in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep missing (config )?keys|add_missing|CASE_KEYS|starter_values|def .*missing.*key|keys? (the|a) (older|old) config lacks in /Users/manta/source/repos/manta/amoeba"
  - "grep --reply|--ask|already_done|hang in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep def cf_argv|def list_slices_command|def list_initiatives_command|\"--json\"|\"-p\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/context_forge/target_read.py"
  - "grep \\$400|under \\$400|standing answer 7|benchmarks? under in /Users/manta/source/repos/manta/amoeba/project-documents"
  - "grep case|look_up|tool_use|mcp in /Users/manta/source/repos/manta/amoeba/src/replay/build.py"
sectionsInDocument: 40
sectionsCovered: 40
effort: xhigh
turns: 61
promptTokens: 5141400
cachedTokens: 4848253
cacheWriteTokens: 293087
completionTokens: 209729
durationSeconds: 867.9
costUsd: 0.941126
costBasis: provider
runId: run-20261228-p456-2fab848d
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: measurement
    summary: "Replay measure counts entries the parent says to leave out"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:299-303"
    conflictsWith: "project-documents/user/architecture/320-arch.stand-in.md"
  - id: F002
    severity: concern
    category: measurement
    summary: "The second sample run decides, after the wording is tuned on that sample"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:299-301"
    conflictsWith: "project-documents/user/architecture/320-arch.stand-in.md"
  - id: F003
    severity: concern
    category: measurement
    summary: "Grader-fault wrong orders are removed by an undefined, unrecorded reading"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:299"
  - id: F004
    severity: concern
    category: correctness
    summary: "`already_done` is accepted on any known citation, and the measure cannot count a wrong one"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:261"
  - id: F005
    severity: concern
    category: contract
    summary: "D7's four edits leave two existing instruction rules that `already_done` contradicts"
    location: "src/amoeba/operations/stand_in_instructions.md:16"
  - id: F006
    severity: concern
    category: integration
    summary: "No success-path carrier for look-ups between `ask_model` and `judge_hand_off`"
    location: "src/amoeba/operations/stand_in_reply.py:22"
  - id: F007
    severity: concern
    category: boundaries
    summary: "`STAND_IN_TIMEOUT` and the directory sweep have no placement the import rules allow"
    location: "src/amoeba/cli/stand_in_case.py:52"
  - id: F008
    severity: concern
    category: test-coverage
    summary: "An existing live test and an existing timeout assertion break, and the design does not name them"
    location: "tests/live/stand_in/test_replay_live.py:138"
  - id: F009
    severity: concern
    category: test-coverage
    summary: "Existing argv, config and schema pins fail on the new keys, flags and column, and the design does not name them"
    location: "tests/replay_tool/test_run.py:39"
  - id: F010
    severity: concern
    category: walkthrough
    summary: "Walkthrough step 3 expects the look-up lines in the wrong place"
    location: "src/amoeba/operations/stand_in.py:174"
  - id: F011
    severity: concern
    category: walkthrough
    summary: "Walkthrough step 6 needs a registry that does not answer, and no mechanism makes one"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:449"
  - id: F012
    severity: concern
    category: security
    summary: "\"Its first line is the fact\" is false for two look-ups, and the agent receives their text"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:282"
  - id: F013
    severity: concern
    category: failure-modes
    summary: "A failed record write is unhandled, so the case can miss a look-up the agent is told about"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:117"
  - id: F014
    severity: concern
    category: behaviour-change
    summary: "A new cost cap on the hook contradicts the parent's \"upgrade changes nothing\""
    location: "project-documents/user/slices/322-slice.looking-things-up.md:241"
  - id: F015
    severity: concern
    category: nfr
    summary: "The NFR for case reads is not restated with a target"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:385"
  - id: F016
    severity: concern
    category: isolation
    summary: "The judge starts in a directory under the user's home, and the design checks only that directory for CLAUDE.md"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:116"
  - id: F017
    severity: concern
    category: contract
    summary: "Working-tree reads reverse a decision that the code and its test still state"
    location: "src/amoeba/upstream/git_read.py:4"
  - id: F018
    severity: concern
    category: proportionality
    summary: "The record file, its directory and its sweep are the heaviest part of the mechanism, and a lighter source is not considered"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:124-126"
  - id: F019
    severity: note
    category: specification
    summary: "`ask_model`'s stated changes are partly wrong"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:139"
  - id: F020
    severity: note
    category: specification
    summary: "`already_done` has no value in the verdict types"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:257"
  - id: F021
    severity: note
    category: verification
    summary: "The \"no result\" claim differs from the existing stub"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:83"
  - id: F022
    severity: note
    category: measurement
    summary: "The prompts hash does not cover the server's instructions or tool descriptions"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:297"
  - id: F023
    severity: note
    category: limits
    summary: "Argument size is unbounded, so the storage figure depends on an unstated limit"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:272"
  - id: F024
    severity: note
    category: specification
    summary: "`UNTIL` has no stated clock"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:229"
  - id: F025
    severity: note
    category: failure-modes
    summary: "A killed hook loses its look-ups"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:124"
  - id: F026
    severity: note
    category: dependencies
    summary: "How the server reaches the hub is not stated"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:178"
  - id: F027
    severity: note
    category: dependencies
    summary: "Dependencies omit 380 and 384"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:72-73"
  - id: F028
    severity: note
    category: project-rules
    summary: "A missing `rests_on` number is dropped silently"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:276"
  - id: F029
    severity: note
    category: project-rules
    summary: "A member's name is used as a look-up argument"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:172"
  - id: F030
    severity: note
    category: security
    summary: "The denylist is case-sensitive"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:187"
  - id: F031
    severity: note
    category: test-coverage
    summary: "Parser fixtures must be captured real output"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:381"
  - id: F032
    severity: note
    category: project-rules
    summary: "The server's per-look-up catch needs to be named as the process boundary"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:308"
  - id: F033
    severity: note
    category: verification
    summary: "Interfaces Required claims cannot be re-checked in this session"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:78"
  - id: F034
    severity: note
    category: verification
    summary: "The budget and the whole-set cap rest on an authorization not read here"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:468"
  - id: F035
    severity: note
    category: proportionality
    summary: "`list_files` is outside what the parent lists for files"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:157"
  - id: F036
    severity: note
    category: proportionality
    summary: "The Special Considerations restate project and parent rules"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:542-544"
  - id: F037
    severity: note
    category: consistency
    summary: "The plan entry \"is changed\" already says what D7 asks for"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:263"
---

# Review: slice — slice 322

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Replay measure counts entries the parent says to leave out

The parent says an entry "that only such a look-up could settle is left out of the count and listed" (320-arch line 236). The 321 entry says the same (320-slices line 60), and the 321 baseline left out four entries that "needed facts from elsewhere" (320-slices line 317). The 322 entry says what only GitHub or a registry could settle "is not in the set" (320-slices line 92). D9 instead keeps those entries, reads them as unknown, counts them against the cap of 34 (line 299), and says the gain "is shown by the live fixture" (line 303). In replay a registry or GitHub answer is always unknown, so a fall in needless questions cannot appear, and the cap can fail on lack of access rather than on the judge. Fix: exclude and list such entries as the parent says, and recount the 34 baseline on the same entries from the stored baseline results.

### [CONCERN] The second sample run decides, after the wording is tuned on that sample

Line 301 lets the wording be "mended where the changed entries show a cause", then "the second run decides". The parent says a change "must not raise the number" (320-arch line 238), and it sets the wrong-order bar over three runs "because one run of a model proves little" (line 237). Here one count above 34 is excused, and a second run passes the change if it lands at 34 or below, after the instructions were edited against the same entries it is measured on. The measure then shows fit to the sample, not the change's effect. Fix: count the first run against the bar; if the wording changes, measure the changed wording on entries not used to edit it, or report the result as tuned on the sample.

### [CONCERN] Grader-fault wrong orders are removed by an undefined, unrecorded reading

"Each wrong order is read with `show`… and only such a one is not counted." "Such a one" (the grader's fault) has no test and no record. The parent defines a wrong order as an order that neither his words nor a rule authorized, "whatever the check called it", with a bar of none (320-arch line 237). An unrecorded reading decides the headline count. Fix: define the grader-fault test in D9 (for example, the grader's `orders` contradict the label's actions) and write each exclusion, with its reason, into the run's report.

### [CONCERN] `already_done` is accepted on any known citation, and the measure cannot count a wrong one

`judge_hand_off` takes `already_done` "when it cites at least one look-up of this judgement whose answer is known" (line 261). The plan says "when a look-up shows it" (320-slices line 84). Nothing checks that the cited look-up supports the claim: "0.9.0 is already released" passes if the judge cites `git_branches`. The agent is then told nothing is left, and the PM never sees the question. The decision orders nothing, so D9's wrong-order count cannot see it. Replay grades every non-`for_pm` verdict (`src/replay/run.py:161-169`), but D9 counts only orders and needless questions, so each false "done" makes the sample look better. Fix: require that the cited look-up's kind can show the claim (for a release, `published` or `git_tags`), and count `already_done` decisions against the label's facts in D9.

### [CONCERN] D7's four edits leave two existing instruction rules that `already_done` contradicts

Line 16 of the current instructions says a closing message that asks about a release "goes to them: never answer it". `already_done` answers exactly that. Line 45 says `settled` "always names work to do now", and that a decision that the agent does nothing is `for_pm`. D7 keeps "`settled` … names work to do now" (design line 257) but makes `already_done` a settled case whose text is that nothing is left to do. It does not say what the agent does with that block, and none of its four edits touches line 16 or line 45. Fix: name lines 16 and 45 in item 2, and state what the agent is told after an `already_done` block.

### [CONCERN] No success-path carrier for look-ups between `ask_model` and `judge_hand_off`

D6 gives look-ups to `StandInError` only (design line 247). On success, `judge_hand_off` must check that a cited look-up is known (line 261), `_decide` must store the look-ups (lines 272, 320-330), and replay must keep them (line 297). But `ModelReply` has only `judgement`, `cost_usd` and `seconds` (`stand_in_reply.py:22-29`), and `ask_model` returns it (`stand_in_judge.py:58-59`). The design never says `ModelReply` gains a field, or how the success path carries the look-ups. Fix: add `look_ups` to `ModelReply` (or a wrapper), and name the type `judge_hand_off` reads.

### [CONCERN] `STAND_IN_TIMEOUT` and the directory sweep have no placement the import rules allow

Design line 124 says the next judgement removes every directory older than `STAND_IN_TIMEOUT`. The constant is defined in `cli/stand_in_case.py:52`. The judgement is `ask_model` in `operations/stand_in_judge.py`, and `tests/test_import_boundaries.py:52` forbids `amoeba.operations` from importing `amoeba.cli`. The component table (design lines 100-102) puts the hook in `cli` but does not say which module sweeps. Line 119 has the hook remove the directory, and line 139 has `ask_model` write into it. Fix: say the hook sweeps and removes, move the constant to `operations/stand_in.py` beside `CHILD_ENV_VAR`, and state that replay's `work/` directories are not swept.

### [CONCERN] An existing live test and an existing timeout assertion break, and the design does not name them

`test_replay_live.py:123-138` calls `call_claude(..., isolated=True)`, which D1 removes (design line 137). Line 137 names `test_claude_call.py` but not this file. In `tests/operations/test_claude_call.py:112-121`, the `hangs` row matches `"the model call"`. D6 (design line 245) makes the timeout text "no reply in N seconds", which does not contain that phrase. Fix: list both files in D1 and D6.

### [CONCERN] Existing argv, config and schema pins fail on the new keys, flags and column, and the design does not name them

- `tests/replay_tool/test_run.py:39` and `tests/replay_tool/test_report.py:23` build `run` argv without `--judge-cost`, which design line 297 makes required for a new run. No replay test is named anywhere in the design.
- `tests/user_configs.py:41-47` (`CASE_KEYS`) and `:72-100` (a `UserConfig` built with every field). `tests/cli/test_init_command.py:116,137-151,170` depends on both. `tests/config/test_user_config.py:49-51` lists the same keys. The two new keys in D6 must join all of these.
- `tests/store/test_schema_holds_no_mirrored_state.py:23-98` requires a reason for each `(table, column)`, including `cases.*`. The new `cases.look_ups` fails the test until it has a reason and a row in `docs/store-contract.md`. Design line 336 names neither.
Fix: name each file in the section that makes its change.

### [CONCERN] Walkthrough step 3 expects the look-up lines in the wrong place

Design line 429 expects the block reason to "end with both look-ups' first lines and the case's number". `reason_for` puts the decision (with its quotes) first, then `REASON_SUFFIX`, then "This is case N" (`stand_in.py:174-180`). `case_named` reads "This is case" directly after the suffix (`stand_in.py:183-187`), so the quotes must sit before the suffix, which D8 ("after the decision's text", line 282) already implies. The step cannot pass as written. Fix: correct the expectation to say the quotes come between the decision and the suffix, and the case number is last.

### [CONCERN] Walkthrough step 6 needs a registry that does not answer, and no mechanism makes one

Line 449 expects "a registry that does not answer" to leave the release to the PM. Line 217 makes the registry addresses two constants in `upstream/registry_read.py`, and no mechanism is stated for pointing them elsewhere in a live test. Fix: take the base address as a parameter with the constant as its default, so the live test can point it at a refusing local port, and say so at line 217.

### [CONCERN] "Its first line is the fact" is false for two look-ups, and the agent receives their text

Line 282 says each look-up "is written so that its first line is the fact", and D8 gives the agent each look-up's first line, up to 200 characters. D2 (lines 155-156) says `read_file` answers with "the text from there" and `search_files` with "the lines that hold the text". Their first line is repository file text, which whoever can write to the repo controls, and it goes into the block the agent reads as instructions. Line 256 treats file text as data for the judge, but nothing does so for the agent. Fix: give the agent the look-up's name, its arguments and a fact the code writes (a count, found or not found), and not file text.

### [CONCERN] A failed record write is unhandled, so the case can miss a look-up the agent is told about

Step 4 writes the "asked" line, asks, writes the answer, and answers the model. No rule covers a write that fails (disk full, permission, or a directory removed by another sweep). The model can then cite a number whose line is missing. Line 276 makes an uncited number "add nothing", so the case silently lacks a look-up that informed the decision. Fix: if a write fails, the server answers the model "unknown: the record could not be written", and a judgement whose first line is missing fails as "the look-ups did not start" (line 143). Add one line to Test Cases.

### [CONCERN] A new cost cap on the hook contradicts the parent's "upgrade changes nothing"

The parent says the starter values "are what the hook uses today, so an upgrade changes nothing by itself" (320-arch line 117). The hook passes no cost cap today: `stand_in_command.py:180` calls `judge_hand_off` with `ask_model`, whose `max_cost_usd` defaults to `None` (`stand_in_judge.py:36`). D6 adds 0.5, and a judgement that reaches it becomes "not judged" (line 245). Look-ups add cost per judgement, and the design gives no estimate for a judgement with up to 20 of them. The baseline is $0.095 per judgement without them (320-slices line 312). The cap can fire in normal use. Fix: say the cap is new, estimate its cost with look-ups from the sample, and have the replay report how many judgements reached it.

### [CONCERN] The NFR for case reads is not restated with a target

The parent says "Every call a session makes must stay cheap on the hub… Reads of cases use an index from the start, and the load test covers them" (320-arch line 288). Design line 385 says `decisions` and `activity` "stay within their limits", and no limit is named. The slice touches the case store and its reads (lines 274, 332). Fix: restate the target (for example, the reads use the existing `cases_*` indexes, checked with a query plan, and the load test has a latency bound), and state that the `look_ups` column is not read by them.

### [CONCERN] The judge starts in a directory under the user's home, and the design checks only that directory for CLAUDE.md

Line 116 starts Claude Code in `<state home>/look-ups/<random name>`. The state home is `~/.local/state/amoeba` (`config/home.py:140-141`), under the user's home. Today's judge runs in an empty temp directory (`stand_in_judge.py:44-48`). Line 80 says no CLAUDE.md "of its directory" has an effect. Claude Code, as I understand it, loads CLAUDE.md from the working directory and its parents (not verified here), so a user's home CLAUDE.md can reach the judge, beyond the rules the prompt already carries. The parent says the judge is "started where the checkout is" (320-arch line 117), and the design does not say why it is not. Fix: keep the call's working directory empty and outside any user tree, pass the sources and config by absolute path, and state the reason; or add a live test that a CLAUDE.md in a parent directory is not read.

### [CONCERN] Working-tree reads reverse a decision that the code and its test still state

The docstring says Amoeba reads "objects at a pinned commit (never the working tree)" and that the allowlist is "four read commands" (lines 4-8). `tests/upstream/test_git_read.py:116-120` pins that as slice 143 D2. D3 (design lines 189-198) adds `ls-files`, `grep` and `status`, which read the working tree, and does not say it supersedes 143 D2. Fix: say so in D3, and change the docstring, the test's comment and its name.

### [CONCERN] The record file, its directory and its sweep are the heaviest part of the mechanism, and a lighter source is not considered

The record has two line kinds, a join by number, a sort, a 0700 directory, an age-based sweep and a kill rule. The design does not say why the call's own output cannot carry the look-ups. `call_claude` already reads stdout from `subprocess.run` (`claude_call.py:77-88`), and Python attaches partial output to `TimeoutExpired` on a timeout. If Claude Code's output format records each tool call and result by id (not verified here), the look-ups could come from that output, and the record file, its sweep and its failure lines would go. The cost is a change of `--output-format`, which `read_result` (`stand_in_reply.py:84-100`) would also need. Fix: test that first and state the result in D1; if the output lacks the ids, say why the record file is needed.

### [NOTE] `ask_model`'s stated changes are partly wrong

`max_cost_usd` already exists as an optional keyword (`stand_in_judge.py:36`) and `cwd` is optional, so "gains three required keyword arguments" is true only of `directory` and `sources`. `src/replay/run.py:145` passes `cwd=empty` today and needs the same change as the hook.

### [NOTE] `already_done` has no value in the verdict types

`Verdict` (`stand_in.py:136-139`) and `CaseVerdict` (`models_cases.py:148-154`) have no `already_done`, and `read_verdict` raises on an unknown value. Say where `already_done` is read and mapped to `settled`; D7 implies `judge_hand_off`.

### [NOTE] The "no result" claim differs from the existing stub

Interfaces Required says the cost-limit object has "no `result`". The 321 stub prints a `result` alongside `error_max_budget_usd` (`tests/operations/test_claude_call.py:99`). `_Cost` reads only the cost, so either shape works, but the design should record which one the live check saw.

### [NOTE] The prompts hash does not cover the server's instructions or tool descriptions

D9 says the hash covers "the list of look-ups with their descriptions." The server's `instructions` (line 141) are sent at MCP initialize, not in the prompt, and `prompts_hash` covers only the judge and grader prompts (`src/replay/prompts_hash.py:88-96`). A changed `instructions` string would not stop a run from continuing. Fix: include the instructions text and the tool descriptions in the hash.

### [NOTE] Argument size is unbounded, so the storage figure depends on an unstated limit

Line 272 says a case holds "at most about 40 KB" (20 answers of 2,000 characters). The `arguments` the judge sends are stored whole, and D5 (lines 226-229) does not bound them. Fix: bound arguments in the server (for example 500 characters, refused as "argument too long", which still counts as a look-up) and add a Test Cases line.

### [NOTE] `UNTIL` has no stated clock

Line 229 passes the server `UNTIL`, but does not say whether it is an absolute time or seconds from the server's start. The server starts after Claude Code does, so a relative value would leave Claude Code's start-up outside the count. Say the clock is absolute (epoch seconds, set by `ask_model`).

### [NOTE] A killed hook loses its look-ups

If the hook is killed after the call answered, the record lines are swept with the directory and never reach the case, which the hub then marks not judged with no look-ups. Test Cases line 492 covers a killed call, not a killed hook. Say so in Special Considerations (line 542), so that "the look-ups are part of their case" is not read as absolute.

### [NOTE] How the server reaches the hub is not stated

D2 has `amoeba_record` call the operations `list sessions` and `activity` (`operations/list_sessions.py:71`, `operations/activity.py:60`) from the server process. The server is started as `python -m amoeba.look_ups SOURCES RECORD UNTIL`, so the hub address, machine identity and config it needs are a hidden dependency. Name how it gets them (the hook's client path) and that it runs no step.

### [NOTE] Dependencies omit 380 and 384

Line 366 says the slice consumes 384's `activity` and 380's `list sessions`, but Prerequisites lists only 320 and 321. Both are in the code (`ActivityKind` is documented as "384 D1", `store/vocabulary.py:205`). Add them.

### [NOTE] A missing `rests_on` number is dropped silently

A number that was not asked "adds nothing" (line 276), and Test Cases line 489 keeps the decision. The project rule says "Never use silent fallback values". Record the drop on the case (for example, as cited but absent) rather than only ignoring it.

### [NOTE] A member's name is used as a look-up argument

`repo` is "chosen from a closed list of names", and the replay match "its name and arguments are the same" (line 293) keys on the member's name, which the PM can change. The project rule against user-facing labels as logical keys applies. Key on the member's id and show the name.

### [NOTE] The denylist is case-sensitive

The PM works on a case-insensitive disk, so a tracked `.ENV` or `CREDENTIALS.JSON` is the same file as a listed name, but it is not matched. Match names case-insensitively and add one Test Cases line.

### [NOTE] Parser fixtures must be captured real output

The project's parsing rule requires a parser's fixture to be the format it reads in production. Line 381 says "a fixture `gh`, `cf`, `sq` or registry" and does not say the fixture is captured output. For `sq review show --json`, `gh`'s JSON and the PyPI and npm replies, say the fixtures are captured from the real tools, and record the versions.

### [NOTE] The server's per-look-up catch needs to be named as the process boundary

The project's exception rule asks for a re-raise with `logger.exception`, or a documented process-boundary handler. Line 308 logs type and place to stderr and answers unknown. That fits only if the server's per-call dispatch is named as the process boundary. Say so.

### [NOTE] Interfaces Required claims cannot be re-checked in this session

This session could not run commands, so the Claude Code 2.1.357 flags, `sq review show --json`, and the `git` behaviour in Interfaces Required (lines 78-87) are unverified here. `cf list slices N --json -p ID` matches `target_read.py:66-73` and `cf_argv`. Re-run the cited checks before the task breakdown.

### [NOTE] The budget and the whole-set cap rest on an authorization not read here

Line 468 says the limits total $370 "within the PM's standing answer 7." The 321 slice cites that answer as read with `amoeba list standing` (`321-slice.replay.md:431`). Standing answers live on the hub, so I could not confirm it. The whole-set cap of $250 also has no stated behaviour when reached. `replay/commands.py:158-162` prints the `--continue` command at that point, and step 8 should name it.

### [NOTE] `list_files` is outside what the parent lists for files

The parent lists "file reading and search" (320-arch line 121). `list_files` is a third file look-up, and `read_file` and `search_files` cover what it does. Under the Amoeba design rules, delete it from the design unless a use is named.

### [NOTE] The Special Considerations restate project and parent rules

Lines 542-544 restate the private-text rule (320-arch line 130), the SQL rule (the project's design rules) and the release order (320-arch line 289). Keep only what adds a fact about this slice.

### [NOTE] The plan entry "is changed" already says what D7 asks for

Line 263 says the plan's entry "is changed to say so." Plan 322 already says the judge "may say that something is already done, when a look-up shows it. That orders no action" (320-slices line 84). Replace the instruction with a check that the entry matches.

### Run Digest

- Response length: 36498 chars
- Response is newline-free: no
- Tool calls made: 60
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 61
- Tokens — prompt / cached / cache write / completion / reasoning: 5141400 / 4848253 / 293087 / 209729 / not computed
- Duration: 867.9 s
- Cost: $0.94 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 37
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 37
- Finding-shaped matches — surviving validation: 37

## Resolution

1. Not true of the design: 321's label already leaves such entries out (`needs_other_facts`), and the baseline did the same, so 34 needs no recount. D9 now says so.
2. Changed: a second sample run no longer decides. The whole-set run does, on the entries outside the sample (D9).
3. Changed: the grader's fault is defined by two cases, and each one is recorded in the plan's notes by its entry's id (D9).
4. Changed: the judge names what is done from a closed list, and only certain look-ups can show each (D7). D9 lists `already_done` apart and allows none that does not agree with the label.
5. Changed: D7 names the two rules that get `already_done` as their exception, and says what the agent does after it.
6. Changed: `ModelReply` gains `look_ups` (D1).
7. Changed: the directory and its sweep are gone, so `STAND_IN_TIMEOUT` stays where it is.
8. Changed: `test_replay_live.py` is named. The time limit's text keeps the words "the model call", so the existing assertion holds.
9. Changed: a table under Technical Requirements names each test that changes.
10. Changed: walkthrough step 3 has the right order.
11. Changed: the registries' addresses are in the look-ups' sources, so a test can name a port that never answers (D4).
12. Changed: each answer has a `fact` that code writes and that holds no text of others. The agent is given only that (D2, D8).
13. Changed: nothing is recorded by the server any more, so there is no such write to fail.
14. Changed: D6 and the architecture say that the cost limit is new. The report says how many judgements reached it, and the starter is raised if one of the sample did.
15. Changed: the load test's limits are stated, the indexes are named, and the two lists do not read `look_ups`.
16. Tested on 20261228: a `CLAUDE.md` in the directory above did not reach the model. The call also runs in the system's temporary directory again, as today.
17. Changed: D3 says that it ends 143's rule and what keeps it, and that the docstring and the test change.
18. Changed: tested, and Claude Code's `stream-json` output has every look-up with its id, also for a call that was killed. The record file, its directory and its sweep are removed (D1).
19. Changed: D1 now says that `max_cost_usd` exists and becomes required, and that `cwd` stays.
20. Covered by the change for 4: D7 says where the verdict is read and that it goes on as a settled case.
21. Rejected: the design has what the real program printed, seen again on 20261228. The stub is only a stub.
22. Deferred to the task breakdown: the hash should cover the server's `instructions` too.
23. Changed: the figure now speaks of the answers alone. No bound on arguments is added.
24. Changed: the time is in the sources, in seconds since 1970 (D5).
25. Rejected: a killed hook sends nothing to the hub, look-ups included, which is 320's behavior.
26. Rejected: `amoeba_record` calls the operations as the MCP server does, which D2 says.
27. Rejected: both are named under Consumes from Other Slices, and both are long merged.
28. Rejected: the look-ups made are all on the case, so what is missing can be seen there.
29. Rejected: names are how the judge tells the repos apart, and a renamed member's old answer in the replay is only unknown.
30. Deferred to the task breakdown: match the names in any case.
31. Deferred to the task breakdown: a project rule already asks for recorded output as fixtures.
32. Deferred to the task breakdown: the server's dispatch is the process boundary.
33. Done in part: the Claude Code claims were run again on 20261228. The others were run the same day and not repeated.
34. Rejected: the standing answer was read for 321, and a run that reaches its limit prints the command that goes on.
35. Rejected: it has a use that the other two do not cover, which is finding a design or task file by its name.
36. Changed: the points on SQL and on releasing are removed.
37. Changed: D7 now says that the plan's entry says so.
