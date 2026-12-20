---
docType: review
layer: project
reviewType: tasks
slice: session-report
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/tasks/381-tasks.session-report.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261220
dateUpdated: 20261220
reviewedSha: 44480adac64e48a6446fae385d7e028aaf759430
reviewedBlob: 6aabdbaf32771c886222fe59b39e9ddf92de15b0
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 60
injected:
  - key: input
    path: "project-documents/user/tasks/381-tasks.session-report.md"
    chars: 34454
    sha256: 184ab81b0af5c10b73177cb5d620e34f7a5a9cbff77cc55dde55143799841263
    whole: true
  - key: against
    path: "project-documents/user/slices/381-slice.session-report.md"
    chars: 38317
    sha256: 7c231b3205ab6238513d50712ef4eb77c0131550484ccece34d844c8eaad2669
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/mcp/presence.py"
  - "src/amoeba/operations/steps/model_base.py"
  - "src/amoeba/cli/claude_hooks.py"
  - "src/amoeba/cli/record_said_command.py"
  - "src/amoeba/operations/processes.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/cli/day_log.py"
  - "src/amoeba/store/sql_sessions.py"
  - "src/amoeba/operations/steps/session.py"
  - "src/amoeba/operations/steps/models_session.py"
  - "src/amoeba/store/sessions.py"
  - "src/amoeba/store/models.py"
  - "src/amoeba/mcp/tick.py"
  - "src/amoeba/operations/status_sessions.py"
  - "src/amoeba/store/message_sweep.py"
  - "src/amoeba/store/adoption.py"
  - "tests/cli/test_stand_in_said.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/operations/status_models.py"
  - "src/amoeba/operations/status.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/hub/call_sessions.py"
  - "src/amoeba/operations/steps/models.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/client/call.py"
  - "tests/test_json_unchanged_269.py"
  - "tests/store/test_acting_machine.py"
  - "tests/store/test_store_tables.py"
  - "src/amoeba/config/home.py"
  - "tests/cli/test_record_said_warning.py"
  - "tests/live/said/harness.py"
  - "src/amoeba/wiring_steps.py"
searches:
  - "grep def steps_for|^TICK_TIMES|def hands_off|def append_day_line|def recent_lines|^LOG_KEEP_DAYS|^DOOR_VERSION|^CHILD_ENV_VAR|def closing_message|def judge|def run_stand_in|def run_record_said|def start_child|def _reason|def register_record_said|^RECORD_SAID_COMMAND|CLI_ONLY_COMMANDS|def warn_stale_hooks\u2026 in ."
  - "list_files src/amoeba/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/{fixtures,store/schema_*.py,live/channels/*,live/said/*,live/mcp/*,load/*,mcp_server/*} in /Users/manta/source/repos/manta/amoeba"
  - "grep def steps_for|^TICK_TIMES|def hands_off|def append_day_line|def recent_lines|^LOG_KEEP_DAYS|^DOOR_VERSION|^CHILD_ENV_VAR|def closing_message|def judge|def run_stand_in|def run_record_said|def start_child|def _reason|def register_record_said|^RECORD_SAID_COMMAND|CLI_ONLY_COMMANDS in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def warn_stale_hooks|def warn_unrecorded_said|^SESSION_CALLS|def write_behind_session|^LIVE_SESSION|def read_member_sessions|def _entry|def session_entry|^QUOTED_DATA_NOTICE|def _shows_others_text|def sweep|def sweep_due|^RETIRED_EVENTS|^WANTED_ENTRIES|_AMOEBA_COMMAND\\s*=|def wanted_commands|def _ch\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^STEP_MODELS|^STEP_FUNCTIONS|^STEP_CALLS|^WRITING_STEPS|class Step\\b|class PresenceState|class ToolPresence|FIRST_TICK_WAIT|class PresenceDeps|def find_client|def serve\\b|def _request|def build_server|def call_tool|def _spec_named|^INSTRUCTIONS|^TOOLS\\b|class SessionTickRequest|class Session\\b|_SESS\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep run_stand_in\\(|run_record_said\\(|register_record_said|register_stand_in|CLI_ONLY_COMMANDS|cli_only in /Users/manta/source/repos/manta/amoeba"
  - "grep SessionTickRequest\\(|ToolPresence\\(|run_stand_in\\(|WANTED_ENTRIES|RETIRED_EVENTS|_AMOEBA_COMMAND|stale_events|wanted_commands|apply_hooks\\(|TOP_LEVEL_KEYS|session_stale_seconds|said_keep_days in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep INSTRUCTIONS|OperationName|TOOLS\\b|_spec_named|list_tools|published in /Users/manta/source/repos/manta/amoeba/tests/mcp_server"
  - "grep DOOR_VERSION|door_version.*== ?7|== 7\\b|\\b7\\b.*door|STEP_MODELS|len\\(STEP|steps?.*== ?19|== ?19|tables?.*== ?25|== ?25|== ?18\\b|schema_version|EXPECTED_SCHEMA_VERSION in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def test_fifty_ticking|def _step_documents|MAX_TICK_SECONDS\\s*[:=]|MAX_GAP_SECONDS\\s*[:=]|def contained_popen|def add_missing_keys|read_member_sessions\\(|SessionEntry\\(|session_entry|sixteen|STEP_COUNT|len\\(STEP_MODELS|== 19|== 22|== 21|== 26|== 25 in /Users/manta/source/repos/manta/amoeba"
  - "list_files {docs/*.md,README.md,page/src/data/*,page/fixtures/*,page/package.json,tests/browser/*.py,tests/test_page_fixtures.py,tests/store/seed_all.py,tests/hub/test_hub_empty.py,tests/hub/test_adopt.py,tests/store/test_store_tables.py,tests/store/test_schema.py,tests/store/test_schema_holds_no_mirrored_stat\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep HEADER_SESSION_ID|is_session_call|write_behind_row|SESSION_CALLS in /Users/manta/source/repos/manta/amoeba/src"
  - "grep PresenceDeps\\(|UserConfig\\(|SessionEntry\\(|EXPECTED_SCHEMA_VERSION\\s*[:=]|def assert_marker_rule|sessions_section|\"sessions\" in /Users/manta/source/repos/manta/amoeba"
  - "grep RUNTIME_TABLES|LAPTOP_TABLES|_owner_required|owner_required|COPY_RUNTIME|EMPTIED_TABLES|RECORD_TABLES|STORE_TABLES in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def claude_settings_path|two.machine|two_machine|TwoMachine in /Users/manta/source/repos/manta/amoeba"
  - "grep said_records_owner_required|instructions|INSTRUCTIONS|Nothing needs you|def assert_marker_rule|silent|client_process|PostToolUse|PreToolUse in /Users/manta/source/repos/manta/amoeba"
  - "grep claude/projects|projects/\\*|\\.claude.*projects|rmtree in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep class ToolPresence|ToolPresence\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep Last beat|Live sessions|SESSION_HEADERS|sessions_section|Directory\\s+\\| in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep session_headers\\(|identity\\s*[:=]|is_session_call|SessionIdentity\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep SESSION_STEP_NAMES in /Users/manta/source/repos/manta/amoeba"
  - "grep testpaths|addopts|markers|norecursedirs|ignore|live|load in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep pytest_collection_modifyitems|collect_ignore|def pytest_addoption|addoption|\"live\"|'live' in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep extra\\s*=|model_config|ConfigDict|unknown|not a known key|unrecognized in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep DOOR_VERSION|== 7|\\b7\\b in /Users/manta/source/repos/manta/amoeba/tests/wire/test_times.py"
sectionsInDocument: 15
sectionsCovered: 15
effort: xhigh
turns: 61
promptTokens: 5161903
cachedTokens: 4879933
cacheWriteTokens: 281912
completionTokens: 152198
durationSeconds: 686.7
costUsd: 0.772373
costBasis: provider
runId: run-20261220-tasks-plan-be9cf710
squadronVersion: 0.25.16
findings:
  - id: F001
    severity: fail
    category: data-safety
    summary: "Live-test cleanup of `~/.claude/projects/*` would delete the PM's own transcripts"
    location: "project-documents/user/tasks/381-tasks.session-report.md:257"
  - id: F002
    severity: concern
    category: correctness
    summary: "A tick stores `client_process` only when the row is due, so the plan's \"every tick\" claim and task 3.4's test are wrong"
    location: "src/amoeba/operations/steps/session.py:36-50"
  - id: F003
    severity: concern
    category: test-coverage
    summary: "Stand-in tests outside the named file would start real report children"
    location: "tests/cli/test_stand_in_said.py:97"
  - id: F004
    severity: concern
    category: sequencing
    summary: "Going back leaves two states that only a hand edit can clear"
    location: "project-documents/user/tasks/381-tasks.session-report.md:264"
  - id: F005
    severity: concern
    category: test-coverage
    summary: "The adoption test's set-up cannot exist as written"
    location: "project-documents/user/tasks/381-tasks.session-report.md:104"
  - id: F006
    severity: concern
    category: design-consistency
    summary: "The stand-in's `working` line is model text, which the design forbids"
    location: "project-documents/user/tasks/381-tasks.session-report.md:230"
  - id: F007
    severity: concern
    category: rules
    summary: "The pre-existing unbounded `record-said` child logs are left out while this slice builds the same pruning"
    location: "project-documents/user/tasks/381-tasks.session-report.md:55"
  - id: F008
    severity: concern
    category: rules
    summary: "The `test_json_unchanged_269` update sits one task after the change that breaks it"
    location: "project-documents/user/tasks/381-tasks.session-report.md:160"
  - id: F009
    severity: note
    category: correctness
    summary: "Child log stem is unspecified"
    location: "src/amoeba/cli/record_said_command.py:179"
  - id: F010
    severity: note
    category: sequencing
    summary: "Linux fixture needs SSH access with no fallback"
    location: "project-documents/user/tasks/381-tasks.session-report.md:79"
  - id: F011
    severity: note
    category: correctness
    summary: "`no_session` from the tool can carry a null reason"
    location: "src/amoeba/mcp/presence.py:60"
  - id: F012
    severity: note
    category: proportionality
    summary: "Wording and proportionality"
    location: "project-documents/user/tasks/381-tasks.session-report.md:265"
---

# Review: tasks — slice 381

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Live-test cleanup of `~/.claude/projects/*` would delete the PM's own transcripts

Task 11.3 says each test removes "its sessions, homes, checkouts, Context Forge projects and `~/.claude/projects/*` directories". Task 1.1 (line 76) does the same with "the `~/.claude/projects/*` directory the capture made". Read literally, the glob removes every Claude Code project folder on the machine, including the PM's real sessions. `record-said` and the stand-in read those transcripts through `transcript_path`. The file's own rule at line 64 says to remove the directories "they made". The existing harness removes only folders found by session id, and asserts `pytest-of-` in the name (`tests/live/said/harness.py:150-162`). Name the folder the test made and delete only that one, in both 1.1 and 11.3.

### [CONCERN] A tick stores `client_process` only when the row is due, so the plan's "every tick" claim and task 3.4's test are wrong

Task 3.3 (line 123) says `UPSERT_SESSION` is "inserted and updated by every tick". Task 3.4 (line 124) requires "a later tick with another value replaces it". In the code, `session_tick` calls `_refresh` (and so the upsert) only when `_due` is true: no row, another member, a heartbeat older than `session_heartbeat_seconds`, or a new push confirmation (lines 106–107). A later tick with a different `client_process` inside the heartbeat window is not stored, so 3.4 fails as written. Production impact is small, because `serve` reads the number once per session id. Either add `client_process` to `_due` and say so in 3.3, or correct "every tick" to "every due tick" and have 3.4 advance past the heartbeat.

### [CONCERN] Stand-in tests outside the named file would start real report children

Task 9.2 (line 231) names only `tests/cli/test_stand_in_command.py` for fake spawner and `ps` runner. But `tests/cli/test_stand_in_said.py:97` calls `run_stand_in()` bare on a settled verdict (`_stop`, line 87). Once 9.2 lands, the default `start_child` and the default `ps` runner run for real in those tests. The rule at line 64 requires `contained_popen` for any test that starts a process. Name this file in 9.2 and pass fakes in its `_stop` helper.

### [CONCERN] Going back leaves two states that only a hand edit can clear

Task 12.1 closes the hook dead end only by order: `amoeba init --remove-hooks` must run before the older release is installed. If it does not, the older `amoeba` exits 2 on `report-turn` and blocks every prompt. The older release cannot clear that state, because its `_AMOEBA_COMMAND` (`src/amoeba/cli/claude_hooks.py:62-64`) matches only `stand-in`, `record-said` and `amoeba-start-gate`. The older `UserConfig` is `extra="forbid"` (`src/amoeba/config/user_config.py:65`), so `session_silent_seconds` makes config reads fail until someone deletes the key by hand. Give the recovery as explicit steps: reinstall the new release and run `amoeba init --remove-hooks`, or name the settings-file entries to delete. Say that the config key is removed by hand.

### [CONCERN] The adoption test's set-up cannot exist as written

Task 2.6 says "a hub holding reports after `hub empty` accepts an adoption". `hub empty` clears `session_reports` (the `HUB_EMPTIED` list at `src/amoeba/store/adoption.py:57`), so a hub cannot hold reports after it. The design's case (design line 483) is a hub with reports and no records, which D9 says an adoption does not refuse. Reword the test to that set-up.

### [CONCERN] The stand-in's `working` line is model text, which the design forbids

Task 9.2 says a settled judgement reports `working` "with the decision's first line". That is the model's text (`judgement.text`, `src/amoeba/cli/stand_in_command.py:244`). D5 (design line 202) says "The line is always the closing message's own, never the model's text", but its table (line 192) keeps the model's line for the sent-back case. The design contradicts itself and the task copies one side. Pick one, state it in both documents, and remove the "always" sentence if the model's line is chosen.

### [CONCERN] The pre-existing unbounded `record-said` child logs are left out while this slice builds the same pruning

Line 55 notes that `record-said`'s child logs under `<logs>/said/children/` "are never pruned" and marks it "Pre-existing, not this slice". Task 7.1 (line 192) adds the same per-event child-log pattern with a day-directory prune. The repo rule is that anything the system writes has a named cleanup. Call the same prune helper for `said/children`, which is one extra call, or file the issue. Either way, the task should say which.

### [CONCERN] The `test_json_unchanged_269` update sits one task after the change that breaks it

Task 5.3 adds `report` to `status -j`. `tests/test_json_unchanged_269.py` compares the rebuilt document byte for byte (`_expected`, lines 51–59), so 5.3 breaks it. The file's rule at line 60 says mechanical updates are made in the task that makes the change, but 5.4 (line 160) puts this one there. The commit point hides the break, but the per-task check fails at 5.3. Move the bullet to 5.3.

### [NOTE] Child log stem is unspecified

Task 7.1 (line 192) names `<stem>` without a rule. `start_child` refuses an existing log, so stems must be unique per child. `record-said` builds its stem from a timestamp and a random token. Say "the same stem as `_start` in `record_said_command.py`".

### [NOTE] Linux fixture needs SSH access with no fallback

Task 1.2 needs `ssh 192.168.1.70`. The plan has no instruction for when access is missing. The BLOCKED rule covers lack of access: write `BLOCKED:` under the task, leave it unchecked, and stop. Say so, so the implementer does not improvise.

### [NOTE] `no_session` from the tool can carry a null reason

Task 6.1 (line 174) returns `{"outcome": "no_session", "reason": <off_reason>}`. `off_reason` is set only by a tick reply with no member. If the first tick fails, as when the hub is down, `off_reason` stays `None`, and the tool returns a null reason. Use `last_error` as the reason in that case, or say what a null reason means.

### [NOTE] Wording and proportionality

- 12.2 repeats the per-section doc checks, and 13.2 repeats the per-section checks. Merge them into those sections.
- 2.1 is a one-line task that fits in 2.2.
- Line 192 says "a listing of at most one entry per day". The meaning is one directory per day; say that.
- Line 101 labels the migration constraint test "(Technical Requirement)", which is not in the design's list.

### Run Digest

- Response length: 21679 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 5161903 / 4879933 / 281912 / 152198 / not computed
- Duration: 686.7 s
- Cost: $0.77 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 12
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 12
- Finding-shaped matches — surviving validation: 12
