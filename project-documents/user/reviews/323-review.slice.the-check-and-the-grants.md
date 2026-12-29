---
docType: review
layer: project
reviewType: slice
slice: the-check-and-the-grants
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/323-slice.the-check-and-the-grants.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: f03e4d70b216bd3b111d8151c50451378d1e585f
reviewedBlob: ecac8080fd2086057d66de16819c88f5f0f5ba18
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 122
injected:
  - key: input
    path: "project-documents/user/slices/323-slice.the-check-and-the-grants.md"
    chars: 44516
    sha256: abc707b1adca28005deab49dd1da64b306426bab4093868d5c500e027214e5d8
    whole: true
  - key: against
    path: "project-documents/user/architecture/320-arch.stand-in.md"
    chars: 38115
    sha256: 63b3a8f31ca0d10ef972c3a87c2963167a1cc8b812a96ad3dc00efe8f0eace33
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "project-documents/user/architecture/320-slices.stand-in.md"
  - "src/amoeba/config/user_config.py"
  - "src/amoeba/config/starter_config.yaml"
  - "src/amoeba/store/schema/027_cases.sql"
  - "src/amoeba/store/schema/028_look_ups.sql"
  - "src/amoeba/operations/case_models.py"
  - "src/amoeba/store/case_values.py"
  - "src/amoeba/store/case_ends.py"
  - "src/amoeba/operations/steps/cases.py"
  - "src/amoeba/operations/stand_in_judge.py"
  - "src/replay/shown.py"
  - "src/amoeba/operations/stand_in_prompt.py"
  - "src/amoeba/operations/rules_gather.py"
  - "src/amoeba/committed_files/source_reads.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/operations/claude_call.py"
  - "src/replay/prompts_hash.py"
  - "src/amoeba/operations/guarded_actions.py"
  - "src/amoeba/operations/stand_in_instructions.md"
  - "src/amoeba/cli/stand_in_rules.py"
  - "src/amoeba/cli/parser.py"
searches:
  - "list_files project-documents/user/architecture/*.md in ."
  - "list_files src/amoeba/operations/stand_in*.py in ."
  - "list_files src/amoeba/operations/{grants,guarded_actions,rules_gather,asked_for_work,case_models}* in ."
  - "list_files src/amoeba/operations/steps/case*.py in ."
  - "list_files src/amoeba/store/**/*case* in ."
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "list_files src/amoeba/operations/stand_in_instructions.md in ."
  - "list_files src/amoeba/operations/*.md in ."
  - "list_files src/amoeba/cli/stand_in*.py in ."
  - "list_files src/amoeba/cli/render/{case,activity_record}.py in ."
  - "list_files src/amoeba/cli/stand_in_rules.py in ."
  - "list_files src/amoeba/replay/*.py in ."
  - "list_files src/amoeba/answering/**/*.py in ."
  - "list_files src/replay/*.py in ."
  - "list_files page/src/{data/constants.ts,data/case-schemas.ts,activity/case-words.ts,**/case-view.tsx} in ."
  - "list_files page/fixtures/full.json in ."
  - "list_files tests/**/{test_stand_in_turn,looking_claude,stand_in_turn,stand_in_support,test_stand_in_look_ups,case_steps_support,test_stand_in_decides_nothing,test_cases_across_machines,case_load,test_door_steps_load,user_configs,test_user_config,test_wheel_contents,test_page_fixtures,test_import_boundaries}.py in ."
  - "list_files docs/{cli-contract,mcp-server,store-contract,config-contract,hub-setup}.md in ."
  - "list_files scripts/update_live.py in ."
  - "grep 323|the-check-and-the-grants|check and the grants in project-documents/user/architecture/320-slices.stand-in.md"
  - "grep ^\\d+\\. \\[.\\] \\*\\*\\(\\d+\\)|^\\s*\\d+\\. \\[.\\] \\*\\*\\(3\\d\\d\\) in project-documents/user/architecture/320-slices.stand-in.md"
  - "grep check_model|answer_model|judge_check_model|stand_in_decides|judge_turn_seconds|judge_max_cost|DOOR_VERSION|door version 1[0-9]|schema version in project-documents/user/architecture/320-slices.stand-in.md"
  - "grep _LimitedRun|def judge_hand_off|def call_claude|def ask_model|def read_committed_sources|def committed_files|def reply_object|def read_verdict|def filled_instructions|def instructions_of|def gather_rules|CHECK_SECONDS|REWRITE_SECONDS in src"
  - "grep judge_turn_seconds|judge_max_cost_usd|judge_model|stand_in_decides|case_keep_days|said_keep_days|check_model|answer_model in src/amoeba/config"
  - "grep DOOR_VERSION|SCHEMA_VERSION|MAX_CASE_DAYS|MAX_SAID_KEEP_DAYS in src"
  - "grep MIN_JUDGE_TURN_SECONDS|MAX_JUDGE_TURN_SECONDS in src"
  - "grep class CaseBasis|BASIS|basis_kind|Literal\\[|kind:|\"said\"|\"standing\"|\"rule\"|\"plan\"|\"look_up\"|\"past_case\"|\"judgment\" in src/amoeba/operations/case_models.py"
  - "grep BasisKind|class BasisView|kind: |number: |path:  in src/amoeba"
  - "grep REFERENCES cases|REFERENCES\\s+cases|sqlite_sequence|foreign_keys|PRAGMA in src/amoeba/store"
  - "grep BasisKind\\b|BASIS_KINDS|class CaseBasis|class BasisView in src/amoeba"
  - "grep decision_no IS NOT NULL|state = 'settled'|decided|DECIDED in src/amoeba/store"
  - "grep def |verdict|Verdict|VERDICT|decision_no|for_pm|late in src/amoeba/store/case_ends.py"
  - "grep class .*Verdict|verdict|SETTLED|settled|LATE|\"late\"|for_pm in src/amoeba/operations/steps/cases.py"
  - "grep decision_no = |decision_no=|DECLINE_CASE|LEAVE_CASE|SETTLE_CASE|SELECT_CASE_NUMBER|next_decision|COALESCE\\(MAX in src/amoeba/store/sql_cases.py"
  - "grep add_argument\\(|def main|subparsers|add_parser in tests/stand_in_turn.py"
  - "grep add_argument\\(|\"--[a-z-]+\" in src/replay"
  - "grep RUNS_EXTERNAL_TOOLS in tests/test_import_boundaries.py"
  - "grep artifacts|\\.md in pyproject.toml"
  - "grep instructions_of\\(|ACTIONS\\}\\}|ask_model\\(|judge_hand_off\\(|stand_in_instructions|without.*look.?up in src"
  - "grep SAID|said_numbers|said=|20\\b|LIMIT|_LAST|last_messages|MAX_ in src/amoeba/cli/stand_in_input.py"
  - "grep \\{\\{[A-Z_]+\\}\\} in src/amoeba/operations"
  - "grep said|SAID|RECORDS|record_limit|_RECORDS|\\[: in src/amoeba/cli/stand_in_command.py"
  - "grep SAID|said_limit|_SAID|RECORDS|= 20|=20|\\b20\\b in src/amoeba/operations/steps"
  - "grep \\bsaid\\b.*(limit|LIMIT|MAX|max|recent|latest)|(LIMIT|MAX)\\w*\\s*[:=].*\\b(said|SAID) in src/amoeba"
  - "grep SAID_LIST_LIMIT|SAID_TEXT_MAX_CHARS|SAID_QUESTION_MAX_CHARS in src/amoeba/operations/said_models.py"
  - "grep main_branch|def .*main_branch|read_committed_sources\\(|class CaseVerdict|FAILED = |FOR_PM = |SETTLED =  in src"
  - "grep record-said|record_said|record_said_cmd|\"said\" in src/amoeba/cli"
  - "grep def cost_in|def tools_in|def look_ups_in|def read_reply|cost_usd|return None|0\\.0 in src/amoeba/operations/stand_in_reply.py"
  - "grep call_claude\\(|NO_TOOLS|look_ups=|cwd=|compare|baseline in src/replay"
  - "grep rules|=== |CLAUDE|AGENTS|def build_rules_document|heading|path in src/amoeba/operations/stand_in_prompt.py"
  - "grep def rules_text|def memory_text|RULES_FILES|CLAUDE|AGENTS|\\.parents|home|label|f\"=== |f\"--- |f\"\\{ in src/amoeba/operations/stand_in_files.py"
  - "grep add_parser\\(\\s*\"(add|said|standing|activity|decisions|init|hub|status|answer|dismiss|needs)|\"--remove-hooks\"|\"hub\"|\"said\"|\"standing\"|\"activity\"|\"add\" in src/amoeba/cli"
  - "grep starter|missing|add_missing|setdefault|keys? (are|is) (added|missing)|not in the file in src/amoeba/cli/init_command.py"
  - "grep \"standing\"|\"said\"|\"add\"|\"activity\"|\"decisions\"|\"init\" in src/amoeba/cli/commands.py"
  - "grep \"init\"|\"up\"|\"add\" in src/amoeba/cli/hub_commands.py"
  - "grep \\bstanding\\b.*(parser|add_parser|command)|add_parser\\(|HUB_INIT|INIT_COMMAND|\\bsaid\\b.*command in src/amoeba/cli"
  - "grep standing|activity|decisions|\"add|said|hub in src/amoeba/cli/parser.py"
  - "grep add_project_command|def add_project_command|\"add\"|'add' in src/amoeba"
  - "grep _command\\(|add_parser|\"init\"|\"up\"|INIT|\\binit\\b in src/amoeba/cli/hub_commands.py"
  - "grep judge_turn_seconds|MIN_JUDGE_TURN|EXPECTED_SCHEMA_VERSION|DOOR_VERSION|== 12|== 28|\\b28\\b|stand_in_instructions|\"left_to_pm\"|LEFT_TO_PM|CaseReason|BasisKind in tests"
  - "grep \\.md|artifacts|instructions|CaseReason|BasisKind|REASON|reason|basis in tests/test_wheel_contents.py"
  - "grep reason|basis|CaseReason|BasisKind|every|fixture in tests/test_page_fixtures.py"
  - "grep rebuild|sqlite_sequence|trigger|carried|REBUILD|table rebuild|CREATE TABLE .*_new|ALTER TABLE .* RENAME in docs/store-contract.md"
  - "grep RENAME|DROP TABLE|CREATE TABLE|sqlite_sequence|PRAGMA|cases_owner_required|TRIGGER in src/amoeba/store/schema"
  - "grep is_authorized|\\bAuthority\\b|AUTHORIZED_BY|DESCRIPTIONS in src"
  - "grep BEGIN|isolation_level|IMMEDIATE|EXCLUSIVE|def transaction in src/amoeba/store"
  - "grep AMOEBA_HOME|AMOEBA_LIVE_CHANNEL_MODEL in src/amoeba/config/home.py"
  - "grep AMOEBA_LIVE_CHANNEL_MODEL|tests/live/stand_in|live/stand_in in tests"
  - "grep --lite|project rm|runs list --all in tests"
  - "list_files tests/live/**/stand_in* in ."
  - "grep AMOEBA_LIVE_CHANNEL_MODEL in tests/live_settings.py"
  - "list_files tests/live/* in ."
  - "grep judge_model|judge|stand-in|stand_in in tests/live"
  - "grep case_settle|CaseSettle|\"settled\"|verdict|settled in tests/live/stand_in"
  - "grep case_settle|CaseSettleRequest|verdict=CaseVerdict|CaseVerdict\\.SETTLED|verdict=\"settled\" in tests"
  - "grep case_steps_support|CaseSettleRequest|verdict=|CaseVerdict\\.SETTLED|\"settled\"|case_settle in tests"
  - "grep case_steps_support|CaseSettleRequest|verdict=|CaseVerdict\\.SETTLED|case_settle in tests"
  - "grep ask_model|prompts_hash|judge_hand_off|--continue|--compare|--baseline|record_count|replay\\.run in tests"
  - "list_files tests/replay_tool/*.py in ."
  - "grep ask_model|prompts_hash|judge_hand_off|continue|baseline|def test_|seconds|judge_cost|hash in tests/replay_tool"
  - "grep cases|028|029|look_ups|INDEX|index|columns|table_info|sqlite_master in tests/store/test_store_tables.py"
  - "grep 028|027|EXPECTED|schema_version|SCHEMA|look_ups\\.sql|migrat in tests/store"
  - "grep case|reason|basis|CHECK|027|028 in tests/store/test_vocabulary_pinning.py"
  - "grep BasisKind|CaseReason|NOT_JUDGED|REASON_WORDS|reason in tests/cli/render/test_activity_cases.py"
  - "grep 138dac60fa590aa6|40ecf3f5d9deb32e|grader's fault|D9 in project-documents/user/slices"
  - "grep \\$400|under \\$400|standing answer 7|answer 7 in project-documents"
  - "grep grader|grader's fault|two cases|### D9|D9 \u2014 in project-documents/user/slices/322-slice.looking-things-up.md"
  - "grep fill_missing_keys|starter_values|write_starter|config in src/amoeba/hub/init.py"
  - "grep extra=|model_config|class UserConfig|def load|read_text|def require_config|lru_cache|cache in src/amoeba/config/user_config.py"
  - "grep def choose_quote|number=|\\.id\\b|enumerate|record\\.id|said_numbers in src/amoeba/operations/stand_in_said.py"
  - "grep said_numbers|enumerate\\(|\\[\\{number\\}\\]|number=record|number=|\\.id in src/amoeba/operations/stand_in_prompt.py"
  - "grep activity|case|decisions|based_on in src/amoeba/mcp"
  - "grep activity|decisions|case in src/amoeba/mcp/tools.py"
sectionsInDocument: 42
sectionsCovered: 40
sectionsNotCovered:
  - "Technical Decisions"
  - "Implementation Details"
effort: xhigh
turns: 123
promptTokens: 10327024
cachedTokens: 10004307
cacheWriteTokens: 322599
completionTokens: 193793
durationSeconds: 813.8
costUsd: 1.172563
costBasis: provider
runId: run-20261229-p456-6bfe6e59
squadronVersion: 0.26.12
findings:
  - id: F001
    severity: concern
    category: time-budget
    summary: "The first check's limit contradicts the reserve the rewrite and second check depend on"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:194"
  - id: F002
    severity: concern
    category: time-budget
    summary: "The main-branch rules read sits outside the one time budget"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:192"
  - id: F003
    severity: concern
    category: architecture
    summary: "The judge applies the authority rule that the architecture gives only to the check"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:242"
    conflictsWith: "project-documents/user/architecture/320-arch.stand-in.md"
  - id: F004
    severity: concern
    category: architecture
    summary: "An agent that commits a rule to main can grant push, merge, update and delete"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:227"
    conflictsWith: "project-documents/user/architecture/320-arch.stand-in.md"
  - id: F005
    severity: concern
    category: under-specification
    summary: "\"Fills in both marks\" fills nothing in the judge's file, and the guarded list has no place in it"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:102"
  - id: F006
    severity: concern
    category: safety
    summary: "The offers rule is removed with nothing to replace it, so an agent's offered next step can become an order"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:243"
  - id: F007
    severity: concern
    category: existing-code
    summary: "\"decisions lists settled cases only, as before\" is wrong for current code"
    location: "src/amoeba/store/sql_cases.py:97-102"
  - id: F008
    severity: concern
    category: proportionality
    summary: "`GrantKind` is a second vocabulary beside `Authority`, which the replay already uses, so 325 cannot add a grant in two files alone"
    location: "src/replay/records.py:150"
  - id: F009
    severity: concern
    category: testing
    summary: "The test plan leaves out the replay suite, which the design's own changes break"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:328-336"
  - id: F010
    severity: concern
    category: testing
    summary: "The 029 migration has no named test, though every migration in the repo has one"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:414"
  - id: F011
    severity: concern
    category: testing
    summary: "Walkthrough step 7 runs live tests that the design never creates"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:500"
  - id: F012
    severity: concern
    category: architecture
    summary: "The sample bar can be passed with wrong orders in it, against the bar before merge"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:307"
  - id: F013
    severity: concern
    category: proportionality
    summary: "Trial results and replay counts restate plan notes and bloat the design"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:77-87"
  - id: F014
    severity: note
    category: existing-code
    summary: "`ask_model` has no no-look-up mode, so the reason given for not using it is wrong"
    location: "src/amoeba/operations/stand_in_judge.py:93"
  - id: F015
    severity: note
    category: under-specification
    summary: "The store file list omits the `look_ups` column and its reader"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:105"
  - id: F016
    severity: note
    category: under-specification
    summary: "`case_settle` has both `text` and `detail` for the failure reason"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:351"
  - id: F017
    severity: note
    category: consistency
    summary: "Some figures do not reconcile with the plan"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:77"
  - id: F018
    severity: note
    category: scope
    summary: "`docs/mcp-server.md` is listed as a changed contract, with no change described"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:60"
  - id: F019
    severity: note
    category: performance
    summary: "`cases_ordering` is used only if its WHERE clause matches the query exactly"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:361"
  - id: F020
    severity: note
    category: upgrade
    summary: "Existing configs with `judge_turn_seconds` between 10 and 29 are refused after the upgrade"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:335"
  - id: F021
    severity: note
    category: consistency
    summary: "\"No new state\" sits beside new columns, an index and a config key"
    location: "project-documents/user/slices/323-slice.the-check-and-the-grants.md:127"
---

# Review: slice — slice 323

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The first check's limit contradicts the reserve the rewrite and second check depend on

Line 194 says `CHECK_SECONDS` (20) is "kept back for the check" and then "The check gets all that is left." Read the second way, the first check can use everything the judge left. The rewrite then never runs (line 196 needs 30 s left), and the second check has nothing. Test Cases line 550 assumes the 20-second reserve. Give the first check a fixed `CHECK_SECONDS` limit and keep the rest reserved, or state the first check's limit explicitly.

### [CONCERN] The main-branch rules read sits outside the one time budget

D3 says `judge_turn_seconds` covers "everything from the judge's start to the last check." D5 (line 234) allows the main-branch git reads 8 s "in all." In the hook, `seconds` is computed before `_decide` runs (`src/amoeba/cli/stand_in_command.py:149-151`), and `_decide` is where the rules are gathered today (`stand_in_command.py:180`). As the code is laid out, the 8 s come on top of the 90 s. Say that the rules read comes out of the same `seconds`, or that the budget includes it.

### [CONCERN] The judge applies the authority rule that the architecture gives only to the check

Architecture line 58 says "Judging and authorizing are separate," and line 155 says "The judge does not get to say which line its decision falls on." Line 242 has the judge "order one when it sees words that plainly allow it." Line 246 keeps the list in the judge's prompt on purpose. D1 (line 150) rejects "letting the judge name what its decision orders," for the same reason, so D6 contradicts D1. Either the judge's prompt keeps only "decide, unless…" and the authority text goes, or the architecture records the two layers.

### [CONCERN] An agent that commits a rule to main can grant push, merge, update and delete

Architecture line 167 gives the reason for the rule grant: the rule is read from main "so an agent cannot write itself one in the course of its work." D4 (lines 211 and 227) grants the four rule-allowed actions from a rule on main, and then says an agent that commits such a rule is not caught. The design records the hole but does not close it, and the architecture still says the opposite. Either narrow the rule grant (which changes 323's scope, since plan 323 includes the rule grant), or change the architecture text to record the residual risk. No success criterion or walkthrough step tests this case.

### [CONCERN] "Fills in both marks" fills nothing in the judge's file, and the guarded list has no place in it

Line 102 says `filled_instructions(path)` "fills in both marks," and line 242 says the judge is given the guarded list. The judge's file is `stand_in_instructions.md`, loaded by `src/amoeba/operations/stand_in_prompt.py:21`, and it contains no `{{…}}` mark. The only `{{ACTIONS}}` marks are in the replay's `src/replay/grade_instructions.md:9` and `label_instructions.md:46`. The design never says which two marks exist, which file each goes in, or where the judge's "always his" list (line 55 of the judge's file) is removed. Name both marks and their placement.

### [CONCERN] The offers rule is removed with nothing to replace it, so an agent's offered next step can become an order

Line 243 removes "the paragraphs on … offers and next steps" (the judge's file, `src/amoeba/operations/stand_in_instructions.md:49`). Line 239 makes the default "decide," and line 241 says a sound, low-risk recommendation "is the decision." Nothing that stays says an agent's "next step," "I could also," or "if you want it" is never the user's request. The check catches starts of work and spends, but not other unguarded orders. The architecture's first goal is no order he did not give (line 36). Keep a short form of the paragraph in "What stays."

### [CONCERN] "decisions lists settled cases only, as before" is wrong for current code

Line 268 says `decisions` "lists settled cases only, as before." `DECLINE_CASE` keeps `decision_no` when the agent declines (`src/amoeba/store/sql_cases.py:97-102`). `decided_cases` filters on `decision_no IS NOT NULL` (`sql_cases.py:17`, `src/amoeba/store/cases.py:182-210`), and `DecidedCase` says its state can be "what became of it once the agent declined" (`src/amoeba/operations/case_models.py:63`). So declined cases are listed today. The new `no_grant`, `unclear` and `check_failed` cases get no number, because `LEAVE_CASE` (`sql_cases.py:90-95`) does not set one. The design must choose: keep declined cases in `decisions` and say so, or filter to `state = 'settled'` and change the list. Add a Test Cases line for it.

### [CONCERN] `GrantKind` is a second vocabulary beside `Authority`, which the replay already uses, so 325 cannot add a grant in two files alone

Line 101 adds `GrantKind` next to `Authority` (`src/amoeba/operations/guarded_actions.py:27-34`) without saying how the two relate. `Authority` drives `is_authorized`, which the replay uses to count wrong orders (`src/replay/count.py:35`), and the labels store `authorized_by: Authority` (`src/replay/records.py:150`). Integration line 424 says 325 can add a grant "in `guarded_actions.py` and `grants.py` alone," but a mandate would also need a label value and a count change. Use one enum, or derive `GrantKind` from `Authority` in one place and state what the labels keep.

### [CONCERN] The test plan leaves out the replay suite, which the design's own changes break

The migration table has no replay test. `tests/replay_tool/test_run.py:43` defines `JUDGE` with `--model sonnet --seconds 20 --judge-cost 0.5`, asserts the judge's arguments (`test_run.py:103-109`), and counts calls. `tests/replay_tool/test_report.py:25` has the same constant. Under the design, a new run needs `--check-model` (line 286), `run` calls `decide` (line 286), and the prompt hash covers the check (line 293). These tests fail as written, and so do the `--continue` cases in `test_run.py:350-361`. Name these files and say what the fake gives the check call. Check any prompt-hash test as well.

### [CONCERN] The 029 migration has no named test, though every migration in the repo has one

Line 414 requires a store at 28 to migrate with every row, index and the next case number kept, but names no test. The repo has `tests/store/test_migration_028.py`, `test_migration_027.py`, and a `schema_NN.py` fixture per schema (`tests/store/schema_27.py`). Name `tests/store/test_migration_029.py` and a `schema_28` fixture. The vocabulary test (`tests/store/test_vocabulary_pinning.py:76-79`) must also match the rebuilt `cases.reason` list.

### [CONCERN] Walkthrough step 7 runs live tests that the design never creates

Step 7 runs `tests/live/stand_in -k "check or grant"` and expects a real check to find the words in one case and not in another. `tests/live/stand_in/` exists, but it holds only the judge's tests (`test_stand_in_live.py`, `test_look_ups_live.py`, `test_replay_live.py`, `test_case_live.py`). No check or grant test is listed to write. The step also sets `AMOEBA_LIVE_CHANNEL_MODEL`, which `tests/live_settings.py:21` defines as the interactive channel tier's model, not the judge's. Name the new test file and its cases, and the variable those tests read.

### [CONCERN] The sample bar can be passed with wrong orders in it, against the bar before merge

The plan's principle (`project-documents/user/architecture/320-slices.stand-in.md:28`) measures every change on the fixed sample "before it merges," and the bar is "no wrong orders" (architecture line 237). Step 2 says "after a second run the whole set decides, whatever that run shows." So a sample with wrong orders can still merge. Keep the sample's "no wrong order" as a bar before merge, and let the whole set decide only the release, as plan 323 (lines 113-114) says.

### [CONCERN] Trial results and replay counts restate plan notes and bloat the design

"Interfaces Required" carries the replay's hand-off counts (line 77) and a trial table (lines 79-87). These measurements already belong in the plan's notes, which hold the 322 measurements (`320-slices.stand-in.md:296-341`). Keep one line that points there. The Money paragraph (line 312) is process and belongs in the same notes. Risk line 564 ("about 1,650 judgements") is not a count the plan gives, so cut it or cite its source.

### [NOTE] `ask_model` has no no-look-up mode, so the reason given for not using it is wrong

Line 196 says the rewrite is not made by `ask_model`, "which takes a judge without its look-ups for a failed one." `ask_model` always passes `look_ups=sources…` (line 93). The rewrite should call `call_claude(…, look_ups=None)` as the check does, because it must have no look-ups. Fix the reason in the text.

### [NOTE] The store file list omits the `look_ups` column and its reader

`028_look_ups.sql:7` adds `cases.look_ups`, and the look-up facts are read through `store/case_look_ups.py`. Neither appears in the store row. The 029 rebuild must carry the column, which the "every column" line implies, and the row should name the reader.

### [NOTE] `case_settle` has both `text` and `detail` for the failure reason

Line 351 adds `detail` for `unclear` and `unchecked`. Today `_left` stores `request.text` as the detail for `failed` (`src/amoeba/operations/steps/cases.py:220`). Say which field carries the reason for each verdict, and whether `text` is empty for `unclear` and `unchecked`.

### [NOTE] Some figures do not reconcile with the plan

"763 past hand-offs" (line 77) does not match the plan's 789 hand-offs (`320-slices.stand-in.md:318`) or its 645-entry set (`320-slices.stand-in.md:328`). If the figure comes from a newer count, date it and say so.

### [NOTE] `docs/mcp-server.md` is listed as a changed contract, with no change described

The MCP `decisions` and `activity` tools carry the case shape (`src/amoeba/mcp/tools.py:126-131` and `281-292`), so the `number` and `path` changes reach them. Say so, or drop the file from the list.

### [NOTE] `cases_ordering` is used only if its WHERE clause matches the query exactly

`027_cases.sql:59-60` says a partial index is used only for a query with the same condition text. Line 417 expects the uses to be "read by `cases_ordering`." State that the query repeats `state = 'settled' AND orders <> '[]'` exactly, and add an `EXPLAIN QUERY PLAN` assertion to the load test.

### [NOTE] Existing configs with `judge_turn_seconds` between 10 and 29 are refused after the upgrade

Raising `MIN_JUDGE_TURN_SECONDS` to 30 (`src/amoeba/config/user_config.py:62`) makes an existing lowered value invalid. The design covers only missing keys. Say what the operator sees (the refusal names the key).

### [NOTE] "No new state" sits beside new columns, an index and a config key

The section says "No new state" but adds `orders` and `check_model` columns, an index (lines 357-361), and a config key (lines 275-277). Reword it to "no new table."

### Run Digest

- Response length: 31534 chars
- Response is newline-free: no
- Tool calls made: 122
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 123
- Tokens — prompt / cached / cache write / completion / reasoning: 10327024 / 10004307 / 322599 / 193793 / not computed
- Duration: 813.8 s
- Cost: $1.17 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21

## Resolution

"Design" is `323-slice.the-check-and-the-grants.md`, "plan" is `320-slices.stand-in.md`, "architecture" is `320-arch.stand-in.md`.

- **Finding 1 (fixed):** D3 gives each check a limit of 20 seconds, and always keeps that much back for the next one.
- **Finding 2 (fixed):** D3 counts from the opened case. Reading the rules and the memory comes out of `judge_turn_seconds`, and `decide` gets what is left.
- **Finding 3 (fixed):** The judge keeps the list. D6 now says that it is advice to the judge and settles nothing about authority; only the check's list and the hub's confirmation let an order through, as the architecture has it.
- **Finding 4 (fixed):** The architecture now says that an edit in a checkout grants nothing, and that a rule an agent commits to the main branch does count. The grant itself is in plan 323 and stays.
- **Finding 5 (fixed):** The design names both marks, `{{ACTIONS}}` and `{{ASKED_FOR_WORK}}`, and where each stands in the judge's file. The first replaces its "Also the user's" paragraph.
- **Finding 6 (fixed):** "What stays" in D6 keeps the rule on offers: work the agent offers or lists outside what he asked for is no request of his.
- **Finding 7 (fixed):** D7 says that `decisions` lists settled cases and those the agent then declined, as today. A test case covers it.
- **Finding 8 (fixed):** One table in `guarded_actions.py` gives each `GrantKind` its `Authority`. The labels and the grader keep `Authority`. The claim about 325 is reworded and held by a test.
- **Finding 9 (fixed):** The replay's tests that change are in the Migration Plan's table, with what the stub answers for the check.
- **Finding 10 (fixed):** `tests/store/test_migration_029.py` and the fixture `schema_28.py` are named. The vocabulary test was already among those updated.
- **Finding 11 (fixed):** Walkthrough step 7 runs the new `tests/live/stand_in/test_check_live.py`, which uses the starter's models and needs no variable.
- **Finding 12 (fixed):** The slice merges only after a run of the sample that meets its bar. The whole set decides on the release.
- **Finding 13 (fixed):** The trial's table and the counts are moved to the plan's notes, the count of judgements is cut, and the paragraph on money is shortened. It stays in D9 because it is the limit on repeated runs.
- **Finding 14 (fixed):** The reason now says that `ask_model` always gives the look-ups.
- **Finding 15 (no change):** The rebuild carries every column, `look_ups` among them, and its reader does not change.
- **Finding 16 (no change):** `text` is the decision and `detail` the reason, for both new verdicts, as the table of reasons shows. `failed` stays as it is.
- **Finding 17 (fixed with 13):** The 763 are the 789 less the 26 whose directory or repo is gone. The plan's notes say so.
- **Finding 18 (no change):** `docs/mcp-server.md` lists the kinds of basis that `decisions` can show, and two are added.
- **Finding 19 (no change):** The store already writes each index's condition once and uses it in the query, and a success criterion holds that this index is used.
- **Finding 20 (no change):** The config is refused with the key's name, as for any value out of its range.
- **Finding 21 (no change):** The section is about the states of a case, and there is no new one.
