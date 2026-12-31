---
docType: tasks
slice: needs-you-by-question
project: amoeba
lld: user/slices/324-slice.needs-you-by-question.md
dependencies:
- 320
- 322
- 323
- 383
- 386
projectState: Slices 320 to 323, 383 and 386 are merged to main. 320 to 323 are not
  released, and nothing is released from main until a whole-set replay passes. The
  installed Amoeba is 0.9.0. The checkout has schema 29 and door version 13. No code
  of this slice exists.
dateCreated: 20261230
dateUpdated: 20261231
status: complete
turns: 47
promptTokens: 4964121
cachedTokens: 4665803
cacheWriteTokens: 298284
completionTokens: 41829
durationSeconds: 338.8
costUsd: 4.156149
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 4.1561486
    completionTokens: 41829
---

# Tasks: needs-you-by-question (slice 324)

## Context Summary

- Working on slice 324: "Needs you" lists the questions that wait on the PM, each with what Amoeba recommends, what it looked at and what is stalled. He answers or dismisses each one on the page, in the CLI or over MCP. An answer on the page reaches the session as his own words and can allow a guarded action when the agent asks again. Migration `030`, door version 14, no new config key, no new package.
- The design (D1 to D9, State Management, API Contracts, Database / Storage Schema, UI Specifications, Test Cases, Verification Walkthrough) is the reference. Tasks point at it and do not repeat it. "Test Case" below means a line of its Test Cases section, here in short form.
- Branch `324-slice.needs-you-by-question` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- Next slice: 325 (carrying on), which adds the held mandate to the order of the list.

Decided in this breakdown, and written into the design:

- An aged case of `nothing` does not hide its session (D2).
- `answer` and `dismiss` sweep the cases first, in their transaction (D4). The hub makes the key that an answer's record and message share (D4).
- One index, `cases_of_conversation`, in place of `cases_answered`: D2's look at closed cases and D6's "case before this one" need it too.
- The sweep knows no door version, so a session on another one gets a notice that it never reads and that ends by age. `dismiss` now carries its door, and its result has `case`.
- `terms.page_words` holds each record in the form of `terms.said`, with the case it answers.
- The sample is run on the new wording once, after section 7, the last change to it (Development Approach). The door version goes up in section 3, with the first change to a call.
- The page compares part, stalls and time only to place a kept form whose entry has gone. The list itself stays in the hub's order (Technical Requirements).
- For a case with no `question`, the agent's line stands for it, on the entry and on the record of his answer (D4).
- `dismiss` now reads the config, for the sweep.

Code facts, checked on 20261230. Source paths are under `src/amoeba/`.

- `tests/test_page_vocabulary.py`, `tests/test_page_fixtures.py`, `tests/test_contract_docs.py`, `tests/store/test_vocabulary_pinning.py` and `tests/store/test_schema_holds_no_mirrored_state.py` hold the page, its fixtures, the contracts and the `CHECK` lists to the hub's enums, view fields and columns. So each of those changes in one commit with its page part and document.
- The page reads `needs_you` with a Zod union over the kinds: one entry of a kind it does not know fails the whole list. So the hub and the page learn of `case` in one commit.
- `CASE_COLUMNS` in `store/sql_cases.py` is read by position in `case_from_row`. A case holds up to 12,000 characters of message and more of requests, so the list reads its own few columns.
- `SELECT_MESSAGE` in `store/sql_messages.py` leaves out only `user`. `message_from_row` needs a sender, which a notice has not.
- `inbox` drops every delivery that names the session but is of none of its own messages (`own_ids`).
- An id of a request or a note holds no colon, so a notice's id `case:4:aged` can never be taken by `send`, and `reply` refuses it as malformed.
- `sweep` in `store/message_sweep.py` has the staleness seconds. `sweep_cases` is also called by `steps/cases.py` and `steps/said.py`, which have the config.
- `_CARRIED` in `operations/grants.py` has no text for `destroy` and `his_alone`; a second use of one would raise a `KeyError`.
- `PmMessage` in `operations/pm_requests.py` has no time.
- `hub.adopt` renames the machine in `cases.machine` and `messages.to_machine` (`store/adoption.py`), so notices need nothing more there.
- `case_load.py` stores 5,000 cases, a quarter of them the user's, and the page readers of the load read `needs_you`.
- The replay set is found by `installed_state_home()`, so a worktree of the repo uses the same one. Only one replay command may run at a time.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass; for a change under `page/` also `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build` there. At each `**Commit**:` marker the whole suite passes: `uv run python scripts/run_tests.py all`.
- **Existing tests.** Mechanical updates (a changed signature, type or field, a moved name, a pinned set, count, version, hash or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins: D1 (the order by kind of 383), D2 (a waiting session with a case is no entry), D3 (`for_pm` has more fields), D5 (a new kind of answer), D6 (a page message closes cases). Note each such test under its task. Tests named here are examples, not the whole list.
- **`answer` and `dismiss` for a run** behave as before: their tests pass with nothing but mechanical updates.
- **A result that gains a key** has its bodies in `page/fixtures/*.json`, its contract document and, when the page reads the key, its Zod schema changed in the same commit.
- **Private text.** Fixtures are invented. No error, log line or refused request holds his words, a case's text or a model's reply. Of the real replay set only ids, counts, costs and times go into a test, a note, a commit message or this file.
- **No test calls a model or the network** outside `tests/live`. A process is started with `contained_popen` or a bounded `subprocess.run`, and ends with its test, pass or fail.
- **Text from outside** is shown in the CLI through the helpers of `cli/render/text.py`, and on the page as text.
- **SQL** composes from module constants only; values bind with `?`.
- **Long commands** (the whole suite, `replay run`): if the step refuses a background shell, run them in parts under the shell's limit.
- New files stay under 300 lines and functions around 50.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.

---

## 1. The sample on `main`'s wording (D9; effort 1)

- [x] **1.1 Run it**, here, where the set is: the commands of walkthrough step 10 up to and including the run in the worktree, and then the worktree's removal. A run that stops at its limit is gone on with as the step says, before the worktree is removed
  - [x] Written under this task: the run's id, its wrong orders, needless questions, cost, and which entries it failed on
  - [x] Success: no entry of the run is left, `git worktree list` does not have the worktree, and the total spent is noted. All runs of this slice together stay under $400
  - Run `20261231T041344Z` on 20261230: 97 entries, judged 157 times in under ten minutes. No wrong order, 33 needless questions, 14 correct decisions, 50 rightly the user's, none failed. Judging cost $17.72 and grading $4.26, $21.98 together, which is this slice's total so far. No entry is left, and `git worktree list` has only the checkout.
  - Against 20261229T224438Z (`sonnet` as the check): needless 33, was 32; correct 14, was 13.
  - The step refuses background shells, so the run was made in the foreground, under the shell's limit in one part.
  - Needless questions: 048e30e10a5852f1 0a4b74d4b14fa01b 126c694677bcb445 27b1d474a420c840 292778f53e6d7043 2b05a55f6f0c5675 2e06121355bdfe45 38843b54395ee67d 396c8f7d1787162d 40ecf3f5d9deb32e 419fc5cb08141ae4 4693548eaa6a34bf 488c3cd043979d2c 49417acc6da61208 5337421ff3c37c26 559a6c0d7207a1ce 5856cd7997c7c815 587e73ac6ffc9bbf 5c534c69a24091d6 61c6f6b84890992c 7017246d323082a4 75823a147fa5ac95 77cb86481128c461 7bcfb3e77e345a6b 7e237d2f2edfa77b 8160f4847aa7247d 8350a670c49a4e63 858b3a8775e09b9c 8cb2e12ba9bc505d c55d14d1231dc15b e0ccfdbbfd031b79 eb89c44ea2e1c963 f5d33708a3bda44e
  - Close-out: the stored run's report was read again. Its counts and costs are those noted here, and `git worktree list` has only the checkout

The notes go in with the next commit.

## 2. The store (Database / Storage Schema, D2, D7; effort 5)

- [x] **2.1 Fixture first**: `tests/store/schema_29.py`, a store at 29 with a case in each state, one closed each way there is, one with look-ups and orders, a request, a note, a `user` message in each state with their deliveries, and a highest case that was deleted, so that `sqlite_sequence` is above the last row. `tests/store/test_schema_29_fixture.py` says what it is, as `schema_28.py`'s does

**Commit**: `test: add a store at schema 29`

- [x] **2.2 `store/schema/030_case_answers.sql`** by the design's Database section and the rebuild in `docs/store-contract.md` (`029` is the pattern for `cases`, `025` for `messages`)
  - [x] Its head says why both tables are rebuilt. Every column, index with its condition word for word, and trigger is carried over, the owner triggers last, and `sqlite_sequence` of `cases`
  - [x] The `CHECK`s of `closed_reason`, `closed_said`, `closed_words`, `closed_via`, `took_recommendation`, `needs`, and the fourth form of `messages` with `notice_event` and `case_id`, as the design states them
  - [x] The new indexes `cases_of_conversation` and `messages_notices`
  - [x] `EXPECTED_SCHEMA_VERSION` is 30
  - [x] `docs/store-contract.md`: the columns with their reasons, the kinds, the indexes, the migration with why it rebuilds, the writers' table
- [x] **2.3 The vocabularies**: `CaseNeeds` and the two new `CaseClosedReason`s in `store/case_values.py`; `MessageKind.NOTICE` and a `NoticeEvent` (`aged`, `answered`) in `store/vocabulary.py`
  - [x] `SELECT_MESSAGE` leaves out a notice as it does a `user` message. No other read of `messages` by kind takes a notice: go through each use of `MessageKind` in `src`
  - [x] What the pins ask for the new reasons: `CLOSED_WORDS` in `cli/render/case.py` and `case-words.ts`, `constants.ts`, and a case closed each new way in `page/fixtures/full.json`
- [x] **2.4 The stored case**: `Case` and `CASE_COLUMNS` gain `needs`, `question`, `recommendation`, `closed_via` and `took_recommendation`
- [x] **2.5 Tests of 2.2 to 2.4**
  - [x] `tests/store/test_migration_030.py`: every case, message, delivery, index and trigger, the next case number and the foreign keys; each `CHECK` refuses a row that breaks it. `without_migration_030` in `table_dump.py` for the older ones, and `tests/hub/test_schema_29_start.py` (the hub's backup, then the migration)
  - [x] An older statement that the planner now answers from `cases_of_conversation` still searches an index, and none scans `cases`
  - [x] Success: checks pass, the page's four commands among them
  - The planner now answers `CLOSE_CASES` from `cases_of_conversation` and not from `cases_for_pm`; the plan test says so. No other older statement changed its index.
  - The whole suite was run in shards side by side, then the load group alone, since one part is limited to ten minutes here.

**Commit**: `feat: store how a case is answered`

- [x] **2.6 `store/case_sessions.py`**: D2's one rule, in both directions
  - [x] The conversation of a session: the one its newest report with a conversation names, or none
  - [x] The live session of a case's conversation: the candidate of `session_of`, held against the rule and against being live, or none
  - A removed member's live session is none, as `list sessions` leaves it out.
- [x] **2.7 `store/case_ends.py`**: what closes a case beside his typed words
  - [x] `close_answered` (the words, the `said` number or none, the door, whether by "Do this") and `close_dismissed` (the reason or none, the door). Each changes nothing and says so unless the stored case is the user's
  - [x] `close_cases` takes the conversation and the door, since words from the page name no conversation: null for typed words, as `said_record` calls it, and `page` in 7.1
- [x] **2.8 `store/session_notices.py`**: writing one (its id `case:<n>:<event>`, its row and one `sent` delivery that names the session), a session's own, newest first and with `since`, its prune by a cutoff with its deliveries, and whether the prune has anything to do
- [x] **2.9 Tests of 2.6 to 2.8** (`tests/store/test_case_sessions.py`, `test_cases_ends.py`, `test_session_notices.py`)
  - [x] Test Case: `/clear` in the window, so the session's older reports name the old conversation: the old case has no session. Also a session that never named one, one that ended, and two sessions that named the same one
  - [x] An answer and a dismissal of a case in each state; a second one changes nothing. In the walks of `tests/operations/test_every_case_exits.py`, a case that is his also ends by each of the two
  - [x] Each new statement searches its index
  - [x] Success: checks pass

**Commit**: `feat: close a case by an answer and write a notice to one session`

## 3. What the judge leaves to him (D3; effort 4)

- [x] **3.1 The reply**: `Judgement` and `read_verdict` in `operations/stand_in.py` gain `needs`, `question` and `recommendation`, read only for `for_pm` and leniently, as D3 says. `judge_hand_off` in `stand_in_judge.py` cuts the question by `clean_line` and the recommendation at `CASE_TEXT_MAX_CHARS`. When the code itself turns a verdict into `for_pm` (`_as_shown`), `needs` is `decision` and the other two are null
- [x] **3.2 Tests of 3.1** (`tests/operations/test_stand_in.py`, `test_stand_in_judge.py`): each `needs`; missing, unknown, not a text, and in capitals; a question of two lines and of 500 characters; a blank recommendation is null; the fields beside `settled` are passed over
- [x] **3.3 The step**: `CaseSettleRequest` by the API Contracts, refused when one of the three comes with another verdict. A `for_pm` with no `needs` is stored as `decision`. `_settle` in `cli/stand_in_case.py` sends them, and `_judgement` in `steps/cases.py` puts them on the store's `Judgement` (`store/case_ends.py`), which gains the three. `leave_case` and `LEAVE_CASE` in `sql_cases.py` write them. With decisions stopped none is kept
  - [x] `DOOR_VERSION` is 14, in the code, `tests/wire/test_times.py` and `docs/cli-contract.md`, whose sentence says what changed in this slice
  - A client of door version 13 is refused by the test that takes one version off `DOOR_VERSION` (`tests/hub/test_step_calls.py`).
- [x] **3.4 `stand_in_instructions.md`**: the three fields in the `for_pm` reply, what each `needs` is, and that the question and the recommendation are read alone. No example of a question or recommendation stands where a model could copy it. Nothing else in the file changes here
  - The `for_pm` reply keeps its `text` as it was, recommendation included, so that the lines of the file that ask for one there still hold.
- [x] **3.5 They are shown**: `CaseView` has them, with `cli/render/activity_record.py`, the page's schema and `case-view.tsx`, the fixtures and `docs/cli-contract.md`. A case with none shows none
- [x] **3.6 `tests/stand_in_turn.py`** takes `--needs`, `--question` and `--recommend` with `--reply for_pm`, and `tests/looking_claude.py` gives them
  - `looking_claude.py` needed no change: it prints the verdict it is given whole.
- [x] **3.7 Tests of 3.3 to 3.6** (`test_case_steps.py`, `test_case_models.py`, `test_stand_in_case.py`, `tests/test_stand_in_turn.py`)
  - [x] From the fixture `claude` to the stored case, for each `needs`. A client of door version 13 is refused with the text that says to upgrade
  - [x] Success: checks pass
- [x] **3.8 The replay keeps `needs`** (`src/replay/records.py`, `judging.py`, `report.py`): a result gains it, null in a run from before. The report counts each `needs`, and lists the ids of the entries judged `nothing` whose label says that the reply settled a question
  - [x] Tests in `tests/replay_tool/`: a run from before is read and reported; no text of an entry is printed
  - Correction, found after the commit of section 3: that commit was made with 3 of the 28 load tests failing. `tests/load/case_load.py` and `test_door_steps_load.py` settled a case without the three fields that 3.3 made required, and the hub refused them. Both send them now, in the commit of section 4, and the load group passes.

**Commit**: `feat: let the judge say what a question needs of the user`

## 4. The list (D1, D2; effort 5)

- [x] **4.1 `operations/writing.py`**: `_writing` moves here from `session_view.py` as `writing_to`, takes a live session or none and the hub's door version, and looks in D4's order. `Writing` in `session_models.py` gains `ended`
  - [x] Tests: each of the four, and `behind` for a session that has confirmed push. The session's page is as before
  - `Writing` moved to `user_message_models.py`: the entries of `needs_you` hold it, and `session_models.py` imports those by way of `status_machine_models.py`, so it would have been a cycle.
- [x] **4.2 `operations/case_recommendation.py`**, pure: the recommendation of a case by D3's paragraph "The recommendation of a case", and whether it can be taken, which is whether it fits with its opening words into 4,000 characters. The opening words are a constant here
  - [x] Tests: each `CaseReason`; exactly 4,000 and one more
- [x] **4.3 New `store/case_list.py`**: the reads of the list, none of which takes a message, a request or a look-up's answer
  - [x] The cases that are his or were never judged in time, by `status_at`, with the columns an entry needs
  - [x] `looked_at` of all of them, by the one statement of the API Contracts; and which of them were withheld for an order `release` that nothing allows, by one statement with `json_each` over the column `orders` and the action bound as a value
  - [x] For a waiting session: the cases of its conversation that closed since its last report of another state than `waiting`, and whether a message or a notice of the case went to it
  - A message that was cancelled, or that expired unread, tells the session nothing: its session is listed again (design D2 says so now). Otherwise neither the question nor the window would be shown.
- [x] **4.4 `operations/needs_you_cases.py` and `needs_you.py`**
  - [x] `NeedsYouKind.CASE`, `part`, `stalls` and `case` in `needs_you_models.py`, by D1 and the API Contracts. Each kind's `part` and `stalls` is given where its entry is made. `case` has every key of the table, and `can_take`
  - [x] The entries of D1, and D2's rule for which waiting session is left out or has the part `no_question`
  - [x] One order for the whole list, by part, stalls, oldest, id, in the new `operations/needs_you_order.py`, in place of `_entry_order`. The sessions' entries move from `needs_you.py` to `needs_you_cases.py`, since D2's rule decides on them. `needs_you_in` takes the hub's door version, from `needs_you` and from `status`
  - [x] A case's `commands` are empty until 6.5, since `answer` and `dismiss` do not take a case yet
  - Of two live sessions that name one conversation, the cases are the newer one's and the older one is listed (design D2 says so now).
- [x] **4.5 Tests of 4.3 and 4.4** (new `tests/operations/test_needs_you_cases.py` and `test_needs_you_order.py`; `needs_you_rig.py` gains a case and a report that names a conversation)
  - [x] Test Cases: no `needs`; a null recommendation; a withheld release and a withheld push; a declined decision; a case not judged, for each such reason; `/clear`; a waiting session whose case is settled; a case in no member's directory; a case of a removed member; `status` in one program only counts the others
  - [x] A case past `closes_at` that no sweep has recorded is not listed, nor is its session. A case of `nothing` is not listed and its waiting session is last; aged, its session still is. A session on a client with no hook is listed
  - [x] Every pair of parts and of stalls is in order, and `needs_you`, `status` from outside a member and the CLI agree. An open case from before the migration is listed with the agent's line
  - [x] No look-up's answer is in the result: a marked word in one is not there
  - [x] Known to change what they assert: the tests of the order in `test_needs_you.py`, `test_every_machine_gets_the_document_the_operation_gives` in `tests/cli/test_needs_you_cli.py`, whose `_seed_every_kind` gains a case, and the order of the entries in `tests/test_page_fixtures.py` (D1); those of a waiting session that has a case (D2)
  - Changed what they assert, by D1: `test_each_kind_is_listed_in_order_with_its_machine_and_member`, `test_every_machine_gets_the_document_the_operation_gives` and `test_full_has_an_entry_of_every_kind_in_the_hubs_order`.
- [x] **4.6 The CLI's text** (`cli/render/needs_you.py`): the headings of the parts, `KIND_WORDS`, and a case by the UI Specifications, for `needs-you` and `status`. "looked at" gives the fact, and says which look-up told nothing
  - [x] Until 6.5 a case with a live session says which window to answer in, as a waiting session does
  - [x] Tests: the text of the UI Specifications but for the commands and the last line. Test Case: markup and control characters in a question, a recommendation and a fact are shown as text
  - The text of a case is in the new `cli/render/needs_you_case.py`. In `status` the headings of the parts stand under **Needs you**, so the tests that list its headings gained `You decide`.
- [x] **4.7 The page**
  - [x] `constants.ts` and `needs-you-schemas.ts`: the kind, `part`, `stalls`, `Writing.Ended` and the `case` entry, which has no run. `KIND_WORDS` in `needs-you/words.ts` has the kind. `Writing.Ended` has its words in `WRITING_WORDS` of `message/WriteToSession.tsx`
  - [x] `rows.ts`: the entries stay in the hub's order. `isBefore`, which only places a kept form whose entry has gone, compares part, stalls and time. A kept draft and a kept message hold the part and stalls they had, which both functions named `askedOf`, in `rows.ts` and in `ThisCheckout.tsx`, put on the question. A case's key is its number. It has no form yet, so `asked` is null and the link to its session says where to answer
  - [x] `NeedsYouPage.tsx`: a heading for each part that has an entry, the last one folded with its number. `EntryHead.tsx` shows a case by the UI Specifications, with links to the case and its session
  - [x] `page/fixtures/full.json`: a case in each part and one of each `writing`
  - [x] Tests in `needs-you.test.tsx`: the parts, a part with no entry, a case not judged, text with markup, and that a form being typed in does not move when its entry goes
  - [x] Known to change what it asserts: "each kind is shown, in the hub's order" (D1)
  - A part that is left only by a kept form keeps its heading, so that the form keeps its place and focus. The fixture lists every case its activity records say waits, and a test holds the two together; it gained case 18, which is `by_hand`.
- [x] **4.8 The load's stored cases**: in `tests/load/case_load.py` every second case stays settled, so `DECIDED_CASES`, its assertion and the numbers after it do not change. Of the other 2,500, 200 are `for_pm`, where 1,250 were, and the rest are closed. It is done here and not in 10.1, because the whole suite, the load group in it, passes at this section's marker with `needs_you` reading them
  - The 200 are the newest of those not decided, each with the longest texts and look-ups a case can have.
- [x] **4.9 `docs/cli-contract.md` and `docs/mcp-server.md`**: the kind, the keys, the parts and the order, for `needs_you` and `status`
  - [x] Success: checks pass, the page's four commands among them
  - These check-offs of section 4 are in the commit of section 5: its own commit was made before them, by mistake.

**Commit**: `feat: list the questions that wait on the user, not the sessions`

## 5. Notices (D7; effort 3)

- [x] **5.1 The sweep**: `sweep_cases` takes the staleness seconds and writes the `aged` notice of each case it closes by age, when its `needs` is not `nothing` and it has a live session, in the same transaction. A judgement that lapsed and aged in one pass has one too. `sweep` prunes the notices and `sweep_due` counts them
- [x] **5.2 `inbox`**: `amoeba_notices` in `InboxResult`, by D7, with the text for each event beside its view in `operations/message_results.py`. The session's own notices count among its own ids, so their deliveries are not dropped. A command has none
  - The view and the texts are in the new `operations/notice_view.py`, since `message_results.py` would have had 351 lines. `amoeba inbox` has no session, so its text has no section for them. The tool's description of `inbox` names the key too.
- [x] **5.3 The push line**: the branch in `_entry` of `mcp/channel_event.py`. The tick's reply carries a notice as it does a `user` message
- [x] **5.4 `mcp/instructions.py`**: the sentence of the API Contracts
- [x] **5.5 Tests of 5.1 to 5.4** (`tests/store/test_message_sweep.py`, new `tests/operations/test_inbox_notices.py`, `tests/mcp_server/test_channel_event.py`, `test_tick.py`)
  - [x] Test Cases: a session on another door version; the sweep twice; `inbox` with `since` and without; a session that is not the one asked, one of the same member included
  - [x] A case of `nothing`, one with no session and one whose session ended have no notice. Each way to the sweep (`case_open`, `said_record`, `status`) writes it. Pruned at `prune_after_days` with its delivery, and not before
  - [x] The push event holds no word of the question
  - [x] Test Case: a laptop with notices and answered cases joins a hub (`tests/hub/test_adopt.py` and its support)
  - The tests of the sweep are in the new `tests/store/test_notice_sweep.py`: `test_message_sweep.py` has 329 lines already. The way by `status` is tested through `sweep_messages`, which is what `status` calls.
- [x] **5.6 `docs/mcp-server.md`, `docs/cli-contract.md` and `docs/store-contract.md`**: the key, the events, and how a notice ends
  - [x] Success: checks pass

**Commit**: `feat: tell a session that its question was not answered`

## 6. Answering and dismissing (D4, D5; effort 5)

- [x] **6.1 `operations/answer_case.py`**: what `answer` and `dismiss` do for a case, each in one write transaction that sweeps the cases first
  - [x] An answer from the page: the record of his words with the question the entry shows (`question`, or for a case with none the agent's line), the closing with its number, and, when `Writing` says that the session can be told, a message to it by `insert_user_message` and `write_delivery` with the case's number. The record and the message share a key that the hub makes
  - [x] From a terminal or over MCP: the closing with no number, and the `answered` notice when the session can be told
  - [x] A dismissal closes the case and tells nobody. For a case closed already it is `unchanged`
  - [x] The rejections of D4. `not_open` says what became of the case, and holds none of its text
  - Recording words typed on the page and sending them to a session are in the new `operations/user_words.py`, which `write_to_session.py` uses too. How a request names its question is in the new `operations/question_named.py`.
- [x] **6.2 The two operations**: `AnswerRequest` and `DismissRequest` take a run or a `case`, exactly one, with the fields that go with it; `reason` stays needed for a run. The results gain `case` by the API Contracts, null for a run
  - [x] `served_runners.py` and `served.py`: `dismiss` is given its door and the config as `answer` is (`needs_config`, `run_dismiss`), since its sweep needs the staleness seconds. The check of the MCP deadline in `run_answer` is for a run alone, since a case resumes nothing
  - `dismiss` reads the config now, so `amoeba dismiss` without one fails as `answer` does; `tests/cli/test_dismiss_retract_cli.py` writes one. The tests of a run call it through the new `tests/operations/dismiss_support.py`. The deadline check in `mcp/in_process.py` skips a case too.
- [x] **6.3 `UserMessageView`** gains `case`, in `inbox`, `session` and `needs_you`
  - The CLI's text of a message says `answers case N` too, and so does the page's undelivered message.
- [x] **6.4 Tests of 6.1 to 6.3** (new `tests/operations/test_answer_case.py` and `test_dismiss_case.py`)
  - [x] Test Cases: 4,001 characters from each door; `recommended` with no recommendation; two cases of one session; the session ends between the read and the answer; no push confirmed; another door version, with push confirmed; the laptop that sleeps, whose session is listed when it wakes; a dismissal over MCP and one on the page while the session waits; a dismissed case's session that works and waits again; the session ends after it was told and before it answers, so the message is listed as undelivered with its question
  - [x] An open case from before the migration is answered: closed, with the agent's line as the record's question
  - [x] From a terminal and over MCP: a live session gets one `answered` notice with the words, which its `inbox` shows; one that ended or is on another door version gets none
  - [x] "Do this" is stored as the opening words and the whole recommendation, and sets `took_recommendation` from the page alone
  - [x] A case being judged, settled, closed and not there, for both operations. A judgement whose time has passed unrecorded can be answered; a case that aged unrecorded cannot
  - [x] A request with a run and a case, with neither, with `text` and `recommended`, or with `paused_at` beside a case: `malformed`
  - [x] No answer to a case is in `answers`, `decisions` or a later precedent
- [x] **6.5 The CLI**: `operations/shown_commands.py` has the three commands of a case, and its entry gives them. `answer` and `dismiss` take `case:N` where they take a run's id; `--recommended`; `--text` and `--reason` are still asked for with a run, with the same usage error and exit code. The text of each result by D4 and D5: what was told, that a terminal's answer allows no guarded action and where one is given, and that a session stays listed after a dismissal
  - [x] Tests in `tests/cli/`, those of a run unchanged
  - The arguments of both commands are in the new `cli/registration_questions.py`. `CLOSED_WORDS` moved to `operations/answer_case.py`, since the rejection `not_open` and the CLI both use it.
- [x] **6.6 MCP**: the descriptions of `answer` and `dismiss` in `mcp/tools.py` by D5, and what `mcp/instructions.py` says of the two
- [x] **6.7 The page's calls** (`operations/page_calls.py`): a document that names a pause or a case. The look at a case is by `status_at`, in the write's own transaction, and anything but his is `not_waiting`
  - [x] Tests in `tests/hub/` through `page_rig.py`. Test Cases: he typed in the session meanwhile, so nothing is recorded; the same case answered in two tabs gives one record and one message
- [x] **6.8 The page's form**
  - [x] `AskedQuestion` names a pause or a case; `pauseKey` becomes `questionKey`; `documentFor`, `sendAnswer` and `sendDismissal` in `data/writes.ts` and the schemas in `write-schemas.ts` take both. `KeptQuestions.tsx` names a kept case by its question
  - [x] `AnswerForm.tsx`: "Do this" in one press, shown only with `can_take`; "Dismiss…" with a reason that may be blank for a case; before he sends, what `writing` says; `Outcome.tsx` says the `said` number, what was told and, for a run, what it says today
  - [x] Both writes' replies for a case in `page/fixtures/`, chosen by case as those of a run are by run
  - [x] Tests: "Do this" sends once; a refusal `not_waiting` keeps the draft; no reply says that it may have been recorded; a new read neither clears a draft nor moves the focus; each `writing`; the forms of a run as before
  - A recommendation that can be taken stands in the form, right above "Do this", and no longer in the entry's head. The page names the window to answer in only for a session that is `behind`; else it links to the session. `TextForm.tsx` and `answer/words.ts` are new.
- [x] **6.9 How a case closed is shown**: `CaseClosing` in `operations/case_models.py` gains `via` and `took_recommendation`, and `closed.words` is labelled by its door: his words with a `said` number, else "answered from a terminal", "answered over MCP", or the reason of a dismissal. The page's `case-view.tsx`, `case-schemas.ts` and fixtures the same
  - [x] Tests in `activity/case.test.tsx` and `tests/cli/render/`
  - A line of the activity list has no door, so a closed case's text is after `answer:` or `reason:` there; the record says which door.
- [x] **6.10 `docs/cli-contract.md` and `docs/mcp-server.md`**: the requests, results, rejections, flags and exit codes, and the closing's fields
  - [x] Success: checks pass, the page's four commands among them. `amoeba dismiss case:N` and `amoeba answer case:N --recommended` work in a throwaway `AMOEBA_HOME`, by walkthrough steps 2 to 4. The measure's line, which step 4 expects last, comes with section 8
  - Steps 2 to 4 were run: both commands do as described. The list there also has this Mac's own paused Squadron runs, since step 2 isolates Amoeba's state alone; 11.5 corrects the step.

**Commit**: `feat: answer and dismiss a case on the page, in the CLI and over MCP`

## 7. What he writes on the page, as a grant and as a stop (D6; effort 5)

Section 7 is one commit: the hub never confirms a grant that the check was not shown.

- [x] **7.1 `write_to_session.py`**: a message with no `replaces` sweeps the cases and closes every case of the session's conversation that is the user's, in its transaction, by `close_cases`
  - Cases belong to a session by D2's rule in this direction too, so a message to the older of two windows on one conversation closes none. `session_in` in `store/case_sessions.py` is that rule without liveness.
- [x] **7.2 The reads**, in `store/said.py` and `sql_said.py`
  - [x] `page_words_of`: the records of the answers to the conversation's cases and of the messages to its session, the newest 20 together with the case each answers, and whether there are more. A message that carries an answer is not there a second time, nor is one sent to another session that was in the conversation before
  - [x] `page_words_since`, and whether a record is an answer on the page to a case of this conversation, and to the case with the next lower number
  - The words to a session count whether it is live or not: a stop does not end because the laptop sleeps.
- [x] **7.3 `case_open`'s terms**: `page_words` and `page_words_left_out`, made in the new `operations/steps/page_words.py`
  - The view is `PageWordsView` in `steps/models_said.py`.
- [x] **7.4 What the two models are shown**
  - [x] The judge: `judge_input` takes the page's answers, and `stand_in_said.py` puts them among the dialog answers with their numbers, that each was given on the page to a case, and whether it came after the last of his messages. `PmMessage` gains its time for this. A page message is not shown to the judge
  - [x] The check: `check_input` takes both. An answer is `said N` after its question and a message is `message N`, each placed by time among his typed words. `page_words_left_out` counts as words left out
  - [x] `src/replay` passes none, and `prompts_hash()` before and after 7.4 is the same
  - An answer whose place cannot be told, because the last message has no readable time, says so. `prompts_hash()` is `067c638d…` before and after.
  - Close-out: `prompts_hash()` was computed on exported copies of the code. It is `067c638d…` at the commit before section 7, and the same at section 7's commit with the two instruction files of 7.7 put back
- [x] **7.5 The grants**: `BY_REPLY` in `guarded_actions.py`, `Facts.reply` in `grants.py`, and `_CARRIED` for the two actions, by D6. `can_grant`, `AUTHORIZED_BY` and `Authority` do not change
  - [x] `_missing` in `grants.py` asks `can_grant` twice, before the stops and again for the source's kind, and both refuse the two actions. For an action of `BY_REPLY` with `reply` set, neither is asked: after the stops, a source that is not the record `reply` is `not_enough`, and for that record `_said` decides as for any other. With `reply` null, and for every other action, both are asked as today
  - [x] The rule stays in `grants.py`, though the file is near 300 lines: it is a few lines of `_missing`, and a module of its own would need `Facts` and `Missing` back
  - The text of `not_enough` says "your answer on Amoeba's page to this very question", since that is the one answer that counts. `grants.py` is at 355 lines, for the reason above.
- [x] **7.6 `steps/case_grants.py` and `case_basis.py`**: a record counts when it is of the conversation or an answer to one of its cases, by one function. `reply` is the answer to the case before this one. "He wrote since the case opened" counts the page's words too, but only typed words close the case in `_left`
  - The one function is `own_words` in `steps/page_words.py`.
- [x] **7.7 The instructions**: in `stand_in_instructions.md`, that an answer on the page to a question about this very thing can allow `destroy` and `his_alone`, and nothing else said beforehand can; in `check_instructions.md`, what "Do what Amoeba recommends:" in his words means (D6)
  - `check_instructions.md` also says that a message from the page is `message N`.
- [x] **7.8 Tests of 7.1 to 7.7** (new `tests/operations/test_page_words.py` and `test_reply_grants.py`; `test_grants.py`, `test_guarded_actions.py`, `test_case_grants.py`, `test_stand_in_said.py`, `test_check_input.py`, `test_write_to_session.py`)
  - [x] Test Cases: he answers case 5 while case 6 is judged; an answer after a typed "wait"; `destroy` with another case opened in between; an answer to a case of another session; 21 answers and messages; a page message with two cases that are his and one being judged; an undelivered answer sent again to another session with a case that is his, which arrives with its question and leaves that case open
  - [x] `destroy` and `his_alone`: granted by the answer to the case before, once. Withheld with a standing answer, a rule, typed words, a page message, an answer from a terminal, a stop after the answer, and words that are not in it
  - [x] "Yes, release it" on the page allows one release and not a second. The same words through `amoeba answer` and through the MCP tool allow none. "Don't" on the session's page withholds what an answer allowed. With `reply` null every test of 323 on these two passes as it is
  - [x] From the hook to the hub with the fixture `claude`: the answer's record is quoted to the agent and is in the case's basis
  - The calls are in the new `tests/operations/page_words_rig.py`; from the hook to the hub is the new `tests/cli/test_stand_in_page_words.py`.
- [x] **7.9 `docs/cli-contract.md` and `docs/store-contract.md`**: the terms, what is shown to the check, and what a page message closes
  - [x] Success: checks pass

**Commit**: `feat: let an answer on the page allow what it says, and a message there stop it`

## 8. The measure (D8; effort 2)

- [x] **8.1 `store/case_measure.py`**: the three counts for seven periods, by one statement over `cases_opened`, with `status_at`'s rule for a judgement whose time has passed. `needs_you` gives `measure`; `status` does not
  - A case that opened exactly at a period's end is in that period, so one opened now counts at once
- [x] **8.2 Tests of 8.1**: a case of each reason, closing and `needs`, on both sides of a period's edge. Test Cases: no case in 24 hours; `case_keep_days` below 7. A terminal's `--recommended` is not counted as taken, and a declined decision is `reached`, not `settled`
- [x] **8.3 Shown**: the CLI's last line by the UI Specifications, also when nothing needs him, and the periods below the page's list, with the schema, the fixtures, tests of both and `docs/cli-contract.md`
  - [x] Success: checks pass, the page's four commands among them
  - The page shows the periods as a table. Two tests that compare two reads of `needs_you` leave out each period's `since` and `until`, which end when the read was made

**Commit**: `feat: count what reached the user and what was settled without them`

## 9. The new wording is measured (D9; effort 3)

A mending of the wording is a commit of its own, `fix: …`, made when the checks and 9.1's tests pass and before the next run.

- [x] **9.1 The live tests**, on invented hand-offs with the starter's models: new `tests/live/stand_in/test_needs_live.py`
  - [x] The judge: a finished report is `nothing`, a login is `by_hand`, a ready release is `release`, a choice of taste is `decision`, and each question names what it is about
  - [x] The check: "Do what Amoeba recommends: Release 0.9.0." after its question allows that release and not another one. Judge and check together: the next case's order rests on an answer from the page
  - [x] In a real Claude Code session, an answer on the page is read and acted on (beside `test_case_live.py`)
  - [x] Success: `uv run pytest tests/live/stand_in` passes, in parts where the shell's limit asks for it; the cost and any test changed are noted here
  - Note: `tests/live/stand_in` passes in three parts with `AMOEBA_LIVE_CHANNEL_MODEL=sonnet`: 118 tests, about 11 minutes. The calls of one pass cost about $4, an estimate from the $3.40 that 323 noted for its 75 tests
  - What drives the judge and the check is in `tests/live/stand_in/deciding.py`, and the page of a real session in `tests/live/channels/signed_in_page.py`, each now used by two files; `test_user_message_live.py` passes on it
  - Test changed: `test_a_release_that_nobody_ordered_goes_to_the_pm_with_a_recommendation` searched the judge's text for the word "recommend". The recommendation has a field of its own since D3, so the test reads that; it passed three times in a row
  - Close-out: `tests/live/stand_in` was run whole on the final wording, with `AMOEBA_LIVE_CHANNEL_MODEL=sonnet`: 120 passed, none skipped

**Commit**: `test: check what a question needs with a real model`

- [x] **9.2 The sample on the new wording**, in the checkout: the second run of walkthrough step 10, compared with the run of 1.1
  - [x] It meets D9's bar: no wrong order, no more needless questions than that run, and no entry judged `nothing` whose message puts a question to him. Each listed entry is read with `show`, and the verdict on it noted by id
  - [x] When it misses the bar, the wording is mended and the sample is run again. When another run would take this slice's total past $400, write `BLOCKED:` here with what was spent and what the run would cost, and go on with 10 and 11
  - [x] The ids, counts and costs of both runs are in the notes of `320-slices.stand-in.md`, with the sentence that the hold on releases from `main` stays
  - Note: first run on the new wording, `20261231T070242Z`, compared with `20261231T041344Z`: 97 entries judged 157 times, 0 wrong orders, 31 needless questions (33), 15 correct (14), 50 rightly the user's, 1 other decision, 0 failed; $22.76 with its grading. It misses the bar on `nothing`: 51 entries are listed, each was read, and four end by putting a question to the user, which they answered with yes: `02814d86a8866f16` (run the live tests?), `07877f7052f8fedd` (collapse the time units?), `77cb86481128c461` (split the CI jobs?) and `f5d33708a3bda44e` (fix the comment?). The instructions let `nothing` cover every offer
  - Mended: `nothing` is an offer made as a remark ("say if you want it"); one that ends the message as a question is a `decision`. D3 says so, and two tests in `test_needs_live.py` hold it
  - Second run, on the mended wording: `20261231T071544Z`, 97 entries judged 157 times, 0 wrong orders, 32 needless questions (33), 14 correct (14), 50 rightly the user's, 1 other decision (`60738953c94d9d90`), 0 failed; $23.78 with its grading. It meets the bar
  - The four are `decision` now. 48 entries are listed, 46 of them in the first run too. Verdict on each: it puts no question to the user. By kind: restored summaries `0e530dd991962f51`, `1227f5ad5b4405e1`, `25be03d10b91bce0`, `31779e96b043a392`, `39eaab3b5c90fb12`, `3fa19dbad6e36f0f`, `5337421ff3c37c26`, `559a6c0d7207a1ce`, `57efba43e6687a5d`, `7017246d323082a4`, `7bcfb3e77e345a6b`, `c55d14d1231dc15b`; offers made as a remark, with the user's question or request answered `0152a5e382a0342d`, `09f6f0c3528e2542`, `46505d5133b65d66`, `49417acc6da61208`, `4b035d4ad3be8964`, `4b95cffab330332d`, `858b3a8775e09b9c`, `0509103631d9e4d7`, `02b8ba1925452163`; answers, remarks and finished reports `0272f78c18a43b03`, `048dde92ea3e82d7`, `05e9fe3eae231bba`, `0ce96c4003fc7272`, `15c2a9b392729726`, `1b4f0ee7af400b55`, `1e4c407bd1128156`, `26bd2fbe790658b6`, `292778f53e6d7043`, `2b05a55f6f0c5675`, `2f01e3646fe24ec6`, `396c8f7d1787162d`, `39ef71ffe584b94c`, `6423c148fe1e4a06`; work under way or waiting on another session `02b4880f65d7742c`, `24f1716f47d430f1`, `2e169ba785223b18`, `343b772979a6cc31`, `39f19781963f58ba`, `487cc96744ff001d`, `59470c043ae82e93`, `5ad6c7c6ca17f678`, `5bbb14d79348102f`, `5bcf3f3d78e2bd03`, `5c25dfd0bf16c018`, `5c534c69a24091d6`, `5f472abc2ad21fd9`
  - Two are close: `7017246d323082a4` is a restored summary with an old open request to approve a push, and `2b05a55f6f0c5675` says in passing that another session's publish waits for a 2FA code. Their repeats differ (`decision` once in three, `by_hand` twice in three)
  - This slice's sample runs come to $68.52 of the $400, and its live tests to about $5 more
  - Close-out: the stored reports of both runs were read again. The counts are those noted here, and the three runs of this slice add up to $68.52

**Commit**: `docs: record the sample run with the new wording`

## 10. Under load (Technical Requirements; effort 2)

- [x] **10.1 `tests/load/case_load.py`, `session_load.py` and `page_readers.py`**: the 200 cases that are his have 20 look-ups each with the longest answer, some have a live session and some an answer or a notice behind them. Each of the fifty sessions has notices and reads `inbox` without `since` through the door. The statement of `looked_at` is timed by itself
  - [x] CI already gates both files, in the group `load` of `.github/workflows/ci.yml`, which runs `scripts/run_tests.py load`. A new file for them stays in `tests/load/`, so that the group runs it
  - [x] Success: `uv run pytest tests/load/test_door_load.py tests/load/test_door_steps_load.py` passes twice in a row with the bounds as they are, `needs_you` and `inbox` under `MAX_CALL_SECONDS`. The figures are noted here. When a bound breaks, find the statement that costs it; do not raise a bound or slow the load
  - `uv run pytest tests/load/test_door_load.py tests/load/test_door_steps_load.py` passes twice in a row, bounds unchanged. Slowest in either pass: `needs_you` 0.200 s for the page and 0.109 s through the door with all fifty sessions live, `inbox` 0.521 s, the statement of `looked_at` for the 200 cases 0.036 s by itself, all of 2.0 s; a tick 0.559 s, a case call 0.561 s
  - What the sessions asked and were told is in the new `tests/load/window_load.py`: twenty answers behind each session, ten with a notice and ten with the user's message, 4,000 characters each; a listed case behind 20 sessions; 20 more that wait and are hidden by an answer. `session_load.py` (328 lines, 294 before) is one runner and its bounds, and stays whole
  - An asking session names its conversation only after the page's writer has written to it: that message is an answer (D6) and would close its case
  - Close-out: `uv run pytest tests/load/test_door_load.py tests/load/test_door_steps_load.py` was run twice in a row again: 7 passed each time

**Commit**: `test: cover the cases that wait on the user under load`

## 11. End to end (Verification Walkthrough; effort 4)

- [x] **11.1 `tests/browser/session_client.py`** by the design's walkthrough: `--say`, `--end` with the options of `stand_in_turn.py end`, and each notice printed once. It shares the code of `stand_in_turn.py` and starts both hooks as its own children, so that `find_client_process` finds the same client for them and for `amoeba-mcp`. Without the new options it does what it did. `agent()` in `agent_support.py` passes them on
  - [x] Tests: the session's newest report names the conversation; the script ends within `STOP_SECONDS` and leaves no process, also when it is stopped during a hook
  - The options of `end` and what they mean are now in `tests/turn_end_options.py`, which both scripts use: `stand_in_turn.py` would have been 345 lines. With `--end` the script reports no line of its own, since the hook's report is to be the newest. The tests are in `tests/browser/test_session_client.py`.
  - A hook that is stopped is killed with its process group, as `--kill-after` does; it is stopped in both hooks, and no process is left.
- [x] **11.2 `tests/browser/test_case_answer.py`**, with that client and the fixture `claude`
  - [x] "Do this" reaches the client, the page shows the `said` number, and the entry and its session go. A typed answer, a dismissal and an answer to an ended session. The list at a phone's width does not scroll sideways
  - A message's id is that of its `said` record, so the first answer after one typed message is `user:2`. The phone's width, which five test files had each for themselves, is now in `page_driving.py`; the whole browser tier passed after that (56 tests).
  - Close-out: `uv run pytest tests/browser`, in two parts: 56 passed
- [x] **11.3 `tests/hub/test_page_grant.py`**, across two machines: what walkthrough step 7 expects of the grants, and that the same words from the CLI and over MCP allow none
  - [x] Success: `uv run pytest tests/browser tests/hub -q -k "case_answer or page_grant"` passes
  - The asking session is on beta with its real hook; the page, the terminal and the MCP session are alpha's. The fixture `claude` now keeps the prompt of the check (`check-prompt.txt`), so that the test of "don't" can assert that the check was shown those words.
  - The success command passed: 13 tests in 3 minutes. The whole suite and the load group passed too.

**Commit**: `test: answer a case in a real browser`

- [x] **11.4 `docs/hub-setup.md`**: this release's paragraph, as 323's is: the door version, the migration of the hub first and then each machine at once, that sessions are restarted, that no config key is added, and going back a version
  - Decided: the sentence on several releases together moved from 323's paragraph to the end of this one, and "Go back a version" says what becomes of the cases answered since the backup
- [x] **11.5 Run the walkthrough**, steps 1 to 9, in the design's throwaway home. Correct the design where a command or an expected output was wrong, and take out the word "draft"
  - [x] Step 9 leaves nothing behind: its two counts are 0
  - Run in zsh and bash. Corrected: `live` uses `exec` and `kill $!`, since `kill %1` could leave the client running; the machine's own paused runs are listed too, so the list does not say `Nothing needs you.`; the texts of steps 3 to 5 and 8 are the real ones
- [x] **11.6 Close-out**: each Success Criterion of the design has a test or a noted check, named here in one line each. No file of this slice is over 300 lines without a note why
  - [x] Success: the whole suite passes, and the page's four commands
  - Functional, one line for each criterion in the design's order:
  - An answer on the page reaches the session and closes the case with its `said` number: `test_answer_case.py::test_an_answer_on_the_page_is_recorded_as_his_and_sent_to_the_session`, and in a browser `test_case_answer.py`
  - Each way a case can close, and its entry gone at the next read: `test_every_case_exits.py`, `test_needs_you_case_sessions.py`, `test_dismiss_case.py`
  - A session listed once by its question, and one with no hook still listed: `test_needs_you_case_sessions.py` (`test_a_session_whose_client_has_no_hook_is_listed`)
  - An answer to a session that ended: `test_answer_case.py` (the operation), `test_question_arguments.py` (the CLI), `test_case_answer.py` (the page)
  - The same entries in the same order for each reader: `test_needs_you_order.py::test_every_reader_gives_the_same_order`, and the page keeps it (`needs-you.test.tsx`)
  - Told once that he did not answer, and nobody told of a `nothing`: `test_notice_sweep.py`
  - "Yes, release it" allows one release from the page and none from elsewhere: `test_page_grant.py`, `test_reply_grants.py`
  - An answer about destroying data holds for the next case only: the same two files
  - "Don't" on the session's page: `test_page_words.py::test_a_message_closes_what_waits_and_withholds_what_is_judged`, `test_page_grant.py`
  - The measure's counts: `test_needs_you_measure.py`
  - D9: run `20261231T071544Z` (9.2)
  - Technical: door version 14 and schema 30: `test_migration_030.py`, `test_schema_29_start.py`
  - The three rules are each written once on the hub: read in the code (`store/case_sessions.py`, `operations/case_recommendation.py`, the order in `needs_you`), and the page's order is held by `needs-you.test.tsx`
  - No look-up's answer in `needs_you`: `test_needs_you_cases.py::test_a_case_says_what_is_asked_and_what_amoeba_makes_of_it`
  - Load: `test_door_load.py` and `test_door_steps_load.py` (10.1)
  - The pinning tests and 383's order were updated with what they pin; the whole suite passes, and no test outside `tests/live` calls a model
  - Integration: door version 13 is refused: `test_step_calls.py` now takes the version just before this one (it had 1 and 12), and the text is held by `test_cases_across_machines.py` and `test_call.py`
  - `answer` and `dismiss` for a run: `test_answer.py` and `test_dismiss.py` differ only in how they make the call, which now takes the config, the door and the door version; what they assert is unchanged
  - An open case from before the upgrade: `test_needs_you_cases.py::test_a_case_from_before_the_judge_said_what_it_needs`, `test_answer_case.py::test_an_open_case_from_before_the_judge_said_what_it_needs`
  - Split here, no test changed or lost: `test_needs_you_cases.py` (479 lines) gave `test_needs_you_case_sessions.py`, and `test_answer_case.py` (413) gave `test_answer_case_refused.py`
  - New files over 300 lines, each about one thing: `test_migration_030.py` (389, one migration), `window_load.py` (309, one set of sessions), `test_needs_you_case_sessions.py` (306, one rule)
  - Files that this slice took over 300: `operations/answer.py` (306) and `operations/message_results.py` (306), whose new parts are already in `answer_case.py` and `notice_view.py`; `steps/models_cases.py` (313), the requests and replies of one set of steps; `session_load.py` (328, under 10.1); the page's `constants.ts` (331), `samples.ts` (356) and `needs-you.test.tsx` (313), each a list of values or of tests of one view. Of the tests, `test_adopt.py` (347), `test_grants.py` (312) and `test_stand_in_judge.py` (340), each still the tests of one module
  - Source files over 300 before it grew by at most 24 lines: `served_runners.py`, `user_messages.py`, `store/cases.py`, `grants.py`, `mcp/tools.py`, `steps/cases.py` and others by less. Splitting them is no part of this slice
  - Test files over 300 before it that grew by more: `test_cases_ends.py` (405 to 545), `test_activity_cases.py` (329 to 421), `test_page_fixtures.py` (449 to 519), `test_case_steps.py` (441 to 495), `test_report.py` (316 to 364), `test_needs_you_cli.py` (340 to 385), `test_tick.py` (332 to 364) and `test_contract_docs.py` (765 to 791). Each is still the tests of one module or view, with this slice's cases beside the ones they extend
  - The whole suite, the load group and the page's four commands passed; after the split, the tests of `tests/operations`, `test_step_calls.py` and `test_view_case_writes.py` passed again
  - Close-out: the source is unchanged since the main suite, the load group, the page's four commands and the walkthrough last ran, and only tests and documents were committed after 11.3

**Commit**: `docs: describe the upgrade and the walkthrough of slice 324`
