---
docType: review
layer: project
reviewType: slice
slice: carry-on
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/325-slice.carry-on.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 861ccb1d63af8b6f179b388639441fd1f6f41d8b
reviewedBlob: f24819fb34831011e40fcda2eb18d3e6783b3ad0
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 83
injected:
  - key: input
    path: "project-documents/user/slices/325-slice.carry-on.md"
    chars: 55236
    sha256: ccc393a1b54a1553a8ec9276c74aadb773faec9dfe0e86705abcd2611c63ea37
    whole: true
  - key: against
    path: "project-documents/user/architecture/320-arch.stand-in.md"
    chars: 38984
    sha256: 4d1392b9f56269e7edf805e9c513078fa906634183cff51de588a683d288e3e3
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/operations/guarded_actions.py"
  - "src/amoeba/operations/grants.py"
  - "src/amoeba/store/case_values.py"
  - "src/amoeba/operations/steps/cases.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/store/case_ends.py"
  - "src/amoeba/cli/stand_in_case.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/turn_decisions.py"
  - "src/amoeba/upstream/squadron/run_list.py"
  - "src/amoeba/upstream/squadron/launch.py"
  - "src/amoeba/upstream/squadron/resume_argv.py"
  - "src/amoeba/upstream/context_forge/plan_read.py"
  - "src/amoeba/upstream/context_forge/target_read.py"
  - "src/amoeba/operations/user_words.py"
  - "project-documents/user/architecture/320-slices.stand-in.md"
  - "src/amoeba/store/case_sessions.py"
  - "src/amoeba/operations/needs_you_models.py"
  - "src/replay/prompts_hash.py"
  - "tests/test_import_boundaries.py"
  - "src/amoeba/store/cases.py"
  - "src/amoeba/upstream/squadron/checkpoint_kind.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/operations/shown_commands.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/store/machine_removal.py"
searches:
  - "list_files project-documents/user/**/*320* in ."
  - "grep DOOR_VERSION|SCHEMA_VERSION|TICK_BOUND_SECONDS|MAX_CALL_SECONDS in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep stand_in_decides|session_stale_seconds|session_silent_seconds|case_open_days|case_keep_days|judge_turn_seconds|judge_max_cost_usd|judge_check_model|judge_model|model_seconds in /Users/manta/source/repos/manta/amoeba/src"
  - "grep DOOR_VERSION\\s*[:=]|TICK_BOUND_SECONDS\\s*=|MAX_CALL_SECONDS\\s*=|EXPECTED_SCHEMA_VERSION\\s*[:=]|^TICK_TIMES|CALL_BOUND_SECONDS\\s*= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\b325\\b in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "grep class GrantKind|class BasisKind|class Authority|AUTHORITY_OF|AUTHORIZED_BY|def can_grant|_RULES\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\bwake\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def sweep_cases|def close_|def .*sweep|def sweep in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep model_seconds|120|timeout|HOOK|hook_seconds|TURN_SECONDS in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep STAND_IN_TIMEOUT|timeout=|_entry\\(|\"Stop\"|StopFailure|stand-in in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep STEP_CALLS|WRITING_STEPS|STEP_FUNCTIONS|STEP_MODELS|SERVED_OPERATIONS|def live_session_of|def read_target|def plan_read|def read_plan|def target_read in /Users/manta/source/repos/manta/amoeba/src"
  - "grep --run-id|--background|--resume|--timeout|REVIEW_GATE|\"validate\"|\"build\"|\"slices\"|\"gate\"|liveness|\"params\"|run_exists|started in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream"
  - "list_files **/squadron/**/run_outcome.py in /Users/manta/.local/share/uv/tools"
  - "list_files **/context_forge/**/gate*.py in /Users/manta/source/repos/manta/amoeba/.venv/lib"
  - "grep run_exists|not_found|\"started\"|sq:monitor|--background|BACKGROUND in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files tests/**/{stand_in_turn.py,looking_claude.py,schema_29.py,schema_30.py,test_migration_030.py,test_migration_029.py,test_contract_docs.py,test_vocabulary_pinning.py,test_mandate*.py,carry*} in /Users/manta/source/repos/manta/amoeba"
  - "list_files {docs/cli-contract.md,docs/mcp-server.md,docs/store-contract.md,docs/hub-setup.md,scripts/update_live.py,src/amoeba/store/mandates.py,src/amoeba/store/vocabulary.py,src/amoeba/operations/stand_in_check.py,src/amoeba/operations/plan_read.py,src/amoeba/upstream/context_forge/plan_read.py,src/amoeba/up\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep \"validate\"|validate design|pending-pm|pending_pm|REVIEW_GATE|\"build\"|phase.*instruction|complete in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/context_forge"
  - "grep unnumbered|no number|index|number in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/context_forge/plan.py"
  - "grep class SliceNotice|class NoticeEvent|AGED|CARRY|class Stalls|class CaseView|mandate|page_only|PAGE_ONLY in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def send_words|def record_words|def typed_words|def confirm\\b|def ask_plain|def decide\\b|class Stalls|def answer_case|def dismiss|def live_session_of\\b|def sweep_cases|LAPSE_JUDGEMENTS\\s*[:=]|SELECT_CASES_DUE\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep add_parser|add_command\\(|\"--recommended\"|\"--reads|def main|\"prune\"|\"rm\"|\"said\"|\"needs-you\"|\"list\" in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep \"--recommended\"|\"needs-you\"|\"settings.json\"|add_command\\(\\s*\"rm\"|\"rm\"|\"carry|\"said\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep recommended|needs.you|needs_you|\"answer\"|\"dismiss\"|\"carry in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep ^\\s*\\*\\*Relative Effort|^\\s*\\*\\*Risk Level in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "grep replay|baseline_hash|REPLAY in /Users/manta/source/repos/manta/amoeba"
  - "grep Authority|GrantKind|BasisKind|GuardedAction|\"words\"|\"rule\"|\"nothing\"|def prompts_hash|sha256|hash in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep import|boundar|forbid|amoeba\\.(store|wire|operations|cli) in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep judgment|look_up|'said'|'standing'|'rule' in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep BasisKind|GrantKind|Authority\\b|NoticeEvent|CaseEntryPoint|CaseReason|CaseClosedReason|CaseNeeds|CaseState in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep CHECK|CREATE TABLE|CREATE TRIGGER|REFERENCES in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/030_case_answers.sql"
  - "grep CREATE TABLE|CHECK \\(|kind in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/029_case_orders.sql"
  - "grep based_on|basis|bases in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep Go back a version|AMOEBA_LIVE_CHANNEL_MODEL|reads-order|--reads|def mark|AGENT_|marked as|agent's text|MARK in /Users/manta/source/repos/manta/amoeba"
  - "list_files {page/src/needs-you,page/src/session,page/src/data,page/fixtures,tests/browser,tests/hub,tests/live/stand_in} in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/needs-you/*.{tsx,ts} in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/browser/**/*.py,tests/hub/**/*.py,tests/live/stand_in/**/*.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep not_converging|loop_exhausted|awaits_human|class HubUnreachableError|UPGRADE_COMMAND\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep not_converging|not converging in /Users/manta/source/repos/manta/amoeba"
  - "grep settings\\.json|\\.claude|Path\\.home\\(\\)|expanduser in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep def run_stand_in|def turn_end|if not hands_off|def main|return judge\\(|judge\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_command.py"
  - "grep settings|claude_settings|CLAUDE_SETTINGS|def apply_hooks|def settings_path|home in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/claude_hooks.py"
  - "grep settings|def claude_settings|CLAUDE_HOME|\\.claude|user_settings in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/init_command.py"
  - "grep def .*settings.*path|SETTINGS|settings_file|claude_dir|CLAUDE_CONFIG in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep CLOSE_CASES|CLOSE_CASE\\b|SELECT_AGING_QUESTIONS in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/sql_cases.py"
  - "grep TICK_TIMES|def _run|times=|DoorTimes|door_times in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep --steps|--reads|add_argument\\(\"--stop|\"end\"|\"say\" in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep \"case:|case:\\{|\\\"case:\\\"|startswith\\(\\\"case|CASE_PREFIX|\\\"said\\\"|add_command\\(\\s*commands,\\s*\\\"said|SAID_COMMAND in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep squadron|context[-_]forge|^version|0\\.26|0\\.19 in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep 0\\.10\\.0 in /Users/manta/source/repos/manta/amoeba"
  - "list_files project-documents/user/slices/32[34]-*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep ^TABLES|^STORE_TABLES|^RECORD_TABLES|^COLUMN_REASONS|^ENUM_FOR_COLUMN|CASE_TABLES|def adopt_tables|TABLE_ORDER in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def remove_member|def rm_member|def close_machine_work|def remove_machine|RENAME_CASE_MACHINE|def remove\\w*\\(|member_removed|MEMBER_REMOVED in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep MAX_CALL_SECONDS|LOAD_BOUND|load_bound in /Users/manta/source/repos/manta/amoeba"
  - "grep environ|getenv|AMOEBA_LIVE_[A-Z_]+ in /Users/manta/source/repos/manta/amoeba/tests/live/stand_in"
sectionsInDocument: 42
sectionsCovered: 38
sectionsNotCovered:
  - "D2 \u2014 Given in a session: his record, and a second reading of it"
  - "D3 \u2014 Given on the page, and stopped from anywhere"
  - "D7 \u2014 A hold is a case, and what lifts it"
  - "D8 \u2014 What he writes in the session is read before the next step"
effort: xhigh
turns: 84
promptTokens: 9492029
cachedTokens: 9162707
cacheWriteTokens: 329234
completionTokens: 209653
durationSeconds: 875.4
costUsd: 1.214258
costBasis: provider
runId: run-20261231-p456-60cda060
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: architecture
    summary: "A case opened before the claim does not hold the next step"
    location: "project-documents/user/slices/325-slice.carry-on.md:222-234"
  - id: F002
    severity: concern
    category: sequencing
    summary: "Row 11 does not cover a stop whose phase is already done"
    location: "project-documents/user/slices/325-slice.carry-on.md:231"
  - id: F003
    severity: concern
    category: sequencing
    summary: "An entry added without a number after the giving is claimed as slice 1"
    location: "project-documents/user/slices/325-slice.carry-on.md:225"
  - id: F004
    severity: concern
    category: failure-modes
    summary: "Hub calls in the hook have no stated retry policy, so the 13-second budget is wrong"
    location: "project-documents/user/slices/325-slice.carry-on.md:242"
  - id: F005
    severity: concern
    category: state
    summary: "Any words typed in a held session close its case, and D7 reopens it after every remark"
    location: "project-documents/user/slices/325-slice.carry-on.md:287"
  - id: F006
    severity: concern
    category: state
    summary: "A dismissed hold is held with no case and no lift on the page"
    location: "project-documents/user/slices/325-slice.carry-on.md:287"
  - id: F007
    severity: concern
    category: state
    summary: "A session without `amoeba-mcp` is reported gone while its run is live"
    location: "project-documents/user/slices/325-slice.carry-on.md:313"
  - id: F008
    severity: concern
    category: existing-code
    summary: "`not_converging` is not a Squadron kind the code knows"
    location: "src/amoeba/upstream/squadron/checkpoint_kind.py:14-26"
  - id: F009
    severity: concern
    category: existing-code
    summary: "The store writer the design names cannot write the hold's case"
    location: "src/amoeba/store/cases.py:184-196"
  - id: F010
    severity: concern
    category: architecture
    summary: "A page give can name slices the plan does not have"
    location: "project-documents/user/slices/325-slice.carry-on.md:193"
  - id: F011
    severity: concern
    category: measurement
    summary: "The new instruction text is not replayed"
    location: "project-documents/user/slices/325-slice.carry-on.md:335"
  - id: F012
    severity: concern
    category: walkthrough
    summary: "Walkthrough step 7 uses `--steps`, which the design never defines"
    location: "project-documents/user/slices/325-slice.carry-on.md:544"
  - id: F013
    severity: concern
    category: integration
    summary: "Adoption and `hub empty` do not know the new tables, and joined mandates keep the local machine name"
    location: "project-documents/user/slices/325-slice.carry-on.md:473"
  - id: F014
    severity: concern
    category: integration
    summary: "Member removal is a Test Case with no caller in the design"
    location: "project-documents/user/slices/325-slice.carry-on.md:632"
  - id: F015
    severity: concern
    category: existing-code
    summary: "Printed commands are unquoted plain text, and the repo's builders are not reused"
    location: "project-documents/user/slices/325-slice.carry-on.md:316"
  - id: F016
    severity: concern
    category: proportionality
    summary: "Proportionality: the design restates itself and carries cuts it does not need"
    location: "project-documents/user/slices/325-slice.carry-on.md:447-458"
  - id: F017
    severity: note
    category: integration
    summary: "Machine removal does not end standing mandates"
    location: "project-documents/user/slices/325-slice.carry-on.md:103-118"
  - id: F018
    severity: note
    category: architecture
    summary: "The replay package is not in the component table"
    location: "project-documents/user/slices/325-slice.carry-on.md:103-120"
  - id: F019
    severity: note
    category: dependencies
    summary: "Prerequisites do not name the replay set (321)"
    location: "project-documents/user/slices/325-slice.carry-on.md:71"
  - id: F020
    severity: note
    category: verification
    summary: "External tool facts cannot be checked from this repo"
    location: "project-documents/user/slices/325-slice.carry-on.md:75-97"
  - id: F021
    severity: note
    category: integration
    summary: "New `run_list` fields must default to null"
    location: "project-documents/user/slices/325-slice.carry-on.md:85"
  - id: F022
    severity: note
    category: integration
    summary: "The mandate sweep is not wired into the callers of `sweep_cases`"
    location: "project-documents/user/slices/325-slice.carry-on.md:146"
  - id: F023
    severity: note
    category: integration
    summary: "The hook's print path and its early returns are not named"
    location: "project-documents/user/slices/325-slice.carry-on.md:124-130"
---

# Review: slice — slice 325

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] A case opened before the claim does not hold the next step

Row 2 holds the plan only for a case "this session opened since the last step was claimed", and line 234 says a case open before the claim "does not hold the plan up". The slice plan's success criterion says nothing starts "while … a case about its last step is open" (project-documents/user/architecture/320-slices.stand-in.md:156). The architecture says "(its leftovers included)" (320-arch.stand-in.md:190). The design also promises 329 that a leftover case "keeps the mandate waiting" (line 438). A leftover that the finished-run check opens before the next claim would not hold the step. Key row 2 on the case's own slice and phase or run, and keep the exception of test line 618 only if it is still wanted.

### [CONCERN] Row 11 does not cover a stop whose phase is already done

Row 11 holds when "the next step is at a stop he named". A stop is a slice and a phase (line 157). Test line 602 says a stop before a slice whose design exists "stops before its tasks", so a stop at `design` must hold at any later phase of that slice. Read literally, row 11 matches only the exact stop. With the design done, the next step is that slice's `tasks`, which does not match, so the stop is passed silently. Define "at a stop" in D1 and row 11 as that slice at that phase or a later one.

### [CONCERN] An entry added without a number after the giving is claimed as slice 1

D2 refuses an unnumbered entry only at giving (line 176). Row 5 holds `not_in_plan` when a number is not in the plan, and test line 601 expects `not_in_plan` "when it is added later". But line 95 says Context Forge gives such an entry "an index of its own, such as 1", and the parser requires `index` on every entry (`src/amoeba/upstream/context_forge/plan.py:71`). Index 1 is then in the plan, so row 5 does not fire. Row 12 claims it, and line 251 prints `sq run P5 1 --run-id …`, a run nobody named. That breaks the first design goal (320-arch.stand-in.md:36). Recognise an unnumbered entry on every read by what Context Forge reports, not by comparing with the initiative's index, and give it a row of its own. Test line 601 must then name the reason it produces.

### [CONCERN] Hub calls in the hook have no stated retry policy, so the 13-second budget is wrong

The time paragraph allows `TICK_BOUND_SECONDS` (13 s) per hub call and computes 120 − 13 − 13 − 2 = 92. That holds only for single-attempt calls. `TICK_BOUND_SECONDS` is one connect plus one read (`src/amoeba/wire/times.py:50`). The default door times retry for 30 s, so one call can take `CALL_BOUND_SECONDS`, 43 s (`times.py:23`). The hook already imports `TICK_TIMES` for its own calls (`src/amoeba/cli/stand_in_case.py:49`). `mandate_next` is a writing call, and the design never says which times the new hook calls use. A default-timed `mandate_next` can run past the 120-second hook limit and be killed after printing nothing. State that `mandate_look`, `mandate_terms` and `mandate_next` use `TICK_TIMES`.

### [CONCERN] Any words typed in a held session close its case, and D7 reopens it after every remark

`close_cases` closes every open for-PM case of a conversation when he writes there (`src/amoeba/store/case_ends.py:153-175`, `src/amoeba/store/sql_cases.py:133-137`). A hold's case is for-PM, so "thanks" or "what is the status?" closes it. D8 reads `neither` as "Stay held" (line 302), and line 287 then holds the mandate again "with a new case" at that turn's end. Every remark in a held session puts a new entry in "Needs you", and the Test Cases line at 615 expects the same reopening. The architecture's rule is that a case once closed does not come back (320-arch.stand-in.md:109). Exclude `mandate_held` cases from `close_cases` unless the reading lifts the hold.

### [CONCERN] A dismissed hold is held with no case and no lift on the page

Line 287 says "Dismissing on the page leaves the mandate held and takes the entry away." A held mandate with no open case is not in "Needs you", although the slice plan says a held mandate "sorts high in 'Needs you'" (320-slices.stand-in.md:149). The "Carrying on" row offers only [Stop] (lines 404-412). The only lifts left are typed words and age (`case_open_days`, 7 days). No walkthrough step or test covers this state. Refuse dismissal of a hold's case (answer only), or re-open the case on dismissal, or give the row a lift control.

### [CONCERN] A session without `amoeba-mcp` is reported gone while its run is live

D9 says a session with the hook and no `amoeba-mcp` "is never live, so it counts as gone" after `session_silent_seconds` (3600 by default, `src/amoeba/config/starter_config.yaml:20`). It then holds the mandate `session_ended` and shows `cd … && claude --resume …` (line 316). The design's sweep does not mention runs, and row 6 (line 226) applies only when `mandate_next` runs, which needs a turn end. A session that starts a build and waits in the background for an hour gets a command that would start a second session in the same checkout. Hold `session_ended` only when no run of the initiative is live, using the machine's last report as row 6 does, or count the session as live while its run is live.

### [CONCERN] `not_converging` is not a Squadron kind the code knows

Row 7 holds `review_failed` for `loop_exhausted` and `not_converging` (project-documents/user/slices/325-slice.carry-on.md:227). `CheckpointKind` has no `not_converging`, and the name appears only in this design. A kind the enum lacks becomes `UnknownKind`, which falls to "else `run_paused`", so a review that did not converge would show as a plain pause. The architecture maps a non-converging review to `loop_exhausted` (320-arch.stand-in.md:70). Use that, or add the kind with its source and a test, and say what row 7 does with `UnknownKind`.

### [CONCERN] The store writer the design names cannot write the hold's case

The hold's case must carry `asked`, `question`, `needs`, `recommendation` and `closes_at` (project-documents/user/slices/325-slice.carry-on.md:265-266), and "the case is opened with the hold" (line 144). The only writer for a for-PM case that nobody judges is `open_for_pm`. It takes a reason and two times, and writes no `needs`, `question` or `recommendation`. The 030 `CHECK` also requires `needs` to be set before `question` or `recommendation` (`src/amoeba/store/schema/030_case_answers.sql:80`). Name the store change: extend `open_for_pm`, or add a writer for a hold with those fields.

### [CONCERN] A page give can name slices the plan does not have

D3 says the hub "has no plan to check the numbers against. The first look does it" (line 193). The architecture says code checks "that the initiative and slices exist" when a mandate is made (320-arch.stand-in.md:188), and the slice plan says "Code checks that the parts exist" (320-slices.stand-in.md:145). A page give therefore becomes a mandate that holds at once with `not_in_plan`, when a mistyped number is the likely cause. Check the plan on the machine before the page's press, or keep the departure and say why in the design.

### [CONCERN] The new instruction text is not replayed

Line 335 says the new text appears only when a mandate exists, no replay entry has one, so the sample is not run and the text is measured only by live tests on invented messages. The architecture requires a replay for "every change to the instructions, the model or the guarded list" (320-arch.stand-in.md:240), and sets as a goal that "new instructions are run against questions he has already answered" (line 39). The hash test (`src/replay/prompts_hash.py:112-132`) shows that prompts without a mandate are unchanged. It says nothing about how the mandate text behaves on real questions. Give replay entries an invented mandate and run the sample with the text on, or record the exception in the architecture with its reason.

### [CONCERN] Walkthrough step 7 uses `--steps`, which the design never defines

Step 7 runs `carry two --reads go_on --steps 1`. `--steps` appears nowhere else in the design. `tests/stand_in_turn.py` has no `--steps` or `--reads` option; its subcommands are `say` and `end` (`tests/stand_in_turn.py:221-224`). The helper section (line 118) names `carry_fixture`, `carrying_session.py` and `looking_claude.py`, but not `stand_in_turn.py`, which gets a `carry` subcommand and new `end --reads` options (lines 481, 544). Define `--steps` on `carrying_session.py` (line 480), and list `stand_in_turn.py` as changed. As written, step 7 cannot run.

### [CONCERN] Adoption and `hub empty` do not know the new tables, and joined mandates keep the local machine name

Line 473 says "A laptop that joins a hub brings its mandates along, as it does its cases." The store's `STORE_TABLES` lists every table once with a kind, and a test holds it equal to a freshly migrated store (`src/amoeba/store/adoption.py:1-8, 40-69`). `mandates` and `mandate_steps` are not listed. Each needs a kind, and `RECORD` is right for both, as for `cases`, so `hub empty` deletes them (`EMPTIED_TABLES`, `adoption.py:75-79`). Adoption renames the copy's `local` machine in `said_records`, `messages` and `cases` (`adoption.py:91-98`, applied at `src/amoeba/hub/adoption_load.py:141`). `mandates.machine` (line 386) needs the same rename, or a joined laptop's mandates name a machine the hub does not know. Neither `store/adoption.py` nor `hub/adoption_load.py` is in the component table (lines 103-118).

### [CONCERN] Member removal is a Test Case with no caller in the design

Line 632 expects `amoeba rm` of a member to end its mandate as `member_removed`. The store step for removing a member is `remove_member` (`src/amoeba/store/programs.py:290`), and `MEMBER_REMOVED_REASON` already exists (`src/amoeba/store/vocabulary.py:286`). The design names neither the step nor the caller that ends the mandates in the same transaction. Name `remove_member`, add it to the component table, and say the mandate ends there.

### [CONCERN] Printed commands are unquoted plain text, and the repo's builders are not reused

The entry command `cd /repo && claude --resume <conversation> …` (line 316) and the step's `sq run` line (line 251) are shell text an agent runs. The directory is not quoted, so a checkout path with a space breaks the `cd`. The repo quotes values in command text (`src/amoeba/operations/shown_commands.py:50`). The Squadron launcher already builds `sq run <pipeline> <target> --run-id …` with value checks (`src/amoeba/upstream/squadron/launch.py:141-181`) and `sq run --resume` (`src/amoeba/upstream/squadron/resume_argv.py:22-30`). The design writes its own strings, and its resume command adds `--background` (line 253), which `resume_argv` does not produce. Reuse `build_argv` and `resume_argv`, quote the directory with `shlex.quote`, and say how `--background` is added.

### [CONCERN] Proportionality: the design restates itself and carries cuts it does not need

At 679 lines for an effort-5 slice, these can go or shrink:
- Functional Requirements (447-458) repeat the walkthrough (475-587) and the Test Cases (589-632). Keep one.
- `steps_left` (line 386) is stored but derived from the plan, so it drifts. Compute it in `list mandates` and on the page.
- D9's prose on a session with no `amoeba-mcp` and on `/clear` (lines 313, 319) is edge behaviour. Each is one Test Cases line.
- D10's "What the replay can say" (line 335) restates D10. One sentence and its test will do.
- D5's time arithmetic (line 242) can be one rule: hook calls use `TICK_TIMES`, and the judgement gets what remains of 120 s, less 2 s and 13 s per call still to make.
- "Development Approach" (650-662) repeats the walkthrough's order.
- The dismissal notice (lines 289-290, the `carry_on` event at 378 and 395, test line 623) adds a new event for one case. The lighter option is to refuse dismissal of a case a mandate waits on, so only an answer ends it.

### [NOTE] Machine removal does not end standing mandates

`close_machine_work` (`src/amoeba/store/machine_removal.py:27-52`) closes a removed machine's open questions and wakes. A standing mandate on that machine is not covered, so it ends by age after a `session_ended` hold whose command names a machine that is gone. An exit exists. Say what `hub rm` does with mandates.

### [NOTE] The replay package is not in the component table

D10 changes what the replay reads. `src/replay/records.py:13` types its records with `Authority` and `GuardedAction`, and `src/replay/prompts_hash.py` hashes the prompts. Neither is listed. List `src/replay/` and say whether the labels and grader need code changes or only test pins.

### [NOTE] Prerequisites do not name the replay set (321)

D10 measures with the replay built in 321, and the slice plan orders 321 before 323 (320-slices.stand-in.md:292). Prerequisites name 320, 323, 324, 383 and 386 only. Name 321, or say it is already in 0.10.0.

### [NOTE] External tool facts cannot be checked from this repo

The Squadron and Context Forge facts (`--background`, `started: false`, `run_exists`, `REVIEW_GATE_BLOCKED`, `cf validate design … pending`, the index of an unnumbered entry, `sq runs list --project`) appear nowhere in `src/amoeba`, except that `run_list.py` and `run_outcome.py` read `sq`'s output. The launcher uses `Popen` (`src/amoeba/upstream/squadron/launch.py:184-215`). I could not run `sq` or `cf`, or read their source from here. These facts rest on the design's own trial on 20261231. Check them against the installed versions before the tasks are written.

### [NOTE] New `run_list` fields must default to null

Every `_Entry` key without a default is required (`src/amoeba/upstream/squadron/run_list.py:95-108`). A listing from a Squadron without `params` or `liveness` would then fail the whole parse as a `RunListProblem`. The design says `run_list.py` "gains both" but not that they default to null.

### [NOTE] The mandate sweep is not wired into the callers of `sweep_cases`

Line 146 says the mandate sweep runs "in the same transaction" as the case sweep, and names no caller. `sweep_cases` is called from at least `operations/steps/cases.py:90`, `operations/steps/said.py:28`, `operations/write_to_session.py:182` and `operations/answer_case.py:178`. Call the mandate sweep from inside `sweep_cases`, or list every caller.

### [NOTE] The hook's print path and its early returns are not named

The step is printed "after the judge" (line 126). But `run_stand_in` prints only a `Decision` (`src/amoeba/cli/stand_in_command.py:290-294`), and `judge()` returns early in four places (`stand_in_command.py:126-136, 152-153`) before any mandate check. Name the new print path, and say where the carry check sits relative to those returns.

### Run Digest

- Response length: 31490 chars
- Response is newline-free: no
- Tool calls made: 83
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 84
- Tokens — prompt / cached / cache write / completion / reasoning: 9492029 / 9162707 / 329234 / 209653 / not computed
- Duration: 875.4 s
- Cost: $1.21 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 23
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 23
- Finding-shaped matches — surviving validation: 23

## Resolution

Design: `project-documents/user/slices/325-slice.carry-on.md`, revised 20261231. No further review was run.

1. **Fixed.** D5 now says that "the last step" is the one claimed before the one in question, so what its work left over is asked after that claim and holds the next. The timing was already so; the wording hid it. The entry for 329 says that 329 adds the cases of the claimed step's run to row 2.
2. **Fixed.** D1 and row 11: a stop is reached by its phase and by any later phase of that slice.
3. **Fixed.** Row 5 looks for an entry with no number at every read and holds as `unnumbered`, a new reason. It is still told by an index below the initiative's: Context Forge 0.19.39 knows which entries have none, but its JSON does not say. The test case is split in two.
4. **Fixed.** D5: every call of the hook uses `TICK_TIMES`, one attempt. A lost reply of `mandate_next` is in the test cases.
5. **Fixed.** D7: writing in the session does not close a hold's case. It closes only when the reading of his words lifts the hold.
6. **Fixed.** D7: a case that a mandate waits for cannot be dismissed (`mandate_waits`). The page offers "Stop carrying on" there.
7. **Fixed.** D9: no `session_ended` while the machine's last report has the claimed step's run as running.
8. **Fixed.** `not_converging` is a kind of Squadron 0.26.15 (`pipeline/pause_kind.py`). `CheckpointKind` gains it, and row 7 says that a kind this code does not know is `run_paused`.
9. **Fixed.** D7 names a writer of its own, `open_mandate_case`, which also takes the mandate's machine.
10. **Fixed.** The departure is kept, with its reason in D3: the hub has no checkout, and the machine checks the numbers at the first look, before any step is claimed.
11. **Fixed.** D10: the sample is replayed with an invented mandate in every prompt (`run --mandate`) before the merge, against 324's run. It is step 12 of the walkthrough.
12. **Fixed.** `--steps` and `--reads` are defined for `carrying_session.py`, and the changed helpers are in the component table.
13. **Fixed.** Both tables are listed as `RECORD`, and the load renames `mandates.machine`. Both files are in the component table.
14. **Fixed.** `set_up_remove.py` ends the mandates after `remove_member`, in the same transaction.
15. **Fixed.** D6 and D9: the commands come from `build_argv` and `resume_argv` with `--background` added, and are quoted with `shlex`.
16. **Fixed in part.** Cut: most functional requirements, the time arithmetic, the `/clear` and no-`amoeba-mcp` prose (now test cases), the numbered development approach, and the `carry_on` notice with the rebuild of `messages`. Kept: `steps_left`, since the hub has no plan to count from; it is stated to be as of the last look.
17. **Deferred to the task breakdown (note).** Such a mandate has an exit already, by age or `carry_stop`.
18. **Fixed (note).** The replay files are in the component table, because finding 11 changes them.
19. **Fixed (note).** 321 is named under the prerequisites.
20. **Rejected (note).** The facts were tried on 20261231 against the installed versions. In this round the parser of Context Forge and the pause kinds of Squadron were read again in their installed source.
21. **Deferred to the task breakdown (note).** Null defaults are how `run_list.py` treats its newer keys already.
22. **Deferred to the task breakdown (note).** The design says "in the same transaction"; where the call goes is a detail of the code.
23. **Deferred to the task breakdown (note).** The data flow gives the order: after the judge, and only when no decision is printed.
