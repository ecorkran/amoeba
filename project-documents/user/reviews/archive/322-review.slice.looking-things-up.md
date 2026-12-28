---
docType: review
layer: project
reviewType: slice
slice: looking-things-up
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/322-slice.looking-things-up.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: a6805d1716a9fecc80f05ed131ebb87a5f44be1c
reviewedBlob: 17399459b6693cc58243b7079a7bfe2c3db94065
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/322-slice.looking-things-up.md"
    chars: 36991
    sha256: b626e6a77a1f09d09d7172d4b3967761366c235945150fd9e80b04216b88fa0a
    whole: true
  - key: against
    path: "project-documents/user/architecture/320-arch.stand-in.md"
    chars: 37689
    sha256: 5bc095b54cbdbaa87acc2cacdbde57565dab6456e1e172679dcf05b2b15756bf
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "project-documents/user/architecture/320-slices.stand-in.md"
  - "src/amoeba/operations/claude_call.py"
  - "src/amoeba/upstream/git_read.py"
  - "src/amoeba/store/schema/027_cases.sql"
  - "src/amoeba/operations/stand_in_reply.py"
  - "src/amoeba/operations/stand_in_judge.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/operations/stand_in_instructions.md"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/store/case_values.py"
  - "src/amoeba/operations/steps/models_cases.py"
  - "tests/test_import_boundaries.py"
  - "src/amoeba/operations/steps/cases.py"
  - "src/amoeba/cli/stand_in_case.py"
  - "src/amoeba/store/schema/012_members_by_name.sql"
  - "src/replay/settings.py"
  - "src/replay/run.py"
  - "src/amoeba/operations/run_lookups.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/hub/calls.py"
  - "tests/operations/test_claude_call.py"
  - "tests/cli/stand_in_support.py"
  - "tests/operations/test_stand_in_judge.py"
  - "docs/hub-setup.md"
searches:
  - "grep safe-mode|max-budget|call_claude|CHILD_ENV_VAR|judge_turn_seconds|DOOR_VERSION|judge_model|BasisKind|judge_hand_off|open_past_repo|RUNS_EXTERNAL_TOOLS in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/**/*{stand_in,case,cases,look,replay}*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep class BasisKind|judge_turn_seconds|judge_model|DOOR_VERSION\\s*[:=]|door_version|CHILD_ENV_VAR\\s*[:=]|RUNS_EXTERNAL_TOOLS\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep DOOR_VERSION(: Final)? =|CHILD_ENV_VAR(: Final)? =|class BasisKind|RUNS_EXTERNAL_TOOLS|GIT_OPTIONAL_LOCKS|GIT_NO_LAZY_FETCH|fsmonitor|\"mcp\"|mcp\\s*[>=~]|^\\s*\"?mcp in /Users/manta/source/repos/manta/amoeba"
  - "grep judge-cost|judge_cost|max-cost|--seconds|--continue|--baseline|add_argument\\(\"--(sample|all|model)|\\$1|1\\.0\\b|USD|max_cost in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep class HereCaller|class HereNotAProject|path|checkout|directory in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/here_document.py"
  - "grep CREATE TABLE|checkout|project_path|local_path|directory TEXT in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep MAX_BODY|max_body|MAX_REQUEST|body_bytes|BODY_LIMIT|max_request|MAX_CALL_BYTES|CONTENT_LIMIT|REQUEST_BYTES in /Users/manta/source/repos/manta/amoeba/src"
  - "grep isolated=|call_claude\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files {tests/stand_in_turn.py,tests/live/stand_in/**/*.py,scripts/update_live.py,docs/cli-contract.md,docs/mcp-server.md,docs/store-contract.md,docs/config-contract.md,docs/hub-setup.md,src/replay/*.py,src/amoeba/upstream/*.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep three|THREE|RUNS_PER|repeat|REPEATS|times_per|runs_per|per_entry in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep def open_past_repo|open_past_repo\\(|def past_repo|class PastRepo in /Users/manta/source/repos/manta/amoeba"
  - "grep GIT_SUBCOMMANDS|not an allowed read|ls-remote|for-each-ref|ls-files|\"status\"|timed out after|no verdict|Command '|DOOR_VERSION.*== ?11|door_version.*11|== 11\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep GIT_SUBCOMMANDS|not an allowed read|ls-remote|for-each-ref|ls-files|timed out after|no verdict|DOOR_VERSION|door_version ==|== 11\\b|= 11\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep AMOEBA_HOME|\"add\"|case:|add_argument\\(\"--(reply|worked|ask)\"|def _mentions|GIT_SUBCOMMANDS|not an allowed read|judge_hand_off\\(|ask_model\\(|AskModel|timed out after|the model call failed in /Users/manta/source/repos/manta/amoeba"
  - "grep add_argument\\(|def _mentions|call_claude|ask_model|stand_in_judge|claude_call|fake_claude|FAKE_CLAUDE|hang|\"--reply\"|--worked in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def _mentions|def _imported_names|def forbidden_imports in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep def read_slice_list|def read_initiatives|def list_runs|def read_run_facts|review\\\", \\\"show\\\"|\\\"review\\\", \\\"show\\\"|def list_sessions|def activity\\b|def read_activity|open_past_repo|keeps|\"case\" in /Users/manta/source/repos/manta/amoeba/src"
  - "grep case|look|whole in /Users/manta/source/repos/manta/amoeba/src/replay/build.py"
  - "grep ^def (read_slice_list|read_initiatives|list_runs|read_run_facts|list_sessions|activity|reduced_origin|reduce_origin|origin_of|reduce\\w*|run_lookups|\\w*look\\w*)\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \"review\"|review_show|\"show\"|--json in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron"
  - "grep \"--json\"|\"-j\"|assert .*argv|\"--safe-mode\"|\"--restricted\"|\"--setting-sources\"|\"--mcp-config\"|\"--max-budget-usd\" in /Users/manta/source/repos/manta/amoeba/tests/operations/test_stand_in_judge.py"
  - "grep master|symbolic-ref|HEAD|packages/|package\\.json|pyproject\\.toml in /Users/manta/source/repos/manta/amoeba/src"
  - "grep backup|restore in /Users/manta/source/repos/manta/amoeba"
  - "grep baseline in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep 322|323|324|looking-things-up|looking things up in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "list_files src/amoeba/{look_ups,upstream,operations,cli,replay,store/schema}/**/* in /Users/manta/source/repos/manta/amoeba"
  - "grep AMOEBA_HOME in /Users/manta/source/repos/manta/amoeba/src"
  - "grep GIT_SUBCOMMANDS|GIT_OPTIONAL_LOCKS|fsmonitor|GIT_NO_LAZY_FETCH in /Users/manta/source/repos/manta/amoeba/src"
  - "grep safe-mode|safe_mode|--mcp-config|--tools|--max-budget|--setting-sources|--no-session-persistence|--strict-mcp|CHILD_ENV_VAR|--allowedTools|--disable-slash in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION|door_version|DoorVersion|DOOR\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep RUNS_EXTERNAL_TOOLS in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files src/amoeba/{operations,cli,upstream}/*stand_in*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep def _mentions|def _imported_names|def forbidden_imports|def _step_sources in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep no verdict|judge_turn_seconds|judge_model|model_failed|not judged|DOOR_VERSION\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "grep class BasisKind|BasisKind\\s*=|rests on|based_on in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def read_slice_list|def read_initiatives|def list_runs|def read_run_facts|def open_past_repo|sq.*review.*show|\"show\" in /Users/manta/source/repos/manta/amoeba/src"
  - "grep github\\.com|reduced|def .*origin in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep stand-in:|amoeba stand-in in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def read_verdict|def read_judgement|REPLY_KEYS|\"standing\"|\"said\"|extra=|def _verdict_dict|VerdictError\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in.py"
  - "grep checkout|local_path|machine_path|project_path|\\bpath\\b.*TEXT in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep MAX_BODY|max_body|BODY_LIMIT|body_limit|MAX_REQUEST|max_request|too large|413 in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep review.*show|review show|\"review\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream"
  - "grep always names|silence|no evidence|settled in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_instructions.md"
  - "grep mcp|MAX_JUDGE_TURN_SECONDS\\s*[:=]|MIN_JUDGE_TURN_SECONDS\\s*[:=] in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep MAX_JUDGE_TURN_SECONDS|MIN_JUDGE_TURN_SECONDS|MAX_BODY_BYTES|MAX_CALL_BYTES|BODY_BYTES in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files {docs/*.md,scripts/update_live.py,tests/stand_in_turn.py,tests/live/stand_in*,tests/live/**/*.py,src/replay/*.py,src/replay/__main__.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep add_argument|add_parser|\"--[a-z-]+\" in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep JUDGE|judge_cost|max_budget|max-budget|\\$1|1\\.0|MAX_COST|max_cost|run\\.json|JUDGE_COST in /Users/manta/source/repos/manta/amoeba/src/replay"
  - "grep add_argument|argparse|--ask|--worked|--reply|hang|settled|def main|\"say\"|\"end\" in /Users/manta/source/repos/manta/amoeba/tests/stand_in_turn.py"
  - "grep restore|backup|Backup|BACKUP in /Users/manta/source/repos/manta/amoeba"
  - "grep judge_hand_off|ask_model|AskModel|call_claude\\(|isolated=|--strict-mcp-config|--safe-mode in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep GIT_SUBCOMMANDS|SUBCOMMAND_|is not an allowed read|git_read\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep DOOR_VERSION|door_version.*== *11|\\b11\\b.*door|027|SCHEMA_VERSION|schema.*27|LATEST in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep judge_hand_off|judge_max|judge_runtime|isolated|RUNS_WITH_ACTION|JUDGE_COST in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\b120\\b|\"timeout\"|timeout.*120|HOOK_TIMEOUT|hook.*seconds in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files page/src/{activity,data}/**/*.{ts,tsx} in /Users/manta/source/repos/manta/amoeba"
  - "grep after_step|after-step|afterwards|claim|def activity|def list_sessions|def read_sessions in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep after|claim in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/served_runners.py"
  - "grep list sessions|\"sessions\"|LIST_SESSIONS|def sessions_list|SESSION_LIST in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\bafter\\w*\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/served.py"
  - "grep claim|wake|tick in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_sessions.py"
  - "grep \\bafter_\\w+|_after\\b|after_call|AFTER_\\w+|after= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def run_after_step|def _after|claim|tick|wake|\"sessions\"|activity in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_steps.py"
  - "grep case:|MODEL_FAILED:|\"master\"|starter_config|missing key|add_missing|missing_keys in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep judge_hand_off\\(|ask_model|def _judge|known =|JudgeInput\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_command.py"
  - "grep master|HEAD|symbolic-ref|default_branch|default branch in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \"case\"|'case'|case_id.*parse|CASE_PREFIX|\"case:\"|\\bcase: in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep \\bmaster\\b|\\bHEAD\\b|symbolic-ref|rev-parse in /Users/manta/source/repos/manta/amoeba/src"
  - "grep case|kind:|record_ref|parse_ref|split\\(\":\"\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/activity_record.py"
  - "grep activity in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/parser.py"
  - "grep ^def |^class |_MAIN_NAMES|_ORIGIN_HEAD in /Users/manta/source/repos/manta/amoeba/src/replay/past_repo.py"
  - "grep CASE\\b|\"case\"|case_id|class ActivityKey|ActivityKey = in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep stand_in_instructions|instructions\\.md|prompt_hash|PROMPT_HASH in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep case_keep_days|case_open_days|SAID_LIST_LIMIT\\s*[:=]|said_keep_days in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep prompts_hash|JUDGE_COST|judge_cost|run\\.json|JUDGE_COST_USD|GRADE_COST_USD|max_cost_usd in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep longer|time limit|hold no turn|no turn open in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "list_files project-documents/user/slices/{38,32}*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep def printed|def install_claude|subtype|result in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep _BASIS_WORDS|BasisKind\\.|\"said\"|'said'|\"standing\"|z\\.enum|kind in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/case.py"
  - "grep kind|standing|said in /Users/manta/source/repos/manta/amoeba/page/src/data/case-schemas.ts"
  - "grep BasisKind in /Users/manta/source/repos/manta/amoeba/page/src"
turns: 122
promptTokens: 7390371
cachedTokens: 6883343
cacheWriteTokens: 506938
completionTokens: 341566
durationSeconds: 1402.2
costUsd: 1.437156
runId: run-20261228-p456-2fab848d
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: integration
    summary: "The judge's call flags have no path through `call_claude`"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:82-83"
  - id: F002
    severity: concern
    category: error-handling
    summary: "A failed judgement has no carrier for its look-ups or cost, and the cost-limit text cannot be read"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:234"
  - id: F003
    severity: concern
    category: testing
    summary: "The step-import test rejects the `amoeba.look_ups.models` import the design needs"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:114"
  - id: F004
    severity: concern
    category: integration
    summary: "Callers of `ask_model` and their test fakes are not accounted for"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:122-126"
  - id: F005
    severity: concern
    category: correctness
    summary: "The git allowlist change cannot be implemented as written"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:185-189"
  - id: F006
    severity: concern
    category: integration
    summary: "The server has no judgement deadline, so the last-quarter rule cannot run"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:104"
  - id: F007
    severity: concern
    category: verification
    summary: "`sq review show --json` is named as a source and is unverified"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:178"
  - id: F008
    severity: concern
    category: correctness
    summary: "Standing answers past 20,000 characters are cut from the prompt, so \"no look-up\" is wrong for them"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:176"
  - id: F009
    severity: concern
    category: correctness
    summary: "\"`run` opens the past repo for each judgement\" describes code that does not exist"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:276"
  - id: F010
    severity: concern
    category: correctness
    summary: "The noise figure contradicts the plan's note, and the wrong-order bar is weaker than the parent's"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:284"
  - id: F011
    severity: concern
    category: verification
    summary: "The walkthrough compares the sample against a baseline that covers only part of it"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:451"
  - id: F012
    severity: concern
    category: correctness
    summary: "Credential files are not excluded, which narrows the parent's guarantee"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:187"
  - id: F013
    severity: concern
    category: convention
    summary: "The new MCP server has no `instructions`, which AGENTS.md requires"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:104"
  - id: F014
    severity: concern
    category: correctness
    summary: "Two entries can share a name in the repo list, and the worktree rule does not say which `repo` means"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:183"
  - id: F015
    severity: concern
    category: scope
    summary: "\"What it may decide is the same\" contradicts the plan, which names this as off limits"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:248"
    conflictsWith: "project-documents/user/architecture/320-slices.stand-in.md"
  - id: F016
    severity: concern
    category: proportionality
    summary: "The design's scope is heavier than the slice needs, in restated and evidence prose"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:40-48"
  - id: F017
    severity: fail
    category: architecture
    summary: "An \"already done\" verdict can reach the agent with no look-up behind it"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:244"
  - id: F018
    severity: concern
    category: data-flow
    summary: "Verdicts other than settled and failed drop their look-ups"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:310"
  - id: F019
    severity: concern
    category: state
    summary: "Look-up text is kept in the system's temporary directory, with no named cleanup"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:130"
  - id: F020
    severity: concern
    category: sequencing
    summary: "The record file has no rule for order, a torn line, or a look-up in flight when the call is killed"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:123"
  - id: F021
    severity: concern
    category: integration
    summary: "`search_files` promises a way to get the rest of a cut answer, and has none"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:216"
  - id: F022
    severity: concern
    category: security
    summary: "`origin`'s password can reach a failed `ls-remote` answer through git's stderr"
    location: "src/amoeba/upstream/git_read.py:51"
  - id: F023
    severity: concern
    category: architecture
    summary: "A session outside any member's repo departs from the architecture's read boundary"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:185"
    conflictsWith: "project-documents/user/architecture/320-arch.stand-in.md"
  - id: F024
    severity: concern
    category: error-handling
    summary: "A `look_up` basis breaks two closed lookups in the renderer and the page"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:261"
  - id: F025
    severity: concern
    category: architecture
    summary: "The main-branch rule \"as in 321\" exists only in the replay package"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:206"
  - id: F026
    severity: concern
    category: scope
    summary: "The UI section and some prose are heavier than the slice plan's scope"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:323"
  - id: F027
    severity: note
    category: state
    summary: "A killed hook leaves look-ups in a temp directory with no named cleanup"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:130"
  - id: F028
    severity: note
    category: correctness
    summary: "`gh` reads `GH_REPO` and `GH_HOST` from the environment, which the design does not clear"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:204"
  - id: F029
    severity: note
    category: correctness
    summary: "The cut message promises a way to get the rest of a search, and `search_files` has no argument for one"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:216"
  - id: F030
    severity: note
    category: state
    summary: "Parallel look-ups are recorded in completion order, but the stored list is said to be in asking order"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:256"
  - id: F031
    severity: note
    category: error-handling
    summary: "Unexpected exceptions in the server could log the message, which can hold repo text"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:291"
  - id: F032
    severity: note
    category: correctness
    summary: "The plan's 322 entry already says \"do not rise\", so \"the plan asked for that\" misattributes"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:286"
  - id: F033
    severity: pass
    category: architecture
    summary: "The parent's guarantees hold: one judge, read-only, no shell or hooks"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:99-114"
  - id: F034
    severity: pass
    category: verification
    summary: "Prerequisites, migration and door claims match the code"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:319"
  - id: F035
    severity: pass
    category: verification
    summary: "The operator path has no dead end, and the walkthrough commands mostly exist"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:379-453"
  - id: F036
    severity: note
    category: sequencing
    summary: "The look-up limits do not fit inside the judgement's limit at the minimum setting"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:215"
  - id: F037
    severity: note
    category: docs
    summary: "Two statements about the parent documents are wrong"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:286"
  - id: F038
    severity: note
    category: scope
    summary: "\"What it may decide is the same\" sits beside a new outcome"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:248"
  - id: F039
    severity: note
    category: integration
    summary: "Two consumed slices are missing from the dependencies"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:6"
  - id: F040
    severity: note
    category: architecture
    summary: "`sq review show --json` has no module in the component table"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:178"
  - id: F041
    severity: note
    category: error-handling
    summary: "The catch-all for look-ups does not match the project's exception rule"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:291"
  - id: F042
    severity: note
    category: docs
    summary: "Two walkthrough steps cannot be run as written"
    location: "project-documents/user/slices/322-slice.looking-things-up.md:426"
---

# Review: slice — slice 322

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 25 findings | $0.6453 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 23 findings | $0.7888 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 32 → 26 findings | $0.0031 |

## Findings

### [CONCERN] The judge's call flags have no path through `call_claude`

D1 says the judge's call takes the flags listed under Interfaces Required (`--mcp-config`, `--allowedTools`, `--disable-slash-commands`, `--restricted`, `--setting-sources ""`) and not `--safe-mode`. The code cannot produce that. `call_claude` (`src/amoeba/operations/claude_call.py:61-75`) builds argv from `tools`, `--strict-mcp-config`, `--no-session-persistence` and the `_ISOLATED` tuple, and `_ISOLATED` contains `--safe-mode` (`:26`). The hook's current call uses `isolated=False` (`stand_in_judge.py:56`), so it drops `--restricted` and `--setting-sources`. The label model uses `isolated=True` (`replay/strong_model.py:47`), which adds `--safe-mode`. Nothing carries an MCP config path or an allowed-tool list. Line 106 names `claude_call.py` as holding "the flags of D1", but the design does not say the signature changes or how `--safe-mode` is split from the isolation set while the label model and grader keep theirs (criterion at line 369).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The judge's call has to drop the isolation bundle, and the design does not say so" (project-documents/user/slices/322-slice.looking-things-up.md:141)

Line 83 says the judge "must not have" `--safe-mode`. In the code, `_ISOLATED` is `--restricted --safe-mode --setting-sources ""` (`src/amoeba/operations/claude_call.py:26`), and `isolated=True` appends it (`claude_call.py:74`). The judge's call today is `isolated=False` (`src/amoeba/operations/stand_in_judge.py:56`), so it has none of these flags.

Reusing `isolated=True` would turn off the look-up server. Every judgement would then end with "the look-ups did not start." Line 141 lists the flags but does not say the judge gets a third form of call: `--restricted` and `--setting-sources ""` without `--safe-mode`, plus `--mcp-config`, `--allowedTools` and `--disable-slash-commands`. `call_claude` takes none of the last three. `tests/operations/test_claude_call.py:44-79` pins the hook's argv exactly, so that pin fails once the judge's argv changes.

Fix: name the call form and its parameters at line 141, and name the pin that changes.

### [CONCERN] A failed judgement has no carrier for its look-ups or cost, and the cost-limit text cannot be read

D6 requires a cost-limit case whose detail reads "it reached its cost limit of $0.50". Line 125 requires `ask_model` to read the record "also when the call failed". The code does not support either. `StandInError` carries only `cost_usd` (`src/amoeba/operations/stand_in.py:165-171`). `_decide` records a failure with only the message (`src/amoeba/cli/stand_in_command.py:181-183`), so no look-ups or cost reach the case. The cost-limit object has no `result`, and `_Envelope.result` is required (`src/amoeba/operations/stand_in_reply.py:37`). `failure_words` then falls back to stderr (`:50-54`), which does not name the limit. The design must say how look-ups travel with the failure, and where the limit's text is produced.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A failed call has no way to hand its look-ups to the failed settle" (project-documents/user/slices/322-slice.looking-things-up.md:125)

Line 125 says `ask_model` reads the record "also when the call failed," and line 310 sends `look_ups` with `failed`. The failure reaches the hook as `StandInError`, which carries only `why` and `cost_usd` (`src/amoeba/operations/stand_in.py:168-171`). The hook then calls `settle_case(..., CaseVerdict.FAILED, str(error))` (`src/amoeba/cli/stand_in_command.py:182`), which passes text only.

Fix: name the carrier, either a `look_ups` field on `StandInError` or `ask_model` returning them with the error.

Also raised in run 2: "A cost-limit stop gets an empty reason" (src/amoeba/operations/stand_in_reply.py:50)

Line 234 requires the detail to read "it reached its cost limit of $0.50." The budget-stop object has `subtype` `error_max_budget_usd` and no `result` (line 86 of the design). `_Envelope` requires `result` (`stand_in_reply.py:37`), so `failure_words` falls back to stderr (`stand_in_reply.py:50-54`). `call_claude` then raises "the model call exited 1: " followed by whatever stderr holds (`claude_call.py:92-97`). Nothing in the code reads `subtype`. The existing test (`tests/operations/test_claude_call.py:96-105`) checks only the cost.

Fix: name the `subtype` read and the message it produces at line 234, and add a Test Cases line that the detail names the limit.

### [CONCERN] The step-import test rejects the `amoeba.look_ups.models` import the design needs

Line 114 adds `amoeba.look_ups` to `RUNS_EXTERNAL_TOOLS` and calls `models` "the exception", because the case step's request holds a `LookUp`. The test has no such exception. `test_steps_import_no_module_that_runs_cf_sq_or_git` (`tests/test_import_boundaries.py:577-591`) rejects any import whose name equals or starts with a listed prefix (`_mentions`, `:129-130`). Its only allowance is `UPSTREAM_ALLOWED_TO_STEPS` (`:511`). `steps/models_cases.py` importing `amoeba.look_ups.models` fails it as written. Name the allowance the test must gain.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Adding `amoeba.look_ups` to `RUNS_EXTERNAL_TOOLS` breaks an existing test, and the design misses a package-import trap" (project-documents/user/slices/322-slice.looking-things-up.md:114)

Line 114 says `models` is the exception but gives no mechanism. `_mentions` matches submodules (`tests/test_import_boundaries.py:129-130`), so a step that imports `amoeba.look_ups.models` fails `test_steps_import_no_module_that_runs_cf_sq_or_git` (lines 577-591). The only allowance in that test is `UPSTREAM_ALLOWED_TO_STEPS`.

There is also a trap. Importing `amoeba.look_ups.models` runs `amoeba/look_ups/__init__.py`. If that file imports the server, the table or upstream modules, every hub step that imports the leaf pulls in `upstream`.

Fix: add a named allowance for `amoeba.look_ups.models` to the test, and state that `look_ups/__init__.py` stays empty.

### [CONCERN] Callers of `ask_model` and their test fakes are not accounted for

The design changes `ask_model` to write sources and read the record (lines 122-126). `judge_hand_off` takes the `AskModel` alias (`stand_in_judge.py:27,80-81`). Existing callers and fakes use three positional arguments: `cli/stand_in_command.py:180`, `replay/run.py:145`, `tests/cli/stand_in_support.py:110`, `tests/cli/test_stand_in_decides_nothing.py:88,146,153`, `tests/cli/test_stand_in_report_door.py:94`, `tests/live/stand_in/test_stand_in_live.py:336`, and `tests/operations/test_stand_in_judge.py:173,183,199`. The design does not say whether the signature gains a parameter, what the fakes become, or how replay passes its past-repo sources.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`ask_model` and `judge_hand_off` change signature, and the fakes that replace them are not mentioned" (project-documents/user/slices/322-slice.looking-things-up.md:122)

Line 122 has `ask_model` write the sources and start the call, but says nothing about how it receives them. `AskModel` is `Callable[[str, str, float], ModelReply]` (`stand_in_judge.py:27`), and `judge_hand_off` calls it with three arguments (`stand_in_judge.py:90`; `src/amoeba/cli/stand_in_command.py:180`). Fakes with the three-argument shape stand in for it in six test modules: `tests/cli/stand_in_support.py:102`, `tests/cli/test_stand_in_decides_nothing.py:88` and `:153`, `tests/cli/test_stand_in_report_door.py:94`, `tests/hub/test_cases_across_machines.py:244`, `tests/operations/test_stand_in_judge.py:84` and `:148`, and the live test `tests/live/stand_in/test_stand_in_live.py:336`. Integration Requirements (line 377) also promises that 323 can add its check "without a change to the look-ups," which depends on the same signature.

Fix: say whether the sources arrive as an argument with a default, through `functools.partial`, or as a new type. Name which fakes change.

### [CONCERN] The git allowlist change cannot be implemented as written

Three gaps in D3 against `src/amoeba/upstream/git_read.py`:
1. "`core.fsmonitor` off" has no mechanism. `git_read` takes the subcommand as the first argument not starting with `-` (`:111-116`). The usual `-c core.fsmonitor=false` makes `core.fsmonitor=false` the "subcommand", which is refused (`:136-137`). Say to use `GIT_CONFIG_COUNT` and its key and value variables, or change `_subcommand`.
2. `ls-remote`, "the last only for `origin`", needs the same argument rule as `remote get-url origin` (`:138-139`). The docstring (`:1-8`) and the frozenset (`:35-37`) also change.
3. "The git root of its working directory" needs a way to find it. `rev-parse` is not in the added list.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The git allow-list and environment changes are underspecified, and they break existing code and tests" (project-documents/user/slices/322-slice.looking-things-up.md:189)

- Line 189 says `core.fsmonitor` is off but not how. `git_read` takes the subcommand as the first argument that does not start with `-` (`src/amoeba/upstream/git_read.py:111-116`). `git -c core.fsmonitor=false status` therefore takes `core.fsmonitor=false` as the subcommand and refuses it. Setting the value through `GIT_CONFIG_COUNT`/`GIT_CONFIG_KEY_0`/`GIT_CONFIG_VALUE_0` in the environment avoids this.
- `git_read` sets only `GIT_TERMINAL_PROMPT` (`git_read.py:40`). `GIT_OPTIONAL_LOCKS=0` and `GIT_NO_LAZY_FETCH=1` are not set today and must be added for every call.
- Line 206 reads the remote's HEAD. The local ref is `refs/remotes/origin/HEAD` (as replay's `past_repo.py:26` reads it), and reading it needs `for-each-ref` with `%(symref)` or `symbolic-ref`. Neither is in the list at line 189. If `ls-remote` is used instead, it is a send to origin that the D4 table does not list (line 196).
- `ls-remote` allowed only for `origin` needs an exact-argument check like the one for `remote` (`git_read.py:138-139`).
- `tests/upstream/test_git_read.py:120` pins `GIT_SUBCOMMANDS == {"show", "log", "ls-tree", "remote"}` and fails on any addition.

Fix: list each subcommand that each look-up uses, state the environment and the `origin` check, and name the pin that changes.

### [CONCERN] The server has no judgement deadline, so the last-quarter rule cannot run

D5 (line 218) stops new look-ups in a judgement's last quarter. The server is started as `python -m amoeba.look_ups SOURCES RECORD`, so it receives no start time or limit. `call_claude` owns the timeout (`claude_call.py:85`), and the hook shrinks the time it allows (`cli/stand_in_case.py` `model_seconds`, lines 91-95). Name how the server learns the deadline: an argument, or an environment variable.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `sq review show --json` is named as a source and is unverified

D2 says `plan`, `runs` and `amoeba_record` "use the readers there are", and that "a review's verdict comes from `sq review show --json`". No such reader exists: `src/amoeba/upstream/squadron/` has `run_list.py`, `run_file.py` and `run_outcome.py`, and nothing for reviews. The command is also absent from the "All tried" list (lines 80-91). Add it to the list with its output, or name the new reader and its tests.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Standing answers past 20,000 characters are cut from the prompt, so "no look-up" is wrong for them

Line 176 says every standing answer that reaches the member is in the prompt, and that the architecture's list "is changed to say so". `build_prompt` cuts the standing list at `STANDING_MAX_CHARS` = 20,000 (`operations/stand_in.py:60`, `:257`). Later answers are dropped from the prompt, and `standing_shown` (`:109-120`) drops them from citation too. The design gives no look-up for standing answers, so an answer past the cut cannot be found. The parent already says standing answers need no look-up (320-arch line 128), so the "changed" claim is also wrong. Say what happens to answers past the bound, or give them a look-up.

Reviewer: haiku-xhigh, run 1

### [CONCERN] "`run` opens the past repo for each judgement" describes code that does not exist

D9 says the past repo of 321 is one "which `run` opens for each judgement". `replay/run.py` `_judged` (`:136-146`) only takes `files.work_directory("call")`. The only caller of `open_past_repo` is `replay/label.py:166`. The design has to add the call and say where the repo lives during a judgement. Its claim that `open_past_repo` exists (`replay/past_repo.py:268`) is correct.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The noise figure contradicts the plan's note, and the wrong-order bar is weaker than the parent's

Line 284 says "a single judge differs from itself by up to two entries", so 35 or 36 passes. The plan's notes say the same judge run twice changed 3 of 92 entries, one of them a wrong order (`project-documents/user/architecture/320-slices.stand-in.md:320`). The threshold therefore has no basis. The bar also weakens the parent: the parent says "The bar is none, over three runs" for wrong orders (`project-documents/user/architecture/320-arch.stand-in.md:237`), and the design says "no new wrong order". The three-run rule exists (`src/replay/settings.py:23`), but this paragraph does not mention it. Use the parent's bar, and recompute the noise from recorded runs.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The walkthrough compares the sample against a baseline that covers only part of it

The expected line says the sample run prints its counts "beside those of the baseline 20261228T135725Z". `replay/report.py:39-42` compares with the newest other run flagged as a baseline, and reports "on the N entries of both". That run has 362 of 645 entries, so the comparison covers only the shared ones. The sample's own baseline is 20261228T142129Z (plan table, `320-slices.stand-in.md:304`), and the "34" in D9 is that run's count. Name that run, and state how the report compares against it, since it is not flagged as a baseline.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Credential files are not excluded, which narrows the parent's guarantee

The parent says file reading "leaves out whatever git ignores, so `.env` files and local credentials are never read" (`project-documents/user/architecture/320-arch.stand-in.md:130`). The design excludes only `.env` and `.env.*` by name. A committed or untracked-but-not-ignored `credentials.json`, `*.pem` or `.npmrc` is listed and read. Add credential patterns to the exclusion, or say the guarantee covers ignored files only and change the parent.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The new MCP server has no `instructions`, which AGENTS.md requires

The project's Agent-Facing Surfaces rule says every MCP server sets `instructions`, with cross-tool guidance on tool ordering, limits and error recovery. `src/amoeba/mcp/instructions.py` shows the existing pattern. The design's `look_ups` server is new, and the design does not mention `instructions`. Say what it carries: the 20-look-up and last-quarter limits, that UNKNOWN is not a no, and error recovery.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Two entries can share a name in the repo list, and the worktree rule does not say which `repo` means

Line 183 adds each program member, and line 185 adds the session's own repo at its git root, which may be a worktree. A session in a worktree of member A then has A's registered checkout and its worktree, both under A's name. D2 (line 172) says `repo` is chosen from "a closed list of names", which two entries under one name do not form. Test 476 expects the worktree to replace the main checkout, but no line says so. `checkouts.path` (`012_members_by_name.sql`) can also name a directory that no longer exists, and the design does not say what that is.

Reviewer: haiku-xhigh, run 1

### [CONCERN] "What it may decide is the same" contradicts the plan, which names this as off limits

The plan's 322 entry says "What it may decide does not change in this slice" (`320-slices.stand-in.md:84`). Its principles say the judge "may decide more only in the slice that adds the check" (`:26`). D7 item 2 (line 244) adds a new outcome for "already done", and it changes the rule that "settled" always names work (line 45 of the instructions file). Calling that "the same" is wrong, and "orders no action" does not reach the change to the rule. The parent does allow "says one is already done, orders none" (`320-arch.stand-in.md:158`), so the outcome fits the parent. The plan's sentence and its criterion ("is told that it is") need reconciling. Say this is the one widening, and change the plan line.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The design's scope is heavier than the slice needs, in restated and evidence prose

Cuts, largest first:
- Lines 80–93 (Interfaces Required): timings for `gh`, `sq` and `cf`, and the Sonnet trial with its costs (line 93). These are evidence, not requirements. Keep the flags and the one-line behaviours, and move the rest to task notes.
- Lines 40–48 (Overview, Value) restate the parent's motivation and the plan's value line.
- Line 176 restates parent line 128.
- Line 232's cost arithmetic and the justification in line 286 are rationale. Keep the measure at 284, and cut 286 to its last sentence.

The sixteen look-ups, the server and the replay changes match the plan's scope and are not cut.

Reviewer: haiku-xhigh, run 1

### [FAIL] An "already done" verdict can reach the agent with no look-up behind it

Item 2 lets the judge settle that a request is already done "when a look-up shows it." The basis rule at line 261 says a look-up that was not asked, or whose answer is unknown, "adds nothing and the decision stands." Nothing then checks that a look-up showed the fact. A `settled` verdict with no citation, or one that cites only an unknown answer, reaches the agent as "already released," with no quote. The code keeps this behaviour (`src/amoeba/operations/steps/cases.py:213-214`: "A number it holds nothing for by now adds none, and the decision stands").

This breaks the architecture's principle that a decision about the state of something is made after looking (320-arch line 60). It also produces the failure the slice exists to remove: an agent told a release is done when it is not. The success criterion at line 357 tests only the positive case.

Fix: a `settled` verdict that says "done" needs a shown look-up in its basis. Without one it becomes `for_pm`. Add a Test Cases line: "a 'done' settle with no shown look-up is left for the PM."

Reviewer: haiku-xhigh, run 2

### [CONCERN] Verdicts other than settled and failed drop their look-ups

The API row for `look_ups` says the list is sent "Also with the verdict `failed`." `for_pm` is not listed. Most cases are `for_pm`: 696 of 779 in the architecture's own count (320-arch line 67). The walkthrough's step 4 uses `--reply for_pm` and expects three look-ups on case 2 (lines 416-424). The "Needs you" entry needs "what was looked at" for each case (320-arch line 227; 320-slices line 121).

Fix: send `look_ups` with every verdict and say so at line 310. Add a Test Cases line: "a case left for the PM keeps its look-ups."

Reviewer: haiku-xhigh, run 2

### [CONCERN] Look-up text is kept in the system's temporary directory, with no named cleanup

Line 130 says that if the hook is killed, the directory "stays in the system's temporary directory, … and the system clears it." That directory holds the record, and line 519 calls its contents private. The record's answers run up to 8,000 characters for `read_file`. Two project rules are broken: state lives in the state directory, and every state has a named cleanup or a stated bound. The code already keeps scratch under the state home (`answering_dir()`, `src/amoeba/config/home.py:228-230`).

Fix: put the directory under the state home and remove it when the call ends. Have the next judgement remove any left by a killed hook, and name that bound.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The record file has no rule for order, a torn line, or a look-up in flight when the call is killed

Three points are unspecified or contradict each other.

- Line 123 appends each look-up after it finishes. Line 222 runs look-ups side by side. So the file is in completion order, but line 257 says the case keeps them "in the order they were asked."
- A kill can land mid-append. The server is gone within a second of the call's limit (line 87), and line 125 has `ask_model` read the file, with no rule for a last line that does not parse.
- Line 132 says a look-up under way "ends by its own limit," but line 87 says the server is gone within a second of a kill. A look-up killed in flight is never recorded, so the case does not show that it was asked.

Fix: write each entry as "asked" when it starts and finish it when it ends. The reader sorts by number, marks an unfinished entry unknown, and drops an unparsable last line. Add a Test Cases line for a killed judgement.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `search_files` promises a way to get the rest of a cut answer, and has none

Line 216 says a cut answer's last line says "how to ask for the rest." For `read_file` that is the first-line argument (line 155). `search_files` takes a repo, text and a directory (line 156), with no offset. A broad search that goes past 8,000 characters has no way to get the rest. Broad searches are normal use.

Fix: say that a cut search tells the judge to narrow the text or the directory. Add a Test Cases line for a search over the limit.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `origin`'s password can reach a failed `ls-remote` answer through git's stderr

Line 470 requires that an origin with a password appear in no answer, record or error. `GitReadResult.stderr_head` returns the start of git's stderr (`git_read.py:51`, `:153`). A failed `ls-remote origin` can print the address with its credentials, and `remote_refs` would pass that text to the judge. The existing code keeps the raw address out of everything except `operations/origin.py` (`git_read.py:102-108`).

Fix: the remote look-ups return fixed text on failure, or reduce any address in stderr with `reduce_origin` (`src/amoeba/operations/origin.py:64`). Line 470 then checks the failure path.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A session outside any member's repo departs from the architecture's read boundary

Line 185 makes a session's own repo "the only repo" when the directory belongs to no member, and line 477 tests it. The architecture limits file reading to "the checkouts of the member and its program" (320-arch line 121). Either update the architecture with the reason, or drop the case so that a session outside any program gets no repo.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A `look_up` basis breaks two closed lookups in the renderer and the page

- `_BASIS_WORDS` (`src/amoeba/cli/render/case.py:44-47`) has only `standing` and `said`, and `_basis` indexes it with `[item.kind]` (line 87). Once a `look_up` basis exists, `decisions` and `activity` raise `KeyError` for that case, and nothing catches it.
- The page mirrors the enum (`page/src/data/constants.ts:277`) and validates with `z.enum(BasisKind)` (`page/src/data/case-schemas.ts:27`). A `look_up` basis fails that parse. `case-view.tsx:14` treats every non-standing kind as `said`.
- The example at line 263 does not match `_basis`, which prints `#N, given DATE: "text"`. A look-up has `given_at` (line 261), so the example should use that format.

Fix: name the `_BASIS_WORDS` entry, the page enum and the case-view branch, and correct the example.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The main-branch rule "as in 321" exists only in the replay package

Line 206 says the main branch is the remote's HEAD, else `main`, else `master`, "as in 321." That rule is in `src/replay/past_repo.py` (`_MAIN_NAMES` at line 28, `_usual_main` at lines 192-198). The hook cannot import replay tooling, so the rule must either move to a module both can import or be copied. A copy breaks the no-duplicate-logic rule.

Fix: name the module the rule moves to.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The UI section and some prose are heavier than the slice plan's scope

The 322 plan entry asks for look-ups "on the case" (320-slices line 83). The case page's "Looked at" list (lines 323-325) duplicates the "what was looked at" that slice 324 adds to "Needs you" (320-slices line 121). Cut the page section and leave it to 324. Keep `activity case:N` (line 327), which the walkthrough uses, and keep the basis line in `decisions`, which the decisions list needs (320-arch line 228).

Also cut to one line each: the trial record in Interfaces Required (lines 80-93, keeping the facts the design relies on), the storage arithmetic (line 257), and the rationale for the replay measure (line 286, which also misstates the plan; see the NOTE below).

Reviewer: haiku-xhigh, run 2

### [NOTE] A killed hook leaves look-ups in a temp directory with no named cleanup

If the hook is killed, the temp directory stays "until the system clears it". It holds private repo text (line 519). Nothing in Amoeba removes it, and the look-ups never reach the case, which the sweep closes as not judged. Name a cleanup, such as the next hook run removing its own look-up directories past a bound. Or say when the system clears them, which the design does not. Also state that a killed judgement's look-ups are not kept.

Reviewer: haiku-xhigh, run 1

### [NOTE] `gh` reads `GH_REPO` and `GH_HOST` from the environment, which the design does not clear

D4 says the GitHub repo is `origin`'s, but the call names no repo. `gh` takes its repo from `-R`, then from `GH_REPO` and `GH_HOST` in the environment. Pass `-R` with the origin-derived name, and drop those variables from the call's environment, as `git_read` does for its own (`git_read.py:40`).

Reviewer: haiku-xhigh, run 1

### [NOTE] The cut message promises a way to get the rest of a search, and `search_files` has no argument for one

D5 says a cut answer "says so and how to ask for the rest". `read_file` has a first-line argument, but `search_files` takes only repo, text and a directory (line 156). Say the message tells the agent to narrow the text or directory, or add a continuation argument.

Reviewer: haiku-xhigh, run 1

### [NOTE] Parallel look-ups are recorded in completion order, but the stored list is said to be in asking order

D1 (line 123) numbers a look-up when it starts and appends its record when it ends. Look-ups asked together run side by side (line 222), so their lines finish in any order. Line 256 says `look_ups` is "in the order they were asked". Say the stored list is sorted by number.

Reviewer: haiku-xhigh, run 1

### [NOTE] Unexpected exceptions in the server could log the message, which can hold repo text

Line 291 has the server log an unexpected exception to stderr and answer unknown "with the exception's name only". The answer is right, but the log is not specified. The AGENTS rule for a process boundary calls for `logger.exception`, and a traceback can carry an exception message that holds repo text. Say the log holds the type and location only, as line 519 promises.

Reviewer: haiku-xhigh, run 1

### [NOTE] The plan's 322 entry already says "do not rise", so "the plan asked for that" misattributes

`320-slices.stand-in.md:92` says neither wrong orders nor needless questions "rise from the baseline", and that "a fall is not asked for". The fall is 323's criterion (`:113`). The sentence "The plan's criterion is changed" therefore changes nothing. Attribute the fall to 323, or drop the sentence.

Reviewer: haiku-xhigh, run 1

### [PASS] The parent's guarantees hold: one judge, read-only, no shell or hooks

The component table and the limits in D1–D4 keep the parent's rules. The judge gets only the sixteen look-ups (D2). Network look-ups send only a number or a name taken from the checkout (D4). `CHILD_ENV_VAR` and `--setting-sources ""` stop child hooks (D1). The judge runs where the files are (D3). The layering fits the code: `look_ups/models.py` is a leaf, steps reach it only through models, and the hub runs no look-up.

Reviewer: haiku-xhigh, run 1

### [PASS] Prerequisites, migration and door claims match the code

320 and 321 are merged (recent commits include "merge: slice 321 — Replay"). `027_cases.sql` is the last migration, so `028` follows. `DOOR_VERSION` is 11 (`src/amoeba/wire/times.py:13`), so 12 is next. `mcp>=2.3,<3` is already a dependency (`pyproject.toml:11`). `judge_turn_seconds` is an integer from 10 to 90 (`config/user_config.py:161`). `judge_model` is read from the hub's config and sent in the terms (`steps/cases.py:128-129`). The existing tests use `DOOR_VERSION` as a constant, not a pinned 11. `git_read` has no test that pins its subcommand list. The `$1` replay constant (`replay/settings.py:16`) is the one `--judge-cost` replaces.

Reviewer: haiku-xhigh, run 1

### [PASS] The operator path has no dead end, and the walkthrough commands mostly exist

From a clean start or an existing install: `amoeba init` adds the two keys, migration 028 has a restore path, and each machine upgrades with `amoeba init`. A machine still on door 11 decides nothing until it is upgraded, and says so. In the walkthrough, `AMOEBA_HOME` (`config/home.py:33`), `amoeba add`, `activity case:N` (`operations/shown_commands.py:40`), `turn say`/`turn end` with `--reply settled|for_pm|fail|hang`, `--worked` and `--kill-after` (`tests/stand_in_turn.py:223-232`), `python -m replay` (`src/replay/__main__.py`) and `tests/live/stand_in` all exist. Steps 3–6 need the new `--ask` and `--judge-cost`, which the design adds. I could not run `cf init --lite`, `cf project rm` or the `claude` flags.

Reviewer: haiku-xhigh, run 1

### [NOTE] The look-up limits do not fit inside the judgement's limit at the minimum setting

`judge_turn_seconds` may be set as low as 10 (`src/amoeba/config/user_config.py:62-63`). A look-up may take 10 seconds (line 215), and the server takes 6 seconds to start (line 84). At 10 seconds, one look-up that runs its full limit leaves the model no time. The last-quarter rule (line 218) starts at 7.5 seconds. Fix: each look-up's limit is the lesser of its own limit and the time left, or the design rejects settings below a stated minimum.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two statements about the parent documents are wrong

Line 286 says "The plan asked for that" and that the plan's criterion "is changed to 'do not rise'." The 322 entry already says "A fall is not asked for" (320-slices line 92). Only 323 asks for a fall (line 113). Line 176 says "The architecture's list is changed to say so," but the architecture already says it (320-arch line 128). Remove both claims or point them at the real lines.

Reviewer: haiku-xhigh, run 2

### [NOTE] "What it may decide is the same" sits beside a new outcome

Line 248 says what the judge may decide "is the same," and then adds a new `settled` case. The slice plan says "What it may decide does not change in this slice" (320-slices line 84), while its own success criterion requires the "already done" telling. Say which governs. The change is the done outcome, under the basis rule in the FAIL finding above.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two consumed slices are missing from the dependencies

The design consumes 380's `list sessions` and 384's `activity` (line 351) but lists only 320 and 321 (lines 6-8 and 74). Both slices exist in the repo (`project-documents/user/slices/380-slice.browser-door.md`, `384-slice.activity.md`). Add them.

Reviewer: haiku-xhigh, run 2

### [NOTE] `sq review show --json` has no module in the component table

Line 178 takes a review's verdict from `sq review show --json`. The component table (lines 101-112) names no module for it, and `src/amoeba/upstream/squadron` has no review reader. Name the module in the table.

Reviewer: haiku-xhigh, run 2

### [NOTE] The catch-all for look-ups does not match the project's exception rule

Line 291 logs "any other exception" to stderr and answers unknown. The project rules want `logger.exception` at ERROR, and a catch-all only at a process boundary or with a stated reason. Say that the tool-call dispatch is that boundary and that the log is `logger.exception`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two walkthrough steps cannot be run as written

Step 5 says "Set `judge_turn_seconds: 10`" with no command. Give one: `sed -i '' 's/^judge_turn_seconds: 90$/judge_turn_seconds: 10/' "$AMOEBA_HOME/config.yaml"`. Step 8 says "on the PM's Mac, where the set is" (line 444). The agent runs it on that machine, so say that.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 33252 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 122
- Tokens — prompt / cached / cache write / completion / reasoning: 7390371 / 6883343 / 506938 / 341566 / not computed
- Duration: 1402.2 s
- Cost: $1.44
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
