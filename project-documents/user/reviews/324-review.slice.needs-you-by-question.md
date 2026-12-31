---
docType: review
layer: project
reviewType: slice
slice: needs-you-by-question
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/324-slice.needs-you-by-question.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: a91dfe4fba1be0ee4f9a30bd5882141350b23c55
reviewedBlob: e5b592201ad6e8ec1e9b60bfc425ef71c0342bd9
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 91
injected:
  - key: input
    path: "project-documents/user/slices/324-slice.needs-you-by-question.md"
    chars: 44867
    sha256: ff1d24318f1fd93b15bda80c0d63b93a361a47e7456bf06b283695ad888f3cea
    whole: true
  - key: against
    path: "project-documents/user/architecture/320-arch.stand-in.md"
    chars: 38615
    sha256: c5bcfbb66e11cec60dd0721b87a140f931e5b379a2c3151483c9e19fe12fea67
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/store/schema/029_case_orders.sql"
  - "src/amoeba/store/case_values.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/store/schema/025_user_messages.sql"
  - "src/amoeba/operations/grants.py"
  - "src/amoeba/operations/guarded_actions.py"
  - "src/amoeba/operations/needs_you.py"
  - "page/src/needs-you/rows.ts"
  - "src/amoeba/cli/render/needs_you.py"
  - "src/amoeba/operations/session_view.py"
  - "src/amoeba/operations/session_models.py"
  - "src/amoeba/operations/write_to_session.py"
  - "src/amoeba/operations/page_calls.py"
  - "tests/browser/session_client.py"
  - "tests/stand_in_turn.py"
  - "src/amoeba/store/case_ends.py"
  - "src/amoeba/store/message_sweep.py"
  - "src/amoeba/operations/steps/cases.py"
  - "src/amoeba/operations/steps/said.py"
  - "src/amoeba/store/sql_activity_columns.py"
  - "src/amoeba/store/schema/021_report_conversation.sql"
  - "src/amoeba/operations/steps/case_grants.py"
  - "tests/test_import_boundaries.py"
  - "tests/store/test_schema_holds_no_mirrored_state.py"
  - "src/replay/run.py"
  - "tests/test_contract_docs.py"
  - "project-documents/user/architecture/320-slices.stand-in.md"
  - "src/amoeba/store/sql_cases.py"
searches:
  - "list_files project-documents/user/architecture/320* in ."
  - "list_files src/amoeba/store/schema/*.sql in ."
  - "grep EXPECTED_SCHEMA_VERSION|DOOR_VERSION\\s*= in src/amoeba"
  - "list_files src/amoeba/store/case*.py in ."
  - "list_files src/amoeba/store/session*.py in ."
  - "grep DOOR_VERSION|door_version.*13|= 13\\b in src/amoeba"
  - "grep class MessageKind|NOTICE|class CaseClosedReason|class Writing|_writing|def write_to_session|def insert_user_message|def record_page_words|def write_delivery|def session_of|def status_at|def first_said_since|def case_open|def terms in src"
  - "grep CREATE TABLE messages|CREATE TABLE user_messages|CREATE TABLE said_records|CREATE TABLE session_reports|CREATE TABLE deliveries|CREATE TABLE sessions\\b in src/amoeba/store/schema"
  - "grep ^def |^class |^[A-Z_]+(: Final)? ?=|def _missing in src/amoeba/operations/grants.py"
  - "grep ^def |^class |^[A-Z_]+(: Final)? ?=|BY_REPLY|his_alone|destroy in src/amoeba/operations/guarded_actions.py"
  - "list_files src/amoeba/**/{case_grants,check_input,sql_said,said,sql_cases,sql_activity_cases,needs_you*,writing,answer_case,dismiss,answer,page_calls,session_notices,case_sessions,case_measure,stand_in_said,stand_in_case,models_cases,channel_event,message_results,write_to_session}.py in ."
  - "grep ^def |^class |^[A-Z_]+(: Final)? ?= in src/amoeba/operations/steps/case_grants.py"
  - "grep ^def |^class |^[A-Z_]+(: Final)? ?=|said|wrote in src/amoeba/operations/check_input.py"
  - "grep ^def |^class |^[A-Z_]+(: Final)? ?= in src/amoeba/store/said.py"
  - "grep ^def |^class |^[A-Z_]+(: Final)? ?= in src/amoeba/store/cases.py"
  - "grep KIND_WORDS|rowsOf|isBefore|ORDER|order in src/amoeba/cli/render/needs_you.py"
  - "list_files page/src/needs-you/**/* in ."
  - "grep class NeedsYouKind|class NeedsYouEntry|class NeedsYouResult|class NeedsYouSession|class NeedsYouOutcome in src/amoeba/operations/needs_you_models.py"
  - "grep not_waiting|NOT_WAITING|not_open|no_such_case|NO_SUCH|QUESTION_WRITES|409 in src/amoeba"
  - "grep class |UNCHANGED|unchanged|run_id|paused_at|reason|NOT_OPEN|NO_SUCH in src/amoeba/operations/dismiss.py"
  - "grep class |run_id|paused_at|text|recommend|said|written|told|Writing|writing in src/amoeba/operations/answer.py"
  - "grep case|Case in src/amoeba/cli/parser.py"
  - "grep case:|\"case\"|CASE_PREFIX|case_id in src/amoeba"
  - "grep MAX_CALL_SECONDS|def test_.*load|200|look_ups|look-up in tests"
  - "list_files {docs/cli-contract.md,docs/mcp-server.md,docs/store-contract.md,docs/hub-setup.md,scripts/update_live.py,tests/stand_in_turn.py,tests/browser/session_client.py,tests/store/test_migration_029.py,tests/store/schema_28.py,tests/store/schema_29.py,tests/store/test_migration_030.py,src/replay/report.py,s\u2026 in ."
  - "grep MAX_CALL_SECONDS|def record_text|def parse_record|ActivityKind\\.CASE|\"--worked\"|\"--reply\"|add_argument\\(\"--reply|add_argument\\(\"--worked|\"live\"|\"answer\"|argv\\[|sys.argv in tests"
  - "grep MAX_CALL_SECONDS|def record_text|def parse_record|record_text\\( in src"
  - "grep backup|hub|sqlite|def main|argparse|add_argument in scripts/update_live.py"
  - "grep session_stale_seconds|prune_notes|prune_after_days|case_keep_days|case_open_days|said_keep_days|request_open_ttl_hours in src/amoeba/config"
  - "grep report|def say|def end|state|waiting|ended in tests/stand_in_turn.py"
  - "grep def _entry|counterparty|raise|user|NOTE|kind in src/amoeba/mcp/channel_event.py"
  - "grep since|user_messages|def |prune_notes|sweep_due|amoeba_notices in src/amoeba/operations/inbox.py"
  - "grep def prune_notes|def sweep_due|prune_notes|sweep_due|def prune_|def sweep in src"
  - "grep sweep_cases\\(|sweep_user_messages\\(|sweep\\(|sweep_due\\( in src"
  - "grep sweep|cases_due in src/amoeba/operations/status.py"
  - "grep conversation in src/amoeba/store/session_reports.py"
  - "grep for_pm|ForPm|left_to_pm|class .*Model|class .*Reply|text:|Field\\(|opus|sonnet|default in src/amoeba/operations/steps/models_cases.py"
  - "grep opus|sonnet|check_model|judge_model|default|DEFAULT in src/amoeba"
  - "grep stand_in_(model|check)|check_model|judge_model|stand_in_decides|answer_limit|for_pm in src/amoeba"
  - "list_files src/amoeba/operations/stand_in*.py in ."
  - "grep ^def |^class |said|message|reply|answer in src/amoeba/operations/stand_in_check.py"
  - "grep for_pm|dialog|Dialog|said|reply|question|recommend in src/amoeba/operations/stand_in_prompt.py"
  - "grep for_pm|FOR_PM|class |def |text|reason in src/amoeba/operations/stand_in_judge.py"
  - "grep DOOR_VERSION|EXPECTED_SCHEMA_VERSION|== 13|== 29|== 28|schema_version.*29|door_version.*13|\\b13\\b.*door|prompt.?hash|sha256|PROMPT_HASH in tests"
  - "grep \\b(13|29|30)\\b in tests"
  - "grep event|CHECK in src/amoeba/store/schema/006_messages.sql"
  - "grep class DeliveryEvent|SENT|CANCELLED|EXPIRED|ANSWERED|UNDELIVERED|NOTE|SEEN|=\\s*\" in src/amoeba/store/vocabulary.py"
  - "grep dismiss|DISMISS|\"answer\"|ANSWER\\b|def answer|def dismiss in src/amoeba/mcp/tools.py"
  - "grep DISMISS|dismiss in src/amoeba/cli/commands.py"
  - "grep add_argument\\(\\s*\"--(sample|compare|check-model|model|seconds|judge-cost|max-cost)\"|\"--(sample|compare|check-model|max-cost|judge-cost)\"|HOME_VARIABLE\\s*[:=]|hash in src"
  - "grep --compare|--sample|--check-model|--max-cost|--judge-cost|--seconds|prompt_hash|PROMPT_HASH|prompt hash in /Users/manta/source/repos/manta/amoeba"
  - "grep --max-cost|--seconds|add_argument\\(\"--compare\"|def .*compare in src/replay/commands.py"
  - "grep def test_|CONTRACT|\\.md|docs/|parse|assert in tests/test_contract_docs.py"
  - "grep instructions|INSTRUCTIONS|pass|since|once in src/amoeba/mcp/instructions.py"
  - "grep 324|needs-you|Needs you|measure|within each|three counts|overrul in project-documents/user/architecture/320-slices.stand-in.md"
  - "grep \\$\\s?[0-9]+|cost|Cost in project-documents/user/architecture/320-slices.stand-in.md"
  - "grep fact|known|class LookUp|name in src/amoeba/look_ups/models.py"
  - "grep look_ups|fact|answer in src/amoeba/store/case_look_ups.py"
  - "grep sweep_cases\\(|cases_due|_writing|_entry_order|KIND_WORDS|CaseClosedReason|MessageKind|NeedsYouKind\\.|isBefore|rowsOf|waiting_live_sessions|needs_you_in\\( in tests"
  - "list_files page/src/{activity/case-view.tsx,answer/*.ts*,data/*.ts,answer/**/*} in ."
  - "grep Go back a version in docs/hub-setup.md"
  - "grep look_ups|LookUp|answer in src/amoeba/operations/case_models.py"
sectionsInDocument: 39
sectionsCovered: 39
effort: xhigh
turns: 92
promptTokens: 6750221
cachedTokens: 6479854
cacheWriteTokens: 270287
completionTokens: 170993
durationSeconds: 717.8
costUsd: 0.897075
costBasis: provider
runId: run-20261231-p456-3b21308a
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: authorization
    summary: "D6 grants `destroy` and `his_alone` from the answer to the previous case, but calls it \"that very case\""
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:225"
    conflictsWith: "project-documents/user/architecture/320-slices.stand-in.md"
  - id: F002
    severity: concern
    category: authorization
    summary: "\"Do this\" stores the judge's sentence as his words, and the check's handling is unstated"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:183"
  - id: F003
    severity: concern
    category: hidden-question
    summary: "An agent can dismiss its own question from a terminal or MCP, and the list gives no sign"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:184"
  - id: F004
    severity: concern
    category: sequence
    summary: "A resend of an undelivered case answer can reach a session that did not ask"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:621"
  - id: F005
    severity: concern
    category: performance
    summary: "Notices are read by polling `inbox` with no index, and the load test does not cover `inbox`"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:333-340"
  - id: F006
    severity: concern
    category: walkthrough
    summary: "The walkthrough's notice counts cannot hold: the session client re-prints each notice on every poll"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:503"
  - id: F007
    severity: concern
    category: walkthrough
    summary: "Walkthrough step 10 has a step with no command and a stop with no continuation"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:544"
  - id: F008
    severity: concern
    category: cost-authority
    summary: "The $400 budget ignores what 323 already spent"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:271"
  - id: F009
    severity: concern
    category: consistency
    summary: "`took_recommendation` has three different rules"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:329"
  - id: F010
    severity: concern
    category: under-specification
    summary: "The page's run-shaped keys and drafts have no case form"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:100"
  - id: F011
    severity: concern
    category: under-specification
    summary: "The component table omits the modules that build what the judge and the check see"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:97"
  - id: F012
    severity: concern
    category: proportionality
    summary: "Mechanism that can be cut or deferred"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:227"
  - id: F013
    severity: concern
    category: edge-case
    summary: "No test line for an answer to a live session without push confirmed"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:546"
  - id: F014
    severity: note
    category: scope
    summary: "The state table lists four closes; the architecture lists five"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:106"
  - id: F015
    severity: note
    category: layering
    summary: "The rule for the recommendation is required to be written once, but no module is named"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:431"
  - id: F016
    severity: note
    category: parent-doc
    summary: "The architecture's measure lists overrules; the plan and the design list \"settled\""
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:249"
  - id: F017
    severity: note
    category: tests
    summary: "Some tests that pin what this design changes are not named"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:434"
  - id: F018
    severity: pass
    category: existing-code
    summary: "Existing-code claims that check out"
    location: "project-documents/user/slices/324-slice.needs-you-by-question.md:227"
---

# Review: slice — slice 324

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] D6 grants `destroy` and `his_alone` from the answer to the previous case, but calls it "that very case"

Lines 225 to 227 say the two lines that need "his reply to that very case" are granted by his page answer to the case before this one, the next lower number in the conversation. Plan 324 says a page answer "is his answer to that very case for the grants" (`320-slices.stand-in.md:123`). The architecture's guard table says destroying data and `his_alone` take "His answer to this very case. Nothing given ahead of time is enough" (`project-documents/user/architecture/320-arch.stand-in.md:148-149`). `320-arch.stand-in.md:168` does say an answer to a case "holds for the next case of that session" when the agent asks again, so the design has a basis. It does not cite that line, and it labels the rule "that very case". The success criterion at line 423 and the test at line 568 pin the next-case behaviour for data destruction. The PM has to settle which reading applies before `BY_REPLY` is built. If the plan's reading stands, cut `BY_REPLY`, `Facts.reply`, the prior-case lookup and the `cases_answered` index (line 331).

### [CONCERN] "Do this" stores the judge's sentence as his words, and the check's handling is unstated

Pressing "Do this" writes `Do what Amoeba recommends: <recommendation>` to `said_records` with source `page` (lines 183 and 192). The recommendation is a model's sentence written from an agent's text (line 635). So a model's sentence becomes a record of his words that a grant can rest on, for `release` and, through the finding above, for `destroy`. Line 183 cites precedent (271). The design never says whether the check is shown the "Amoeba recommends" provenance, or whether a recommendation press can grant a guarded action at all. The architecture says Amoeba "never writes as him" (`320-arch.stand-in.md:59`). Decide it in the text: the `said` row carries a `recommended` flag that the check sees, or a recommendation press grants nothing.

### [CONCERN] An agent can dismiss its own question from a terminal or MCP, and the list gives no sign

D5 (lines 196 to 205) limits what a terminal answer may grant. It does not limit dismissal. Line 184 lets `dismiss` take a case, and `dismiss` is already an MCP tool (`src/amoeba/mcp/tools.py:160-165`). A dismissed case hides its session (line 145) and tells nobody (line 247). So an agent that runs `amoeba dismiss case:N` on its own question removes that question and its session from the PM's list. `closed_via` records the door (line 328) and `activity` shows it, so it is not invisible, but the list gives no sign. Plan 324 names CLI and MCP dismissal (`320-slices.stand-in.md:123`), so this is a decision for the PM: restrict dismissal to the page, as D5 does for answers, or state that an agent can clear its own question.

### [CONCERN] A resend of an undelivered case answer can reach a session that did not ask

The operator table says an undelivered message is "sent again, or dropped". The resend path is `write_to_session`, and its `_replaced` check (`src/amoeba/operations/write_to_session.py:131-135`) compares only the member of the replaced message with the target session's member. Nothing requires the resend to go to the session that asked. A case answer resent to another live session of the same member would reach a session that did not ask. Add a rule (resend only to the case's session under D2's rule, or refuse with `ended`) and a test line.

### [CONCERN] Notices are read by polling `inbox` with no index, and the load test does not cover `inbox`

`inbox` gains `amoeba_notices` (line 309), and the walkthrough polls it every two seconds. An `inbox` call without `since` shows a notice again (line 241). The only index that serves a session's messages is `messages_to_session`, and it is partial: `WHERE kind = 'user'` (`src/amoeba/store/schema/025_user_messages.sql:106-108`). A query for `kind = 'notice'` cannot use it, so each poll of each session scans `messages`. The architecture requires every session call to stay cheap on the hub (`320-arch.stand-in.md:288`). The load requirement at line 433 covers `needs_you` only. Name an index for notices and add `inbox` to the load test.

### [CONCERN] The walkthrough's notice counts cannot hold: the session client re-prints each notice on every poll

Step 5 expects one `live notice case:4:answered answered` line (line 503). Step 6 expects `grep -c "case:5:aged" live.log` to print 1 (line 513). The session client calls `inbox` with only `directory` every two seconds (`tests/browser/session_client.py:61`). Its `_seen` set dedupes user messages only (line 66). Line 449 says the client "prints each notice", and D7 (line 241) makes a notice show on each call without `since`. As written the log gets one line per poll, and both expectations fail. The client has to keep the ids it has printed.

### [CONCERN] Walkthrough step 10 has a step with no command and a stop with no continuation

Nothing creates the worktree of `main`, and the step ends with "the worktree is removed" and no command for it. The two runs use `--max-cost 40` (lines 540 and 541). A run that reaches the cap stops and prints its own continuation, `run --continue <id> --max-cost …` (`src/replay/commands.py:203`). The step does not say to run it. Add the `git worktree add` and `git worktree remove` commands, and a line that says to continue a run that stopped at the cap.

### [CONCERN] The $400 budget ignores what 323 already spent

Line 271 says "All of them together stay under $400, the most the PM's standing answer 7 allows without asking." The plan's notes say the 323 runs over the set "cost $357.30 of the $400 allowed" (`project-documents/user/architecture/320-slices.stand-in.md:374`). If the $400 counts across the initiative, about $42.70 is left. The design's own sample costs about $20 with `sonnet` as the check (plan notes, `320-slices.stand-in.md:317`), and `opus` costs more. State what remains and whether the allowance is per slice or per initiative. Standing answer 7 is not in the repo, so I could not verify its wording.

### [CONCERN] `took_recommendation` has three different rules

The column table says "1 only for `answered`" (line 329). D8 counts only answers "on the page with 'Do this'" (line 257). The walkthrough expects a terminal `--recommended` answer to count as 0 (line 492). Under the column rule a terminal recommended answer sets the flag, so `activity case:N` (line 315) shows it as taken while the measure does not count it. Pick one rule and write it in all three places.

### [CONCERN] The page's run-shaped keys and drafts have no case form

The Page row says `rowsOf` and `isBefore` will compare D1's values. Other functions in `page/src/needs-you/rows.ts` also key on the run. `askedOf` reads `entry.run` and returns a `{ runId, pausedAt }` `AskedQuestion` (lines 16 to 28). `keyOf` builds its key from `entry.run.run_id` and `entry.run.paused_at` (lines 38 to 42). A `case` entry has no run, so these fail on it. The draft store is keyed by `pauseKey`. Line 374 says "A draft belongs to its case", but nothing says how a case draft is keyed or what `AskedQuestion` becomes. Name each change in `rows.ts`, `answer/drafts.tsx`, and the entry schema in `page/src/data/needs-you-schemas.ts`.

### [CONCERN] The component table omits the modules that build what the judge and the check see

D6 changes what the judge sees (dialog answers with numbers and a flag for whether they follow his last message, line 217). It also changes what the check sees (`said N`, `message N`, lines 217 to 219). The dialog answers are rendered in `src/amoeba/operations/stand_in_prompt.py:194`. The check's words are rendered in `src/amoeba/operations/stand_in_check.py:109-124`, which labels typed messages `message N` (line 117). Neither file is in the table: line 97 is the judge row and line 98 the grants row. `stand_in_judge.py`, which builds `for_pm` and cuts the text (`:177`), is also changed by D3 and is missing. Add all three.

### [CONCERN] Mechanism that can be cut or deferred

(a) `BY_REPLY`, `Facts.reply`, the prior-case lookup and the `cases_answered` index (lines 225 to 227 and 331) exist only for `destroy` and `his_alone`. If the first finding resolves to "that very case", all of it goes.
(b) D3 gives the question a 200-character limit (line 165) and also says a long question is cut (line 170). Pick one. The cut that `judge_hand_off` already applies (`stand_in_judge.py:177`) is the existing convention.
(c) Line 433 reports a measured 16 ms for a query that does not exist yet. The design cannot verify it, and it belongs in the plan's notes, not in a requirement.

### [CONCERN] No test line for an answer to a live session without push confirmed

D4 and the Writing rule (line 194) make an answer to a live session without confirmed push `when_it_checks`. That is an ordinary state for a client without push, and the answer waits for the session's next `inbox`. No Test Cases line covers it. Add: "A live session with no push confirmed: the answer is recorded, `writing` is `when_it_checks`, and the message is read at the session's next `inbox`."

### [NOTE] The state table lists four closes; the architecture lists five

The architecture's close "its run has left that pause" (`320-arch.stand-in.md:106`) is missing. It belongs to runs, which this slice excludes until 328 (line 67). Say so in the table so it is not read as complete.

### [NOTE] The rule for the recommendation is required to be written once, but no module is named

`store` cannot import `operations` (`tests/test_import_boundaries.py:40-46`), and steps may not import the stand-in modules (`:513-516`). A pure function in `operations` can be imported by `steps/models_cases.py` and by `needs_you`. Name the module. The session rule is already named (`store/case_sessions.py`).

### [NOTE] The architecture's measure lists overrules; the plan and the design list "settled"

D8 counts reached, took-recommendation and settled. The architecture's measure (`320-arch.stand-in.md:229`) lists overrules. Plan 324 says "what was settled without him" (`320-slices.stand-in.md:127`), and the design follows the plan. Update the architecture's measure line, or record the difference.

### [NOTE] Some tests that pin what this design changes are not named

Line 434 names the tests to update in general terms. Two that will fail are not named. `tests/wire/test_times.py:30` pins the door version as 13. `tests/store/test_schema_holds_no_mirrored_state.py` pins each column to a reason and to a `docs/store-contract.md` entry (`:23-345`), so each new `cases` and `messages` column fails until it has both. Name both files and say which reason each new column gets.

### [PASS] Existing-code claims that check out

Confirmed: schema is at 29 (`src/amoeba/store/migrations.py:25`); DOOR_VERSION is 13 (`src/amoeba/wire/times.py:13`); `_missing` returns `NOT_ENOUGH` for `destroy` and `his_alone` before it reads a source (`src/amoeba/operations/grants.py:246-249`); `AUTHORIZED_BY` matches the description (`src/amoeba/operations/guarded_actions.py:83-94`); the `sweep_cases` callers have config (`steps/cases.py:87`, `steps/said.py:25`); `status` runs the sweep (`src/amoeba/operations/status.py:208`); `_entry` refuses a row with no counterparty (`src/amoeba/mcp/channel_event.py:69-71`); `session_of` and `session_reports.conversation_id` exist; `cases_opened` exists; `stand_in_turn.py` already has `--reply` and `--worked`, and `session_client.py` takes `SERVER NAME MODE`.

### Run Digest

- Response length: 29011 chars
- Response is newline-free: no
- Tool calls made: 91
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 92
- Tokens — prompt / cached / cache write / completion / reasoning: 6750221 / 6479854 / 270287 / 170993 / not computed
- Duration: 717.8 s
- Cost: $0.90 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 18
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 18
- Finding-shaped matches — surviving validation: 18

## Resolution

All changes are in `324-slice.needs-you-by-question.md`. Nothing is deferred.

- **Finding 1 (concern): fixed.** D6 no longer says "that very case". It quotes the architecture's rule that it builds: "When the agent asks again, it holds for the next case of that session." The architecture has settled the reading, so `BY_REPLY` stays.
- **Finding 2 (concern): fixed.** D6 now says that "Do this" grants as a typed answer does, that its opening words stay in the record, so the check sees that Amoeba worded the rest, and that the check's instructions say what they mean.
- **Finding 3 (concern): fixed.** Only a dismissal on the page hides the session (D2). After one from a terminal or over MCP the session stays in the list while it waits, and the result says so (D4). The tool's description says that the PM must have asked for it (D5). The success criterion is changed and a test case added.
- **Finding 4 (concern): fixed, but not by refusing.** Sending again to another session that the PM picks is 386's contract, and an undelivered message's own session has ended. D4 now says so, and that the message takes its question along and has no case number. D6 says that a message sent again closes no case there. A test case covers both.
- **Finding 5 (concern): fixed.** The migration adds the index `messages_notices`, and the load test has fifty sessions that read `inbox` with notices.
- **Finding 6 (concern): fixed.** The session client keeps the ids it has printed and prints each notice once.
- **Finding 7 (concern): fixed.** Walkthrough step 10 has the commands that make and remove the worktree, and says how a run that stopped at its limit is finished. It also unsets the `AMOEBA_HOME` that step 9 deleted.
- **Finding 8 (concern): fixed.** Standing answer 7 was read on 20261230: "Run benchmarks on the subscription without asking if the estimated API cost is under $400." It limits an estimate and names no total for the initiative. D9 quotes it, and says that each slice counts its own runs and what the runs here come to.
- **Finding 9 (concern): fixed.** One rule: `took_recommendation` is 1 only for "Do this" on the page. The column table now says so, as D8 and the walkthrough did.
- **Finding 10 (concern): fixed.** The Page row names the changes to `AskedQuestion`, `pauseKey`, `askedOf`, `documentFor` and the entry schema, and a draft is kept under its case's number.
- **Finding 11 (concern): fixed.** `stand_in_judge.py`, `stand_in_prompt.py`, `stand_in_check.py` and `check_instructions.md` are in the component table.
- **Finding 12 (concern): fixed in part.** (b) The 200-character limit is out of the field's meaning, and the cut stays. (c) The measured 16 ms is deleted. (a) is rejected: Finding 1 keeps `BY_REPLY`, and the index `cases_answered` also serves `page_words`, which every page answer needs.
- **Finding 13 (concern): fixed.** The test case is added.
- **Finding 14 (note): fixed.** The state table is now said to be of a session's case. Runs' cases come with 328, as the scope says.
- **Finding 15 (note): no change.** The requirement stands, and the task breakdown can name the module.
- **Finding 16 (note): no change.** The design follows the slice plan, and names overrules as what 327 adds to the measure.
- **Finding 17 (note): no change.** The requirement covers these tests in general terms (the door version, the store's columns), and the task breakdown can name the files.
- **Finding 18 (pass): no change needed.**
