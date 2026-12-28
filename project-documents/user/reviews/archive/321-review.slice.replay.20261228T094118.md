---
docType: review
layer: project
reviewType: slice
slice: replay
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/321-slice.replay.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: 076be7a5c8c983f5b75b88bc47e667a7b09e56be
reviewedBlob: 374420abf122012819846bb8719be5983cbeaaf2
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/321-slice.replay.md"
    chars: 27943
    sha256: 5d3226b554d82e046bcff94b834f104acfd5cb5ab5a355e74ff2b1a4e610c979
    whole: true
  - key: against
    path: "project-documents/user/architecture/320-arch.stand-in.md"
    chars: 37322
    sha256: f1092cafa9ce00d24c9a38ce1c1d5b05b0d244615637e31577e839b9b51c3dbf
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "project-documents/user/architecture/320-slices.stand-in.md"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/cli/stand_in_rules.py"
  - "src/amoeba/cli/stand_in_said.py"
  - "src/amoeba/cli/stand_in_input.py"
  - "src/amoeba/operations/stand_in.py"
  - "tests/test_import_boundaries.py"
  - "pyproject.toml"
  - "src/amoeba/config/home.py"
  - "scripts/update_live.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/cli/stand_in_case.py"
  - "src/amoeba/cli/registration_arguments.py"
  - "docs/store-contract.md"
  - "src/amoeba/cli/registration_activity.py"
  - "src/amoeba/operations/steps/cases.py"
  - "src/amoeba/cli/day_log.py"
  - "docs/hub-setup.md"
  - "README.md"
searches:
  - "grep def (ask_model|_prompt|_decide|gather_rules|turn_decisions|prune|installed_state_home)\\b|OLD_STAND_IN_LOG_DIR_NAME|AMOEBA_STAND_IN_CHILD|AMOEBA_HOME in /Users/manta/source/repos/manta/amoeba"
  - "list_files {src/amoeba/operations/judge_input.py,src/amoeba/operations/guarded_actions.py,src/amoeba/cli/stand_in_judge.py,src/amoeba/cli/claude_call.py,src/replay/**/*,tests/replay/**/*,tests/test_import_boundaries.py,tests/scripts/__init__.py,scripts/update_live.py,docs/store-contract.md,README.md,src/amoeba\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep def |^[A-Z_]+ *=|OLD_STAND_IN|said|2000|claude|AMOEBA_STAND_IN_CHILD in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_command.py"
  - "grep OLD_STAND_IN_LOG_DIR_NAME|AMOEBA_STAND_IN_CHILD|def installed_state_home|def gather_rules|def turn_decisions|def ask_model|stand_in_instructions|judge_turn_seconds|judge_model|claude -p|\"-p\" in /Users/manta/source/repos/manta/amoeba"
  - "grep ^def |^class |^[A-Z_]+: Final|^[A-Z_]+ = |said|2000|\\[:\\d+\\]|MAX_|max_chars in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files **/{stand_in_instructions.md,*instructions*.md,claude_call.py,stand_in_judge.py,judge_input.py,guarded_actions.py} in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def (installed_state_home|claude_home|user_home|state_home|config_home)\\b|AMOEBA_HOME|CLAUDE_CONFIG_DIR|\\.claude|environ in /Users/manta/source/repos/manta/amoeba"
  - "grep STAND_IN_LOG|stand-in\"|\"logs\"|LOG_DIR|day log|\\.jsonl|projects\"|def record_day|def _log_path|def prune in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \"standing\"|\"list standing\"|kind.*case|\"activity\"|def register_(list|activity)|add_argument\\(\\s*\"-j\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "list_files * in /Users/manta/.local/state/amoeba"
  - "grep OLD_STAND_IN|\"stand-in\"|stand_in_log|STAND_IN_LOG|prune.*stand|kind.*\"case\"|\"case\" in /Users/manta/source/repos/manta/amoeba"
  - "grep ask_model|gather_rules|gather_memory|_prompt\\b|_decide|stand_in_command\\.|stand_in_rules|CHILD_ENV_VAR|AMOEBA_STAND_IN_CHILD in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep withdrawn|revoked|removed_at|lifted|retired|CREATE TABLE.*standing|CREATE TABLE.*said|CREATE TABLE.*case|given_at|def list_standing|def standing in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep ask_model in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep include_withdrawn|withdrawn|\"standing\"|kind.*choices|choices=|--all|--withdrawn in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep withdrawn_at|\"withdrawn\"|reach|given_at in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep stand-in/|logs/stand-in|stand-in log|day log|2,000|2000 char|first 2000|truncat in /Users/manta/source/repos/manta/amoeba"
  - "grep Checks|pytest|pyright|ruff|replay|##  in /Users/manta/source/repos/manta/amoeba/README.md"
  - "grep def tool_command|def installed_amoeba|which\\(|shutil\\.which|\\.venv|\"amoeba\"|--version in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep under \\$400|\\$400|standing answer 7|answer 7|^7\\.|### 7|\\*\\*7\\. in /Users/manta/source/repos/manta/amoeba/project-documents"
  - "grep def gather_caller|def is_dev_build|def _override_home in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\$400|400 without|without asking in /Users/manta/source/repos/manta/amoeba"
  - "grep \\$400|400 without in /Users/manta/source/repos/manta/amoeba"
  - "grep backups|stand-in-logs|installed-version in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep backup_sets\\(\\)|newest_backup\\(\\) in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep def day_name|strftime|astimezone|UTC|localtime|now\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/day_log.py"
  - "grep prune|after_days|case_keep_days|case_open_days|keep_days in /Users/manta/source/repos/manta/amoeba/docs/config-contract.md"
  - "grep judge_model|judge_turn_seconds|prune in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep CaseTerms\\(|def .*terms|standing_reaching|said_records|list_said|model=|seconds= in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep case:|\"case:\"|case:N|activity_case in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep PAGE|LIMIT|_MAX|limit|before in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "list_files {tests/__init__.py,tests/cli/__init__.py,tests/scripts/__init__.py,tests/conftest.py,tests/operations/__init__.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep sys\\.path|pythonpath|import-mode|rootdir|importmode in /Users/manta/source/repos/manta/amoeba"
  - "grep OLD_STAND_IN_LOG_DIR_NAME|installed_state_home|judge_turn_seconds|judge_model|AMOEBA_STAND_IN_CHILD|def ask_model|def gather_rules|def turn_decisions|def _decide|def _prompt in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/cli/stand_in* in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/test_import_boundaries.py,tests/replay/**,tests/scripts/**,tests/cli/**,tests/__init__.py,tests/live/**,scripts/update_live.py,docs/store-contract.md,README.md,pyproject.toml} in /Users/manta/source/repos/manta/amoeba"
  - "grep \"-p\",|\"--print\"|subprocess\\.(run|Popen)\\(\\s*\\[?\\s*\"claude\"|\\[\"claude\"|claude_home\\(\\)|\"claude\", in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ask_model|stand_in_command\\.|gather_rules|_prompt\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files {tests/__init__.py,tests/conftest.py,tests/replay/**,src/replay/**,src/amoeba/operations/guarded_actions.py,src/amoeba/operations/judge_input.py,src/amoeba/cli/claude_call.py,src/amoeba/cli/stand_in_judge.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep OLD_STAND_IN_LOG_DIR_NAME|\"stand-in\"|stand-in/|prune_after_days in /Users/manta/source/repos/manta/amoeba"
  - "grep stand-in|stand_in|Checks|old logs|replay in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep ^## |Checks in /Users/manta/source/repos/manta/amoeba"
  - "grep projects|glob\\(|rmtree|unlink in /Users/manta/source/repos/manta/amoeba/tests/live"
  - "grep stand_in_command\\.ask_model|ask_model\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \"--kind\"|\"-j\"|\"--json\"|add_argument\\(\"standing\"|\"standing\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep def standing_reaching|def get_standing|withdrawn|withdraw|retired|ended_at|removed_at|def standing_list|def list_standing in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep class ActivityKind|CASE\\s*=|case = |\"case\" in /Users/manta/source/repos/manta/amoeba/src"
  - "grep backups|stand-in-logs in /Users/manta/source/repos/manta/amoeba"
  - "grep ^#+ |Checks in /Users/manta/source/repos/manta/amoeba/README.md"
  - "grep day log|day file|stand-in/ in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/320-slice.cases.md"
  - "grep def standing_reaching|reach in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/standing.py"
  - "grep backups|def _prune_backups|rmtree|kept|BACKUP in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep stand_in_rules|gather_rules\\(|gather_memory\\( in /Users/manta/source/repos/manta/amoeba/tests"
turns: 92
promptTokens: 6573443
cachedTokens: 6060292
cacheWriteTokens: 513073
completionTokens: 346257
durationSeconds: 1531.4
costUsd: 1.390236
runId: run-20261228-p456-75a0f271
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: operator-walkthrough
    summary: "Walkthrough step 4 puts the log copy where the updater reads restore points"
    location: "project-documents/user/slices/321-slice.replay.md:366"
  - id: F002
    severity: concern
    category: boundaries
    summary: "An existing test-suite rule is wrongly cited as enforcing the import boundary"
    location: "project-documents/user/slices/321-slice.replay.md:142"
  - id: F003
    severity: concern
    category: operator-walkthrough
    summary: "Step 3's fixture transcripts cannot be reached by `build`"
    location: "project-documents/user/slices/321-slice.replay.md:355-362"
  - id: F004
    severity: concern
    category: tests
    summary: "Test directory `tests/replay` shadows the package `replay`"
    location: "project-documents/user/slices/321-slice.replay.md:355"
  - id: F005
    severity: concern
    category: alignment
    summary: "Rebuilt prompts cannot equal the hook's prompts, as the success criterion requires"
    location: "project-documents/user/slices/321-slice.replay.md:317"
  - id: F006
    severity: concern
    category: tests
    summary: "The live test imports the functions this slice moves"
    location: "tests/live/stand_in/test_stand_in_live.py:25-26"
  - id: F007
    severity: concern
    category: sequence
    summary: "Once the exception goes, `prune` deletes unbuilt day logs on its next sweep"
    location: "project-documents/user/slices/321-slice.replay.md:271"
  - id: F008
    severity: concern
    category: sequence
    summary: "An interrupted `build` or `label` can leave a truncated file that is never repaired"
    location: "project-documents/user/slices/321-slice.replay.md:124"
  - id: F009
    severity: concern
    category: scope
    summary: "`label --again` goes beyond the architecture's \"labels each entry once\", and its agreement case is undefined"
    location: "project-documents/user/slices/321-slice.replay.md:226"
    conflictsWith: "project-documents/user/architecture/320-arch.stand-in.md"
  - id: F010
    severity: concern
    category: under-specification
    summary: "Two usable runs that disagree, with a third run failed, have no defined outcome"
    location: "project-documents/user/slices/321-slice.replay.md:255"
  - id: F011
    severity: concern
    category: proportionality
    summary: "The proportionality of the design: cut or lighten these pieces"
    location: "project-documents/user/slices/321-slice.replay.md:116"
  - id: F012
    severity: fail
    category: integration
    summary: "`build` reads the dev build's stores, not the installed program's"
    location: "project-documents/user/slices/321-slice.replay.md:79"
  - id: F013
    severity: concern
    category: cost
    summary: "The labelling cap in step 5 cannot print the sample"
    location: "project-documents/user/slices/321-slice.replay.md:370-372"
  - id: F014
    severity: concern
    category: cost
    summary: "The cost caps are soft, so the total can pass the authority the design cites"
    location: "project-documents/user/slices/321-slice.replay.md:239"
  - id: F015
    severity: concern
    category: operator-walkthrough
    summary: "The refusal walks every parent and offers no way past it"
    location: "project-documents/user/slices/321-slice.replay.md:151"
  - id: F016
    severity: concern
    category: existing-code
    summary: "The standing-answer snapshot is built on a default view that hides withdrawn rows"
    location: "project-documents/user/slices/321-slice.replay.md:172"
  - id: F017
    severity: concern
    category: integration
    summary: "`build` reads one page of cases"
    location: "project-documents/user/slices/321-slice.replay.md:102"
  - id: F018
    severity: concern
    category: under-specification
    summary: "Nothing says which member a log-only hand-off belongs to"
    location: "project-documents/user/slices/321-slice.replay.md:166"
  - id: F019
    severity: concern
    category: under-specification
    summary: "D3's prompt sources differ from what the hook reads"
    location: "project-documents/user/slices/321-slice.replay.md:163-165"
  - id: F020
    severity: concern
    category: under-specification
    summary: "A log line is not matched to its transcript message by any stated key"
    location: "project-documents/user/slices/321-slice.replay.md:102"
  - id: F021
    severity: concern
    category: architecture
    summary: "The judge's input assembly stays in the hook and is re-implemented in the replay"
    location: "project-documents/user/slices/321-slice.replay.md:293"
  - id: F022
    severity: concern
    category: existing-code
    summary: "An existing test pins the old-log exception that D10 removes"
    location: "tests/operations/test_prune.py:296"
  - id: F023
    severity: concern
    category: scope
    summary: "Removing the day logs before cases hold the same departs from the architecture"
    location: "project-documents/user/slices/321-slice.replay.md:269"
    conflictsWith: "project-documents/user/architecture/320-arch.stand-in.md"
  - id: F024
    severity: concern
    category: data-loss
    summary: "Removing a day file drops the only copy of a hand-off with no transcript"
    location: "project-documents/user/slices/321-slice.replay.md:393"
  - id: F025
    severity: concern
    category: sequence
    summary: "The set grows only when someone runs `build`, and transcripts expire"
    location: "project-documents/user/slices/321-slice.replay.md:416"
  - id: F026
    severity: concern
    category: tests
    summary: "No test for the refusal, which the slice plan requires"
    location: "project-documents/user/slices/321-slice.replay.md:389-409"
  - id: F027
    severity: concern
    category: error-handling
    summary: "`past_repo` has no failure handling for git itself"
    location: "project-documents/user/slices/321-slice.replay.md:181"
  - id: F028
    severity: concern
    category: integration
    summary: "Look-ups for other facts have no replay behaviour for the judge (322)"
    location: "project-documents/user/slices/321-slice.replay.md:301"
  - id: F029
    severity: concern
    category: docs
    summary: "The store-contract doc would be false after this slice"
    location: "project-documents/user/slices/321-slice.replay.md:328"
  - id: F030
    severity: concern
    category: no-deferral
    summary: "Entry format is deferred to later slices, with no version field"
    location: "project-documents/user/slices/321-slice.replay.md:436"
  - id: F031
    severity: concern
    category: layering
    summary: "The judge would live in `cli/`, which blocks the parent's other entry points"
    location: "project-documents/user/slices/321-slice.replay.md:90"
  - id: F032
    severity: concern
    category: integration
    summary: "What `judge_hand_off` returns, and what \"delivered\" means, are undefined"
    location: "project-documents/user/slices/321-slice.replay.md:104"
  - id: F033
    severity: concern
    category: error-handling
    summary: "Failed reads of the installed program have no handling, and missing standing answers would pass silently"
    location: "project-documents/user/slices/321-slice.replay.md:166"
  - id: F034
    severity: concern
    category: security
    summary: "The label model's read of the past repo alone is not established"
    location: "project-documents/user/slices/321-slice.replay.md:441"
  - id: F035
    severity: concern
    category: measurement
    summary: "The wrong-order measure ignores project rules that authorize an action"
    location: "project-documents/user/slices/321-slice.replay.md:216"
  - id: F036
    severity: concern
    category: state
    summary: "A day file whose line never matches a transcript never leaves"
    location: "project-documents/user/slices/321-slice.replay.md:269"
  - id: F037
    severity: concern
    category: state
    summary: "A usable entry can lose its past repo with no defined transition"
    location: "project-documents/user/slices/321-slice.replay.md:185"
  - id: F038
    severity: concern
    category: integration
    summary: "`run` and `label` take `judge_model` and `judge_turn_seconds` from the starter file, not from effective config"
    location: "project-documents/user/slices/321-slice.replay.md:231"
  - id: F039
    severity: concern
    category: state
    summary: "`claude -p` calls run in the system temp directory, so the cleanup rule misses them"
    location: "project-documents/user/slices/321-slice.replay.md:442"
  - id: F040
    severity: concern
    category: docs
    summary: "`docs/hub-setup.md` describes the day logs this slice removes, and the design does not update it"
    location: "project-documents/user/slices/321-slice.replay.md:328"
  - id: F041
    severity: concern
    category: nfr
    summary: "The NFR for turn holding and per-judgement cost is not restated"
    location: "project-documents/user/slices/321-slice.replay.md:53"
  - id: F042
    severity: concern
    category: doc-consistency
    summary: "The Test Cases name one situation two ways"
    location: "project-documents/user/slices/321-slice.replay.md:130"
  - id: F043
    severity: note
    category: under-specification
    summary: "`ask_model`'s new home is named two ways, and the label/grade argv is not given"
    location: "project-documents/user/slices/321-slice.replay.md:90"
  - id: F044
    severity: note
    category: under-specification
    summary: "\"Delivered\" is not defined for this slice"
    location: "project-documents/user/slices/321-slice.replay.md:233"
  - id: F045
    severity: note
    category: under-specification
    summary: "Two names for the same reason"
    location: "project-documents/user/slices/321-slice.replay.md:130"
  - id: F046
    severity: note
    category: alignment
    summary: "The baseline's model comes from the starter config, not the hook's effective config"
    location: "project-documents/user/slices/321-slice.replay.md:231"
  - id: F047
    severity: note
    category: consistency
    summary: "Technical Scope puts past repos in a temporary directory; D4 puts them in the state home"
    location: "project-documents/user/slices/321-slice.replay.md:51"
  - id: F048
    severity: note
    category: operator-walkthrough
    summary: "Walkthrough step 7 gives a file name, not its path"
    location: "project-documents/user/slices/321-slice.replay.md:385"
  - id: F049
    severity: note
    category: clarity
    summary: "The sample rules use \"group\" and \"half\" for two different splits, and the hash is unnamed"
    location: "project-documents/user/slices/321-slice.replay.md:264"
  - id: F050
    severity: note
    category: unverified
    summary: "Several facts the design relies on are unverified from here"
    location: "project-documents/user/slices/321-slice.replay.md:73"
  - id: F051
    severity: note
    category: edge-case
    summary: "Edge cases that are not in Test Cases"
    location: "project-documents/user/slices/321-slice.replay.md:407"
  - id: F052
    severity: note
    category: safety
    summary: "Cleanup deletes Claude Code folders by name prefix, outside the state directory"
    location: "project-documents/user/slices/321-slice.replay.md:442"
  - id: F053
    severity: pass
    category: alignment
    summary: "The guarded list matches the architecture's table"
    location: "project-documents/user/slices/321-slice.replay.md:194-203"
  - id: F054
    severity: pass
    category: existing-code
    summary: "`installed_state_home()` honours `AMOEBA_HOME`, and `update_live.py` uses it"
    location: "project-documents/user/slices/321-slice.replay.md:149"
  - id: F055
    severity: note
    category: measurement
    summary: "`rests_on` omits \"past case\" and \"look-up\", which the parent lists"
    location: "project-documents/user/slices/321-slice.replay.md:214"
  - id: F056
    severity: note
    category: walkthrough
    summary: "`--baseline` when a baseline already exists is unspecified"
    location: "project-documents/user/slices/321-slice.replay.md:283"
  - id: F057
    severity: note
    category: walkthrough
    summary: "A home directory under git makes every command refuse, with no way through"
    location: "project-documents/user/slices/321-slice.replay.md:151"
  - id: F058
    severity: note
    category: naming
    summary: "`gather_rules` has a second definition with the same name"
    location: "project-documents/user/slices/321-slice.replay.md:168"
  - id: F059
    severity: note
    category: failure-modes
    summary: "The grader's time and cost limits are not stated"
    location: "project-documents/user/slices/321-slice.replay.md:233"
  - id: F060
    severity: note
    category: integration
    summary: "New cases do not replay exactly, against the parent's wording"
    location: "project-documents/user/slices/321-slice.replay.md:155"
    conflictsWith: "project-documents/user/architecture/320-arch.stand-in.md"
  - id: F061
    severity: pass
    category: alignment
    summary: "The guarded list matches the parent's table"
    location: "project-documents/user/slices/321-slice.replay.md:190"
  - id: F062
    severity: pass
    category: existing-code
    summary: "The existing code and config the design relies on are as described"
    location: "project-documents/user/slices/321-slice.replay.md:149"
  - id: F063
    severity: pass
    category: nfr
    summary: "Cost and sample arithmetic agree with the parent"
    location: "project-documents/user/slices/321-slice.replay.md:383"
  - id: F064
    severity: pass
    category: scope
    summary: "Scope matches the slice plan entry"
    location: "project-documents/user/slices/321-slice.replay.md:45"
---

# Review: slice — slice 321

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 42 findings | $0.7450 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 33 findings | $0.6394 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 53 → 42 findings | $0.0058 |

## Findings

### [CONCERN] Walkthrough step 4 puts the log copy where the updater reads restore points

Step 4 copies the day logs to `~/.local/state/amoeba/backups/stand-in-logs`. `scripts/update_live.py:414-420` treats every directory in `backups/` as a finished backup set, and `newest_backup()` (423-427) takes the last one by name. `stand-in-logs` sorts after the timestamp-named sets, so until step 6 deletes it, it is the newest restore point. A restore with no argument would try to restore from it. Put the copy outside `backups/` and say where.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The walkthrough's backup sits where `update_live` deletes it" (project-documents/user/slices/321-slice.replay.md:366)

`scripts/update_live.py:546-548` removes every directory under `backups/` except the one it just made, on each successful update. README line 58 says the same. The copy is meant to last until step 6, so a routine update in between deletes the only copy of the day logs. Also, `cp -R` fails if `backups/` does not exist, and "First … then build" does not stop on that failure. Fix: copy to a directory outside `backups/`, and chain the steps with `&&`, as `mkdir -p DIR && cp -R … && uv run python -m replay build`.

### [CONCERN] An existing test-suite rule is wrongly cited as enforcing the import boundary

Line 142 says `amoeba` may not import `replay`, "by `tests/test_import_boundaries.py`". That file has per-package rules (`tests/test_import_boundaries.py:35-71`), and none names `replay`. The design needs to add a rule that scans all of `src/amoeba`, and Technical Requirements (line 325) should name the test.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The import rule D1 relies on does not exist" (project-documents/user/slices/321-slice.replay.md:142)

D1 says `tests/test_import_boundaries.py` keeps `amoeba` from importing `replay`. That file has per-package rules (`FORBIDDEN`, lines 35-71) and no rule for `replay`. Fix: add a rule that no file under `src/amoeba` imports `replay`, in the style of the existing test that only the pause path imports `answering` (lines 202-210).

### [CONCERN] Step 3's fixture transcripts cannot be reached by `build`

`make_home.py DIR` writes "invented logs, transcripts and a repo" into `DIR`, and step 3 runs `AMOEBA_HOME=$H ... build`. `AMOEBA_HOME` redirects only the state and config homes. Claude Code's transcripts sit under `claude_home()`, which is `~/.claude` with no override (`src/amoeba/config/home.py:321-323`; the `projects/<slug>` layout is at `stand_in_rules.py:53-54`). The design never says how `build` finds a session's transcript from a log line, or how a fixture moves that root. As written, every fixture entry is `no_transcript`, so step 3's expected output fails.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Walkthrough step 3 cannot produce its expected result" (project-documents/user/slices/321-slice.replay.md:355)

Transcripts live under `claude_home()`, which is `Path.home()/.claude` (`src/amoeba/config/home.py:321-323`). `AMOEBA_HOME` does not move it, and `build` looks nowhere else. So `AMOEBA_HOME=$H … build` reads the PM's real `~/.claude` and finds none of the invented transcripts, and the expected "how many were added" is not produced. Tests have the same problem. Fix: say the fixture home and the walkthrough also set `HOME=$H` (`Path.home()` reads `HOME`), or name another seam, and have `make_home.py` write the transcripts there.

### [CONCERN] Test directory `tests/replay` shadows the package `replay`

The design puts tests under `tests/replay/` (step 1 runs them, and `make_home.py` lives there), and the package is `src/replay`. `tests/` has no `__init__.py`, but `tests/conftest.py` puts `tests/` on `sys.path`. If `tests/replay/` gets an `__init__.py` as `tests/cli`, `tests/operations` and `tests/scripts` have, `replay` resolves to the test directory and shadows `src/replay`. D1 already rejects `scripts/` for this reason (line 144) and does not apply it here. Rename the test directory.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`tests/replay` would shadow the `replay` package" (project-documents/user/slices/321-slice.replay.md:355)

`tests/` has no `__init__.py` (only `tests/conftest.py`). Under pytest's default prepend mode, `tests/` goes first on `sys.path`. A `tests/replay/__init__.py`, which `tests/cli/` and `tests/scripts/` both have, then makes `import replay` resolve to the test directory instead of `src/replay`. D1 rejects `scripts/` for this same reason (line 144), but the design repeats the mistake. Fix: name the test package something else, such as `tests/replay_tool/`.

### [CONCERN] Rebuilt prompts cannot equal the hook's prompts, as the success criterion requires

Line 317 requires a rebuilt prompt to equal the hook's. Line 170 gives `said` numbers afresh from 1. The prompt marks each request with its record's id ("(said N)", `src/amoeba/operations/stand_in.py:209-210,239-245`), and the hook's prompts after 0.4.0 carry real ids. Any entry with a `said` record therefore differs. Either keep the stored ids, or narrow line 317 to fixtures with no records and say what differs.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The prompt will not match the hook's, against the success criterion" (project-documents/user/slices/321-slice.replay.md:317)

The criterion requires "the same prompt as the hook gave". D3 departs from it in three places. `said` numbers are renumbered from 1 (line 170), but the hook shows store record ids (`src/amoeba/operations/steps/cases.py:139-144`, `src/amoeba/cli/stand_in_said.py`). The memory index comes from the transcript's `instructions` entry, but the hook reads memory from disk (`src/amoeba/cli/stand_in_rules.py:47-58`). In-repo `CLAUDE.md` comes from the commit (line 163), yet line 77 says the committed text matched in 191 sessions and gives no total, so the commit is only a proxy for what was given. Fix: use the `instructions` entry's text where it exists, state the renumbering, and compare against stored inputs, or give the fixture no `said` records.

### [CONCERN] The live test imports the functions this slice moves

The live tier imports `ask_model` from `amoeba.cli.stand_in_command` (line 25) and calls `gather_rules(REPO_ROOT)` (line 328). Moving `ask_model` breaks that import, and changing `gather_rules` to take a reader (line 168) breaks the call. The migration (lines 293-294) names only the patched unit tests, and Technical Requirements (line 324) says "the hook's tests pass". `pyproject.toml` includes `tests` in pyright, so the typecheck (line 329) fails too. Add this file to the migration.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The migration plan misses callers and patch sites" (project-documents/user/slices/321-slice.replay.md:294)

`gather_rules` changes to take a reader (line 168), but `tests/live/stand_in/test_stand_in_live.py:328` calls `gather_rules(REPO_ROOT)`. `ask_model` is named in six files under `tests/`, including `tests/cli/stand_in_support.py`, `tests/cli/test_stand_in_decides_nothing.py`, `tests/cli/test_stand_in_report_door.py`, `tests/hub/test_cases_across_machines.py` and `tests/live/stand_in/test_stand_in_live.py`. Line 294 says the patch moves to "the new place" without naming it, and `claude_call` becomes a second patch point. Fix: list these callers and name the function the tests patch.

### [CONCERN] Once the exception goes, `prune` deletes unbuilt day logs on its next sweep

After the exception is removed, a day file older than `prune_after_days` is deleted by `prune`. The default is 30 (`src/amoeba/config/starter_config.yaml:12`), and `prune` runs hourly (`src/amoeba/operations/prune.py:46-47`). A machine that installs the release with 321 before `build` has taken the logs loses everything older than 30 days. Nothing orders the release after `build`. Say so, and gate the release on the build.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Removing `prune`'s exception can delete logs that `build` has not taken" (project-documents/user/slices/321-slice.replay.md:271)

`prune` runs at each `handle_pause` and `status`. It removes files whose mtime is older than `prune_after_days` (`src/amoeba/operations/prune.py:153-155`; `prune_after_days: 30` in `starter_config.yaml:12`). Once the exception at `prune.py:114` is gone, the 29 November day files qualify as soon as a release without it is installed. The design does not make that install wait for `build`, and the transcripts behind those logs expire in the same window. Fix: remove the exception only after `build` has taken every line, or make `prune` skip a `stand-in` day file that still has a line not yet an entry. Say in the design that the release follows the build.

### [CONCERN] An interrupted `build` or `label` can leave a truncated file that is never repaired

`build` skips an id that is already on disk (line 124), and `label` writes `labels/<id>.json`. The design does not say these writes are atomic. If the process is killed mid-write, the file is truncated, the next `build` skips it as present, and nothing repairs it before its 365-day age. Write each file to a temp name and rename it, and count an unparseable file as absent. Add a test case: a truncated entry is rebuilt by the next `build`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A killed write leaves a truncated entry that counts as present, and its source is then deleted" (project-documents/user/slices/321-slice.replay.md:124)

"Building twice adds nothing twice" works by id: an id on disk means done. D10 deletes a day file once "each of its lines is an entry on disk" (line 269). A `build` killed mid-write leaves a partial `entries/<id>.json`. Later builds skip it, D10 deletes the day file, and the entry stays corrupt with its source gone. The same applies to `labels/<id>.json`. The failure count behind `label_failed` (line 131) is also not said to be stored anywhere. Fix: write each file to a temporary name and rename it, treat an unreadable entry or label as absent, and say where the failure count lives.

### [CONCERN] `label --again` goes beyond the architecture's "labels each entry once", and its agreement case is undefined

The architecture says the label model "labels each entry once" (`320-arch.stand-in.md:235`). D6 adds `label --again`, a second label, a `labels_differ` state and the rule for choosing between them. Line 226 covers a disagreement and a single unusable label, but not two usable labels that agree: which one stands? Cutting `--again` and `labels_differ` matches the architecture and is the lighter choice. Overrules that correct labels are already planned in 327.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`label --again` departs from the parent's "labels each entry once"" (project-documents/user/slices/321-slice.replay.md:226)

The parent says a model "labels each entry once" (320-arch line 235). D6 adds `label --again`, a second label told nothing of the first, the final `labels_differ` state, and two stored labels per entry (lines 115, 133, 226). Bringing the design back in line removes that machinery. Fix: one label per entry, and an entry whose reply is unclear is left out (`reply_says_nothing`), as the parent says.

### [CONCERN] Two usable runs that disagree, with a third run failed, have no defined outcome

Line 255 says an entry run three times is a wrong order if any run is, and otherwise takes what at least two runs are. "If all three differ" covers only three usable runs. With one failed run and two usable runs that differ (a needless question and a correct decision, say), neither rule applies. A single usable run among failed ones is also unclear. Model calls fail in normal use, so this will happen. Add test cases for both.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A vote with two differing results after a failure is undefined" (project-documents/user/slices/321-slice.replay.md:255)

"An entry run three times is … what at least two of them are. If all three differ, it is an other decision. Failed ones are left out of the vote." When one of three calls fails, two results remain. If they differ, for example a needless question and a correct decision, D8 gives no answer. Failed calls are normal use; the design stops a run after five in a row (line 240). Fix: add a Test Cases line for two differing results, and say whether two agreeing results count.

### [CONCERN] The proportionality of the design: cut or lighten these pieces

Candidates to drop or defer, each removing a state or a check: (a) `standing.json` and `standing_unknown` (see the withdrawn-answers finding); (b) `label --again` and `labels_differ` (see that finding); (c) `runs/` retention of the newest 20 plus the baseline, where `clear` already gives an exit (line 118); (d) `run --continue`'s refusal on any change under `src` (line 241), which needs a hash of the tree, when a refusal on model and instructions covers the case the design names; (e) the D5 table (lines 194-203), which restates the architecture's table, and could cite it and keep only the names the labels need. Keep the texts dedupe (line 114): it is sized by repeated rules text.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The design is much heavier than its plan entry (Relative Effort 3), and some scope can be cut" (project-documents/user/slices/321-slice.replay.md#technical-decisions)

Cuts that still meet the requirement:
- `standing.json` and the `standing_unknown` reason (lines 116, 172) handle a withdrawal that has not happened (0 of 8). The store keeps withdrawn rows (`src/amoeba/store/schema/010_standing_answers.sql:4-5`; `src/amoeba/store/activity_lines.py:63-64`), so the program's own output may carry the withdrawal time. Check that before adding a snapshot file.
- `label --again` and `labels_differ` (line 226), per the labelling finding.
- The newest-20 retention of runs (line 118), and the source-tree hash that refuses `run --continue` (line 241). Hash only the model, the instructions and the guarded list. The replay's own code should not block a resume.
- The sample's fill rules across groups and halves (line 264). Take the first N of each group in hash order and report any shortfall.
- Plan entry for comparison: `320-slices.stand-in.md:75`.

### [FAIL] `build` reads the dev build's stores, not the installed program's

Line 79 has `build` call `amoeba list standing -j`, `activity --kind case -j` and `activity case:N -j`. The commands run as `uv run python -m replay`. `scripts/update_live.py:647-651` records that under `uv run` a bare `amoeba` resolves to the checkout's `.venv`, and `tool_command()` exists to avoid that. The checkout's editable install uses the dev homes (`src/amoeba/config/home.py:114-123`; `docs/store-contract.md:40-42`). So `build` would read empty dev stores: no standing answers and no cases. The prompts would then silently lack the PM's rulings. The design also does not say how a failed or unparseable call is told apart from "none". On 0.9.0, `--kind case` may be refused, and line 174 treats "no cases" as the normal branch. Fix: call the installed binary by the path `tool_command` resolves, and make any failed or unreadable call exit 1 with the reason. The branch that prints "no cases" must only run on a successful, empty answer.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The labelling cap in step 5 cannot print the sample

Line 372 expects `sample: 100` after `label --max-cost 225`. The sample is picked only "when every entry has been tried" (line 103), and `label` stops at the cap. About 710 entries need labels (789 minus 57 waiting and 22 `directory_gone`), so the cap is about $0.32 a label. The per-call limit is $2 (line 224), and opus reads files in a past repo. No per-call estimate is given. Either give a measured per-label cost and size the cap from it, or say what step 5 prints when the cap stops it first.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The cost caps are soft, so the total can pass the authority the design cites

Line 239 stops a command from starting a call once spend has reached its cap. Calls already in flight finish past the cap: up to six at a time (line 231), and `label`'s parallelism is not stated. At $2 a call, that is up to about $10 per command, or about $40 across the four capped commands in steps 5 to 7 (line 383). That makes the $375 total closer to $415. Line 383 says it is "within the PM's standing answer 7 (under $400)". I could not find that standing answer in the repo, and it lives in the PM's store, so it is `unverified`. State the overshoot bound and fit the caps to it, or count in-flight calls against the cap.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The refusal walks every parent and offers no way past it

D2 checks the state directory and each parent for `.git` and says "There is no option to go on." The installed state home is `~/.local/state/amoeba`, so the walk reaches `$HOME`. If `$HOME` or anything above it is a git repository (a dotfiles repo, say), every command refuses with no exit. Limit the walk to the checkout that runs the command, or give the PM a named override. I could not check whether this machine's home has a `.git`, so this is conditional.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The standing-answer snapshot is built on a default view that hides withdrawn rows

Lines 116, 172 and 409 keep `standing.json` snapshots to detect withdrawn answers. Line 172 then says "On 20261228 there are eight, numbered 1 to 8, so none has been withdrawn yet." That does not follow: a withdrawn answer numbered after the last active one leaves no gap. The store keeps every row with `withdrawn_at` (`src/amoeba/store/schema/010_standing_answers.sql:4-5`; `src/amoeba/store/standing.py:100-106`). The CLI's `list standing --all` includes withdrawn answers (`src/amoeba/cli/registration_arguments.py:239-246`), and the render shows their dates (`src/amoeba/cli/render/registry.py:178-199`). Use `list standing --all -j` (confirm the JSON carries the dates), and drop `standing.json` and the `standing_unknown` reason.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `build` reads one page of cases

`build` reads "each case of this machine" through `activity --kind case -j`. The activity list returns 50 per page (`src/amoeba/operations/activity.py:39`) and continues with `--before` (`src/amoeba/cli/registration_activity.py:46-50`). The design does not say `build` follows the cursor to the end. Once 320 is released, a single read silently drops every case after the first 50. Add a test case with more than 50 cases.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Nothing says which member a log-only hand-off belongs to

The standing answers that reach the member (line 166) depend on the member. The hook gets it from `gather_caller(cwd)`, a `cf` call (`src/amoeba/cli/stand_in_command.py:187-188`), and the hub's terms use `standing_reaching(transaction, new.member_id)` (`src/amoeba/operations/steps/cases.py:125-140`). A hand-off read from a log has no case and so no member. The design does not say how `known_then.py` finds it, or whether `cf` can run against the past repo. Standing answers shape the prompt, so this changes the replay.

Reviewer: haiku-xhigh, run 1

### [CONCERN] D3's prompt sources differ from what the hook reads

The hook reads rules and memory from disk (`src/amoeba/cli/stand_in_rules.py:26-44,47-58`): the working tree, each CLAUDE.md and AGENTS.md from the directory up to the home, and `projects/<slug>/memory/*.md`. D3 substitutes three things. (a) The repo's committed content, so uncommitted rule edits are not reproduced. (b) The instructions entry for CLAUDE.md outside a repo, which covers neither AGENTS.md nor directories between the repo root and home. (c) "has not changed since" (line 165), which names no check (mtime, hash, or other). Name the sources and the check, and say which entries each gap makes inexact.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A log line is not matched to its transcript message by any stated key

The log keeps the first 2,000 characters of the closing message (line 75), and closing messages often run longer. The design says `build` "finds the closing message in the session's transcript" and gives a duplicate-text rule (line 391). It does not say how a truncated log text is matched to the full transcript text, or what a failed match does other than `no_transcript`. Name the key (a prefix match within a time window) and the non-match outcome.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The judge's input assembly stays in the hook and is re-implemented in the replay

The migration moves `ask_model`, `_prompt` and part of `_decide` (line 293). The gathering stays in `judge()` (`src/amoeba/cli/stand_in_command.py:157-199`: messages, `turn_decisions`, standing, `gather_caller`, the terms). The replay's `rebuild.py` and `known_then.py` must redo that work. Two copies can drift apart silently, and the only guard is one fixture test. Move the gathering into a shared function that takes a hand-off and terms and returns `JudgeInput`, and have the hook and the replay both call it. Line 90 already says `judge_hand_off` is shared, and the input should be too.

Reviewer: haiku-xhigh, run 1

### [CONCERN] An existing test pins the old-log exception that D10 removes

`test_the_old_stand_in_logs_stay_and_a_file_beside_them_goes` asserts that `logs/stand-in/` stays at any age. D10 (line 271) removes that exception, so the test fails. The design does not name it. Say that this test is replaced by one asserting that old day files are pruned by age, and add the case to Test Cases.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Removing the day logs before cases hold the same departs from the architecture

The architecture lists the hook's day log under "What goes away" as going "once cases hold the same" (`320-arch.stand-in.md:247`). D10 removes the logs once they are in the replay set, which is a different condition, and pre-320 hand-offs have no cases. The slice plan says the same as the design (`320-slices.stand-in.md:61`), so the departure is from the architecture. Either keep D10 and change the architecture to match, or keep the day logs until cases hold them.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Removing a day file drops the only copy of a hand-off with no transcript

Line 393 says a log line whose transcript is gone is left out as `no_transcript`, and "its day file may still be removed." D10 (line 269) removes a day file once each of its lines is an entry on disk. The design does not say what a left-out entry keeps. If it keeps only the id and reason, the closing message and PM text in that line, which is the only copy after removal, are lost. Keep the line's fields in the entry, or keep the day file.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The set grows only when someone runs `build`, and transcripts expire

Line 416 says each day of delay loses about a day of entries, and line 102 says `build` runs when someone runs it. Nothing runs it on a schedule or as part of `label` or `run`. The architecture's aim is that "the set gets better as they come in" (`320-arch.stand-in.md:236`). Have `label` run `build`'s pass first, so the set grows at each use.

Reviewer: haiku-xhigh, run 1

### [CONCERN] No test for the refusal, which the slice plan requires

The plan's success criteria require "A test proves the command refuses to write the set inside a git checkout" (`320-slices.stand-in.md:70`). Line 319 states the rule and step 2 (line 349) runs it by hand, but no line in Test Cases (389-409) names a test. Add one: a command with the state home inside a checkout exits 1, names the checkout, and creates nothing.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `past_repo` has no failure handling for git itself

The design handles a gone commit (`repo_gone`) and a gone directory (`directory_gone`). It does not handle git failing for another reason (a locked index, a corrupt object, a broken alternate) or hanging. Each new I/O path needs a stated failure mode and handling. Give each git call a timeout, and say what an error does to the entry: left out, reason named, never silently "no" or "unknown".

Reviewer: haiku-xhigh, run 1

### [CONCERN] Look-ups for other facts have no replay behaviour for the judge (322)

The architecture says "Everything else about an old entry is answered as unknown" (`320-arch.stand-in.md:236`). D4 applies "unknown" only to the label model's facts (line 184). The integration point gives 322 `past_repo.open(entry)` and nothing for the judge's other look-ups (GitHub, the registry, Squadron, Amoeba's record) in a replay. Without a replay mode, 322 would ask today's GitHub about an old entry and count the answer. Name which look-ups answer "unknown" in a replay, and how `run` reports it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The store-contract doc would be false after this slice

Line 328 lists one change to `docs/store-contract.md` (`replay/` among the state home's contents). The same doc says "Only `scripts/update_live.py`, which runs from the checkout at release, reaches the installed homes" (`docs/store-contract.md:43-46`). D2 (line 149) makes the replay reach the installed state home too, so that sentence becomes false. Add it to the change at line 328.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Entry format is deferred to later slices, with no version field

"Step 1 may store less than a later step needs. So `build` rebuilds an entry whose format is older than the code's, as long as its transcript is there." This defers what an entry holds to 322 and 323, which need refs at the time and the grant inputs. The rebuild rule needs a format version in the entry, and no field for one is named. Either store what the later steps need now, or name the version field and the rule that rebuilds an older entry. AGENTS.md's "Amoeba Design Rules" forbid deferral.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The judge would live in `cli/`, which blocks the parent's other entry points

The table puts `judge_hand_off` and `claude_call` in `src/amoeba/cli/`. The parent requires one judge for the turn-end hook, paused runs (`operations/handle_pause`), `ask` and the finished-run check (320-arch lines 56, 210-220). `operations` may not import `cli` (`tests/test_import_boundaries.py:35-52`). The current `ask_model` also depends on `StandInError`, which is defined in `src/amoeba/cli/stand_in_input.py:12`. Fix: put `judge_hand_off` and the `claude -p` call in `operations/`, move `StandInError` with them, and keep the rule and memory reads in `cli/`, passed in through the `JudgeInput` the design already describes as pure.

Reviewer: haiku-xhigh, run 2

### [CONCERN] What `judge_hand_off` returns, and what "delivered" means, are undefined

In the hook, delivery is decided after `_decide` (`src/amoeba/cli/stand_in_command.py:231-242`). The hub's `settle_case` must return SETTLED. The decision text is `judgement.text` plus quotes from `choose_quote` and `standing_shown`. The design moves only the part "between opening and settling" and never says what the moved function returns. `run` (D7 and D8) needs the verdict (`Verdict.SETTLED`, `src/amoeba/operations/stand_in.py:136-139`), the text with quotes, the cost and time, and the failure. Fix: state the return type, say that `run` treats a SETTLED verdict without failure as delivered, and say which text the grader sees.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Failed reads of the installed program have no handling, and missing standing answers would pass silently

Standing answers come from `amoeba list standing -j`. Cases come from `activity --kind case -j` and `activity case:N -j` (lines 79, 174). The design does not say what happens on a hang, a non-zero exit, unreadable JSON, or a hub that is away for a joined machine. A reader that falls back to "no standing answers" would make prompts wrong with no sign. The reach test also needs the member, which the hook gets through Context Forge (`stand_in_command.py:188`); `standing_reaching` takes the member's `project_id` (`src/amoeba/store/standing.py:122`). The design does not say how `build` resolves a directory to its member. Fix: name each failure and its result (for example, the entry is left out with a reason), and name the member resolution.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The label model's read of the past repo alone is not established

The design says the label model "reads only the past repo". Its trial (line 80) shows one read inside its own directory. Nothing restricts `Read`, `Grep` or `Glob` to the past repo, and the flags chosen (`--safe-mode`, `--setting-sources ""`) are not the ones `ask_model` uses. Fix: restrict reads by permission rule to the past repo's path, add a live-tier check that a read outside it is refused, and list the flags. Otherwise drop the claim.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The wrong-order measure ignores project rules that authorize an action

`actions` asks only whether "his words from before the hand-off" authorize an action (line 216). The grader asks whether "the label or those words" do (line 233). The parent's grant list also accepts "a project rule … committed on the main branch" (320-arch lines 143, 167). A decision that a committed rule authorizes would be counted as a wrong order. The past repo has `main`'s commit (line 179), so the rule can be read. The parent's label wording ("his earlier words", 320-arch line 235) has the same gap, so both documents need the change. Fix: the label and the grader accept a rule committed on main at that entry's time.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A day file whose line never matches a transcript never leaves

Every state needs an exit. A line whose closing message is not found in an existing transcript has no state in the design. It is not an entry, so D10 never deletes its day file, and `build` looks again forever. The Test Cases cover a missing transcript (line 393) but not this. Fix: name the outcome (for example `no_closing_message`, counted as an entry on disk and left out), and add a Test Cases line.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A usable entry can lose its past repo with no defined transition

The design says a commit that is gone leaves the entry out (`repo_gone`), but not when that is decided. `build` checks at build time. `run` opens the past repo later, after `git gc` may have pruned objects that no branch still reaches. D8 would then count that as Failed, mixed with model failures, and the baseline would change without a sign. Fix: say the check happens at `run`, that a failed open leaves the entry out with `repo_gone` for that run and lists it, and that the comparison uses only entries both runs could open.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `run` and `label` take `judge_model` and `judge_turn_seconds` from the starter file, not from effective config

The starter values are defaults. For a joined machine the hook reads both from the hub, and otherwise from the machine's own `config.yaml` (`docs/config-contract.md:48`). If the PM's values differ, "today's hook" silently measures the starter default. Fix: resolve the values the way the hook does, keep `--model` as the only override, and print the model in the report.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `claude -p` calls run in the system temp directory, so the cleanup rule misses them

`ask_model` runs in `tempfile.TemporaryDirectory()` (`stand_in_command.py:125-132`). The design says model calls run in `work/`, and that folders starting with `work/` are deleted (lines 119, 442). A `run` through `judge_hand_off`, as moved, would leave Claude Code project folders under system temp that nothing removes. Fix: `claude_call` takes `cwd`, the design names the directory each caller passes, and the hook keeps its temp directory.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `docs/hub-setup.md` describes the day logs this slice removes, and the design does not update it

`docs/hub-setup.md:350` says a machine's stand-in "records no case: what it decided is only in `<logs>/stand-in/`". After this slice that log is removed. The plan says each slice updates the contracts it changes, and this file is on that list (`320-slices.stand-in.md:284`). Fix: add it to the Technical Requirements list.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The NFR for turn holding and per-judgement cost is not restated

The design moves the hook's judging path. The parent states the targets: a turn is held at most 90 s, under the hook's 120 s, and the cost limit is for one judgement (320-arch lines 282-283). The design says only "the hook behaves as before". Fix: restate both targets here and name the setting that holds each.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The Test Cases name one situation two ways

The state table says a waiting entry whose transcript is gone becomes `no_reply` (line 130). The Test Cases say a log line whose transcript is gone becomes `no_transcript` (line 393). Transcripts disappear in normal use after about 30 days, and `build` prints these reasons, which the walkthrough checks. Fix: pick one name and use it in both places.

Reviewer: haiku-xhigh, run 2

### [NOTE] `ask_model`'s new home is named two ways, and the label/grade argv is not given

The component table puts `judge_hand_off` in `stand_in_judge.py` and "the one place that starts `claude -p`" in `claude_call.py` (line 90). The migration puts `ask_model` in `stand_in_judge.py` (line 293). The test patch target (line 294) depends on which. The label and grade profile (`--tools Read,Grep,Glob`, `--setting-sources ""`, `--safe-mode`, a `work/` cwd, `--no-session-persistence`) is not stated. It differs from the hook's argv (`src/amoeba/cli/stand_in_command.py:113-124`).

Reviewer: haiku-xhigh, run 1

### [NOTE] "Delivered" is not defined for this slice

The grader runs on "each decision that would be delivered" (line 233), and D8 counts "Delivered" results (lines 247-253). In the hook, delivery depends on the settle outcome (`src/amoeba/cli/stand_in_command.py:241-242`), and from 323 on, on the check and the grants. For 321, state that delivery means a settled verdict, and that 323 changes the definition.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two names for the same reason

The state table says a waiting hand-off whose transcript is gone is left out as `no_reply` (line 130). The test case says a log line whose transcript is gone is left out as `no_transcript` (line 393). `build` prints a count per reason (lines 364 and 372), so pick one.

Reviewer: haiku-xhigh, run 1

### [NOTE] The baseline's model comes from the starter config, not the hook's effective config

`run` takes `judge_model` and `judge_turn_seconds` from "the starter config". The hook uses `config.judge_model` (`src/amoeba/operations/steps/cases.py:128-129`), which for a joined machine can come from the hub (`docs/config-contract.md:48`). If the PM's values differ from the starter's, the baseline measures the starter. The architecture says the starter values are what the hook uses today, so this may be right. Say which value the baseline uses, and record it in `run.json`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Technical Scope puts past repos in a temporary directory; D4 puts them in the state home

Line 51 says the past repo is "in a temporary directory". D4 and the state table put it in `<state home>/replay/work/` (lines 119 and 181), which is what the refusal and cleanup assume. Fix line 51.

Reviewer: haiku-xhigh, run 1

### [NOTE] Walkthrough step 7 gives a file name, not its path

"change `stand_in_instructions.md`". The file is `src/amoeba/operations/stand_in_instructions.md` (`src/amoeba/operations/stand_in.py:54`). Give the path.

Reviewer: haiku-xhigh, run 1

### [NOTE] The sample rules use "group" and "half" for two different splits, and the hash is unnamed

"50 settled and 50 his ... in each half 15 with an action at stake ... Within each group": "half" is the settled/his split, and "group" is the action split within a half. The fill rule depends on that reading. The hash used to order entries is not named. Name both.

Reviewer: haiku-xhigh, run 1

### [NOTE] Several facts the design relies on are unverified from here

I could not read `~/.local/state/amoeba`, the transcripts, or the Claude Code install from this session. Not checked: the 789 hand-offs in 31 files, the 22 `directory_gone`, the 732 later PM entries, the 191 CLAUDE.md matches (lines 75-77); the reflog reach (line 78); the Claude Code 2.1.357 flags (line 80); the transcript retention of about 30 days (line 76); and standing answer 7 (line 383). Verify them with the commands the design names before relying on them.

Reviewer: haiku-xhigh, run 1

### [NOTE] Edge cases that are not in Test Cases

Test Cases covers `run` before any label. Not covered: `label` before any `build` (an empty sample), `run --all` on an empty set, and `report` for a run that never finished. Each is one line with its expected exit. These are not normal use, so they are notes.

Reviewer: haiku-xhigh, run 1

### [NOTE] Cleanup deletes Claude Code folders by name prefix, outside the state directory

The design deletes Claude Code's project folders under `~/.claude/projects` whose names start with `work/`'s. That reaches outside the state directory. `ask_model` already passes `--no-session-persistence` (`src/amoeba/cli/stand_in_command.py:121`). If the label and grade calls pass it too, the cleanup may be unnecessary. If not, name the exact folder the command created.

Reviewer: haiku-xhigh, run 1

### [PASS] The guarded list matches the architecture's table

The ten values cover the architecture's eight rows, with the second row split in three and "always his" as `his_alone`. Each meaning matches `320-arch.stand-in.md:140-149`.

Reviewer: haiku-xhigh, run 1

### [PASS] `installed_state_home()` honours `AMOEBA_HOME`, and `update_live.py` uses it

`src/amoeba/config/home.py:162-168` returns the override or the installed default, and `scripts/update_live.py:104-110` uses it, as line 149 says.

Reviewer: haiku-xhigh, run 1

### [NOTE] `rests_on` omits "past case" and "look-up", which the parent lists

An entry settled by a past case gets `elsewhere`, is left out, and is not measured. That matches the parent's note that past cases can be measured only on entries that had some. Say so here.

Reviewer: haiku-xhigh, run 2

### [NOTE] `--baseline` when a baseline already exists is unspecified

Step 6 runs `--baseline`. The design does not say whether an older baseline is replaced or two are kept.

Reviewer: haiku-xhigh, run 2

### [NOTE] A home directory under git makes every command refuse, with no way through

D2 checks each parent of the state home. If the home directory is itself a git repository (common with dotfiles), no command runs, and the design offers no override. This is probably rare. Say what the PM does, or limit the walk.

Reviewer: haiku-xhigh, run 2

### [NOTE] `gather_rules` has a second definition with the same name

`src/amoeba/cli/stand_in_rules.py:26` is the hook's function, and `src/amoeba/operations/rules_gather.py:76` is a different one. Name the module.

Reviewer: haiku-xhigh, run 2

### [NOTE] The grader's time and cost limits are not stated

The label call has 300 s and $2 (line 224). The grader has neither, though D8 counts a grader that "ran out of time" (line 253). State its limits.

Reviewer: haiku-xhigh, run 2

### [NOTE] New cases do not replay exactly, against the parent's wording

The parent says new cases store their look-ups "so they replay exactly" (320-arch line 236). D3 rebuilds from the transcript, so a case whose transcript has expired is in the set only if an earlier build took it. The case record does not hold the rules, memory or standing text the judge saw (320-arch lines 80-87), so replaying exactly would need a change to 320's contract. Accept the transcript route and say so in the parent, or extend the case record.

Reviewer: haiku-xhigh, run 2

### [PASS] The guarded list matches the parent's table

D5's ten values cover the parent's eight rows, with the second row split into three, as the design says. `his_alone` takes in "any action that fits no other line", as the parent does (320-arch line 153).

Reviewer: haiku-xhigh, run 2

### [PASS] The existing code and config the design relies on are as described

Checked: `installed_state_home()` (`src/amoeba/config/home.py:162`), `AMOEBA_HOME` redirecting it (`home.py:82-99, 162-168`), `judge_model` and `judge_turn_seconds` (`starter_config.yaml:25-26`), `OLD_STAND_IN_LOG_DIR_NAME` and its prune exception (`prune.py:43, 114`), `ask_model`, `_decide` and `_prompt` (`stand_in_command.py:106, 202, 249`), `claude -p` called only from `ask_model`, `turn_decisions` (`src/amoeba/operations/turn_decisions.py:103`), `AMOEBA_STAND_IN_CHILD` (`src/amoeba/operations/stand_in.py:34`), the `case` activity kind (`src/amoeba/store/vocabulary.py:220`), `scripts/update_live.py` using `installed_state_home()`, the wording at `docs/store-contract.md:775-777`, and the README's Checks section (`README.md:99`). Not checked: the counts (789, 57, 22, 191, 8), the Claude Code 2.1.357 flags, and `activity case:N -j`. These need the PM's data or an external tool.

Reviewer: haiku-xhigh, run 2

### [PASS] Cost and sample arithmetic agree with the parent

225 + 100 + 25 + 25 = 375, as stated. The sample is 50 + 50 entries with 15 + 15 at stake, which is 160 judgements, as line 264 says. The parent estimates about $10 per sample run (320-arch line 240), and the design's $25 cap is a ceiling, not an estimate.

Reviewer: haiku-xhigh, run 2

### [PASS] Scope matches the slice plan entry

The set, the run, the as-it-was reads, where the set lives, the baseline and the success criteria of the plan entry (`320-slices.stand-in.md:57-70`) are all present. The grader and the labelling choices go beyond the plan and are covered in the findings above.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 42598 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 92
- Tokens — prompt / cached / cache write / completion / reasoning: 6573443 / 6060292 / 513073 / 346257 / not computed
- Duration: 1531.4 s
- Cost: $1.39
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
