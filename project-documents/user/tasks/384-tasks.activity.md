---
docType: tasks
slice: activity
project: amoeba
lld: user/slices/384-slice.activity.md
dependencies:
- 380
- 381
- 382
- 383
projectState: Slices 260 to 271 merged to main. Slices 380 (browser door), 381 (session
  report), 382 (agents board) and 383 (needs you) are designed and broken into tasks
  but not built; this slice starts after all four are merged. On main today the store
  is at schema 18 and `DOOR_VERSION` is 7; after 383 the store is at 22, the door
  version is 9, and `PAGE_CALLS` with its writes, `session_reports` with `conversation_id`,
  `Door.PAGE` and `page/` with its address list exist.
dateCreated: 20261220
dateUpdated: 20261226
status: complete
turns: 45
promptTokens: 3794566
cachedTokens: 3441265
cacheWriteTokens: 353269
completionTokens: 45491
durationSeconds: 376.5
costUsd: 4.424681
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 4.4246809
    completionTokens: 45491
---

# Tasks: activity (slice 384)

## Context Summary

- Working on slice 384: one list of what happened across every repo and machine, newest first, read a page of 50 at a time and filtered by program, member, machine and kind. `amoeba activity`, the MCP tool `activity` and the page give the same document. The page sets the unread answers apart and marks them read. Migration `023` only adds indexes; nothing new is recorded; the door version stays 9.
- **Precondition.** Slices 380 to 383 are merged to `main`. Check with `git log main --oneline | grep -iE "complete slice 38(0|1|2|3)"` (four lines) and `ls src/amoeba/store/schema/022_*`. If any is missing, write `BLOCKED: slice 380, 381, 382 or 383 is not merged` here and stop.
- The design (D1 to D7, API Contracts, Database / Storage Schema, UI Specifications, Test Cases, Verification Walkthrough, Operator walkthrough) is the reference; tasks point at it and do not repeat it.
- Branch `384-slice.activity` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- Next planned slices: 385 (what Amoeba knows; uses the page call `list programs`), 386 (writing to a session; adds two events, last in D1's order, and rebuilds `messages`).

Code facts checked on 20261220 against `main` and the 380 to 383 task files. Source paths are under `src/amoeba/`. Names those slices create are marked (380) to (383); confirm each once they are merged, and where one differs, follow the code and note it under the task.

- `encode_timestamp` (`store/row_values.py`) writes every stored time as UTC `isoformat()`, with no microseconds part when it is zero. As text, `...:00+00:00` sorts before `...:00.5+00:00`, so text order is time order. `parse_since` (`operations/since.py`) gives that form for any time with an offset.
- `_TERMINAL` (`store/sql_messages.py`, private) spells the four ended states sorted: `'cancelled', 'declined', 'done', 'expired'`.
- **Plans, tried on SQLite 3.50.4 with D2's clauses and the indexes of `023`.** With no hint SQLite takes `messages_state_expires` for `request_ended`, `wakes_member_started` for wakes of one member, and the `UNIQUE (member_id, commit_sha)` index for releases of one member, each with a sort. With `INDEXED BY` every form is a `SEARCH` on the time's index with no sort, joins to `questions`, `machines` and `checkouts` included. A partial index is used only when the query has the same `IN` list, the same values in the same order, as literals; another order, or `?`, is the error `no query solution`.
- `questions` rows and `answers` rows are never deleted. Messages, wakes and session reports are pruned by age; `said_records` by `expires_at`. `hub rm` sets `wakes.machine_id` to null (`store/machine_removal.py`), and removing a member deletes its checkouts but keeps its memberships.
- `machines.name` is `UNIQUE`; `checkouts` is `UNIQUE (machine_id, cf_project_id)`. `said_records.project_id` is a Context Forge project id, not a member id. `said_records_place` starts with `machine`. `session_reports` (381) has no index on `machine`.
- No SQL outside `store/sql.py` may name the table `members` (`tests/store/test_members_queried_in_one_place.py`). Names come from `get_member_any` (`store/programs.py`), programs from `programs_of` (`store/memberships.py`).
- By-id reads that exist: `get_message`, `get_question`, `get_answer`, `answers_of`, `get_wake`, `get_said` (leaves out an expired record), `machine_name` and `machine_id_by_name` (`store/machines.py`). None exists for a release by `seq`, a standing answer by id, or a report by `report_id`; `Release` and `RELEASE_COLUMNS` have no member.
- `store/decisions.py`: `answers_since`, `read_marker`, `advance_marker`, `DecisionRow`; `_SELECT_DECISIONS` in `store/sql.py`. `operations/decisions.py`: `_record(row, names)` and `_names_for(transaction, rows)`. `operations/list_registry.py`: `standing_view` builds `StandingRow` inline; `programs_view` gives each program's active members as `members` and, in `names`, also the concept's member, who may not be one.
- `attached_said(transaction, message, now)` (`operations/said.py`) gives a message view's `said`. `effective_state` (`store/messages.py`) reads an open request past its time as `expired`. `LIVE_WAKE` (`store/sql_wakes.py`): a wake whose deadline is exactly now is no longer live.
- `find_member_for_removal` (`operations/caller.py`) finds an active member by name in any case, then by id, then a removed one by id. `unknown_program_problem` and `validation_problems` are in `operations/reject_codes.py`.
- A served operation is registered as 382's `session` is: `OperationName` (`operations/names.py`), `SERVED_OPERATIONS` (`wire/protocol.py`), `served.py`, `served_runners.py`, `served_types.py`, `wiring.py` (the `_dispatch` match), `wiring_results.py`, `mcp/tools.py`, `cli/parser.py`, `cli/commands.py` (`_document_for`), `cli/render/dispatch.py`. `tests/mcp_server/test_instructions.py` requires `INSTRUCTIONS` (`mcp/server.py`) to name every tool.
- (383) each `PAGE_CALLS` entry is a record of its document test and `writes`; `run_page_write(name, store, document, edges)` reads the question that `run_id` and `paused_at` name before it runs, which is right for `answer` and `dismiss` only. (382) `ADDRESSES` in `page/src/address/`; the fixture server picks a reply by the posted `document`. (383) the last fixture of an old store is `tests/store/schema_21.py`.
- `tests/load/test_door_load.py`: five of the sixteen clients call `decisions` since 2020-01-01, and five others `mark_read` through `seqs[0]`, the last of `seed_answers`' 500; every one of those calls is held to `MAX_CALL_SECONDS`.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass; for page tasks also `pnpm lint typecheck test build` in `page/`. At each `**Commit**:` marker the whole `uv run pytest` suite passes.
- **Existing tests.** Mechanical updates (a changed type, signature or field, a moved name, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins: 380's walk of names a sign-in is refused (D4, and `list programs` in UI Specifications). Note each such test under its task. The tests named in the design's Technical Requirements are examples, not the whole list.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.
- **SQL** composes from module constants only; values bind with `?`.
- **Shown as text.** Every subject, body, word, question, line and name from the store is rendered as text, in the CLI and on the page.
- **Processes and ports.** A test that starts a process uses `contained_popen` (`tests/process_containment.py`) and ends it, pass or fail. A test that serves binds port 0. Walkthroughs remove their homes, checkouts and Context Forge projects.
- New files stay under 300 lines and functions around 50.

---

## 1. Migration `023` (Database / Storage Schema; effort 2)

- [x] **1.1 `tests/store/schema_22.py`**, modeled on 383's `schema_21.py`: stop at 22 with the same helper, then insert by plain SQL what `schema_21.py` inserts plus one row in each table `023` indexes that it leaves empty
  - [x] Success: a short test asserts the stamp is 22 and `PRAGMA foreign_key_check` is empty

**Commit**: `test: add the schema-22 fixture`

- [x] **1.2 `store/schema/023_activity_indexes.sql`**
  - [x] `ls src/amoeba/store/schema`: the last file is `022_*`. If `023` is taken, use the next number everywhere the design names it, and update the design
  - [x] The twelve indexes of the design's table and nothing else, each named `<table>_<what it is for>`. The partial index on `messages` lists its states exactly as `_TERMINAL` spells them (code facts); a comment says so. `EXPECTED_SCHEMA_VERSION` 23
  - [x] `wakes_started` stays: the wake prune searches it, and this migration only adds
- [x] **1.3 Tests**
  - [x] `tests/store/test_migration_023.py`: the schema-22 store opens at 23 with every row of every table unchanged (compare a dump of each), `foreign_key_check` empty, and the twelve indexes in `sqlite_master` with their columns and conditions
  - [x] `tests/hub/test_schema_22_start.py`, modeled on 383's `test_schema_21_start.py`: a hub on a schema-22 store starts, with a backup for 22 under `pre-migration/`
  - [x] `docs/store-contract.md`: each index in its table's section, with a sentence that `activity` reads by it and that a later rebuild of the table must make it again; `023` in the migration list and 23 as the highest. The sentence on `008` that no index exists on `questions` stays, as it speaks of that time
  - [x] Success: checks pass
  - Decided: `_TERMINAL` became public (`TERMINAL`) here and not in 3.1, so the migration's test can hold the partial index to it. `tests/store/test_migration_013.py` pins the indexes of `questions` and `wakes` at the latest schema and gained the three new names.

**Commit**: `feat: add migration 023, the activity indexes`

## 2. The vocabulary, the ids and the position (D1, D2; effort 2)

- [x] **2.1 `store/vocabulary.py`**: `ActivityEvent` (the thirteen events, in D1's order, which is the order of the enum) and `ActivityKind` (ten kinds). Each event's kind is one constant mapping beside them. No column holds either, so neither goes in `ENUM_FOR_COLUMN` of `tests/store/test_vocabulary_pinning.py`
- [x] **2.2 `store/activity_position.py`**
  - [x] A record's key by kind: a text (`request`, `note`, `wake`), a number (`amoeba_answer`, `pm_answer`, `standing`, `release`, `report`, `said`) or the pair (`run_id`, `paused_at`) for `question`. `key_text(kind, key)` and `key_from_text(kind, text)`: a question's text is split at the last `@`; a number is decimal digits, 1 to 2^63 - 1, so SQLite can always bind it. Anything else is a `ValueError`
  - [x] `ActivityPosition` (`at`: stored text, `event`, `key`) and its text form `<time>,<event>,<id>`; parsing splits at the first two commas. `sort_key` orders lines as D2 does: time newest first, then event in the enum's order, then key highest first. Two questions compare as the pair and not as the joined text, because the SQL compares the two columns
- [x] **2.3 Tests** (`tests/store/test_activity_position.py`)
  - [x] Every kind's key goes to text and back; a note's `release:4f0c` keeps its colon; a `run_id` holding `@`; `0`, `-1`, `1.0`, `2^63` and `x` are refused for a number kind
  - [x] The order: same time and three kinds; same event and time, numbers 9 and 10; a time with microseconds and one without in the same second
  - [x] The mapping covers every event and every kind has an event
  - [x] Success: checks pass

**Commit**: `feat: add the activity vocabulary and position`

- [x] **2.4 `tests/store/activity_support.py`**, for sections 3 to 7
  - [x] `seed_every_event(store)`: through the store's own functions, two programs, a member in both, a removed member (another member now has its old name), two machines, a removed machine, and rows that give every `ActivityEvent`, three kinds at one time among them. It returns the lines the store should give once every event has its source, `user_said` included, written out by hand as (event, id, time, members, programs, machine), never worked out by the code under test
  - [x] `add_random_rows(store, seed, count)`: rows of every kind at random times with ties, from a fixed seed, returning the same description of each
  - [x] `plain_filter(lines, ...)`: D3's rules over those descriptions in plain Python: the check the filters are compared with
  - [x] Success: a short test asserts that every `ActivityEvent` is in `seed_every_event`'s list
  - Decided: the fixture is four files, each under 300 lines: `activity_world.py` (programs, members, machines), `activity_rows.py` (one writer per kind of record), `activity_support.py` (`seed_every_event`, `plain_filter`) and `activity_random.py` (`RandomRows(store, seed).add(count, start)`, in place of `add_random_rows`, so rows can be added again between two pages). A wake is written with the store's own insert: `claim_wake` needs a request that asked for it, which would be two more events.

**Commit**: `test: add a store with every activity event`

## 3. Twelve sources and the merged read (D1, D2; effort 4)

- [x] **3.1 `store/sql_activity.py`**: one frozen `Source` per event but `user_said` (3B adds it), in one tuple in D1's order (386 adds its events at the end). Each has its table with `INDEXED BY`, its time column, its key columns, its own condition (D1's "Which rows") and its select list
  - [x] The position clauses are D2's three. The first page has no position: it takes the third form with one named constant above every stored time, so there is no fourth form
  - [x] `request_ended` uses the state list of `sql_messages` (`_TERMINAL` made public), and `question_closed` uses `state = 'closed'` built from `QuestionState.CLOSED`: both as literals in the SQL, never bound, or `INDEXED BY` fails with `no query solution` (code facts). `question_asked` leaves out a question with an answer by the answerer. `release_versioned` needs `versioned_at > reported_at`
  - [x] Each text of these twelve is its first 301 characters (`substr`), so Python knows it was longer than `LINE_TEXT_MAX_CHARS` (300) without reading it all. The one text cut from its other end is in 3.6
  - Decided: the sources are in `store/sql_activity_sources.py`, beside `sql_activity.py` with `Source` and the two statements, and the row to `ActivityLine` mapping is in `store/activity_lines.py`, so each file stays under 300 lines.
- [x] **3.2 `store/activity.py`**: `read_activity(transaction, *, now, before, page_size, scan_limit) -> ActivityPage` (`lines`, `next`)
  - [x] For each source, first its bound: the key of the last of `scan_limit` index rows from the position (the operation always passes `ACTIVITY_SCAN_LIMIT`, 5,000, a named constant), and whether one more exists (`LIMIT 2 OFFSET ?` with `scan_limit - 1` bound, on the index alone). A source has stopped only when one more exists. The bound counts index rows before the event's own condition, except a condition the partial index holds
  - [x] Then its rows: `page_size + 1` at most, no older than the bound when it stopped
  - [x] Merge by `sort_key`. When sources stopped, the newest of their last rows is the floor: lines after it in the order are dropped. More than `page_size` lines left: cut, and `next` is the last line's position. Otherwise `next` is the floor's position, or `None` when no source stopped
  - [x] `ActivityLine` (frozen): event, key, stored time, member ids, program of a program note or a standing answer, machine, session, the cut texts, and the columns `state` and `detail` are worked out from. Names and programs are the operation's (section 5)
  - Decided: the bounds of all sources are read first and each source's rows are then read down to the floor, not only to its own bound: what is below the floor is dropped anyway. `now` came with `user_said` (3.6), the first to need it. Two sources of one table stop at the same row, so a line at the floor's time can be on the next page.
- [x] **3.3 Tests of the order and the paging** (`tests/store/test_activity.py`)
  - [x] `seed_every_event`: each line once, in the order written by hand (Success Criterion). Until 3B, 3.3 to 3.5 keep only the expected lines whose event has a `Source` in the tuple, by one helper in `activity_support.py`
  - [x] Random rows read in pages of every size from 1 up, with new rows of every kind added between pages: each line there at the start that has not moved or gone comes exactly once (Success Criterion)
  - [x] A page that ends between three kinds of one time, between two rows of one event and time, and between a time with microseconds and one without (Test Cases)
  - [x] Exactly 50 lines: `next` is `None`. 51: the second page has one (Test Case)
  - [x] A `before` whose row is gone: the list goes on from there (Test Case)
- [x] **3.4 Tests of the bound**, with a small `scan_limit`
  - [x] One source stops while another has older lines: those come in a later page, in order, once each (Test Case). Many questions Amoeba answered, newer than one it did not: the first page can be empty with a `next`, and following it reaches the question. Exactly `scan_limit` rows and no more: not stopped
- [x] **3.5 Tests of the plans** (`tests/store/test_activity_plans.py`): `EXPLAIN QUERY PLAN` of every source's two statements in each of the three forms is a `SEARCH` on the source's own index, with no temporary B-tree, and its subqueries and joins are `SEARCH`es too, with no `SCAN` and no automatic index (Technical Requirement). With each index of `023` these sources use dropped in turn the check fails, so 386 cannot forget one
  - [x] Success: checks pass

**Commit**: `feat: read twelve kinds of event as one ordered list`

## 3B. The recorded words, and how lines move (D1, D3, D5; effort 3)

- [x] **3.6 The `user_said` source**, last in the tuple. It needs `expires_at` after now
  - [x] Its session is the newest kept report whose `conversation_id` is the record's `session_id`, a subquery on `023`'s index. The record's own `session_id` is Claude Code's and is never the line's `session`. Its member is found through `machines` and `checkouts` (D3)
  - [x] The words are read as 3.1's texts are. The agent's text before them is its last 301 characters (`substr(question, -301)`), and the last 300 are kept (D5)
- [x] **3.7 Tests of it**: the helper of 3.3 is removed, so 3.3 to 3.5 expect every event, and a test asserts that every `ActivityEvent` has exactly one `Source`; 3.5 with this source and the last two indexes of `023`
  - [x] An expired word not yet deleted: not listed (Test Case). Words with no kept report of their conversation: no session (Test Case)
- [x] **3.8 Tests of the events** (`tests/store/test_activity_events.py`), through the functions that write each row
  - [x] A request sent, read past, then done: its new line is first when read again, nothing in the open list repeats. A release on a later page corrected before it is read: not in the open list, no other line skipped, first when read again (Test Cases)
  - [x] A release reported with a version: one line; versioned a day later: two; corrected after that: one. Two consumers: two notes beside it; withdrawn: its lines go and two notes are added (Test Cases)
  - [x] A question Amoeba answers: the answer's line only. Declined, then answered by the PM: the question's and the answer's. The PM's answer over Amoeba's: both answers and no question line. Dismissed, then answered: the closing line goes (Test Cases)
  - [x] A question held for two days whose request is declined: at the time it was held. One whose request is done and which Amoeba then declines: at the time it was taken up again (Test Cases)
  - [x] Success: checks pass
  - Decided: the tests are in two files: `test_activity_events.py` (lines that move, releases) and `test_activity_questions.py` (questions, words, what a line holds).

**Commit**: `feat: read every kind of record as one ordered list`

## 4. The filters (D3; effort 3)

- [x] **4.1 `ActivityFilter`** (`store/activity.py`): `kind`, `program`, `member` (an id), `machine` (a name), each or none. `read_activity` takes it. A source the kind or the machine rules out is skipped and never stops the read. The clauses are constants on each `Source`, applied after the bound
  - [x] Member: D3's table. A note matches each member with a `sent` delivery of it. A standing answer matches by reach: `all`; the member's own; a program the member has a membership in, withdrawn ones too (`SELECT_STANDING_REACHING` reads active ones only, so it is not reused)
  - [x] Program: a membership of one of the line's members, a note's delivered members included, or the note's own program. A standing answer: `all`, that program's, or a member's who is in it
  - [x] Machine: `wake` by the machine's id, `report` and `said` by the stored name. Every other source is skipped
  - Decided: the clauses are in `store/sql_activity_filters.py`, so `sql_activity_sources.py` stays under 300 lines.
- [x] **4.2 `machine_is_known(transaction, name)`** (`store/activity.py`): a row in `machines`, then a kept word, then a kept report. The last has no index on the machine and is read only for a name the first two do not know; its table is bounded by `prune_after_days`
- [x] **4.3 Tests** (`tests/store/test_activity_filters.py`)
  - [x] Each filter and each pair, over `seed_every_event` and random rows, gives what `plain_filter` gives, read page by page (Success Criterion). 3.5's plan test runs with each filter too
  - [x] A filter whose only match is behind more than `scan_limit` rows of its source: no line and a `next`, and following it reaches the match (Test Case)
  - [x] The members and programs Test Cases, one test each: a member in two programs, once under each; a request between two programs; a program note by a member it was delivered to, and by one that joined later; standing answers for all, for a program, for a member that joined after, and for a removed member's programs; a removed member's kept lines by id
  - [x] The machine Test Cases: a kind with no machine gives an empty list; a removed machine's reports and words by its name, its wakes listed with none; one project id on two machines
  - [x] Words typed in a directory of no member, and in a removed member's checkout: listed with no member and under no program (Test Cases)
  - [x] Success: checks pass
  - Decided: the tests are in two files: `test_activity_filters.py` (against the plain check, the scan limit, known machines) and `test_activity_belonging.py` (members, programs, machines and words).

**Commit**: `feat: filter the activity by program, member, machine and kind`

## 5. The operation: the list (API Contracts; effort 3)

- [x] **5.1 `operations/activity_models.py`**: `ActivityRequest`, `ActivityOutcome` (`listed`, `shown`, `rejected`), `ActivityRejection`, `ActivityLineView` and `ActivityResult`, with every key of API Contracts in order but the result's `record`, which 7.3 adds with its model. `RejectCode` does not change
  - [x] The request takes `program`, `member`, `machine`, `kind` and `before`, and forbids any other field. `before` is parsed with 2.2, its time through `parse_since`, so `Z` works. Anything else is `malformed`
  - [x] It has no `unread` and no `record` yet: 6.2 and 7.3 add each with what handles it, so until then a document with either is `malformed`
- [x] **5.2 `operations/activity.py`**: `activity(store, document, clock) -> ActivityResult`, everything in one `store.read()`. It writes nothing, needs no acting machine and no config
  - [x] The program is checked with `unknown_program_problem`, the member found with `find_member_for_removal`, the machine with 4.2: `unknown_program`, `unknown_member`, `unknown_machine`, each naming what was given
  - [x] Each line: names and `programs` of its members, each member read once a call; `state` and `detail` by the design's table, in one function per kind. A request's sent line uses `effective_state`'s rule, a wake `LIVE_WAKE`'s
  - [x] A text the row does not have stays null and counts as not cut, as `about` for words with no agent's text before them (`said_records.question` null). `text_cut` is true when `text` or `about` was cut. The mark `…` is added here, once, so every reader shows the same
  - [x] `notice`: `QUOTED_DATA_NOTICE` when a line of any kind but `standing`, `wake` and `said` is shown; `SAID_NOTICE` when a `said` line is; both joined by a blank line when both are; null for no line
  - Decided: a line is built in `operations/activity_lines.py`. A `detail` somebody wrote (a reason, why a resume was refused) has no limit in the store, so it is cut to 300 characters too; the design says so now. A wake that exited says `exit code <n>`.
- [x] **5.3 Tests** (`tests/operations/test_activity.py`)
  - [x] Each event's `text`, `about`, `state`, `detail`, `member`, `to`, `to_program`, `programs`, `machine` and `session`, as the design's tables say
  - [x] An open request past its time: `expired`, and the ending line only after the sweep. A wake past its deadline: `overdue`. An answer with no resume: `not_handed_back`; a retracted one: `retracted` with its reason (Test Cases)
  - [x] A text of 300 characters whole, of 301 cut; the agent's text before a word keeps its end (Test Case). Words with no agent's text before them: `about` null and `text_cut` false
  - [x] A `before` with `Z`: the same lines as with `+00:00`. One that is no position, or with an unknown event: `malformed` (Test Cases). Each unknown filter value: its rejection. A member's name in another case; a removed member's old name gives the member that has it now (Test Cases)
  - [x] The notices: each alone, both, none
  - [x] Success: checks pass
  - Decided: three files: `test_activity.py` (what is asked, filters, notices), `test_activity_lines.py` (states, cuts) and `test_activity_events.py` (every event, field by field).

**Commit**: `feat: add the activity operation's list`

## 6. The unread answers (D4; effort 2)

- [x] **6.1 Store**: `unread_answers(transaction, marker)` (`store/decisions.py`): the count, the highest `seq` and the earliest `recorded_at` of the answers above the marker, in one statement on the key. `ActivityFilter` gains the marker and that earliest time: only the two answer sources run, with `seq` above the marker and no row older than that time looked at. No unread answer: no source runs
- [x] **6.2 Operation**: the request gains `unread`: true or absent, with `kind` only for the two answer kinds, and not with `machine`. With it, `marker` and `unread_count` are set (the count whatever other filter is given), and `read_through` only with no `program`, `member`, `kind` or `before` and at least one unread answer. All from the one read transaction. Without `unread` the three are null
- [x] **6.3 Tests** (`tests/operations/test_activity_unread.py`)
  - [x] The unread lines are the records `decisions` lists, and `read_through` equals its `read_through`. More than one page unread: `read_through` is the highest over all pages
  - [x] An answer recorded after the read stays unread once `mark_read` is given that `read_through` (Test Case). None unread: count 0, `read_through` null, no `next`, with 5,001 older answers in the store too (Test Case). With a program, or with `before`: `read_through` null (Test Case)
  - [x] `unread` with `machine`, or with `kind` `note`: `malformed` (Test Case)
  - [x] Success: checks pass

**Commit**: `feat: list the unread answers in the activity`

## 7. One record (D5, API Contracts; effort 3)

- [x] **7.1 By-id reads**, each with its own test: `release_by_seq` (`store/releases.py`, the release and its member's id), `get_standing` (`store/standing.py`), `get_report` (`store/session_reports.py`), `decision_of(transaction, seq)` (`store/decisions.py`, from `_SELECT_DECISIONS`)
  - Decided: `release_by_seq` gives the release only. Whose a record is comes from `record_place` (`store/activity.py`), which reads the columns of the kind's source, so the rule is written once for every kind. The tests are in `tests/store/test_activity_records.py`.
- [x] **7.2 Shared views**: `_record` and `_names_for` (`operations/decisions.py`) become `decisions_record` and `names_of`; `standing_row(transaction, row)` (`operations/list_registry.py`) builds a `StandingRow`, and `standing_view` calls it. Their results do not change: the tests of `decisions` and `list standing` pass unchanged (Technical Requirement)
- [x] **7.3 `operations/activity_record.py`**: a kind and a key to `ActivityRecord` (`kind`, `id`, `member`, `machine`, `session` and exactly one view, which a validator holds). `ActivityReport`, `ActivityQuestion` and `ActivityWake` are in `activity_models.py`
  - [x] The request gains `record`, not with any other field, and the result its `record`
  - [x] The record is looked up by its kind and not by an event's condition: a question Amoeba answered has no `question_asked` line, but its closing line still links to it. The kind must fit the row (a note is no `request`, the PM's answer no `amoeba_answer`), else `no_such_record`
  - [x] Messages carry `attached_said`; a request's `direction` is null. The machine, session and member of a word come from the same rules as its line, written once in `store/activity.py`
  - [x] `notice` as 5.2's, and `SAID_NOTICE` too when a message's `said` is shown
  - Decided: `report` is 382's `SessionReportLine`, which has the same four fields, so there is no `ActivityReport`. A question's record also has the question's text, and names its answers as records (`pm_answer:2`), so each can be opened. The validator holds the view of the record's own kind and no other. The design says so now.
- [x] **7.4 Tests** (`tests/operations/test_activity_record.py`)
  - [x] Every line of `seed_every_event` opens its record, with the line's member, machine and session (Success Criterion). A question Amoeba answered and the PM then dismissed opens from its closing line
  - [x] `note:release:<hex>` (Test Case). A pruned, an expired, a withdrawn and a never-given id, and a key of the wrong kind: `no_such_record` (Test Cases). `record` with another field, an unknown kind, no colon: `malformed`
  - [x] A body of 4,000 characters whole. A request naming an expired word says so as `inbox` does (Test Case)
  - [x] Success: checks pass

**Commit**: `feat: show one activity record in full`

## 8. The command, the tool and the text (API Contracts, D7; effort 3)

- [x] **8.1 Registration**: `OperationName.ACTIVITY` everywhere the code facts list, a `ServedOperation` that gathers nothing and needs no config, not in `WRITING_CALLS`; exit 1 for `rejected`. The pins in the design's Technical Requirements gain it
- [x] **8.2 The command** (`cli/parser.py`, and `_document_for` in `cli/commands.py`): the design's arguments; `unread` goes in the document only when given
- [x] **8.3 The tool**: a `ToolSpec` with `takes_directory=False`, `READ_ADVICE`, and a description with `QUOTED_DATA_NOTICE` and that only the `text` of a `user_said` line is the user's own. `INSTRUCTIONS` gains one line: what happened across every repo is `activity`; `decisions` stays the way to what `mark_read` takes
- [x] **8.4 `cli/render/activity.py`**
  - [x] The list: per line its time, the event's words (one table over `ActivityEvent`, complete by the type checker), members, machine, state and detail, then the text and what it is about with whose words each is, and `<kind>:<id>`, which `amoeba activity` takes. The notice, as the other renderers print theirs
  - [x] With a `next`: how far back it looked and `--before '<position>'` to go on, for a page with no line too. No line and no `next`: "Nothing to list." `unread` starts with the count and, when there is one, `amoeba mark-read --through <read_through>`
  - [x] One record: every field of its view, through the existing renderers where one fits
  - Decided: no text of the store is a command to a terminal: the renderer writes control characters out (`\\x1b`), through one helper over the whole result (`cli/render/printable.py`). A record's texts are whole and wrapped, by one renderer over its view's fields (`activity_record.py`); `said`'s own renderer is used for `said`, and the block of `inbox` for the words a message names. The other renderers cut to the width, so they do not fit D5.
- [x] **8.5 Tests** (`tests/cli/test_activity_cli.py`, `tests/cli/render/test_activity.py`)
  - [x] On the two-machine fixture: `amoeba activity -j` from `beta` equals the in-process result; each filter flag, `--unread`, `--before` with a printed position, and a record; each rejection exits 1
  - [x] A subject, a body, a result and a word holding markup and control characters: printed as text (Test Case)
  - [x] A hub that refuses `activity` as `not_served` (wrapped as 380's older hub is): the message says the hub does not serve it (Operator walkthrough)
  - [x] `docs/cli-contract.md` (command, request, result and line keys, ids, outcomes, rejections, exits, the 300 and 5,000 limits) and `docs/mcp-server.md` (the tool). `tests/test_contract_docs.py`: the values of `ActivityOutcome`, `ActivityRejection`, `ActivityKind` and `ActivityEvent`, and every field of `ActivityResult` and `ActivityLineView`
  - [x] `DOOR_VERSION` is still 9 (Technical Requirement)
  - [x] Success: checks pass

**Commit**: `feat: add amoeba activity and its tool`

## 9. The page calls (D4, D7; effort 2)

- [x] **9.1 `operations/page_calls.py`**: `activity` (a read, any document, so its own model refuses a bad one); `mark_read` (a write, any document); `list` also for the subject `programs` and its alias, with no other key
- [x] **9.2 `run_page_write`**: 383's check of the named question applies to the writes that name one, `answer` and `dismiss`, by one constant set; `mark_read` goes straight to `run_served`. Its result, a `rejected` one included, is a done reply
- [x] **9.3 Tests** (`tests/hub/test_view_calls.py`, `tests/hub/test_view_routes.py`)
  - [x] 380's walk: `activity`, `mark_read` and `list programs` leave the refused set (Technical Requirement). `list programs` with `all` or `program`: refused
  - [x] Signed in, `/view/call/activity` gives the document of `amoeba activity -j` (Success Criterion), on the connection that cannot write, with `CALL_ORDER` held by another thread
  - [x] `mark_read` moves the marker `amoeba decisions` starts from (Success Criterion); twice: `unchanged`. From another origin, or with no cookie: refused, the marker where it was
  - [x] A marker beyond the last answer (a restored store): `beyond_last_record`, and the next `unread` read is right (Test Case)
  - [x] Success: checks pass
  - Decided: the new cases are in `tests/hub/test_view_activity.py`, one file of their own; `test_view_joined.py` compares the page with the real CLI; the walk in `test_view_routes.py` has the three calls as reached, and the one in `test_view_calls.py` never named them.

**Commit**: `feat: serve activity, mark_read and list programs to the page`

## 10. The page: the list (D6, UI Specifications; effort 4)

Read first: `project-documents/ai-project-guide/project-guides/rules/react.md` and `typescript.md`; context7 for React and TanStack Query. Commands run in `page/`.

- [x] **10.1 Data and fixtures**
  - [x] Zod schemas for `ActivityResult`, `MarkReadResult` and `ProgramsView` in `page/src/data/`. `page/src/activity/events.ts`: the one table of each event's kind and words, which the lines and the Kind menu both read
  - [x] `full.json` gains more than one page of lines with every event, unread answers of more than one page, a record of every kind, `list programs`, and a `mark_read` reply. The fixture server answers `activity` by the posted document: it filters the fixture's lines, pages them by `before`, finds a record, and after a `mark_read` gives no unread answer until it is restarted
  - [x] `tests/test_page_fixtures.py`: each body validates into its Python model, and the lines hold every `ActivityEvent`. A Vitest test: the table has every event of the fixture set
  - Decided: context7 is not connected in this session; what the list needs of TanStack Query (`refetchInterval` and `staleTime` as functions, `fetchNextPage`) was read in the installed 5.108.9 source. Lines of the fixture without a record show the `no_such_record` state.
- [x] **10.2 Addresses** (`page/src/address/`): `#/activity`, with filters after a `?`, and `#/activity/<kind>:<id>`, in `ADDRESSES`. An id is percent-encoded in a link and decoded when read: a question's holds `@`, `:` and `+`. A header link "Activity"
- [x] **10.3 The list** (`page/src/activity/`): day headings and times in the browser's time zone, a line as the design's sketch, whose words each text is, the link to its record and, with a `session`, to the session's page; stacked at a phone's width
  - [x] The first page is read every five seconds. "Show older" stops the timer and adds the next page below; a line above says when the list was read; "Newest" goes back to the first page and the timer. A page with no line and a `next` says how far back it looked
  - Decided: a line says its event in the CLI's words with its state beside them ("request ended", "done") and not in the sketch's ("Request done"); `tests/test_page_vocabulary.py` holds the two together.
  - Decided: older lines that cannot be read are reported by their button, not as "Still trying", since nothing is tried by itself then. Older lines stay as they were when another part of the page is opened and left.
- [x] **10.4 Tests** (Vitest, `fetch` stubbed, fake timers): every event of the fixture with its words; no read while older lines are open, one at once on "Newest"; the empty states; markup shown as text; each kind's id through a link and back, a question's with `+00:00`
  - [x] Success: checks pass

**Commit**: `feat: show the activity list on the page`

## 11. The page: filters, unread answers and one record (D4, D5, UI Specifications; effort 4)

- [x] **11.1 Filters**: four menus and a press on a line's member, program or machine, all kept in the address only. Programs and members come from `list programs` (its `members`, not every key of `names`), machines from `list machines`, both read when the part opens. A press sends `member.id`. An unknown value in an old link shows the hub's message and a button that clears the filters
  - Decided: a filter no menu holds, as of a removed member or from an old link, shows in its menu as an entry of its own (the name with the id when a line on screen gives it). Menus that cannot be read say so beside the filters and are tried again; the list is not held up by them.
- [x] **11.2 The part set apart**: the `unread` read with its own older pages and timer rule; not shown when `unread_count` is 0. "Mark N read" shows `unread_count` and sends the `read_through` of the read on screen: opening older pages does not change it. While it is sent the button is off; when it fails, is rejected or gets no reply in 15 seconds, the reason shows and the part stays; when done, both reads are made again, the full list's only when no older lines are open in it (D6)
- [x] **11.3 One record** (`page/src/activity/`): each of the nine views, in full, with its links; `no_such_record` says it is no longer kept and links to the list
  - Decided: a request or note names its members by id only; the page takes their names from `list programs`, and shows the id of one no program names.
- [x] **11.4 Tests** (Vitest): each row of the design's table of states; a filter set by menu, by press and by address, and back; a removed member pressed on a line is filtered by its id; an answer that arrives between the read and the press is not in the posted `through` (Test Case); the button's count; `unread_count` 0: the part is not on the page (Test Case); each kind's record; a word labelled as the PM's and the text before it as the agent's
  - [x] Success: checks pass

**Commit**: `feat: filter the activity, mark answers read and open a record`

## 12. Browser tests and the load case (Success Criteria, Technical Requirements; effort 4)

- [x] **12.1 `tests/browser/test_activity_page.py`** on `two_machine_hub`: a list of several pages read to its end while rows arrive through the door, each line once; the machine filter; "Mark N read", after which the part goes and `amoeba decisions` lists none; a line's record and the browser's back; a reload keeps the filters; at 390 pixels wide in Chromium and WebKit, `scrollWidth` not over the viewport on the list and on a record
- [x] **12.2 Load** (`tests/load/test_door_load.py`): 383's case, with each page reader also making two `activity` reads as often as a page does (every five seconds, #59), `unread` and one filtered by a member with no rows, and one machine making that filtered read through the door every second
  - [x] The store has 20,000 answers and questions. The 19,500 beside `seed_answers`' 500 are inserted after them, in one transaction, with times in 2019: `decisions` since 2020 still returns 500, so the sixteen clients keep their own bound, and `mark_read` through `seqs[0]` leaves the 19,500 unread
  - [x] Every tick within `MAX_TICK_SECONDS`, every gap within `MAX_GAP_SECONDS`, both unchanged; every page read answers (Technical Requirement). CI gates it through the `Tests` step of `.github/workflows/ci.yml`, which `tests/test_ci_gates_load.py` pins
  - Decided: the seeding, the filtered read through the door and what each reply must hold are in `tests/load/activity_load.py`, as `door_load_support.py` is over 300 lines already. Both bounds held at the first run (slowest tick 1.12 s, longest gap 2.58 s; on the idle hub the unread read took 8 ms and the filtered one 11 ms, `needs_you` 19 ms), so no statement was changed. `MAX_GAP_SECONDS` is 4.0 since `de26e7c6`, before this branch; the design said 3.0 and is corrected.

  When a bound does not hold, time each source's statements on this store and lower the cost there. D2's 5,000 rows and the two bounds do not change. When a bound still does not hold after that, only a change of behavior is left, which is not this task's to make: write the timings and a `BLOCKED:` line here, leave 12.2 unchecked and stop.
- [x] Success: `uv run pytest tests/browser` and `uv run pytest tests/load` pass
  - Verified at close-out (`f3665c06`): `uv run pytest tests/browser` 34 passed; `uv run pytest tests/load` 28 passed, slowest tick 0.50 s, longest gap 2.28 s with ticks every 2 s and 5.05 s with ticks every 5 s (bound 7.0).

**Commit**: `test: drive the activity in browsers and under load`

## 13. Walkthrough and final validation (effort 3)

- [x] **13.1 `docs/hub-setup.md`**: the hub is upgraded first, and a machine upgraded before it is told that the hub does not serve `activity`; no config key and no hook changes.
  - Decided: the guide also says what "Activity" is, beside "Needs you", and `docs/mcp-server.md` names the tool among the reads that may be run again from a shell after a timeout.
- [x] **13.2 The design's Verification Walkthrough**, steps 1 to 6
  - [x] Run as written in a throwaway `AMOEBA_HOME`, never the live hub. The pages of steps 1 and 4 are driven with a short Playwright script (`amoeba view --no-open` in step 4). Put the real outputs in the design; write `not observed` for a step that could not be done
  - [x] When a step fails, still run those that do not depend on it, fix the cause and run it again
  - [x] Step 6 runs whatever happened before it. Confirm `cf project list` has no `activity-one` or `activity-two`, and no process of the walkthrough is left (`ps`). The walkthrough starts no `sq` run
  - Decided: every step worked, and it showed two small faults, both fixed with a test: `amoeba activity` cut its rejection at 100 columns, before what to give instead (now whole, `cli/render/activity.py`), and on the page a line's time and words had no space between them in the text a screen reader gets. Step 6 needs `cf project rm --yes`; the design has it.
  - Verified at close-out: the design holds the output of each of the six steps; `cf project list` has no `activity-one` or `activity-two`, and `ps` shows no `amoeba view` or fixture server.
- [x] **13.3 Final validation**
  - [x] `uv run ruff format --check`, `uv run ruff check`, `uv run pyright`, `uv run pytest` (which includes `tests/load`) and `uv run pytest tests/browser` pass; in `page/`, `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build` pass
  - [x] `DOOR_VERSION` is 9 and `EXPECTED_SCHEMA_VERSION` 23. Confirm each Success Criterion and Test Case of the design has the test its section names, and that each passed
  - Decided: `uv run pytest` was run in two parts, without `tests/load` in parallel (8532 passed) and `tests/load` alone (28 passed), as a serial run takes over 20 minutes; `tests/browser` 34 passed, the page 265.
  - Decided: `main` has moved on since this branch was forked: `c2d25544` (#59) lowered the load case's `needs_you` reads to one every five seconds, in the files 12.2 changes (`page_readers.py`, `session_load.py`, `test_door_load.py`), and split CI by test group. The merge in Phase 7 meets this. The activity reads cost 8 and 11 ms against 19 ms for `needs_you`.
  - Verified at close-out (`f3665c06`): `ruff format --check`, `ruff check` and `pyright` clean; Python 8532 passed without `tests/load`, whose 28 and the 34 of `tests/browser` passed too; `pnpm lint`, `typecheck` and `build` clean, `pnpm test` 265 passed; `DOOR_VERSION` 9, `EXPECTED_SCHEMA_VERSION` 23. The `task-checker` agent compared all 150 items with the diff and found none ticked that is not done.

**Commit**: `docs: complete slice 384, activity`
