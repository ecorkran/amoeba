---
docType: review
layer: project
reviewType: slice
slice: agents-board
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/382-slice.agents-board.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261217
dateUpdated: 20261217
reviewedSha: a473176269a5f3633dbe4b4ed3078962e9782b30
reviewedBlob: a3c881e49bb03cc4b7ffa0d4df866e75c10d1e03
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 71
injected:
  - key: input
    path: "project-documents/user/slices/382-slice.agents-board.md"
    chars: 31271
    sha256: 3f855c617d90a2080eef334bcbf125b1de08d7bbba4e92bc7cc2beba2774c0ed
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 32556
    sha256: 1fccac34c44e30b2501379de1716423bdac91b556721b2d27551f47f6e2b5c05
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/store/said.py"
  - "src/amoeba/operations/steps/models_said.py"
  - "src/amoeba/operations/steps/said.py"
  - "src/amoeba/operations/names.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/operations/served_types.py"
  - "project-documents/user/slices/381-slice.session-report.md"
  - "src/amoeba/store/questions.py"
  - "src/amoeba/store/sql_sessions.py"
  - "src/amoeba/store/machine_runs.py"
  - "src/amoeba/store/checkouts.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "tests/cli/test_parser_names.py"
  - "tests/operations/test_served.py"
  - "tests/test_contract_docs.py"
  - "project-documents/user/architecture/380-slices.hub-view.md"
  - "project-documents/user/slices/380-slice.browser-door.md"
  - "src/amoeba/hub/calls.py"
  - "tests/test_import_boundaries.py"
  - "src/amoeba/operations/run_gather.py"
  - "src/amoeba/operations/status.py"
searches:
  - "list_files **/{list_sessions,status_machines,same_checkout,session_report_view,session_view,served,served_runners,served_types,names,page_calls,protocol,tools,said,questions,sessions,session_reports,migrations,models_report,report,report_turn_command,stand_in_command,names}.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files **/store/schema/*.sql in /Users/manta/source/repos/manta/amoeba"
  - "grep DOOR_VERSION\\s*=|EXPECTED_SCHEMA_VERSION\\s*= in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/{operations,cli,store,mcp,wire,page}/**/*.{py,ts,tsx} in /Users/manta/source/repos/manta/amoeba"
  - "grep ^DOOR_VERSION|DOOR_VERSION: Final|EXPECTED_SCHEMA_VERSION\\b.*=|def checkouts_on_machine|said_keep_days|said_records|UNIQUE|PRIMARY KEY in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep SESSIONS|sessions|session_row|list_sessions|ListSubject\\.|\"Session\"|Session\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep extra\\s*=|model_config in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/model_base.py"
  - "grep report[-_]turn|report_turn in /Users/manta/source/repos/manta/amoeba"
  - "grep list sessions|oldest|0(19|20|21)_|EXPECTED_SCHEMA_VERSION|DOOR_VERSION|door version|session_reports|PAGE_CALLS|list_sessions|\\bsession_report\\b|conversation|prune_after_days|silent in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep list sessions|oldest|0(19|20|21)_|EXPECTED_SCHEMA_VERSION|DOOR_VERSION|door version|session_reports|conversation|prune_after_days|silent|Session\\b|behind|machine_runs|reports_more|ended in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "list_files project-documents/user/slices/3[89]*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep order|oldest|newest|sort in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep session_id|machine|directory|working_directory|paused_at in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/013_local_work.sql"
  - "grep machine|directory|working_directory|member_id in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep class Session\\b|class QuestionRecord|class Member\\b|class MachineRuns|claimed_at|updated_at|checkout:|machine_id|session_id:|member_id: in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/models.py"
  - "grep working_directory|class RunLine|class RunsDocument|class OpenRun|checkpoint|pipeline in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/runs_document.py"
  - "grep session_id|sys\\.stdin|stdin in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep SERVED_OPERATIONS|WRITING_CALLS|STEP_CALLS|UNKNOWN_ADVICE|STEP_MODELS|OperationName\\)|len\\(SERVED|len\\(STEP|EXPECTED_SCHEMA_VERSION|== 1[0-9]\\b|== 2[0-9]\\b|DOOR_VERSION in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep cli-contract|mcp-server|store-contract|hub-setup|said_records|list sessions|sessions in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep session_report_view|steps/models_report|steps/report\\.py|page_calls|dev:fixtures|client\\.py|list_sessions|same_checkout|session_view|conversation|open_read_only|#code|amoeba add in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices"
  - "grep def test_|docs/|\\.md in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep sweep|call_scope|def _sweep|prune|expired in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/calls.py"
  - "grep 382|agents-board|[Aa]gents board|by state|by program|load|NFR|latency|milliseconds|seconds in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/380-slices.hub-view.md"
  - "grep load|every second|five seconds|ten pages|milliseconds|p95|latency|limit in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep MAX_TICK_SECONDS|MAX_GAP_SECONDS|load case|load test|Load in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
  - "grep def open_read_only|def call_scope|def read\\(|query_only|mode=ro in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "grep open_read_only|read_only|query_only|mode=ro in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class AnswerRecord|answered_by|recorded_at:|class QuestionState|WAITING_ON_PM =|CLAIMED =|ANSWERED|CLOSED =|NOTICE|notice|class Checkout\\b|path:|said_notice|SAID_NOTICE|QUOTED in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep Hub-setup|Go back a version|update_live|## Go back in /Users/manta/source/repos/manta/amoeba"
  - "grep class AnswerRecord|class QuestionState|WAITING_ON_PM|ANSWERED_UNRESUMED|answered_by:|recorded_at:|PM_SAID_NOTICE|SAID_NOTICE|notice: str in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class QuestionState|class CheckoutRow|class Checkout\\(|path: str in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep def get_member\\b|removed_at IS|def get_member_including|def member_name_for_id|SELECT_MEMBER\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep len\\(TOOLS\\)|== \\d+|TOOLS|SERVED_OPERATIONS|WRITING_CALLS|STEP_CALLS in /Users/manta/source/repos/manta/amoeba/tests/mcp_server/test_tools.py"
  - "grep def test_|FORBIDDEN|forbidden|may not import|must not import|store.*operations|operations.*cli|wire in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep list|sessions in /Users/manta/source/repos/manta/amoeba/tests/test_json_unchanged_269.py"
  - "grep child|stdin|temporary|tmp|JSON in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/381-slice.session-report.md"
  - "grep SESSION_STORE|session_store|STORE_SESSION|def test_|machine_runs|said|CALLERS|allowed in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep SESSION_STEPS|SESSION_STORE_FUNCTIONS in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep resolve\\(\\)|realpath|os\\.path\\.realpath|Path\\.cwd\\(\\)|SESSION_DIRECTORY|HEADER_SESSION_DIRECTORY|directory= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep SESSION_SHOWN_CHARS\\s*[:=]|def is_entry_id|ENTRY_ID_PATTERN in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep store_calling_runs|put_machine_runs|machine_runs in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep working_directory|resolve\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/run_gather.py"
  - "grep class ListedRun|working_directory: |def listed_run|working_directory= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep 44|sideways|as text|shown as text|one link|screen reader|mark|phone|390 in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/380-slice.browser-door.md"
sectionsInDocument: 36
sectionsCovered: 36
effort: xhigh
turns: 72
promptTokens: 5204072
cachedTokens: 4936806
cacheWriteTokens: 267206
completionTokens: 141911
durationSeconds: 646.3
costUsd: 0.764296
costBasis: provider
runId: run-20261217-slices-plan-2f22c278
squadronVersion: 0.25.15
findings:
  - id: F001
    severity: concern
    category: failure-modes
    summary: "A machine upgraded before the hub gets a `status` warning that nothing produces"
    location: "project-documents/user/slices/382-slice.agents-board.md:208"
  - id: F002
    severity: concern
    category: operator-walkthrough
    summary: "Verification walkthrough step 2 cannot run as written"
    location: "project-documents/user/slices/382-slice.agents-board.md:389-391"
  - id: F003
    severity: concern
    category: nfr
    summary: "The page's `session` read has no restated performance target"
    location: "project-documents/user/slices/382-slice.agents-board.md:361"
  - id: F004
    severity: concern
    category: consistency
    summary: "The design says the page keeps the server's order, then sorts headings by name"
    location: "project-documents/user/slices/382-slice.agents-board.md:98"
  - id: F005
    severity: concern
    category: integration
    summary: "Path matching is text-only, and the three sources are not normalized the same way"
    location: "project-documents/user/slices/382-slice.agents-board.md:155-156"
  - id: F006
    severity: concern
    category: testing
    summary: "Test Cases omit normal-use boundaries the design decides"
    location: "project-documents/user/slices/382-slice.agents-board.md:447"
  - id: F007
    severity: concern
    category: proportionality
    summary: "Overweight design; cut these"
    location: "project-documents/user/slices/382-slice.agents-board.md"
  - id: F008
    severity: note
    category: dependencies
    summary: "Door version and schema values depend on 380 and 381"
    location: "project-documents/user/slices/382-slice.agents-board.md:353"
  - id: F009
    severity: note
    category: consistency
    summary: "Reuse the existing eight-character constant"
    location: "project-documents/user/slices/382-slice.agents-board.md:214"
  - id: F010
    severity: note
    category: interfaces
    summary: "Two new store reads are missing from Interfaces Required"
    location: "project-documents/user/slices/382-slice.agents-board.md:74-79"
  - id: F011
    severity: note
    category: error-handling
    summary: "A malformed `conversation` drops the state report too"
    location: "project-documents/user/slices/382-slice.agents-board.md:439"
  - id: F012
    severity: note
    category: behavior
    summary: "Same conversation open in two live sessions"
    location: "project-documents/user/slices/382-slice.agents-board.md:128-129"
  - id: F013
    severity: note
    category: integration
    summary: "The `Session` column needs a flag in the shared renderer"
    location: "project-documents/user/slices/382-slice.agents-board.md:95"
  - id: F014
    severity: note
    category: documentation
    summary: "Fixture sentence contradicts itself"
    location: "project-documents/user/slices/382-slice.agents-board.md:322"
  - id: F015
    severity: note
    category: testing
    summary: "Existing test sets need `session` added"
    location: "project-documents/user/slices/382-slice.agents-board.md:357"
---

# Review: slice — slice 382

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] A machine upgraded before the hub gets a `status` warning that nothing produces

D8 says a machine upgraded first "loses its hook reports until then, and `status` there warns of them." No mechanism produces that warning. The door version is 8 on both sides, so `behind` does not fire. 382 changes no hook entry, so 381's "hooks out of date" warning (381-slice.session-report.md:221) does not fire either. The old hub refuses the new field because `StepModel` is `extra="forbid"` (`src/amoeba/operations/steps/model_base.py:18`), and nothing tells the machine. The operator row at line 479 inherits the gap. A usable source exists: `hello` returns `hub_version` (`src/amoeba/wire/protocol.py:108`), so `status` can compare its own program version with the hub's. Otherwise, drop the warning claim. Add a test line for this skew either way.

### [CONCERN] Verification walkthrough step 2 cannot run as written

Step 2 says to "save the client script of 381's walkthrough, step 2 ... with the state and line taken from its second and third arguments and a wait of 600." 381's script (381-slice.session-report.md:397-410) is an inline heredoc that hard-codes `working` and "Reading the plan" and sleeps 60 seconds. The operator would have to author the modified script from a description. The script reads `sys.argv[1]` as the server command, so the state and line from `run()` arrive at `argv[2]` and `argv[3]`, which the text does not say. Inline the script with its arguments and wait.

### [CONCERN] The page's `session` read has no restated performance target

The architecture requires that a load test shows no tick slowed (380-arch.hub-view.md:200), and this slice adds a read to that path. Line 361 says only "stays within the same limits." 380 defines them: a four-thread page-read limiter and a refusal after five seconds without a thread (380-slice.browser-door.md:190), and `MAX_TICK_SECONDS` and `MAX_GAP_SECONDS` (380-slice.browser-door.md:438). `session` is heavier than `list`. Its words query is an `IN` list over every distinct conversation of the session's kept reports, with no cap (line 144). It parses a runs report, and a reply can carry up to 50 words of 4,000 characters each (line 493) on every five-second poll. State the bound `session` must meet, and either cap the conversation list or replace it with a subquery.

### [CONCERN] The design says the page keeps the server's order, then sorts headings by name

Line 98 says the page "works nothing out ... and keeps the order it was given." Line 195 says the by-program view puts "each program by name, then each machine by name." Both cannot hold. The architecture says where rows stand is the page's own, "in the order the operation gave" (380-arch.hub-view.md:57). Decide whether the operation sends the groups in order or the page sorts them, and fix line 98 to match. Success criterion 343 checks placement only.

### [CONCERN] Path matching is text-only, and the three sources are not normalized the same way

D3 compares path text with no normalization rule. The checkout path is resolved (`src/amoeba/operations/here.py:99`), a question's checkout is `git_root(...) or directory.resolve()` (`src/amoeba/operations/pause_eligibility.py:211`), and a session's directory is `Path.cwd()` (`src/amoeba/mcp/presence_task.py:47`). A run's `working_directory` is stored as Squadron reports it, with no resolve (`src/amoeba/operations/run_gather.py:236`). On this Mac, a run spelled `/var/...` for a checkout stored as `/private/var/...` would match nothing, and the run would be missing from the session's page with no message. I have not verified what Squadron emits. Name which side resolves run directories before the runs document is built, and add a test line with a symlinked checkout and run.

### [CONCERN] Test Cases omit normal-use boundaries the design decides

D4 caps words and questions at 50 (lines 165-170), but only reports have a boundary line (447). Add "Exactly 50 words: `words_more` false; 51: true" and the same for questions. D6's order for cards that are not waiting (line 193) has no line; the waiting-order line (453) exists. Add "two working sessions: by member name, then by start." Each is a normal-use path, and each line is the fix.

### [CONCERN] Overweight design; cut these

- D8 (lines 205-208) restates the plan's door-version rule (380-slices.hub-view.md:28). Keep only the skew sentence, which must become a test (finding 1).
- Special Considerations line 493 restates the architecture's browser and words principles (380-arch.hub-view.md:62 and :192). Cut it or cite it in one line. Line 494 restates 271's identity caveat; cut it.
- UI Specifications lines 305-310 repeat 380's phone and no-colour-alone rules (380-slice.browser-door.md:372), and success criteria lines 345 and 349 repeat them again. Keep one statement, in 380, and cite it.
- Success criteria 343-349 restate test cases and the walkthrough. Keep only those no test line covers.

### [NOTE] Door version and schema values depend on 380 and 381

Today `DOOR_VERSION` is 7 (`src/amoeba/wire/times.py:13`) and `EXPECTED_SCHEMA_VERSION` is 18 (`src/amoeba/store/migrations.py:25`). The values 8 and 21 hold only after 381 and 380 land. Write "8, as 381 sets it" and "21, after 019 and 020."

### [NOTE] Reuse the existing eight-character constant

Line 54 and line 214 both use "eight" as a literal. `SESSION_SHOWN_CHARS = 8` already exists (`src/amoeba/cli/render/said.py:25`). Name it so the `Session` column and the short-id minimum share one value.

### [NOTE] Two new store reads are missing from Interfaces Required

"A session's machine id" is a new read: the session columns have no machine (`src/amoeba/store/sql_sessions.py:23-26`). The removed member's name in `ended` needs `get_member_any`, since `get_member` filters removed members (`src/amoeba/store/sql.py:67-70`, `src/amoeba/store/programs.py:102`). Name both reads.

### [NOTE] A malformed `conversation` drops the state report too

A malformed optional `conversation` makes `session_report` refuse the whole report, so the card keeps its old state. Claude Code ids are UUIDs, so this is unlikely. Say whether the child should drop the field and keep the state instead.

### [NOTE] Same conversation open in two live sessions

If a conversation is resumed in a second window while the first is live, both pages show the same words. Success criterion 346 covers only distinct conversations. State the intended result and add a test line.

### [NOTE] The `Session` column needs a flag in the shared renderer

`cli/render/sessions.py` renders `status`'s Live sessions too, and 380 has `list sessions` reuse its cells (380-slice.browser-door.md:219). Say that the column is a parameter, so `status` text does not change.

### [NOTE] Fixture sentence contradicts itself

"One `session` reply for each card, an ended one among them": an ended session has no card. Reword.

### [NOTE] Existing test sets need `session` added

`tests/cli/test_parser_names.py:122-142` needs a `session` entry in `minimal`, with an ID argument. `tests/mcp_server/test_tools.py:52-59` `READ_TOOLS` must include `session`, or the advice test at lines 109-118 expects the wrong advice. Name both sets.

### Run Digest

- Response length: 20416 chars
- Response is newline-free: no
- Tool calls made: 71
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 72
- Tokens — prompt / cached / cache write / completion / reasoning: 5204072 / 4936806 / 267206 / 141911 / not computed
- Duration: 646.3 s
- Cost: $0.76 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 15
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 15
- Finding-shaped matches — surviving validation: 15

## Resolution

- Finding 1: rejected. The warning exists: a refused report is a `failed` line in 381's report log, and `amoeba status` warns of those for 24 hours (381, D3). D8 now cites it.
- Finding 2: changed. The client script is inline in step 2, with its arguments and wait. An earlier round asked for it to be cut; being runnable matters more.
- Finding 3: changed. The load case names `MAX_TICK_SECONDS` and `MAX_GAP_SECONDS` and reads a session at the cap of 50 words. The conversations are a subquery.
- Finding 4: changed. The page orders headings by name and keeps the operation's order for rows. The architecture's sentence says the same.
- Finding 5: changed. `run_gather` resolves run directories on the machine before sending them, with a symbolic-link test case.
- Finding 6: changed. The boundary case covers reports, words and questions, and a case for the order of working sessions was added.
- Finding 7: changed in part. Cut Special Considerations, the repeated phone and color rules in UI Specifications, and the checkout criterion, now a test case. D8 stays, because it says what happens when a machine is upgraded first. The other criteria stay, because they are the plan's.
- Finding 8: no change. Prerequisites names 380 and 381, and 381 sets both numbers.
- Finding 9: deferred to the task breakdown: which constant holds the eight characters.
- Finding 10: no change. The component table lists the machine id read, and the result table says a removed member's name is given.
- Finding 11: rejected. Claude Code's ids have the required shape, so a malformed one means broken input, and refusing it shows in `status`.
- Finding 12: no change. D1 says a resumed conversation is the same conversation, so both windows show its words.
- Finding 13: no change. The component table already says the column is in `list sessions` only and that `status` text does not change.
- Finding 14: changed. The fixture sentence no longer gives an ended session a card.
- Finding 15: deferred to the task breakdown. The design already names both test files.
