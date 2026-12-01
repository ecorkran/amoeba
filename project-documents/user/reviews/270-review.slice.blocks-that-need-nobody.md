---
docType: review
layer: project
reviewType: slice
slice: blocks-that-need-nobody
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/270-slice.blocks-that-need-nobody.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261201
dateUpdated: 20261201
reviewedSha: 577be7aad455328d464010c2ec02a3f0a358b6a9
reviewedBlob: 740a68039bb66fb87ef6f2d0cfb4d621503fb7dd
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md"
    chars: 34329
    sha256: 65508f4296096a9a30707745c15fcd7308ad110644bf1bddfc18a55756ce7550
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.the-hub.md"
    chars: 48078
    sha256: 56d55a766a6da3cc2ffa87b4614c3f3529b43750d02d8b2fba5489436cdab4fd
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "project-documents/user/architecture/260-slices.the-hub.md"
  - "src/amoeba/operations/pause_observed.py"
  - "src/amoeba/upstream/squadron/run_file.py"
  - "src/amoeba/upstream/squadron/run_outcome.py"
  - "src/amoeba/upstream/squadron/checkpoint_kind.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/answering/decide.py"
  - "src/amoeba/answering/values.py"
  - "src/amoeba/answering/artifacts.py"
  - "src/amoeba/answering/gate.py"
  - "src/amoeba/answering/source_reads.py"
  - "src/amoeba/answering/pipeline_file.py"
  - "src/amoeba/answering/answering.yaml"
  - "src/amoeba/answering/inputs.py"
  - "src/amoeba/cli/parser.py"
  - "src/amoeba/operations/mark_read.py"
  - "tests/answering/test_pipeline_yaml.py"
  - "tests/answering/test_prepare_scratch.py"
  - "tests/operations/test_status.py"
  - "tests/cli/test_read_side_cli.py"
  - "tests/operations/test_pause_eligibility.py"
  - "tests/cli/test_stand_in_command.py"
  - "src/amoeba/operations/steps/settle.py"
  - "src/amoeba/operations/steps/models_pause.py"
  - "src/amoeba/operations/pause_eligibility.py"
  - "src/amoeba/wire/protocol.py"
  - "tests/hub/test_nothing_unserved.py"
  - "src/amoeba/cli/claude_hooks.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/store/errors.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/operations/pause_class.py"
  - "project-documents/user/project-guides/000-concept.amoeba.md"
  - "tests/fixtures/squadron/run_file_schema5.json"
  - "src/amoeba/operations/steps/begin.py"
  - "src/amoeba/operations/answering_settle.py"
  - "src/amoeba/operations/pause_claim.py"
  - "tests/test_contract_docs.py"
  - "src/amoeba/operations/names.py"
  - "tests/operations/test_status_placement.py"
  - "src/amoeba/operations/start_gate.py"
  - "tests/wire/test_protocol.py"
searches:
  - "list_files **/{stand_in,pause_observed,pause_eligibility,pause_claim,pause_class,run_file,source_reads,decide,artifacts,gate,settle,stand_in_command,status,mark_read,question_sweep}.py in ."
  - "grep DOOR_VERSION\\s*=|def classify_run_only|HANDLED_KINDS|STOP_TEXT|PLAN_ROWS\\s*=|schema_version|prune_after_days|answer_limit|stop_hook_active in /Users/manta/source/repos/manta/amoeba"
  - "grep 270 in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep DOOR_VERSION|door_version in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def classify_run_only|kind\\s*(==|in|not in)|agent_question|awaits_human in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep QUESTION_TAIL_CHARS|MAX_CHARS|_CHARS\\s*[:=]|TIMEOUT|timeout|stop_hook_active|hand.?off|HANDOFF|pending-pm|needs approval|parent_conflict|CLOSING|closing in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/answering/**/* in ."
  - "grep outside the machine|reaches outside|outside this machine in /Users/manta/source/repos/manta/amoeba"
  - "grep class DeclineReason|class AnswerKind|def decide_answer|def read_answer|def _normalize|PLAN_ROWS|class QuestionSettleRequest|class AnsweringEvidence|def read_verdict in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep pm_marker|last_seen|answers_read|read_through|sessions_read in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \"--all\"|add_argument\\(\\s*\"-j\"|\"--through\"|\"--sessions|\"--no-pause-hook\"|no-pause-hook|\"--recommend\"|\"standing\"|\"dismiss\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep CREATE TABLE (questions|decisions|answers|sessions)|question\\s+TEXT|answer_via|ALTER TABLE questions|waiting_reason|decline_reason in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "list_files {docs/*.md,tests/test_contract_docs.py,tests/live/**/*.py,scripts/update_live.py,tests/store/test_migrations.py,tests/answering/*.py,tests/operations/test_stand_in*.py,tests/operations/test_handle_pause*.py,tests/operations/test_status*.py} in ."
  - "grep AMOEBA_HOME|\"init\"|OperationName\\.INIT|def .*init in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep status --all|--all in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep awaits_human|AWAITS_HUMAN|NOT_AGENT_QUESTION|not_agent_question in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep not_authorized\\.md|prompt_files|five|rule\\.md|len\\(.*entries|scratch in /Users/manta/source/repos/manta/amoeba/tests/answering"
  - "grep DOOR_VERSION|door_version.*== ?5|== 5\\b|schema_version|SCHEMA_VERSION|014|migrations?\\b.*(len|count|== ) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep kind.*(option|hold|bogus|unknown|other)|\"option\"|\"hold\" in /Users/manta/source/repos/manta/amoeba/tests/answering/test_read_answer.py"
  - "grep INSTRUCTIONS|publishes|for_pm|HANDOFF|hands_off|user's own|the user's|paragraph in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def open_store|def run_served|def run_step|def served_store|client file|has_client|is_joined in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep Store|set_up|CHECK|check_decisions|pending.decision in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/resume.py"
  - "grep --resume|--instructions|INSTRUCTIONS_FLAG|\"--timeout\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron"
  - "grep class EvidenceModel|class QuestionKeyFields|extra\\s*=\\s*\"forbid\"|def to_evidence in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps"
  - "grep 400|QUESTION_TAIL|question_tail|cut_to_bound|BOUND in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep 400|question_tail|QUESTION_TAIL in /Users/manta/source/repos/manta/amoeba/tests/answering/test_question_tails_fixture.py"
  - "grep SERVED|served_operations|SERVED_OPERATIONS|every OperationName|OperationName\\)|set\\(OperationName|for .* in OperationName in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep SERVED_OPERATIONS|STEP_CALLS in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files {.venv/lib/python3.13/site-packages/squadron*/**/*.py,docs/store-contract.md,docs/squadron-hook.md,docs/mcp-server.md,docs/config-contract.md,scripts/update_live.py,src/amoeba/config/starter_config.yaml} in ."
  - "grep answer_limit|prune_after_days|wake_timeout|answering_wait|resume_wait in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/starter_config.yaml"
  - "grep restore|def main|add_parser|add_argument\\( in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep CONNECT_SECONDS|RETRY_SECONDS|READ_SECONDS|TICK_BOUND|CALL_BOUND|== 5\\b|DOOR_VERSION ==  in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep class LocalStoreClosedError|class StoreError|class StoreBusyError in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/{operations/status_models.py,operations/status.py,operations/start_marker.py,cli/render/waiting.py,operations/steps/pause.py,operations/pause_claim.py,store/answers.py,store/questions.py,store/standing.py,operations/question_sweep.py,operations/pause_class.py} in ."
  - "grep extra\\s*=\\s*\"(forbid|ignore)\"|extra=\"forbid\"|class StepModel|class CallReply|class DoneReply in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep action_results|\"outputs\"|\"response\"|agent_question|\"metadata\" in /Users/manta/source/repos/manta/amoeba/tests/fixtures/squadron/run_file_schema5.json"
  - "grep ^\\s*\\d+\\. \\[[ x]\\] \\*\\*\\((26\\d|270)\\) in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep parent_conflict|awaits_human|pause hook|pause_hook in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep QuestionSettleRequest\\(|EvidenceModel\\(|decide_answer\\(|read_answer\\(|prepare_scratch\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep QuestionSettleRequest\\( in /Users/manta/source/repos/manta/amoeba/tests/operations/test_settle_step.py"
  - "grep class QuestionReplaceClaimRequest|class QuestionClaimHeldRequest|class QuestionInsertRequest|class AppliedReply|def replace_claim|def claim_held|def claim_wake|def insert_question in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^class \\w+\\((\\w+\\.)*\\w*(Error|Exception)\\w*\\)|^class \\w+Error in /Users/manta/source/repos/manta/amoeba/src/amoeba/client/errors.py"
  - "grep from amoeba\\.operations|import amoeba\\.operations in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering"
  - "grep from amoeba\\.(answering|operations)|import amoeba\\.(answering|operations) in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream"
  - "list_files **/{stand_in,stand_in_command,stop_rule,stop_text,record_clear,session_clears,status,status_models,mark_read,run_file,pause_observed,pause_eligibility,pause_claim,pause_class,question_sweep,settle,pause,gate,artifacts,decide,values,source_reads,pipeline_file,inputs,waiting,decisions}.py in ."
  - "grep DOOR_VERSION\\s*=|STOP_TEXT|answer_limit|prune_after_days in ."
  - "list_files **/*slices.the-hub.md in ."
  - "grep DOOR_VERSION|STOP_TEXT|MAX_CHARS|400|12_?000|HANDLED|classify_run_only|agent_question|awaits_human in src/amoeba"
  - "list_files src/amoeba/**/migrations/*.py in ."
  - "grep pm_marker|last_seen|class DeclineReason|answer_limit_reached|answerer_declined|held_for_user|no_blocked_line in src/amoeba"
  - "grep def _normalize|def \\w+\\(|^\\s*def _ in /Users/manta/source/repos/manta/amoeba/src/amoeba/answering/gate.py"
  - "grep QuestionSettleRequest|question_settle|question_reclaim|answer_limit|settle_answered|mark_resume_started|claim_held|claim_wake|question\\.md|passages\\.md|not_authorized\\.md|rule\\.md|PLAN_ROWS|BLOCKED|answerer_declined|answering_wait_seconds|pause_claim_seconds in src/amoeba"
  - "grep prepare_scratch|render_question|QuestionInput\\(|prompt_files|five|NOT_AUTHORIZED_FILE|PASSAGES_FILE|QUESTION_FILE in tests"
  - "grep prepare_scratch|QuestionInput\\(|render_question\\( in src/amoeba"
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep def |Decided|settled|session_clears|mark-read|mark_read in src/amoeba/operations/mark_read.py"
  - "grep DOOR_VERSION|door_version.{0,12}== ?5|== 5\\b in tests"
  - "list_files tests/**/test_contract_docs.py in ."
  - "grep stop_hook|Stop|timeout|stand-in in src/amoeba"
  - "grep \"handle-pause\"|\"mark-read\"|\"standing\"|\"dismiss\"|\"answer\"|\"adopt\"|\"init\"|\"--through|--sessions-through|--all\" in src/amoeba/cli"
  - "grep SCHEMA_VERSION|user_version|== 14\\b|== 15\\b|len\\(.*OperationName|class OperationName|SERVED_OPERATIONS\\s*[:=]|def served_operations in src"
  - "grep SCHEMA_VERSION|user_version|== 14\\b|== 15\\b|len\\(OperationName|len\\(list\\(OperationName|== 20\\b in tests"
  - "grep SERVED_OPERATIONS|WRITING_CALLS|WRITING_STEPS|STEP_CALLS|STEP_MODELS in tests"
  - "grep class StatusResult|class .*Model|extra=|cleared|waiting|class |def build|def status in src/amoeba/operations/status_models.py"
  - "grep DeclineReason|REASON|_TEXT|_NOTE|: Final = \\{|MappingProxyType in src/amoeba/cli/render/waiting.py"
  - "grep for reason in DeclineReason|DeclineReason\\)|all DeclineReason|set\\(DeclineReason|len\\(DeclineReason|list\\(DeclineReason in tests"
  - "grep awaits_human|AWAITS_HUMAN|NOT_AGENT_QUESTION|not_agent_question|OTHER_CHECKPOINT|other_checkpoint in tests"
  - "grep 400|QUESTION_TAIL_CHARS|tail in tests"
  - "grep parametrize|def test_another|usage_limit|interactive_checkpoint|loop_exhausted|awaits_human|\"other\" in tests/operations/test_pause_class.py"
  - "grep kind=|\"kind\"|usage_limit|awaits|interactive|loop_exhausted in tests/operations/test_pause_eligibility.py"
  - "grep awaits|usage_limit|interactive|loop_exhausted|other in tests/operations/test_status_runs.py"
  - "grep ADD COLUMN|AUTOINCREMENT|evidence in src/amoeba/store/schema"
  - "grep \\.reached|reached\\b|answer_limit_reached|ANSWER_LIMIT_REACHED in src/amoeba/operations"
  - "grep class EvidenceModel|class QuestionSettleRequest|model_config|class QuestionKeyFields in src/amoeba/operations/steps/models_pause.py"
  - "list_files .venv/lib/python3.13/site-packages/squadron*/**/*.py in ."
  - "grep no-pause-hook|no_pause_hook|--instructions|check_decisions|BLOCKED in .venv/lib/python3.13/site-packages"
  - "list_files /Users/manta/source/repos/**/squadron/**/run_pause*.py in ."
  - "grep no-pause-hook|--resume|--instructions in src/amoeba"
  - "list_files {tests/store/test_migrations.py,tests/live/stand_in,tests/live/pause,tests/live/stops,scripts/update_live.py,tests/operations/test_stand_in.py,tests/operations/test_status.py,tests/operations/test_handle_pause.py,tests/operations/test_record_clear.py,tests/operations/test_stop_text.py,tests/test_con\u2026 in ."
  - "grep def |restore in scripts/update_live.py"
  - "list_files tests/live/**/*.py in ."
  - "grep run_stand_in|_mark_continued_turn|write_marker|ask_model|judge\\( in tests"
  - "grep 270|blocks-that-need|Blocks That Need|BLOCKED|Squadron 0\\.24|agent_question|Decided without in project-documents/user/architecture/260-slices.the-hub.md"
  - "grep ^\\d+\\. \\[[ x]\\] \\*\\*\\(26[0-9]\\)|^\\d+\\. \\[[ x]\\] in project-documents/user/architecture/260-slices.the-hub.md"
  - "grep \\(268\\)|\\(269\\)|start gate|readable status in project-documents/user/architecture/260-slices.the-hub.md"
  - "grep door version|DOOR_VERSION|door_version in project-documents/user/architecture/260-slices.the-hub.md"
  - "grep AMOEBA_HOME in src/amoeba/config/home.py"
  - "grep pre-migration|before_migration|backup in src/amoeba/hub/start.py"
  - "grep action_results|agent_question|\"response\"|\"outputs\"|\"metadata\"|\"step_results\"|\"steps\" in tests/fixtures"
  - "grep ^ in src/amoeba/operations/status.py"
  - "grep ^ in src/amoeba/operations/pause_claim.py"
  - "grep ^ in src/amoeba/store/sql.py"
  - "grep ^ in src/amoeba/cli/render/waiting.py"
  - "grep through|MALFORMED|malformed in tests"
  - "grep on_pause_command|handle-pause|handle_pause in src/amoeba/cli/init_command.py"
  - "grep on_pause_command in src"
  - "grep pause_command|pause-command|PAUSE_HOOK|pause_hook|PAUSE_COMMAND|on_pause in src/amoeba"
  - "grep def question_replace_claim|def question_claim_held|def question_hold|def question_insert|def replace_claim|def claim_held in src"
turns: 171
promptTokens: 15108816
cachedTokens: 14520584
cacheWriteTokens: 588072
completionTokens: 389902
durationSeconds: 1712.4
costUsd: 1.981927
runId: run-20261201-p4-5d78a501
squadronVersion: 0.24.47
findings:
  - id: F001
    severity: fail
    category: architecture
    summary: "The answering pipeline is changed beyond what the hub architecture allows"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:90"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F002
    severity: concern
    category: error-handling
    summary: "`record_clear`'s unknown outcome leaves a recorded decision with no block"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:266"
  - id: F003
    severity: concern
    category: architecture
    summary: "`record_clear` has no call id and no retry, against the architecture's repeat rule"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:266"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F004
    severity: concern
    category: error-handling
    summary: "`record_clear`'s failures escape the stand-in's exception handler"
    location: "src/amoeba/cli/stand_in_command.py:280"
  - id: F005
    severity: concern
    category: interface
    summary: "`record_clear`'s place among the door's lists is not decided"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:264"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F006
    severity: concern
    category: architecture
    summary: "The door bump for an added status field contradicts the architecture's door rule"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:283"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F007
    severity: concern
    category: correctness
    summary: "The reply and settle shapes for `option` and `hold` are unspecified, and the current parser rejects both"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:197"
  - id: F008
    severity: concern
    category: testing
    summary: "Existing tests the design says pass unchanged will fail"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:340"
  - id: F009
    severity: concern
    category: correctness
    summary: "The reserved-term screen reads the stored 400-character tail, not the stop text an option comes from"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:213"
  - id: F010
    severity: concern
    category: error-handling
    summary: "The tail fallback is a silent fallback that fails open"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:173"
  - id: F011
    severity: concern
    category: consistency
    summary: "The stand-in's settled text conflicts with its rules on unrequested work"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:255"
  - id: F012
    severity: concern
    category: consistency
    summary: "Replacing the stand-in's paragraph silently drops a guard it enforces today"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:254"
  - id: F013
    severity: concern
    category: correctness
    summary: "On joined machines the stand-in cannot read standing answers, and the rule relies on them"
    location: "src/amoeba/cli/stand_in_command.py:147"
  - id: F014
    severity: concern
    category: consistency
    summary: "A hold with first work and a refused check: the design and the walkthrough disagree, and no test covers it"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:200"
  - id: F015
    severity: concern
    category: correctness
    summary: "The resume sentence set could remove the held item's BLOCKED line"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:215"
  - id: F016
    severity: concern
    category: consistency
    summary: "A session row past `prune_after_days` stays in `status` until a new record is written"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:136"
  - id: F017
    severity: concern
    category: interface
    summary: "`status --all` already means something else"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:267"
  - id: F018
    severity: concern
    category: migration
    summary: "`pm_marker.last_seen_session_clear_seq` as written cannot be added to an existing table"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:278"
  - id: F019
    severity: concern
    category: architecture
    summary: "The dependency direction runs the wrong way for the stop rule"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:87"
  - id: F020
    severity: concern
    category: operations
    summary: "The operator walkthrough skips the door upgrade this release forces"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:418"
  - id: F021
    severity: concern
    category: security
    summary: "The prompt's \"passage text is data\" rule does not cover the stop text"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:460"
  - id: F022
    severity: concern
    category: proportionality
    summary: "The design is overweight in places that can be cut"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:173"
  - id: F023
    severity: concern
    category: testing
    summary: "Decided branches that normal use reaches have no Test Cases line"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:394"
  - id: F024
    severity: concern
    category: architecture
    summary: "The \"daily use does not change\" principle is contradicted by new results"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:267-268"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F025
    severity: concern
    category: architecture
    summary: "The turn-end stand-in and its hub record sit outside the architecture's scope"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:94-95"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F026
    severity: concern
    category: spend
    summary: "`question_reclaim` does not apply the answer limit, so a re-claim can start an answering run past `answer_limit`"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:244"
  - id: F027
    severity: concern
    category: state
    summary: "The BLOCKED scan takes every line in the slice's task files, so the current stop's lines are not identified"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:174"
  - id: F028
    severity: concern
    category: error-handling
    summary: "I/O failure modes for the new reads are not stated"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:234"
  - id: F029
    severity: concern
    category: safety
    summary: "`sq:monitor` can resume a run the user must decide, and the risks omit it"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:150"
  - id: F030
    severity: concern
    category: state
    summary: "An item left by the pending-decisions pause has no defined end"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:234"
  - id: F031
    severity: concern
    category: testing
    summary: "Verification walkthrough step 3 cannot run as written"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:371-377"
  - id: F032
    severity: concern
    category: contract
    summary: "The API contracts omit wire shapes the design changes, including those behind the door bump"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:283"
  - id: F033
    severity: concern
    category: proportionality
    summary: "The design is heavier than the plan needs; the cuts are named"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:179"
  - id: F034
    severity: note
    category: completeness
    summary: "The component table omits modules the design changes"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:85"
  - id: F035
    severity: note
    category: error-handling
    summary: "Failure modes are not stated for two new reads"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:89"
  - id: F036
    severity: note
    category: consistency
    summary: "Helper access and the BLOCKED read path"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:201"
  - id: F037
    severity: note
    category: verification
    summary: "Squadron claims cannot be checked in this checkout"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:146"
  - id: F038
    severity: note
    category: verification
    summary: "`parent_conflict` is named as a kind this code does not have"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:62"
  - id: F039
    severity: note
    category: consistency
    summary: "The status section's name and its program scope differ from the existing precedent"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:267"
  - id: F040
    severity: note
    category: correctness
    summary: "`--recommend` is said to gain nothing, and a claimed row drops the text silently"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:245"
  - id: F041
    severity: note
    category: architecture
    summary: "\"The settle reads the stop text from the scratch\" conflicts with \"the hub never reads a client's disk\" if the settle is the hub step"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:203"
  - id: F042
    severity: note
    category: testing
    summary: "One test as worded cannot pass"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:292"
  - id: F043
    severity: note
    category: nfr
    summary: "The NFR targets are not restated"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:338"
  - id: F044
    severity: note
    category: architecture
    summary: "The session record does not keep what Amoeba looked at"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:279"
  - id: F045
    severity: note
    category: clarity
    summary: "\"Three things the slice plan gave to Amoeba\" is not named"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:60"
  - id: F046
    severity: note
    category: under-specification
    summary: "The truncation rule conflicts with the start-option criterion"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:177"
  - id: F047
    severity: note
    category: dry
    summary: "`STOP_TEXT_MAX_CHARS` duplicates `MESSAGE_MAX_CHARS`"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:177"
  - id: F048
    severity: note
    category: verification
    summary: "D1's Squadron facts cannot be checked in this checkout"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:143"
  - id: F049
    severity: note
    category: under-specification
    summary: "The run file's steps sit under `completed_steps`, which the design does not name"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:173"
  - id: F050
    severity: note
    category: structure
    summary: "Files the design grows are already past the ~300-line guidance"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:83-97"
  - id: F051
    severity: note
    category: state
    summary: "The stand-in's marker is written before `record_clear`, so a failed record leaves the marker standing"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:424"
  - id: F052
    severity: note
    category: architecture
    summary: "On a joined machine before 264, the stand-in still opens the local store"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:322"
  - id: F053
    severity: note
    category: sequencing
    summary: "DOOR_VERSION 6 is fixed, but 264 to 267 are unbuilt"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:283"
  - id: F054
    severity: note
    category: testing
    summary: "`mark-read` with neither number has no test line"
    location: "project-documents/user/slices/270-slice.blocks-that-need-nobody.md:300"
---

# Review: slice — slice 270

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 34 findings | $0.9947 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 30 findings | $0.9809 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 43 → 33 findings | $0.0063 |

## Findings

### [FAIL] The answering pipeline is changed beyond what the hub architecture allows

The architecture says "The answering pipeline is deleted by 320, so it is changed only where it touches the store: its reads, its final write, and the answer-limit check" (260-arch.the-hub.md:286). Line 90 adds `rule.md` as a fourth prompt file and rewrites both prompts for two new reply kinds. Line 91 changes the parser and `decide_answer` to decide holds and options. None of that touches the store. Before building, either amend the architecture to carve out 270, or design the hold and option decisions to live outside the pipeline.

Also raised in run 2: "The answering pipeline is changed beyond what the architecture allows" (project-documents/user/slices/270-slice.blocks-that-need-nobody.md:90-91)

Reviewer: haiku-xhigh, run 1

### [CONCERN] `record_clear`'s unknown outcome leaves a recorded decision with no block

The stand-in records before it prints the block (flow at line 120). If the reply is lost, the outcome is unknown: the row may exist while no block is printed. The agent never gets the settled work, the user sees the settled items in the closing message, and `status` lists them as decided. Line 424 ("The stand-in records nothing") is true only when the hub is unreachable, not when a reply is lost, which the architecture treats as its own case (260-arch.the-hub.md:132, step 8 at :270). Name this state and what `status` shows for it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `record_clear` has no call id and no retry, against the architecture's repeat rule

The architecture requires every call to carry a client-made id, and a client with no reply repeats the same call for the retry time. Only the pause tick and the two adoption calls are exempt (260-arch.the-hub.md:64, :128, :134). Line 266 gives `record_clear` one attempt, and line 302 gives it no id. The reason is the hook's budget (90 + 13 < 120), which the design should state. It can still carry an id, so a repeat after a lost reply returns the kept result instead of writing twice. `TICK_TIMES` (`src/amoeba/wire/times.py:48`) is a one-attempt precedent, but a tick keeps no result, so it does not cover this call.

Also raised in run 2: "The stand-in records a decision before it blocks, with no retry, so a lost reply leaves a record the agent never acts on" (project-documents/user/slices/270-slice.blocks-that-need-nobody.md:266)

Reviewer: haiku-xhigh, run 1

### [CONCERN] `record_clear`'s failures escape the stand-in's exception handler

Line 266 says a failed record prints "one stderr line and exits 1". `run_stand_in` catches only `StandInError`, `MarkerError`, `AmoebaHomeError`, `PackageNotFoundError`, `OSError` and `JSONDecodeError` (lines 280–287). A record can raise `StoreError` (`src/amoeba/store/errors.py:13`), or through the door `HubUnreachableError`, `HubRefusedError` or `HubCertificateError` (`src/amoeba/client/errors.py:15-23`). None is an `OSError`, so the hook prints a traceback instead. Name these exceptions and add them to the boundary, or wrap them in `StandInError`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `record_clear`'s place among the door's lists is not decided

The design calls `record_clear` a served operation with no CLI command and no MCP tool. In the code, served names live in `SERVED_OPERATIONS` (`src/amoeba/wire/protocol.py:19-38`), which must equal the `SERVED` registry (`tests/operations/test_served.py:96-100`). Hub calls that are not operations a person calls belong in `STEP_CALLS` (`protocol.py:59-62`). Only names in `WRITING_CALLS` (`protocol.py:43-58`) keep results. The answer decides whether the hub keeps `record_clear`'s result, which the repeat rule needs. The same question applies to `question_reclaim` (line 303), which needs its `STEP_MODELS` and `STEP_CALLS` entries and a `keeps_result` value.

Also raised in run 2: "`record_clear` is specified as a served operation with no CLI or MCP door" (tests/wire/test_protocol.py:32-35)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The door bump for an added status field contradicts the architecture's door rule

The architecture says "an added call or field does not change it" (260-arch.the-hub.md:124). Line 283 raises `DOOR_VERSION` from 5 (`src/amoeba/wire/times.py:13`) to 6 because the `status` reply gains `cleared` (line 267). The bump is needed for this code: the status reply models forbid extra fields (`src/amoeba/operations/status_models.py:31`, `src/amoeba/operations/status.py:96`), so a client that parses them with those models rejects the reply. The design should say it is taking an exception to the architecture's rule for that reason, and the architecture should be amended or the new field made tolerant.

Also raised in run 2: "The architecture says added fields do not bump the door version; the design bumps for one" (project-documents/user/slices/270-slice.blocks-that-need-nobody.md:283)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The reply and settle shapes for `option` and `hold` are unspecified, and the current parser rejects both

`read_answer` requires non-empty `answer` text for any non-decline reply (`src/amoeba/answering/artifacts.py:127-128`) and a `cited` list (`:129-130`). An `option` reply has no `cited`, and a `hold` has no `answer`, so both are malformed as written. Line 197 says the new checks run "after its existing checks", but `_after_answer` runs the citation check first (`src/amoeba/answering/decide.py:223-227`), so every option would be UNCITED. Say the new kinds are handled before `_after_answer`, and that `decide_answer` takes the stop text for the quote check. On the wire, `StepModel` forbids extra fields (`src/amoeba/operations/steps/model_base.py:15-18`). The new fields on `QuestionSettleRequest` (line 210) and on `EvidenceModel` (`src/amoeba/operations/steps/models_pause.py:53-73`, which the design does not name and whose `to_evidence` is positional) must be listed, each marked required or defaulted.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Existing tests the design says pass unchanged will fail

Line 340 says the existing answering, pause and stand-in tests pass "with their assertions unchanged, apart from the stand-in prompt's replaced paragraph." Four do not:
- `tests/answering/test_pipeline_yaml.py:73-77` asserts `prompt_files` equals `[question, passages, not_authorized]` exactly. Line 90 adds `rule.md`.
- `tests/answering/test_prepare_scratch.py:23-31` asserts the exact scratch entries. Line 90 adds `rule.md`.
- `tests/operations/test_settle_step.py:58-64` builds `QuestionSettleRequest` with no new fields (see the wire finding above).
- `tests/cli/test_stand_in_command.py:71-95` stubs the model and standing reads only. The settled-path tests will reach `record_clear`, and so a store or hub, unless the helper stubs it.

Say which assertions change and what the stand-in test helper stubs.

Also raised in run 2: "The design says existing tests pass unchanged; at least five pinned assertions break" (tests/answering/test_pipeline_yaml.py:75-76)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The reserved-term screen reads the stored 400-character tail, not the stop text an option comes from

Line 213 says the screen reads "the stored question and the answer for `passages` and `option`." The stored question is the tail (line 177). `question_settle` calls `evaluate_gate(row.question, ...)` (`src/amoeba/operations/steps/settle.py:45-48`). A reserved term in the first part of a long stop text ("Should I merge to main? Option 1 …") is therefore not screened when the option's own words do not contain it. The check step sees the full text and is a second line, but the mitigation at line 439 names the screen as a safeguard. Pass the full stop text, or a client-side screen result, for `option`.

Also raised in run 2: "The reserved-term screen reads the 400-character tail, not the text the pair judged" (project-documents/user/slices/270-slice.blocks-that-need-nobody.md:203)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The tail fallback is a silent fallback that fails open

When `schema_version` is not 5 or the reply is missing, line 173 feeds the pair the 400-character tail, and line 397 says `handle-pause` does not fail. The reader's own convention is "A problem is a value naming the file and field; the caller raises, and nothing falls back to a guessed mode" (`src/amoeba/upstream/squadron/run_file.py:6-10`), and the project rules forbid silent fallback values. The fallback also fails open. `hold` is not quote-checked, so a hold named earlier in the reply than the tail is missed, and the pair may answer. Raise as `read_run_facts` does, and let the pause show as not handled.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The stand-in's settled text conflicts with its rules on unrequested work

Line 255 has the stand-in tell the agent to edit parent documents and commit, delete items, drop checks and fix code. The stand-in's prompt says "adding no work beyond what the user asked for" (`src/amoeba/operations/stand_in.py:164-167`). Every reason is wrapped in `REASON_SUFFIX`: "If any of this is work the user did not ask you for, leave that part undone and say so" (`stand_in.py:61-64`). That suffix would attach to the new settled texts and invite the agent to skip them. The design must say the suffix does not apply to these texts, or that the edits are the user's request, and reconcile this with 268 D4 ("never starts work they did not ask for", `stand_in.py:10-12`).

Also raised in run 2: "The settled text tells agents to drop a check and delete items, against the no-deferral rule and the prompt's own limits" (project-documents/user/slices/270-slice.blocks-that-need-nobody.md:255)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Replacing the stand-in's paragraph silently drops a guard it enforces today

Line 254 replaces the prompt's paragraph on what is the user's with `HOLD_RULE_TEXT`. The current paragraph (`src/amoeba/operations/stand_in.py:153-157`) also makes the user's anything that "publishes or sends something outside the machine that they have not asked for." `HOLD_RULE_TEXT` (line 160) lacks it. Line 150 says Amoeba's rule deliberately lacks Squadron's "anything else that reaches outside this machine" item, but the design does not say the stand-in's version goes too. The concept covers only actions that are irreversible and reach outside the repo (`project-documents/user/project-guides/000-concept.amoeba.md:164`). State that the guard is removed and why, and add a test for the case that now passes.

Also raised in run 2: "The stand-in's rule drops the "outside the machine" hold it has today" (project-documents/user/slices/270-slice.blocks-that-need-nobody.md:254)

Reviewer: haiku-xhigh, run 1

### [CONCERN] On joined machines the stand-in cannot read standing answers, and the rule relies on them

Line 162 says "a standing answer or rule that reserves the situation for the user is followed," and the judge needs standing answers to apply it. On a joined machine `gather_standing` calls `open_store`, which raises `LocalStoreClosedError` when the home holds a client file (`src/amoeba/store/errors.py:58`, `src/amoeba/hub/store_open.py:72-79`). That is a `StoreError`, so `gather_standing` returns "(the store could not be read …)" and the judge settles without standing answers. Line 71 says no 264–267 prerequisites, and line 322 says 264 will change this. So the rule is not honoured on joined machines until 264 lands. Make 264's standing read a prerequisite for the stand-in on joined machines, or fail closed (`for_pm`) when standing answers cannot be read.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A hold with first work and a refused check: the design and the walkthrough disagree, and no test covers it

Line 200 says a `hold` with first work that the check refuses waits for the user as `held_for_user` "for the whole stop", so no first work runs. Line 112 lists the same case as "waiting_on_pm, as today." The operator walkthrough says "The run does what it can first, then waits at that step" (line 421), and success criteria (line 332) say the run "resumes first with that work." Choose one behaviour, put it in Test Cases, and make lines 112 and 421 match.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The resume sentence set could remove the held item's BLOCKED line

Line 215 says the resume instructions for an answerer's answer end with "remove a `BLOCKED` line this answers." Line 212 builds a separate hold-first answer ("the item is the user's and is not decided"). The design does not say whether the fixed sentence set is also appended to hold-first resumes. If it is, the agent is told to remove the BLOCKED line for the very item the user must decide. Also, line 213 says the screen reads "only the first work" for `hold_first`, but `evaluate_gate` takes the question and the answer (`src/amoeba/operations/steps/settle.py:45-48`), so a new input is needed. State the hold-first resume text and the gate inputs.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A session row past `prune_after_days` stays in `status` until a new record is written

Line 136 deletes session rows "once older than `prune_after_days`, in the transaction that records the next one." Line 137 says an unread session entry ends at `mark-read` or by the age limit. Nothing runs on a read, so an old unread row stays in **Decided without you** until another session settles. Line 426 says "Session rows age out," which is false without a new record. Apply the age limit when `status` reads, or state that old rows are shown with their age until `mark-read`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `status --all` already means something else

Line 267 makes `amoeba status --all` show every Decided-without-you row. `status --all` already means "also show each unplaced run and the other runs" (`src/amoeba/cli/parser.py:102-106`, `docs/cli-contract.md:731-740` and `:780-786`). Use another flag, or the count line's pointer will print a different list. Change the flag and the count line together.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `pm_marker.last_seen_session_clear_seq` as written cannot be added to an existing table

Line 278 says `INTEGER NOT NULL`, "set to 0." SQLite's `ALTER TABLE … ADD COLUMN` rejects a NOT NULL column without a non-NULL default. Write `INTEGER NOT NULL DEFAULT 0`. As written, the migration fails at first start, and the PM's live store is the one that would fail, since `pm_marker` is a one-row table (`src/amoeba/store/schema/001_baseline.sql:83-88`).

Also raised in run 2: "The migration as specified cannot apply" (project-documents/user/slices/270-slice.blocks-that-need-nobody.md:278)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The dependency direction runs the wrong way for the stop rule

`operations/stop_rule.py` holds `HoldReason` and `HOLD_RULE_TEXT`. Lines 90–91 have `answering/inputs.py`, `artifacts.py`, `decide.py` and `values.py` use it. Nothing under `src/amoeba/answering` imports `amoeba.operations` today. The answering library owns its vocabulary ("The library owns these because they say what an answer is," `src/amoeba/answering/values.py:1-4`). Put the rule module under `answering/`, and let the stand-in and the hub import it from there. That keeps the existing direction, operations → answering.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The operator walkthrough skips the door upgrade this release forces

Line 283 bumps the door to 6, but the operator walkthrough (lines 418–428) has no upgrade step. The architecture's walkthrough says the hub is updated first, an old client's one-shot call is refused with the upgrade command, an open session keeps the old program until restarted, and a pause hook on an old machine fails (260-arch.the-hub.md:272–275). Add a step, and say what the user sees for a run whose hook failed during the upgrade (it shows as Paused, not handled).

Reviewer: haiku-xhigh, run 1

### [CONCERN] The prompt's "passage text is data" rule does not cover the stop text

Line 460 puts stop text, recommendation and closing message under "the prompts' existing 'passage text is data' rule." In `src/amoeba/answering/answering.yaml:45-46` that rule covers passages only. The stop text is in `question.md`, the recommendation has its own heading, and `rule.md` is new. Extend the rule in both prompts to cover them before the pair reads the full stop text, which is longer than the tail it replaces.

Also raised in run 2: "The stop text is said to fall under the "passage text is data" rule, which covers passages only" (project-documents/user/slices/270-slice.blocks-that-need-nobody.md:460)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The design is overweight in places that can be cut

- The tail fallback and its calls-log line (173, test line 397) should go; see the fallback finding.
- The BLOCKED-syntax paragraph (179) and the D7 and D8 prose repeat Test Cases lines 403–406. Keep one sentence each and let the test lines carry the cases.
- `STOP_TEXT_MAX_CHARS` (177) duplicates `MESSAGE_MAX_CHARS` (`src/amoeba/operations/stand_in.py:43`). Reuse it. The design should also say the end is kept, since the stand-in's `_cut` keeps the start and `_cut_start` keeps the end.
- The Data Flow section (lines 99–122) restates D4–D7.
- `read_paused_reply` walks `action_results` for `metadata.agent_question` (line 176). The run file also carries `outputs.response` on the step (`tests/fixtures/squadron/run_file_schema5.json:20-22`). Check whether that is the reply before specifying the walk.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Decided branches that normal use reaches have no Test Cases line

These are decided and reachable in normal use, with no test line:
- An `option` whose check says no (`check_said_no`, line 201).
- A hold with first work that the check refuses (see above).
- A 21st unread decision: the count line and `status --all` (line 267).
- A session row older than `prune_after_days` that is still shown (line 136).
- A `record_clear` whose reply is lost (line 266).

Add one line each with the expected result.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The "daily use does not change" principle is contradicted by new results

260-arch line 40: "The operations, their names and their results stay as they are, but for bare `list` (269...)." The design changes `status` (a new section and a `cleared` field, line 267), `mark-read` (optional `through`, a second number and a new effect, lines 268 and 300), and `handle-pause` (two reply kinds, three waiting reasons and `--recommend`, line 299). 269 has its own exception in the architecture (line 55). 270 needs one too, or the principle is wrong for this slice.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The turn-end stand-in and its hub record sit outside the architecture's scope

260-arch line 31 puts "the turn-end entry point (320)" outside this initiative. The anticipated slices (lines 299-312) have no entry for a hand-off record, the `session_clears` table, a new hub operation, or the `cleared` section. The design rewrites the stand-in's prompt and flow, adds a table and a hub call, and says 320 will record its settlements there (line 318). Either the architecture gets an entry for these, or the design says which slice owns them.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `question_reclaim` does not apply the answer limit, so a re-claim can start an answering run past `answer_limit`

Line 244 excludes the reason `answer_limit_reached` from re-claims, not the count. The count is what the limit checks (`src/amoeba/operations/steps/begin.py:152-154`). A question declined when its run had two of three answers can be re-claimed after the run's third answer, because its reason is `answerer_declined`. Nothing before the claim checks the count. The existing claim path refuses when `begun.limit.reached` (`src/amoeba/operations/pause_claim.py:227-235`), and the architecture requires that check on the hub, in the transaction (260-arch lines 61 and 286). The answering run starts and costs money, and only the settle gate refuses it (`src/amoeba/answering/gate.py:43`). Make `question_reclaim` check the count in its own transaction and write `answer_limit_reached` without claiming. Add the case to the test list.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The BLOCKED scan takes every line in the slice's task files, so the current stop's lines are not identified

`awaits_human` judges "each `BLOCKED` line in the slice's task files" (line 174). Held items stay in the file until the user answers them (line 215), and an agent may leave a line it should have removed. A later stop's text then carries earlier items, and the pair can answer or hold the wrong one. The design does not say which lines belong to this stop (the paused step's task, or lines written since the last resume). It also does not say how `{slice}` is set, though line 78 needs one (`src/amoeba/answering/source_reads.py:66`). Specify both and add a test with a stale line.

Reviewer: haiku-xhigh, run 2

### [CONCERN] I/O failure modes for the new reads are not stated

Two new reads have no failure handling: the `BLOCKED` scan of the working tree, and the run file's paused step (line 173). Line 234 turns "no BLOCKED lines" into `no_blocked_line`, so a missing, unreadable or non-UTF-8 task file would tell the user no BLOCKED line exists. The run file can also be missing, unreadable or malformed. The existing reader returns a `RunFileProblem` for these (`src/amoeba/upstream/squadron/run_file.py:47-49`, `:77-100`). The design's test cases cover only a missing reply and another schema version (lines 396-397). Name a handling for each: a named error that gives the file, not `no_blocked_line`. Add test lines.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `sq:monitor` can resume a run the user must decide, and the risks omit it

Line 150 says the monitor has "no instruction left against resuming a run that waits on the user," and its hold list lacks Amoeba's "outside the machine" item. The plan leaves the monitor unchanged. So a held stop can be cleared by Squadron's monitor, and nothing in Amoeba's rule stops it. The success criterion at line 330 and the rule's promise at line 254 assume Amoeba is the only resumer. The risk section (lines 434-440) does not mention this, and operator step 8 (line 425) covers only the case where both resume. Name it as a risk, say what the user can see (the `status` row), and say whether the design accepts it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An item left by the pending-decisions pause has no defined end

Line 132 says `no_blocked_line` ends by `amoeba answer`, `amoeba dismiss` or the close sweep. Line 236 says an answer resumes into `check_decisions` and pauses again, so `amoeba answer` produces a new question. The design does not say what `dismiss` does to the paused Squadron run, which stays paused unless someone resumes it. The only end that resumes the run is the user editing the design and then running `sq run --resume`, a manual Squadron command. The Amoeba Design Rules say every state has an exit "with nobody editing files." State the end after `dismiss`, state what the answer case does, or record the case as the stated dead end at line 428.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Verification walkthrough step 3 cannot run as written

Step 3 runs `amoeba init` in a temp home, then `sq run`, and expects the hook to start `handle-pause`. Nothing in `amoeba init` sets Squadron's `pipeline.on_pause_command`. The hook doc says to set it with `sq config set pipeline.on_pause_command "amoeba handle-pause"` (pinned by `tests/test_contract_docs.py:371-374`). `AMOEBA_HOME` does not isolate Squadron's config. Without that command, the step's expected result (the run running again) does not happen. Add the command to the step.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The API contracts omit wire shapes the design changes, including those behind the door bump

Line 283 bumps the door because "the `status` reply, the settle request and the `pause_begin` request change shape." No contract lists a `pause_begin` change. The settle request's new fields (`basis`, `quote`, and the hold's reason, item and first work, lines 210-212) are not in the API section (lines 297-303). `EvidenceModel` (`src/amoeba/operations/steps/models_pause.py:53-57`) is the wire form of `AnsweringEvidence` and is not mentioned. Add each request and reply shape, so the door version describes something concrete.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The design is heavier than the plan needs; the cuts are named

These cuts keep every mechanism the plan asks for:
- Prose the Test Cases already cover: the BLOCKED dialect (line 179; see 403), the quote normalisation (line 201; see 398), the `hold` screen (line 213; see 401-402), and the re-claim rules (lines 245-247; see 405). Replace each with a pointer to its test line.
- The verification walkthrough (lines 352-392) restates the success criteria (lines 330-336) and the test cases. Keep the commands and drop the restated expectations.
- The four-way sort in D9 (line 255). The plan's #50 criterion (260-slices line 298) needs the design session to get the parent edits and the ghe.com drop. Keep those two. The other branches can stay with the existing prompt wording.
- D8's new `waiting_on_pm -> claimed` transition. The code already has claim steps for the held case and for replacement (`src/amoeba/operations/steps/pause.py:110-150`). Say why a new step is needed, or reuse one.
- The "Rejected" paragraphs (lines 166, 224, 249, 270). Each can be one line.

Reviewer: haiku-xhigh, run 2

### [NOTE] The component table omits modules the design changes

Not listed: `src/amoeba/operations/pause_class.py` (`observed_from_document` builds `ObservedPause.question` at lines 28–36, which is where `awaits_human`'s reason has to go); `src/amoeba/operations/steps/models_pause.py` (`EvidenceModel`, `QuestionSettleRequest`); `src/amoeba/operations/steps/models.py` (the new step models); `src/amoeba/wire/protocol.py` (served and step lists); `src/amoeba/wire/times.py` (`DOOR_VERSION`); and `src/amoeba/store/migrations.py` (`EXPECTED_SCHEMA_VERSION`, imported by `tests/hub/test_admin.py:31`).

Reviewer: haiku-xhigh, run 1

### [NOTE] Failure modes are not stated for two new reads

Neither `read_paused_reply` nor the working-tree BLOCKED read states what happens for a missing run file, an unreadable file, or a task file in a checkout that is not on this machine. The run file reader returns a named problem for these (`src/amoeba/upstream/squadron/run_file.py:77-100`). A read error must not become `no_blocked_line`, which reads as "nothing to answer." Also say which working tree is read: `RunFacts.working_directory` (`run_file.py:44`) is the run's checkout, and `_wrong_checkout` already enforces it (`src/amoeba/operations/pause_eligibility.py:214-229`).

Reviewer: haiku-xhigh, run 1

### [NOTE] Helper access and the BLOCKED read path

`_normalize` is private to `src/amoeba/answering/gate.py:21`, and the design names it for the quote comparison. Promote it to a public name in one place. Line 78 says the task files come from `PLAN_ROWS`, but `source_reads` reads at a commit (`src/amoeba/answering/source_reads.py:78-83`), while line 179 says the working tree. Say that a new working-tree reader is built.

Reviewer: haiku-xhigh, run 1

### [NOTE] Squadron claims cannot be checked in this checkout

Squadron is not in `.venv` or this repo, so the D1 claims (0.24.46 and 0.24.47 behaviour, `squadron#406`) and D7 (`check_decisions` and the resume) could not be checked, and `sq` was not run. The design says the task breakdown re-reads D1; say the same for D7 and for the replay fixtures that come from agent-kit slice 102 and #49 and #50. The run-file fields in D1 do match `tests/fixtures/squadron/run_file_schema5.json`.

Reviewer: haiku-xhigh, run 1

### [NOTE] `parent_conflict` is named as a kind this code does not have

`CheckpointKind` has no `parent_conflict` member (`src/amoeba/upstream/squadron/checkpoint_kind.py:14-26`). It falls through to `UnknownKind` and is skipped as an other checkpoint, so "skipped as today" holds. Name it as an unknown kind, or drop it, so a future member is not taken for a handled one.

Reviewer: haiku-xhigh, run 1

### [NOTE] The status section's name and its program scope differ from the existing precedent

The heading is "Decided without you — every program" (line 267), and elsewhere "Decided without you" (lines 42, 55). The section ignores `--program`. The existing `settled` JSON is narrowed by `--program` ("Only `--program` narrows it," `docs/cli-contract.md:271`). Say why this section differs, or match the precedent.

Reviewer: haiku-xhigh, run 1

### [NOTE] `--recommend` is said to gain nothing, and a claimed row drops the text silently

Line 461 says `--recommend` "gains nothing the pause's own text could not already say." But line 244 makes `answerer_declined`, `check_said_no` and `reserved_term` rows re-claimable, so a second pair run can take an option the first run declined. The checks bound this, but say so. Line 245 says a claimed row is "handled as today, and the text is not used"; the reply should say the text was not used.

Reviewer: haiku-xhigh, run 1

### [NOTE] "The settle reads the stop text from the scratch" conflicts with "the hub never reads a client's disk" if the settle is the hub step

`question_settle` runs on the hub. If it reads `question.md`, it breaks "The hub never reads a client's disk" (260-arch.the-hub.md:39). The sentence probably means the client-side settle that `handle-pause` runs. Say which.

Reviewer: haiku-xhigh, run 1

### [NOTE] One test as worded cannot pass

Line 292 asks for a test that `answering.yaml` and the stand-in's instructions "do not contain the five reasons' text themselves." Line 254 puts `HOLD_RULE_TEXT`, which contains that text, into the stand-in prompt. Define the test as: the prompt contains the constant and no second copy of it.

Reviewer: haiku-xhigh, run 1

### [NOTE] The NFR targets are not restated

The architecture's latency rule is one call per store step, counted in 262 D16 (260-arch.the-hub.md:291). `handle-pause` gains steps (hold, question_reclaim, awaits_human), and the plan's `status` target, about two-thirds of the time (slice plan, 269 entry), applies to the new section. The design states neither target. Give the call count for a `handle-pause` and a `status` time, and the load-test expectation the architecture requires for network code (260-arch.the-hub.md:290).

Reviewer: haiku-xhigh, run 1

### [NOTE] The session record does not keep what Amoeba looked at

The concept requires each decision to be stored "with the question, what Amoeba looked at, what it decided and why" (`000-concept.amoeba.md:161`). `session_clears` keeps the message and the decision. The judge's inputs (requests, rules, memory, standing answers) are in the stand-in log only, which keeps `request` and `message` (`src/amoeba/cli/stand_in_command.py:235-244`). Decide whether that log is the record, and say so.

Reviewer: haiku-xhigh, run 1

### [NOTE] "Three things the slice plan gave to Amoeba" is not named

Line 60 says three things are already done by Squadron 0.24.47 but does not name them. D1 (lines 148-151) lists four facts, and one of them (line 151) is a Squadron behaviour Amoeba relies on, not a plan item. Name the three.

Reviewer: haiku-xhigh, run 2

### [NOTE] The truncation rule conflicts with the start-option criterion

"The end of the text is kept and it is cut to `STOP_TEXT_MAX_CHARS`." For a reply over 12,000 characters the start is cut, and the start is where the option is named (line 331). Say which part is cut, and add a test line.

Reviewer: haiku-xhigh, run 2

### [NOTE] `STOP_TEXT_MAX_CHARS` duplicates `MESSAGE_MAX_CHARS`

`src/amoeba/operations/stand_in.py:43` already defines 12,000 as `MESSAGE_MAX_CHARS`, the bound the design cites. The repo rule is one definition per value. Reuse it or name it once.

Reviewer: haiku-xhigh, run 2

### [NOTE] D1's Squadron facts cannot be checked in this checkout

Squadron is not installed in `.venv`, and no Squadron checkout is on disk. The claims about 0.24.46 and 0.24.47, `squadron#406`, `sq:monitor` and the BLOCKED keyword list are unverified here. Line 153 already defers them to the task breakdown; D1 should mark them as unverified too. The `--no-pause-hook` flag and the `--instructions` forcing rule are in this repo (`src/amoeba/operations/answering_run.py:53`, `src/amoeba/operations/start_gate.py:58-66`). GitHub issues #49 and #50 and agent-kit slice 102 are also unverified here.

Reviewer: haiku-xhigh, run 2

### [NOTE] The run file's steps sit under `completed_steps`, which the design does not name

The schema-5 fixture keeps the paused step under `completed_steps[]`, with `action_results[].outputs.response` and `metadata.agent_question` (`tests/fixtures/squadron/run_file_schema5.json:13-23`). The reader's `_Body` (`src/amoeba/upstream/squadron/run_file.py:62-69`) reads none of them. The design names only `action_results`. Name the container, and have the parser find the step by `step_name` first.

Reviewer: haiku-xhigh, run 2

### [NOTE] Files the design grows are already past the ~300-line guidance

Current line counts: `operations/status.py` 332, `operations/pause_claim.py` 332, `cli/stand_in_command.py` 294, `cli/render/waiting.py` 290. The design adds to all four. No split is planned. Name a split for `status` (the new section) and for `pause_claim`.

Reviewer: haiku-xhigh, run 2

### [NOTE] The stand-in's marker is written before `record_clear`, so a failed record leaves the marker standing

`src/amoeba/cli/stand_in_command.py:279` writes the start gate's marker before the block. With `record_clear` after it, a failed record leaves the marker, which stops start commands until the user's next message. The walkthrough's "The stand-in records nothing" (line 424) is then not quite true. The effect is conservative; say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] On a joined machine before 264, the stand-in still opens the local store

`gather_standing()` opens `open_store(state_layout())` (`src/amoeba/cli/stand_in_command.py:147-152`). The architecture forbids that on a joined machine (260-arch line 227). Line 322 says 264 changes it, but the plan allows 270 to be built before 264 (260-slices, implementation order). Say that 270 is not for joined machines until 264 lands.

Reviewer: haiku-xhigh, run 2

### [NOTE] DOOR_VERSION 6 is fixed, but 264 to 267 are unbuilt

The plan lets 270 be built at any point, and 264 to 267 are unbuilt. Write "one more than the version at build time," or name the slice that owns each bump.

Reviewer: haiku-xhigh, run 2

### [NOTE] `mark-read` with neither number has no test line

`through` is required today (`src/amoeba/operations/mark_read.py:25`). The design's "at least one" rule needs a malformed case, and the test list (lines 405-412) has none.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 35590 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 171
- Tokens — prompt / cached / cache write / completion / reasoning: 15108816 / 14520584 / 588072 / 389902 / not computed
- Duration: 1712.4 s
- Cost: $1.98
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
