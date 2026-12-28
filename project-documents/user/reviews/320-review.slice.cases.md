---
docType: review
layer: project
reviewType: slice
slice: cases
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/320-slice.cases.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: 1975704721e2f75bbba0d31b917632e6e179f5da
reviewedBlob: 0674e6dea16af9b3c87e9c494036f9fd55460348
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/320-slice.cases.md"
    chars: 38101
    sha256: 368bc42bd152d6f56c702fde713df8b258263fd03a9147e0f35d161e2144d682
    whole: true
  - key: against
    path: "project-documents/user/architecture/320-arch.stand-in.md"
    chars: 37263
    sha256: 32092508588848a4fe1b527720c0849a53ff2e5f132a6938f087e6b083a70ecc
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "project-documents/user/architecture/320-slices.stand-in.md"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/cli/claude_hooks.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/operations/turn_decisions.py"
  - "src/amoeba/cli/stand_in_said.py"
  - "src/amoeba/operations/steps/said.py"
  - "src/amoeba/store/message_sweep.py"
  - "tests/test_import_boundaries.py"
  - "tests/operations/test_said_not_precedent.py"
  - "src/amoeba/operations/mark_read.py"
  - "src/amoeba/store/decisions.py"
  - "src/amoeba/store/vocabulary.py"
  - "tests/test_json_unchanged_269.py"
  - "src/amoeba/answering/rule_entries.py"
  - "src/amoeba/answering/import_follow.py"
  - "src/amoeba/answering/source_reads.py"
  - "src/amoeba/answering/rule_imports.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/wiring.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "src/amoeba/operations/stand_in_said.py"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/answering/values.py"
  - "src/amoeba/answering/settings.py"
  - "src/amoeba/answering/__init__.py"
  - "src/amoeba/answering/passage_types.py"
  - "src/amoeba/operations/steps/models_said.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/store/adoption.py"
  - "src/amoeba/cli/record_said_command.py"
  - "src/amoeba/store/said.py"
  - "tests/operations/test_turn_decisions.py"
  - "tests/load/session_load.py"
  - "docs/hub-setup.md"
searches:
  - "list_files src/amoeba/answering/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION\\s*=|EXPECTED_SCHEMA_VERSION\\s*=|STAND_IN_TIMEOUT|TICK_BOUND_SECONDS|MAX_TICK_SECONDS|MAX_GAP_SECONDS in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION\\s*[:=]|STAND_IN_TIMEOUT\\s*[:=]|TICK_BOUND_SECONDS\\s*[:=]|MAX_TICK_SECONDS\\s*[:=]|MAX_GAP_SECONDS\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep DOOR_VERSION\\s*[:=]|EXPECTED_SCHEMA_VERSION\\s*[:=]|STAND_IN_TIMEOUT\\s*[:=]|TICK_BOUND_SECONDS\\s*[:=]|MAX_TICK_SECONDS\\s*[:=]|MAX_GAP_SECONDS\\s*[:=] in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/**/stand_in*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep answering in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/operations/turn_decisions*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep stand-in|LOG_DIR_NAME|prune_after_days|logs in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/prune.py"
  - "grep ^\\s*(from amoeba\\.answering|import amoeba\\.answering|from \\.+answering) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/operations/{answering_run,answering_settle,member_answering,pause_claim,pause_context,pause_existing,program_sources,resume,standing_fit,standing_sources,steps/settle,rules_gather,rules_choice,decisions,decisions_models,mark_read,activity*}.py in /Users/manta/source/repos/manta/amoeba"
  - "grep ^def |^class |project_of|project_details in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/here.py"
  - "grep apply_hooks\\(|claude/settings|settings\\.json|CLAUDE_CONFIG_DIR|AMOEBA_HOME in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files {tests/live/stand_in,tests/browser,tests/load,tests/stand_in_turn.py,scripts/update_live.py,docs/cli-contract.md,docs/mcp-server.md,docs/store-contract.md,docs/config-contract.md,docs/hub-setup.md,src/amoeba/config/starter_config.yaml,src/amoeba/config/setting_types.py,src/amoeba/store/decisions.py,\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep TICK_PERIOD_SECONDS\\s*[:=]|fifty|FIFTY|SESSIONS\\s*[:=]|5_?000|SEED|= 50\\b in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep gather_standing|_place\\b|_reaching|gather_said|_session_records|LOG_DIR_NAME|JUDGE_MODEL|JUDGE_TIMEOUT_SECONDS|ask_model|append_day_line|could not be read|stand-in/|\"stand-in\"|prune_after_days in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep pm_marker|last_seen|CREATE TABLE said_records|entry_uuid in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep class ActivityKind|class ActivityEvent|class DeliveryEvent|ACTIVITY|class Door\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/vocabulary.py"
  - "grep EXPLAIN|USING INDEX|SEARCH in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep BASELINE_CALLS|OperationName\\.|\"decisions\"|\"mark_read\"|\"activity\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ActivityEvent|ActivityKind|KIND_OF_EVENT|ACTIVITY_KINDS|MESSAGE_ENDED in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep sweep_due|message_sweep\\.sweep|\\bsweep\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^\\s*(from|import) (amoeba|\\.) in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering"
  - "grep ^def rules_choice|^def |^class |^[A-Z_]+ *(: *Final)?\\s*= in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/member_answering.py"
  - "grep ^from|^import|^    [A-Za-z_]+,$ in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering/passages.py"
  - "grep ^def |^class |^[A-Z_]+\\b.*=|^[A-Z][A-Za-z]+ =  in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering/passages.py"
  - "grep \"--kind\"|\"--through\"|\"mark-read\"|\"--text\"|\"--remove-hooks\"|\"--since\"|\"--session\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep PROTECTED_LOG_DIRECTORIES|said_keep_days|prune_after_days: in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep restore|backup in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "list_files {src/amoeba/cli/render/activity_record.py,src/amoeba/cli/registration_arguments.py,src/amoeba/mcp/tools.py,src/amoeba/hub/adoption_load.py,src/amoeba/store/adoption.py,src/amoeba/operations/steps/dispatch.py,src/amoeba/operations/steps/models.py,src/amoeba/operations/steps/models_said.py,src/amoeba/\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep judgement|Judgement|verdict in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_report.py"
  - "list_files {page/src/activity/*,page/src/data/*,tests/browser/*.py,tests/load/*.py,tests/live/stand_in/*.py,tests/hub/*.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep def turn_end|Verdict|SETTLED|FOR_PM|judgement is|judgement\\b.*None in /Users/manta/source/repos/manta/amoeba/src"
  - "grep example_values|def _add_missing|starter|missing in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep def turn_end\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def invoke\\(|door_times: DoorTimes|door_times=|CALL_BOUND_SECONDS|raise .*Door|DOOR_VERSION|def _check_door|OPERATIONAL_ERRORS\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def said_of_session|def standing_reaching|def said_at_place|def record_said|def delete_expired_said|def said_session in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep ^(class|def) |^[A-Z][A-Za-z_]* *(: *[A-Za-z\\[\\], ]+)?=|^[A-Z_]{3,} *(: *\\w+)? *=  in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering"
  - "grep said_records|RECORD_TABLES|record_tables|machine_name|laptop in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep (?i)(guide request|request to (the )?ai-project-guide|send.*request.*guide|issue.*ai-project-guide|ai-project-guide.*(issue|request)) in /Users/manta/source/repos/manta/amoeba/project-documents/ai-project-guide"
  - "list_files src/amoeba/answering/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION\\s*=|EXPECTED_SCHEMA_VERSION\\s*= in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "grep amoeba\\.answering|from \\.\\.?answering|from amoeba import answering in /Users/manta/source/repos/manta/amoeba"
  - "grep EXPECTED_SCHEMA_VERSION|^DOOR_VERSION|DOOR_VERSION:\\s*\\w+\\s*=|DOOR_VERSION\\s*=\\s*\\d in /Users/manta/source/repos/manta/amoeba/src"
  - "grep TICK_BOUND_SECONDS|STAND_IN_TIMEOUT|MAX_TICK_SECONDS|MAX_GAP_SECONDS|five|TURN_LIMIT|turn_limit|MAX_SENT_BACK|sent_back in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/**/*stand_in*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/**/{turn_decisions,said,said_record,message_sweep,adoption,adoption_load,prune,claude_hooks,decisions,mark_read,case_values,vocabulary,setting_types,answer_values,user_config}.py in /Users/manta/source/repos/manta/amoeba"
  - "grep record-said|RECORD_SAID|record_said|SAID_RECORD|said_record in /Users/manta/source/repos/manta/amoeba/src"
  - "grep seconds|SECONDS|_MAX|keep|KEEP|expires|EXPIRES|days|DAYS in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/said.py"
  - "grep prune_after_days|PRUNE|stand-in|LOG_DIR|day_log|append_day_line in /Users/manta/source/repos/manta/amoeba"
  - "grep ^\\s*(from|import)\\s+amoeba\\.answering|^\\s*from\\s+amoeba\\s+import\\s+.*answering in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^(from|import) |^    [A-Za-z_]+,?$|^\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering"
  - "grep ^(def |class |[A-Z_][A-Z_0-9]* *(:[^=]+)?=) in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering/passages.py"
  - "grep ^(def |class |[A-Z_][A-Z_0-9]* *(:[^=]+)?=) in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering/standing_passages.py"
  - "grep import|rules_document|committed|read_committed|rule_imports|source_reads in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/rules_document.py"
  - "grep [\"']amoeba\\.(answering|operations\\.(rules_gather|stand_in|turn_decisions|prune|decisions|mark_read|said))[\\w.]*[\"'] in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS|5_000|5000 in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "list_files {tests/live/stand_in,tests/live/answering,tests/browser,tests/hub,docs}/**/*.{py,md} in /Users/manta/source/repos/manta/amoeba"
  - "grep test_json_unchanged_269|def test_.*activity.*index|index in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep stand_in|stand-in|append_day_line|LOG_DIR_NAME|JUDGE_MODEL|JUDGE_TIMEOUT|ask_model|gather_standing|_session_records|_place|_reaching|TICK_TIMES in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def append_day_line|append_day_line\\(|from amoeba\\.cli\\.day_log|cli\\.day_log in /Users/manta/source/repos/manta/amoeba"
  - "grep TICK_PERIOD_SECONDS\\s*[:=]|REAL_TICK_SECONDS\\s*[:=]|fifty|FIFTY|SESSIONS\\s*[:=]|sessions\\s*=\\s*\\d+|= 50\\b in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep patch|monkeypatch|setattr|LOG_DIR|stand-in\"|\"stand-in|day|JUDGE|gather_standing|ask_model|output-format|list.*standing in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep prune_after_days|def fill_missing|def write_starter|starter|STARTER|def load_|class .*Config|answer_limit|passages_max_chars|authorize_items|max_cost_usd|model in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep fill_missing|update_live|hub_init|plan_hub_init|add missing|missing keys in /Users/manta/source/repos/manta/amoeba"
  - "list_files {scripts/update_live.py,docs/hub-setup.md,docs/config-contract.md,docs/store-contract.md,docs/cli-contract.md,docs/mcp-server.md,src/amoeba/config/starter_config.yaml,src/amoeba/store/schema/027*,src/amoeba/cli/research*} in /Users/manta/source/repos/manta/amoeba"
  - "grep restore|Restore|backup in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep backup|update_live|migrat in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep door_times|keeps_result|retry_seconds|CALL_BOUND_SECONDS|def invoke in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep UNKNOWN_ADVICE|WRITING_STEPS|WRITING_CALLS|SAID_RECORD|\"said_record\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep pm_marker|read_through|previous|current|through|since|program in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/mark_read.py"
  - "grep class ActivityKind|class ActivityEvent|class .*Kind\\(|ACTIVITY|SAID|MESSAGE|\"said\"|\"message\"|\"decision\"|\"answer\"|\"activity\"|\"request\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/vocabulary.py"
  - "grep pm_marker in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep ^def test_|^[A-Z_]+ *[:=].*(json|CAPTURED|capture)|decisions|mark_read|activity|standing|needs_you|DOOR|capture in /Users/manta/source/repos/manta/amoeba/tests/test_json_unchanged_269.py"
  - "grep def test_|one.switch|closed|CLOSED in /Users/manta/source/repos/manta/amoeba/tests/hub/test_one_switch.py"
  - "grep answering|committed|packages|include|hatch|setuptools|\\[tool\\. in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep empty|already|refuse|not empty|EMPTY|records already in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/adoption_load.py"
  - "grep BASELINE_CALLS|def capture|OperationName\\.|\"(decisions|activity|mark_read|needs_you|status|list|standing)\"|\\(\\s*\"[a-z_ ]+\"\\s*, in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep BASELINE_CALLS\\s*[:=]|def capture\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep LIMIT|SELECT_STANDING_REACHING|STANDING_REACHING in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep cut_passages\\(|file_pieces\\(|parse_git_date\\(|format_utc\\(|_front_matter_end\\(|PlanRow\\b|select_plan_files\\(|match_rules_entry\\(|glob_matches\\(|fence_after\\(|normalized_citations\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \"--text\"|\"--kind\"|\"--through\"|\"--cases|\"--session\"|\"--remove-hooks\"|AMOEBA_HOME|\"standing\"|\"said\"|\"record-said\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep FRESH_SECONDS|wait_seconds\\s*[:=]|poll_seconds\\s*[:=]|AMOEBA_HOME in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep OPERATIONAL_ERRORS\\s*[:=]|Behind the hub|upgrade this client|AHEAD_OF_THE_HUB|class HubRefusedError|class .*Refused.*Error in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep OPERATIONAL_ERRORS|NO_HUB_DOOR_VERSION|door_version|DOOR_VERSION|version_refused|too_new|newer in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep is_ahead_of_hub|def is_behind|door_version.*(>|<|!=)|DoorVersion.*(refus|older|behind)|HubRefusedError\\(|refuse.*door in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep add_argument\\(|nargs|metavar|positional|kind:|view|\"record\"|RECORD_VIEW|VIEW in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/registration_activity.py"
  - "list_files {page/src/activity,page/src/data,src/amoeba/hub/page}/**/*.{ts,tsx} in /Users/manta/source/repos/manta/amoeba"
  - "grep def rules_choice|rules_choice\\(|def gather_rules|rules_gather|RULES in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {src/amoeba/cli/render/activity.py,src/amoeba/cli/render/activity_record.py,src/amoeba/cli/registration_arguments.py,src/amoeba/mcp/tools.py,src/amoeba/cli/render/simple.py,src/amoeba/operations/activity_record.py,src/amoeba/operations/steps/dispatch.py,src/amoeba/operations/steps/models.py,src/amoe\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep recent_lines|LOG|day|declin|may_decide|worked_since|def test_ in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep _NEWEST_FIRST|SESSION_SAID|SAID_SESSION_LIMIT|= 20\\b|HANDOFF|200\\b|ASKED_MAX|ASKED_CHARS|ASKED in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep said_of_session|def said_of|fill_missing_keys in /Users/manta/source/repos/manta/amoeba"
  - "grep starter|missing|fill_|write_starter|user_config|config\\.yaml|CONFIG in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/hub_init_command.py"
  - "grep starter|missing|fill_|write_starter|user_config|config\\.yaml|CONFIG in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/init.py"
turns: 149
promptTokens: 13961984
cachedTokens: 13344700
cacheWriteTokens: 617148
completionTokens: 391182
durationSeconds: 1626.7
costUsd: 2.039123
runId: run-20261228-p456-00571084
squadronVersion: 0.26.9
findings:
  - id: F001
    severity: concern
    category: walkthrough
    summary: "The verification walkthrough has dead ends that the fixture cannot produce"
    location: "project-documents/user/slices/320-slice.cases.md:477-481"
  - id: F002
    severity: concern
    category: error-handling
    summary: "A machine still on the old release decides without standing answers during the upgrade window"
    location: "src/amoeba/cli/stand_in_command.py:154-175"
  - id: F003
    severity: concern
    category: error-handling
    summary: "The 120-second budget depends on a timeout the design does not set, and the arithmetic is off"
    location: "src/amoeba/wiring.py:176-183"
  - id: F004
    severity: concern
    category: error-handling
    summary: "Declining a decision has no failure path"
    location: "project-documents/user/slices/320-slice.cases.md:115"
  - id: F005
    severity: concern
    category: boundary
    summary: "The move list leaves imports that the new direction rule forbids"
    location: "project-documents/user/slices/320-slice.cases.md:163-164"
  - id: F006
    severity: concern
    category: tests
    summary: "Existing hook tests break, and the design does not name them"
    location: "tests/cli/test_stand_in_standing.py:21"
  - id: F007
    severity: concern
    category: under-specification
    summary: "The judge's reply is parsed as if it were the verdict, but the design changes it to an envelope"
    location: "src/amoeba/cli/stand_in_command.py:218-219"
  - id: F008
    severity: concern
    category: error-handling
    summary: "`prune` keeps no stand-in log files"
    location: "src/amoeba/operations/prune.py:93-112"
  - id: F009
    severity: concern
    category: state
    summary: "A session reports WORKING when the decision was not delivered"
    location: "src/amoeba/cli/turn_events.py:88-95"
  - id: F010
    severity: concern
    category: contract
    summary: "The store-contract test would reject the new columns under the reasons the design implies"
    location: "tests/store/test_schema_holds_no_mirrored_state.py:330-338"
  - id: F011
    severity: concern
    category: contract
    summary: "`decisions` would show the PM's words, which a rule in 271 forbids for precedent"
    location: "tests/operations/test_said_not_precedent.py:67-96"
  - id: F012
    severity: concern
    category: state
    summary: "Read-time state and stored state disagree on closing and expiry"
    location: "project-documents/user/slices/320-slice.cases.md:237"
  - id: F013
    severity: concern
    category: proportionality
    summary: "Proportionality: the case view and the agent's case number go beyond what the 320 plan asks for"
    location: "project-documents/user/slices/320-slice.cases.md:241"
  - id: F014
    severity: concern
    category: under-specification
    summary: "The request to `ai-project-guide` has no channel"
    location: "project-documents/user/slices/320-slice.cases.md:575-577"
  - id: F015
    severity: concern
    category: boundary
    summary: "The steps guard does not follow the file reader out of `answering`"
    location: "project-documents/user/slices/320-slice.cases.md:171"
  - id: F016
    severity: concern
    category: state-machine
    summary: "A settled case whose reply was lost cannot be corrected"
    location: "project-documents/user/slices/320-slice.cases.md:192"
  - id: F017
    severity: concern
    category: scope-verification
    summary: "A plan success criterion for pruning is missing from the design"
    location: "project-documents/user/slices/320-slice.cases.md:419"
  - id: F018
    severity: concern
    category: verification
    summary: "The load gap bound does not match the cadence it is paired with"
    location: "project-documents/user/slices/320-slice.cases.md:436"
  - id: F019
    severity: concern
    category: contract
    summary: "The `here` field does not say how \"no project\" is sent"
    location: "project-documents/user/slices/320-slice.cases.md:288"
  - id: F020
    severity: note
    category: architecture
    summary: "D10 misstates the parent document"
    location: "project-documents/user/slices/320-slice.cases.md:270"
  - id: F021
    severity: note
    category: tests
    summary: "A decision with no case number is described as both \"declined\" and \"no case changes\""
    location: "project-documents/user/slices/320-slice.cases.md:538"
  - id: F022
    severity: note
    category: under-specification
    summary: "The triggers for `turn_limit` and `other_hook` are not in the data flow"
    location: "project-documents/user/slices/320-slice.cases.md:113-120"
  - id: F023
    severity: note
    category: error-handling
    summary: "A lost reply leaves two cases for one question"
    location: "project-documents/user/slices/320-slice.cases.md:192"
  - id: F024
    severity: note
    category: under-specification
    summary: "Adoption needs its own rename for `cases`"
    location: "project-documents/user/slices/320-slice.cases.md:105"
  - id: F025
    severity: note
    category: under-specification
    summary: "The hub's switch is not specified"
    location: "project-documents/user/slices/320-slice.cases.md:256"
  - id: F026
    severity: note
    category: boundary
    summary: "Step 4 should name the `here` function"
    location: "project-documents/user/slices/320-slice.cases.md:116"
  - id: F027
    severity: note
    category: tests
    summary: "The load bounds do not say what they measure"
    location: "project-documents/user/slices/320-slice.cases.md:436"
  - id: F028
    severity: pass
    category: verified
    summary: "The current values the design cites are as stated"
    location: "project-documents/user/slices/320-slice.cases.md:254"
  - id: F029
    severity: pass
    category: verified
    summary: "D1's pause-path list matches the modules that still import from `answering`"
    location: "project-documents/user/slices/320-slice.cases.md:173"
  - id: F030
    severity: note
    category: accuracy
    summary: "The `other_hook` reason describes the wrong trigger"
    location: "project-documents/user/slices/320-slice.cases.md:144"
  - id: F031
    severity: note
    category: accuracy
    summary: "D10 misstates what the parent says"
    location: "project-documents/user/slices/320-slice.cases.md:270"
  - id: F032
    severity: note
    category: accuracy
    summary: "The highest `judge_turn_seconds` is not what the text says"
    location: "project-documents/user/slices/320-slice.cases.md:254"
  - id: F033
    severity: note
    category: accuracy
    summary: "`decisions_stopped` is marked \"not judged\" but holds a judgement"
    location: "project-documents/user/slices/320-slice.cases.md:146"
  - id: F034
    severity: note
    category: data-retention
    summary: "Retention of the old stand-in logs changes"
    location: "project-documents/user/slices/320-slice.cases.md:263"
  - id: F035
    severity: note
    category: error-handling
    summary: "The model-failure output appears only in the walkthrough"
    location: "project-documents/user/slices/320-slice.cases.md:118"
  - id: F036
    severity: note
    category: integration
    summary: "Only the failure-line steps are classified as writing steps"
    location: "project-documents/user/slices/320-slice.cases.md:277"
  - id: F037
    severity: note
    category: uncategorized
    summary: "The judge's cost limit is deferred, as the plan assigns"
    location: "project-documents/user/slices/320-slice.cases.md:243"
  - id: F038
    severity: note
    category: data-model
    summary: "The shown numbers are not stored, so \"was shown\" cannot be checked"
    location: "project-documents/user/slices/320-slice.cases.md:545"
  - id: F039
    severity: note
    category: operator-walkthrough
    summary: "The request to `ai-project-guide` has no sending mechanism"
    location: "project-documents/user/slices/320-slice.cases.md:577"
  - id: F040
    severity: note
    category: verification
    summary: "Two external facts are unverified"
    location: "project-documents/user/slices/320-slice.cases.md:85"
  - id: F041
    severity: pass
    category: uncategorized
    summary: "The starting facts the design cites match the code"
    location: "project-documents/user/slices/320-slice.cases.md:95"
  - id: F042
    severity: pass
    category: uncategorized
    summary: "The D1 rows name the right module for each type they list"
    location: "project-documents/user/slices/320-slice.cases.md:157-163"
---

# Review: slice — slice 320

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $0.8438 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $1.1920 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 25 → 19 findings | $0.0032 |

## Findings

### [CONCERN] The verification walkthrough has dead ends that the fixture cannot produce

Three steps cannot run as written:
- Step 4 expects "`turn end` with `--worked` on another settled case leaves it settled" (line 481). No earlier step makes a second settled case: step 3 makes case 1 settled, step 4 declines it, and step 5 uses `for_pm`.
- Step 4 expects a decline of case 1. The hook detects a decision by reading the block reason back from the transcript (`src/amoeba/operations/turn_decisions.py:50-57`). With no decision found and no `stop_hook_active`, `may_decide` returns True (`turn_decisions.py:45-46`), so the hook judges again and opens a new case. The fixture (line 451) is described as keeping a transcript and printing what the hook printed. It is not said to write the "Stop hook feedback" entry the hook reads back.
- Step 3 expects case 1 to rest "on standing answer #1 with its words" (line 477). The fixture's `--reply` options (line 451) carry only a verdict and text, so nothing names the standing number and the case has no basis.
Fix: state that the fixture writes the feedback entry on a block, add an option that names the cited standing or record number, and make the second settled case an explicit earlier step.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Two walkthrough steps cannot run as written" (project-documents/user/slices/320-slice.cases.md:479)

Step 4 (lines 479-481) ends with "`turn end` with `--worked` on another settled case leaves it settled". No step creates a second settled case: step 3 creates case 1, and step 4 declines it. Step 3 (line 477) expects case 1 to rest on "standing answer #1 with its words", but `--reply settled` cannot produce a basis: the reply options on line 451 name no standing number. Add a setup turn that creates a second settled case, and give the fixture reply a way to name a standing number.

### [CONCERN] A machine still on the old release decides without standing answers during the upgrade window

Line 557 expects an old-release hook, after the hub is upgraded, to "decide nothing and say that it must be upgraded". The old code cannot do that. A door refusal is a `HubRefusedError` (`src/amoeba/client/call.py:93-100`), which is in `OPERATIONAL_ERRORS` (`src/amoeba/wiring.py:108-117`). `gather_standing` catches it and returns "(the standing answers could not be read: ...)" (`stand_in_command.py:173-175`). `judge()` then calls the model anyway (lines 259-260 and 268-274). So the old hook decides without the standing answers, which is the behaviour D2 (line 180) removes, and it writes its day log, not a case. The design should either accept and state that window, or refuse the old reads in a way the old hook fails on. Replace line 557 with the behaviour that actually happens.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The upgrade-window test describes behaviour the old hook does not have" (project-documents/user/slices/320-slice.cases.md:557)

Line 557 says a machine still on the old release "decides nothing and says that it must be upgraded". This slice does not change the old hook, and the old hook does not do that. A door-11 hub's reply fails the door check on a door-10 client (src/amoeba/client/call.py:126), which raises `HubRefusedError`. `gather_standing` and `gather_said` catch it as an operational error and return a line (src/amoeba/cli/stand_in_command.py:173-175; src/amoeba/cli/stand_in_said.py:98-100). The old hook then calls the model (stand_in_command.py:274). So, during the window that line 599 sets up ("hub first"), every old machine judges without the standing answers, which D2 (line 180) rules out. Either accept the window and say so in D2, or choose an order and state what it breaks.

### [CONCERN] The 120-second budget depends on a timeout the design does not set, and the arithmetic is off

D3 (lines 192-194) bounds each hub call at `TICK_BOUND_SECONDS` (13), so the judgement fits in 120 seconds. That bound holds for one attempt only, which is `TICK_TIMES` (`src/amoeba/wire/times.py:48-50`). `invoke`'s default is `DoorTimes()` (`wiring.py:183`), which retries for 30 seconds, so one call can take `CALL_BOUND_SECONDS` = 43 (`times.py:23`). The hook today passes `door_times=TICK_TIMES` (`stand_in_command.py:115` and `:169`). The design never says that `case_open`, `case_settle` and `case_decline` must pass it too. The highest `judge_turn_seconds` is also given as 90, "what the hook's 120 seconds leave after two calls to the hub" (line 254). 120 − 2×13 is 94, and D3's two-second margin gives 92. The number 90 is not derived, and the test that "holds the three together" needs the exact inequality written out.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The hub calls must each make one attempt, and the design does not say so" (project-documents/user/slices/320-slice.cases.md:194)

The budget on line 194 counts one 13-second bound per hub call. That holds only if all three steps are called with `TICK_TIMES`, which makes one attempt (src/amoeba/wire/times.py:48). The default `DoorTimes()` retries for 30 seconds (times.py:41; src/amoeba/wiring.py:183), and `send()` re-sends the same body until that time runs out (src/amoeba/client/call.py:223-226). `case_open` keeps no result and has no unique key (line 283; the pattern to copy is `keeps_result=False` at src/amoeba/operations/steps/models_said.py:76, which relies on a unique key). A retried `case_open` whose first reply was lost opens a second case. State that the hook calls all three with `TICK_TIMES`, and that `case_open` is never repeated.

### [CONCERN] Declining a decision has no failure path

Step 3 calls `case_decline` and ends the turn. D3 covers an unreachable hub only at steps 4 and 6 (line 189). If `case_decline` cannot reach the hub, nothing is printed, the agent's second question is not recorded, and the first case stays settled. The hook should write the "decided nothing" line on stderr, as D3 does for the other steps, and the design should say so. Add a test line for it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A failed `case_decline` call has no handling" (project-documents/user/slices/320-slice.cases.md:189)

D3's first bullet covers an unreachable hub "at step 4 or 6". Step 3 is `case_decline` (line 115) and has no failure handling. If the hub is down there, the case stays `settled`, nothing is written to stderr, and the agent's new question is never recorded. Extend the bullet to step 3 with the same stderr line and exit code, or say why the failure is silent.

### [CONCERN] The move list leaves imports that the new direction rule forbids

D1 says `committed_files` may not import `answering` (line 171). The moved `source_reads` imports `PlanRow`, `parse_git_date`, `select_plan_files`, `file_pieces`, `SourceFile`, `SourcesProblem`, `SourcesProblemKind`, `unreadable` and `PassageKind` from `passages` (`src/amoeba/answering/source_reads.py:20-30`). The moved `rule_entries` imports `match_rules_entry` (`rule_entries.py:16-21`), and `rule_imports` imports `fence_after` (`rule_imports.py:18`). `PlanRow` (`passages.py:201`) and `parse_git_date` (`passages.py:254`) are neither listed in D1 nor clearly "cutting and matching". Followed literally, D1 leaves them in `answering`, and `committed_files` then imports `answering`. Name every passages function that moves and check the closure.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D1's move list leaves out names the moved reader needs" (project-documents/user/slices/320-slice.cases.md:164)

Row 164 moves `SourceFile`, `SourcesProblem`, `SourcesProblemKind`, `unreadable`, and "the cutting and matching that `source_reads` calls". Two names `source_reads` calls are neither cutting nor matching: `parse_git_date` (src/amoeba/answering/passages.py:254, called at src/amoeba/answering/source_reads.py:312) and the type `PlanRow` (passages.py:201, imported at source_reads.py:22). `rule_imports.py:18` also imports `fence_after` from `passages`, which the row does not name. As written, `committed_files` imports `answering`, which line 171 forbids, so the boundary test fails on the first step. Name every function and type that moves, and name what stays (`AnswererSettings`, `StandingAnswer`, `standing_chars`, `Passage`, and the pipeline modules).

### [CONCERN] Existing hook tests break, and the design does not name them

The design removes `gather_standing`, `_place`, `_reaching`, `_session_records`, `LOG_DIR_NAME`, `JUDGE_TIMEOUT_SECONDS` and the `ask_model` signature, and it stops the could-not-read line and the day log. The tests that use them are not named. `test_stand_in_standing.py:21` imports `gather_standing`. `tests/cli/stand_in_support.py:65-66` monkeypatches `ask_model` and `gather_standing`. `test_stand_in_said.py:109` reads `LOG_DIR_NAME` and `:265` reads `JUDGE_TIMEOUT_SECONDS`. `test_stand_in_command.py`, `test_stand_in_report.py` and `test_stand_in_report_door.py` monkeypatch the same names. `tests/live/stand_in/test_stand_in_live.py:25` imports `ask_model`. The design should list these and say which are rewritten and which are deleted.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Existing hook tests that the design breaks are not in its update list" (project-documents/user/slices/320-slice.cases.md:438)

Line 438 lists the tests to update, and no stand-in hook test is on it. D2 removes `gather_standing`, `_place`, `_reaching` and `_session_records` (line 122). D8 and D2 change the day log and the judge's timing. D10 changes the decline rule. These tests break: `tests/cli/test_stand_in_standing.py` (imports `gather_standing`, line 21, and tests it throughout); `tests/cli/stand_in_support.py:58-66` and `tests/cli/test_stand_in_command.py:157-158` (patch `gather_standing` and `ask_model`); `tests/cli/test_stand_in_said.py:109` (reads the day log through `LOG_DIR_NAME`), `:114` and `:265` (`JUDGE_TIMEOUT_SECONDS`); `tests/operations/test_turn_decisions.py:60-79` (the declined and other-hook rows). Add them to the list and say which assertions move to the new behaviour.

### [CONCERN] The judge's reply is parsed as if it were the verdict, but the design changes it to an envelope

Line 85 of the design says the hook switches to `--output-format json`, which prints one object with `result`, `is_error`, `total_cost_usd` and `duration_ms`. The code reads the reply with `read_verdict` (`src/amoeba/operations/stand_in.py:242-293`). That function takes everything from the first `{` to the last `}` and expects `verdict` and `text` at the top level. On the envelope it finds neither and raises `VerdictError`, so every judgement becomes `model_failed`. The design never says that `result` is what gets parsed, or how `is_error`, the cost and the duration are read. Specify it, and add a test that reads a real envelope, as the parser rule in AGENTS.md requires.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `prune` keeps no stand-in log files

D9 (line 263) and the success criterion at line 435 say `prune` leaves the stand-in day logs alone. Adding `stand-in` to `PROTECTED_LOG_DIRECTORIES` (`prune.py:34-39`) does not do that. That tuple is read only by `_remove_emptied_directories` (`prune.py:114-124`), which stops removal of empty directories. `_removable_log` names only the answering, resume and calls-log directories. For any other file it returns `self._older(file)` (`prune.py:112`), so day-log files older than `prune_after_days` (30) are still deleted, which is what D9 exists to prevent. The design needs a `_removable_log` case for the stand-in directory that returns False.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A session reports WORKING when the decision was not delivered

`turn_end` reports WORKING whenever the in-memory judgement is SETTLED (lines 94-95). The design prints a decision only on the hub's `settled` (lines 119-120). A `late` reply gives no decision (line 190), and a switch flipped during judgement stores `for_pm` (line 191). In both cases the model said settled, so the report says the agent is working while the question is the PM's. Step 8 (line 120) says the report happens "as today". The report has to take the hub's outcome, not the model's verdict.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The store-contract test would reject the new columns under the reasons the design implies

`test_every_column_is_pinned_under_one_reason` fails for any new column until it has one of nine reasons. Its companion test requires the same list in `docs/store-contract.md`. The design adds about 25 `cases` columns and `pm_marker.last_seen_decision` (lines 338-367) and names no reason for any of them. The `record` reason is "written once when it did, never updated to follow anything else" (test lines 23-25). `state`, `state_changed_at`, `decision_no` and the `closed_*` columns are all updated after the row is written, so they do not fit it. Add a reason for cases, define it in the test and the contract, and put `last_seen_decision` under `marker`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `decisions` would show the PM's words, which a rule in 271 forbids for precedent

That test says a record of the PM's words is never precedent, and it asserts the words are absent from `decisions`. `decisions.py` is on the precedent list (`tests/test_import_boundaries.py:378`). The design makes `decisions` list cases with `based_on` text and `closed_words` (design lines 326-330), so the PM's words reach `decisions` through cases. The test passes only because no said-record import is involved. The design has to say whether a case's copied words count as precedent, and how that fits 271 D9, or keep the words out of `decisions`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Read-time state and stored state disagree on closing and expiry

D4 says a read shows a `for_pm` case past `closes_at` as `closed` (line 199). Two things go against that:
- `said_record` closes "every `for_pm` case" by its stored state (line 208). A case that already reads as aged can therefore be closed as `he_wrote` and receive the PM's words.
- D7 gives `case_closed` the time `state_changed_at`, "once `closed` is stored" (line 237). The closing line appears only after a sweep and carries the sweep's time, while `case_opened` already shows the state as closed. The sweep runs only when `sweep_due` says so (line 201), and the design does not say that `sweep_due` includes the case clauses.
The close step should apply D4, and the closing line should take `closes_at`, computed on read.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Proportionality: the case view and the agent's case number go beyond what the 320 plan asks for

The 320 plan entry asks for the decisions list and the activity list, each with its basis (plan lines 50-53). It does not ask for the whole-case view (`activity case:N`, line 241), the record page with its requests folded (line 381), or each request's `said` number on activity (line 328). These can wait for 324 or 327, which answer cases. D10 can point at `amoeba decisions`, which already shows the case number, instead of `activity case:N`. D10's sentence (line 268) also needs a parse that `turn_decisions` does not have: `_decision_text` stops at `REASON_SUFFIX` (`turn_decisions.py:57`), so the number after it is invisible, and the pre-upgrade test (line 538) exists because of it. The design should say why the number is needed rather than the newest settled case of the conversation, which the hub already holds.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The request to `ai-project-guide` has no channel

Step 1 says "Send the request below" and names no channel or command. The guide's readme names GitHub issues as the channel (`project-documents/ai-project-guide/readme.md:145`), so the request would be a public issue on an external repository. The slice plan (line 41) authorizes sending it when the slice starts, so it may go. The step should still name the command and say the text is public once sent. Otherwise the implementer has to choose the channel.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The steps guard does not follow the file reader out of `answering`

Line 171 changes `tests/test_import_boundaries.py` to the new layering, but not the guards that keep steps away from file reads. `test_steps_import_nothing_from_answering_that_reads_a_file` builds its list from `src/amoeba/answering/*.py` (tests/test_import_boundaries.py:394-401, 421-426). `test_steps_import_no_module_that_runs_cf_sq_or_git` checks direct imports only (:404-418). Once `source_reads`, `import_follow` and the `rule_*` modules move to `committed_files`, which imports `upstream.git_read` and `upstream.context_forge.cli_call`, a step can import the reader and no test fails, including through a transitive import. Add `amoeba.committed_files` to the steps' forbidden list and say so.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A settled case whose reply was lost cannot be corrected

Line 192 accepts a settled case the agent never heard about. The only exits from `settled` are the agent's decline and expiry (line 129). D5 closes only `for_pm` cases (line 208), so the PM's answer in that session leaves the case settled. The case stays listed as a decision that was given (line 221), and nothing in this slice repairs it. Decide the outcome: for example, let the PM's next message in that session close a settled case that the next turn's transcript does not show as delivered, or state that the record stays wrong until 327 and what the PM sees. Then add a Test Case line for it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A plan success criterion for pruning is missing from the design

The plan's entry for 320 lists "Old cases are pruned at their configured age" (project-documents/user/architecture/320-slices.stand-in.md:49). The design deletes expired cases in D4 (line 201) and indexes them (line 363), but no Success Criteria or Test Cases line checks it. Add a criterion and a test line: a settled or closed case past `expires_at` is gone after the next sweep, and a `for_pm` case past `closes_at` reads as closed.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The load gap bound does not match the cadence it is paired with

Line 436 pairs a 5-second cadence ("opens and settles one every 5 seconds") with a 4.0-second gap. The existing profiles pair these values differently. `TICKING` is a 2-second period with a 4-second gap (tests/load/session_load.py:84). `REPORTING` is a 5-second period with a 7-second gap (session_load.py:87-89). As written, a session that acts every 5 seconds breaks the 4.0 bound by construction, unless the case sessions also tick every 2 seconds, which the design does not say. State the profile and its gap.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The `here` field does not say how "no project" is sent

Line 288 says `here` is "the caller's project, or that there is none", and that it is null only with `member_unknown`. So "no project" needs a non-null value, and the design does not name it. The hook is run from any directory, so this is normal use. The step model already has the two shapes (`here: HereCaller | HereNotAProject`, src/amoeba/operations/steps/models_said.py:47). Say that `case_open` uses that shape, so null stays reserved for a failed `cf` call.

Reviewer: haiku-xhigh, run 2

### [NOTE] D10 misstates the parent document

D10 says the architecture "said any end without work is a decline" and that its text is changed. The architecture already says "an agent that hands something over again without having done anything since the decision has declined it" (`project-documents/user/architecture/320-arch.stand-in.md:212`), which is what D10 says. The behaviour agrees with the parent, so the sentence about changing it can go.

Reviewer: haiku-xhigh, run 1

### [NOTE] A decision with no case number is described as both "declined" and "no case changes"

Declining needs a case to name. The design should say whether the hook skips `case_decline` for a decision that has no number, or sends it and gets `not_settled`.

Reviewer: haiku-xhigh, run 1

### [NOTE] The triggers for `turn_limit` and `other_hook` are not in the data flow

Those reasons (lines 143-144) need a step that produces them, and the flow never says which check does. The code already has the check: `TurnDecisions.may_decide` returns False at the limit, and when `stop_hook_active` is set with no decision found (`src/amoeba/operations/turn_decisions.py:38-47`). Name both checks in steps 2 to 4.

Reviewer: haiku-xhigh, run 1

### [NOTE] A lost reply leaves two cases for one question

When the hub stored a settled decision but the reply was lost, the agent sees the question again, finds no decision in the transcript, and is judged again. That opens a second case. The first still lists as "Amoeba decided", and nothing can overrule it before 327. The case is rare and D3 accepts it, but the design should say how the two cases relate.

Reviewer: haiku-xhigh, run 1

### [NOTE] Adoption needs its own rename for `cases`

"The load gives its rows the laptop's name on the hub, as for `said_records`" needs to be explicit. `said_records` has `RENAME_SAID_MACHINE` (`src/amoeba/store/adoption.py:90`). `cases` needs an equivalent `UPDATE cases SET machine = ? WHERE machine = ?`, or a laptop's cases keep its old name, which test line 551 says they must not.

Reviewer: haiku-xhigh, run 1

### [NOTE] The hub's switch is not specified

The Value (line 50) and D8 say one hub setting stops every decision. The design does not say how that value is set on the hub, whether the hub reads config per call or only after a restart, or what a person would do. The walkthrough sets it in a local config (line 506), which covers only the one-machine case.

Reviewer: haiku-xhigh, run 1

### [NOTE] Step 4 should name the `here` function

Step 4 says the hook "asks `cf` which project the directory is" and names no function. `tests/test_import_boundaries.py:247-255` allows only `here.py` and three others to import `project_of`. `gather_caller` in `src/amoeba/operations/here.py:84-90` returns the `HereCaller | HereNotAProject` the design's `here` field needs. Name it.

Reviewer: haiku-xhigh, run 1

### [NOTE] The load bounds do not say what they measure

The 2.0-second tick bound and the 4.0-second gap are the existing bounds on session ticks (`tests/load/door_load_support.py:266-275`). The case steps are not ticks, and the sweep runs inside `case_open`. The design should say which calls the bounds measure, and add a bound for opening a case.

Reviewer: haiku-xhigh, run 1

### [PASS] The current values the design cites are as stated

`DOOR_VERSION` is 10 (`src/amoeba/wire/times.py:13`) and `EXPECTED_SCHEMA_VERSION` is 26 (`src/amoeba/store/migrations.py:25`), so 11 and 27 are the next values. `STAND_IN_TIMEOUT` is 120 (`src/amoeba/cli/claude_hooks.py:51`) and `TICK_BOUND_SECONDS` is 13 (`src/amoeba/wire/times.py:50`). The model is "sonnet" and the limit is 90 (`src/amoeba/cli/stand_in_command.py:85-86`), which matches D8's starter values. Migration 026 is the last file (`src/amoeba/store/schema/`), and `prune_after_days` starts at 30.

Reviewer: haiku-xhigh, run 1

### [PASS] D1's pause-path list matches the modules that still import from `answering`

I checked every module under `src/amoeba` that imports `amoeba.answering` (43 files). Every module that imports a name D1 leaves in `answering` is on the pause-path list. The other importers import only names D1 moves. "About forty" modules is accurate.

Reviewer: haiku-xhigh, run 1

### [NOTE] The `other_hook` reason describes the wrong trigger

The code's rule is "a stop hook continued the turn and no decision of this hook is in the transcript" (src/amoeba/operations/turn_decisions.py:38-47). Its own test comment also covers "a shape this cannot read" (tests/operations/test_turn_decisions.py:68). The reason text, "cannot count its own decisions", covers neither. Write the trigger and both causes.

Reviewer: haiku-xhigh, run 2

### [NOTE] D10 misstates what the parent says

Line 270 says "The architecture said any end without work is a decline", and that its text "is changed". The parent already says a hand-off without work since the decision is a decline, and an acknowledgement is acceptance (project-documents/user/architecture/320-arch.stand-in.md:212). The design matches the parent. Drop the sentence about changing it. No parent change and no `conflicts-with` tag are needed.

Reviewer: haiku-xhigh, run 2

### [NOTE] The highest `judge_turn_seconds` is not what the text says

120 − 2 × 13 = 94, or 92 with the 2-second margin, not 90. The allowed maximum of 90 is a choice inside that range. Say so, and have the test check 90 + 2 × 13 ≤ 120.

Reviewer: haiku-xhigh, run 2

### [NOTE] `decisions_stopped` is marked "not judged" but holds a judgement

Row 146 marks `decisions_stopped` as not judged. D3 (line 191) stores "what the judge said" when the switch goes off mid-judgement. One reason covers two states. Give the mid-judgement path its own reason, or take the verdict out of the not-judged mark.

Reviewer: haiku-xhigh, run 2

### [NOTE] Retention of the old stand-in logs changes

Today `prune` removes files under `logs/` by age (src/amoeba/operations/prune.py:93-112), so the stand-in's day files, which hold up to 2,000 characters of PM text per line (src/amoeba/cli/stand_in_command.py:281-292), go after 30 days. D9 keeps them until 321 deletes them, which may be a long time. State the new retention and its bound.

Reviewer: haiku-xhigh, run 2

### [NOTE] The model-failure output appears only in the walkthrough

Data flow step 6 and D3 do not say what the hook prints for a `failed` verdict. The walkthrough (line 504) expects one stderr line and exit 1. The current hook does exactly that for a model failure (src/amoeba/cli/stand_in_command.py:298-311). Say so in step 6.

Reviewer: haiku-xhigh, run 2

### [NOTE] Only the failure-line steps are classified as writing steps

The three new steps go in `STEP_CALLS` (src/amoeba/wire/protocol.py:67). The "outcome is unknown" advice is added only for names in `WRITING_CALLS` or `WRITING_STEPS` (src/amoeba/client/call.py:236). The design should say whether `case_settle` and `case_open` are in `WRITING_STEPS` (they keep no result, as `said_record` does, so they are not). If they are not, a lost reply produces no "outcome unknown" text, which D3's message relies on.

Reviewer: haiku-xhigh, run 2

### [NOTE] The judge's cost limit is deferred, as the plan assigns

The parent says the judge runs with a cost limit from config (project-documents/user/architecture/320-arch.stand-in.md:117). The plan gives that limit to 322 (320-slices.stand-in.md:82), and D8 follows the plan. No change is needed. It is recorded here so the gap is visible.

Reviewer: haiku-xhigh, run 2

### [NOTE] The shown numbers are not stored, so "was shown" cannot be checked

Line 545 needs the hub to check that a named number was shown. The schema (lines 338-351) stores no list of the standing or recorded numbers shown at opening. Store them with the case, or say the check recomputes reach at settle time and what that does to a number that changed in between.

Reviewer: haiku-xhigh, run 2

### [NOTE] The request to `ai-project-guide` has no sending mechanism

Step 1 says "Send the request below", and the design names no channel or command. I could not check how `ai-project-guide` takes requests. Name the mechanism.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two external facts are unverified

The `--output-format json` fields (line 85) and the `cf` commands in the walkthrough (lines 467, 525) are not checked, because this session has no shell. Check them before the task breakdown.

Reviewer: haiku-xhigh, run 2

### [PASS] The starting facts the design cites match the code

The design's starting facts hold. `EXPECTED_SCHEMA_VERSION` is 26 (src/amoeba/store/migrations.py:25) and `DOOR_VERSION` is 10 (src/amoeba/wire/times.py:13). `TICK_BOUND_SECONDS` is 13 (times.py:50), and `STAND_IN_TIMEOUT` is 120 (src/amoeba/cli/claude_hooks.py:51). The judge uses `sonnet` with a 90-second timeout (src/amoeba/cli/stand_in_command.py:85-86). The hook's three hub calls exist (stand_in_command.py:109 and 163; stand_in_said.py:88). `FRESH_SECONDS` is 10 (src/amoeba/cli/record_said_command.py:69), so the 60-second seen list covers the window in which `record-said` re-sends entries. `SELECT_STANDING_REACHING`, `said_of_session`, `sweep_due` and `fill_missing_keys` exist. `rules_choice` is at src/amoeba/operations/member_answering.py:36, and `rules_gather` calls `read_committed_sources`.

Reviewer: haiku-xhigh, run 2

### [PASS] The D1 rows name the right module for each type they list

Each name in the rows for `values`, `settings`, `passage_types`, `standing_passages` and `passages` (other than the gap in row 164) is defined in the module the row gives. `AnswererSettings` stays in `answering`, which the design leaves unsaid (finding 1).

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 29538 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 149
- Tokens — prompt / cached / cache write / completion / reasoning: 13961984 / 13344700 / 617148 / 391182 / not computed
- Duration: 1626.7 s
- Cost: $2.04
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

All changes are in `320-slice.cases.md`.

- Finding 1: fixed. The fixture writes the feedback entry on a block, `--standing N` names a standing answer, and step 4 makes its own second settled case.
- Finding 2: fixed. D2 accepts and describes the upgrade window; the wrong test line is replaced by the refusal a version 10 client gets.
- Finding 3: fixed. D3 says all three calls use `TICK_TIMES` and are never repeated; D8 writes out the sum (90 + 2 × 13 + 2 = 118 of 120).
- Finding 4: fixed. D3 covers a failed `case_decline` with the same stderr line and exit code, and a test case is added.
- Finding 5: fixed. D1 names every function and type that moves from `passages`, `PlanRow`, `parse_git_date` and `fence_after` included, and what stays. Checked against the moved modules' imports.
- Finding 6: fixed. Technical Requirements list each hook test and what becomes of it.
- Finding 7: fixed. Interfaces Required says how the envelope is read and what counts as a failed call, with a test case on a recorded one.
- Finding 8: fixed. D9 names `_removable_log` as the place of the exception, with a test case.
- Finding 9: fixed. Step 8 reports from the hub's answer, with a test case.
- Finding 10: fixed. The columns go under `record`, where `questions.state` and other updated columns already are, and `last_seen_decision` under `marker`. No new reason is needed.
- Finding 11: fixed. D6 says cases are shown and are never precedent, and the import test keeps `store.cases` out of the modules that gather it. The words that closed a case were never in `decisions`.
- Finding 12: fixed. `said_record` sweeps before it closes, an aged case closes at its `closes_at`, and `sweep_due` counts cases. `closes_at` is now set at the opening, so a read of a lapsed judgement needs no config.
- Finding 13: fixed in part. His requests are cut from the case's view. The view stays, because every kind in the activity list opens by its id and a case left to the PM is in no other list. D10 says why the number is needed.
- Finding 14: fixed. Step 1 names `gh issue create -R ecorkran/ai-project-guide`, as used for the two Squadron requests, and says the repo is public.
- Finding 15: fixed. The steps' guard also forbids `committed_files`.
- Finding 16: fixed. D3 says the record stays settled until pruned, what the PM sees, and that 327 can overrule it, with a test case.
- Finding 17: fixed. A success criterion and a test case for pruning are added.
- Finding 18: fixed. The load runs in both existing profiles, each with its own gap bound, and case calls have a bound of their own.
- Finding 19: fixed. `here` is `HereCaller` or `HereNotAProject`; null means `cf` failed.
- Finding 20: fixed. The sentence is removed. The reviewer read the architecture with this design's edit already in it.
- Finding 21: fixed. The hook makes no call for a decision with no number.
- Finding 22: no change. The reasons table gives each trigger.
- Finding 23: fixed with finding 16: the second question is a second case.
- Finding 24: no change. The component table already gives the rename to the adoption load.
- Finding 25: no change. The hub reads its config on every call.
- Finding 26: no change. A note on naming only.
- Finding 27: fixed with finding 18.
- Finding 28: pass, no change.
- Finding 29: pass, no change.
- Finding 30: fixed. The reason now gives the trigger and both causes.
- Finding 31: fixed with finding 20.
- Finding 32: fixed with finding 3.
- Finding 33: fixed. What the judge said is no longer stored when the switch goes off, so "not judged" is true.
- Finding 34: no change. D9 already says how long the files stay and why they cannot grow.
- Finding 35: no change. The walkthrough states today's behavior, which stays.
- Finding 36: no change. The steps keep no result, as the contract says, and the hook's own line reports a lost reply.
- Finding 37: no change needed, as the finding says.
- Finding 38: no change. The hook checks what was shown, as today, and sends null otherwise.
- Finding 39: fixed with finding 14.
- Finding 40: rejected. The JSON fields were checked by running the command on 20261227, and the `cf` commands are those of 386's walkthrough, which was run.
- Finding 41: pass, no change.
- Finding 42: pass, no change.
