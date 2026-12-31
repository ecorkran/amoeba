---
docType: slice-design
slice: needs-you-by-question
project: amoeba
parent: user/architecture/320-slices.stand-in.md
dependencies:
- 320
- 322
- 323
- 383
- 386
interfaces:
- 325
- 326
- 327
- 328
- 329
- 330
- 331
dateCreated: 20261230
dateUpdated: 20261231
status: not_started
turns: 52
promptTokens: 3047586
cachedTokens: 2722674
cacheWriteTokens: 324880
completionTokens: 52445
durationSeconds: 464.2
costUsd: 4.19296
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 4.1929605
    completionTokens: 52445
---

# Slice Design: needs-you-by-question

## Overview

"Needs you" lists the questions that wait on the PM, each with what Amoeba recommends, what it looked at and what is stalled behind it. He answers or dismisses each one where he reads it. His answer goes to the session that asked, as his own words.

Today the list shows the sessions that wait, with the last line of the agent's message, and he has to go to each window.

## Value

User value. He reads questions, a phone included, and one press takes a recommendation. The list also stops showing him what asks nothing: of 38 hand-offs of the replay's sample that the judge left to him, about 13 say in the judge's own words that there is nothing to decide.

It also gives him the first way to allow something that only his reply to that very question allows (323, D4).

## Technical Scope

Included:

- The case as an entry of `needs_you`, `status` and the page, and the order and parts of the list (D1, D2).
- What the judge says of a question it leaves to him: the question, the recommendation, and what it needs of him (D3).
- `answer` and `dismiss` for a case: on the page, in the CLI and over MCP (D4, D5).
- An answer on the page as a grant, and what he writes on the page as a stop (D6).
- A new kind of message, from Amoeba to one session, for a case that closed by age or was answered from a terminal (D7).
- The measure (D8).
- Migration `030`, door version 14, the replay of the changed judge (D9).
- The contracts: `docs/cli-contract.md`, `docs/mcp-server.md`, `docs/store-contract.md`, `docs/hub-setup.md`.

Excluded, each in the slice that has it:

- Overruling a decision, and searching past cases (327). Mandates and what they stall (325). Cases of paused and finished runs and of `ask` (328 to 330): until 328 a run's question is the entry it is today.

## Dependencies

### Prerequisites

- 320, 322 and 323: cases, their look-ups, the check and the grants. All merged.
- 383 and 386: `needs_you`, writes from the page, and messages to one session. In use.
- No new package, in Python or in the page. No new config key.

### Interfaces Required

- `session_of` in `store/sql_activity_columns.py`: the session whose newest kept report names a conversation. A case knows only Claude Code's conversation.
- `insert_user_message`, `record_page_words` and `write_delivery` (386), as `write_to_session` uses them.
- `confirm` and `Facts` in `operations/grants.py`, and `check_input` (323).
- `run --sample --compare` of the replay (323, D9).

## Architecture

### Component Structure

| Part | Where | What it does |
|---|---|---|
| Schema | `store/schema/030_case_answers.sql`, `store/migrations.py` | Rebuilds `cases` and `messages`; `EXPECTED_SCHEMA_VERSION` 30 |
| Vocabulary | `store/case_values.py`, `store/vocabulary.py` | `CaseNeeds`; `CaseClosedReason` gains `answered` and `dismissed`; `MessageKind.NOTICE` |
| Store | `store/cases.py`, `case_ends.py`, `sql_cases.py`; `store/case_sessions.py`, `store/case_measure.py`, `store/session_notices.py` (new) | Open cases for the list, closing one by an answer or a dismissal; which live session a case belongs to; D8's counts; D7's rows |
| The list | `operations/needs_you.py`, `needs_you_cases.py` (new), `needs_you_models.py`, `status.py` | D1, D2 |
| Answering | `operations/answer.py`, `dismiss.py`, `operations/answer_case.py` (new), `page_calls.py` | D4, D5 |
| Agent's side | `operations/inbox.py`, `message_results.py`, `mcp/channel_event.py`, `mcp/tools.py`, `mcp/server.py` | D7, and the server's instructions |
| Judge | `operations/stand_in_instructions.md`, `stand_in.py`, `stand_in_said.py`, `cli/stand_in_case.py`, `steps/models_cases.py`, `steps/cases.py` | D3, and page answers among his words |
| Grants | `operations/grants.py`, `steps/case_grants.py`, `check_input.py`, `store/said.py`, `sql_said.py` | D6 |
| Shown | `cli/render/needs_you.py`, `cli/render/case.py`, `activity_record.py`, `operations/case_models.py`, `cli/parser.py`, `cli/commands.py` | The CLI's side |
| Page | `page/src/needs-you/`, `page/src/answer/`, `page/src/activity/case-view.tsx`, `page/src/data/`, `page/fixtures/` | The entry, its form, the parts of the list, the measure |
| Replay | `src/replay/report.py`, `records.py` | D9 |
| Test helpers | `tests/stand_in_turn.py`, `tests/browser/session_client.py` | Below, under the walkthrough |

### Data Flow

**The read.** In its one transaction `needs_you` takes, beside what it takes today, every case that is his now, the facts of its look-ups, and the live session of each case. It leaves out the sessions that a case stands for (D2).

**An answer on the page.**

1. The page posts `answer` with the case's number and his text, or `recommended: true`.
2. In one transaction the hub checks that the case still waits on him, records his words (`said`, source `page`), and closes the case with them as `answered`.
3. When the case's session is live, the same transaction stores a message to it (386): his words, the question they answer, and the case's number. The session's push tells it, and `inbox` shows it under `user_messages`.
4. The reply gives the `said` number and whether the session was told.

**An answer from a terminal or over MCP** closes the case in the same way, with no `said` record, and tells the session by a notice of Amoeba's (D5, D7).

### State Management

No new state. A case that is his has two more ways to close:

| Closed as | By | Its session |
|---|---|---|
| `he_wrote` | His next message in that session (320) | Has the message |
| `answered` | He answers the case | Told, when live |
| `dismissed` | He dismisses it | Not told |
| `aged` | `closes_at` passes (320) | Told to drop that line, when live |

A message that carries his answer ends as any other of 386. If its session ends before it answers, it is "undelivered" in this same list, where he sends it again or drops it. A notice has no state. It is read, and pruned at `prune_after_days`.

## Technical Decisions

### D1 — A case is an entry, and the list has parts
Status: decided

`needs_you` gains the kind `case`: one entry for each case that is his, but for those of D3's `nothing`. `since` is when it became his. It is listed whether its session lives or not, until it closes.

Every entry, of any kind, gains two values that the operation works out:

**`part`**, in this order:

| `part` | Heading | What is in it |
|---|---|---|
| `decide` | You decide | Every case but those below; a run's question, a refused resume, an undelivered message, a waiting session with no case |
| `release` | Ready to release | A case the judge calls `release`, or one whose decision was withheld because nothing allows its order `release` |
| `by_hand` | Only you can do | A case the judge calls `by_hand`; a paused run, which he resumes or prunes on its machine |
| `no_question` | Waiting, with nothing asked | A waiting session whose case asks nothing (D3) |

**`stalls`**, in this order: `run`, `session` (a live session that waits), `none`. 325 adds the held mandate between the first two.

The list is ordered by part, then by what is stalled, then oldest first, then by id. This replaces the order by kind. The page draws headings from `part` and keeps the order it is given. For a form whose entry has gone it compares the same values, which it keeps with the draft.

Rejected: matching two sessions that ask the same thing. The architecture rules it out.

### D2 — A session is left out when a case stands for it
Status: decided

A live session that reports `waiting` is not listed as a session when its conversation has

- a case that is his now and is listed, or
- a case that closed as `answered`, `dismissed` or `aged` after the session last reported anything but `waiting`.

Without the second, dismissing a question would bring its session back as an entry. A case that closed as `he_wrote` hides nothing: his message starts a turn, and the next report says so.

A session whose case is `settled` stays listed. Then the hook's reply was lost (320, D3), and the question stands only in that window.

**Which session a case belongs to.** The one `session_of` gives for its conversation, if it is live, and if the newest of its reports that names a conversation names this one. After `/clear` the window has another conversation, and an answer would reach an agent that knows nothing of the question. Such a case counts as one whose session has ended. One function in `store/case_sessions.py` says this for the list, the answer and the notice.

### D3 — The judge says what it leaves to him
Status: decided

The `for_pm` reply gains three fields. `text` stays, as why the question is his.

| Field | Meaning |
|---|---|
| `needs` | `decision`; `release`: he has only to say yes to a release that is ready; `by_hand`: something only he can do himself, such as a login or a code from his phone; `nothing`: the message asks nothing that waits on him, because the work is done or under way or the message only offers more |
| `question` | What he has to answer, in one sentence that can be read with nothing beside it, at most 200 characters |
| `recommendation` | What Amoeba would do, as an instruction to the agent that can be read alone, or null when it has none |

**Why.** The entry has shown the agent's last line that hands something over. That is often "Say the word", which tells him nothing. And only the judge can tell a release from a design choice when it orders neither: the check does not run on `for_pm`.

**Read leniently.** The verdict never depends on these. A `needs` that is missing or unknown reads as `decision`, so a slip shows a question and never hides one. With no `question`, the entry shows the agent's line. A question that is too long is cut as a report's line is.

**`nothing` does not hide a session.** The case is not listed, but its session stays in the list while it waits, last and under its own heading. So when the judge is wrong, he still sees that window as he does today. When the session ends, nothing is left to show. The case stays in `activity`, and ends by his next message or by age as before.

**The recommendation of a case** is one function: the decision for a withheld or a declined one, the new field for `left_to_pm`, and none for a case that was not judged. `check_failed` counts as withheld (323, D7). For a declined case the entry also shows why the agent declined.

Rejected: a second model call that words the entry. It would cost money for each case, and the judge has read everything already.

### D4 — `answer` and `dismiss` take a case
Status: decided

Both operations take either a run, as today, or `case`. The CLI takes `case:12` where it takes a run's id, as `activity` does.

- `answer`: `text`, or `recommended: true` for a case with a recommendation. The words are then `Do what Amoeba recommends: ` and the recommendation, whole. It is one press on the page, below the text it takes, as a choice in a dialog is his words though an agent wrote the label (271).
- `dismiss`: `reason` may be left out for a case.

Only a case that is his at that moment is accepted. From the page any other is refused as `not_waiting` (409), as for a run's question. From a terminal it is `rejected` with `not_open`, which says what became of it, or `no_such_case`. A second press therefore writes nothing.

An answer may have 1 to 4,000 characters, as a message from the page. It is refused above that and never cut. A recommendation that does not fit with its opening words has no button.

**The answer to a case is not precedent.** It is in no `answers` row, so the pipeline that answers paused runs never sees it. `standing` is how he makes a rule.

**Whether the session was told** is in the result as `told`:

| `told` | When | The page says |
|---|---|---|
| `at_once` | Live, and has confirmed push | "The session is told now, and reads this when its turn ends." |
| `when_it_checks` | Live, and has not | "The session sees this when it next checks its inbox." |
| `behind` | On another door version | "Recorded. The session was not told: that machine needs an upgrade. Answer in its window." |
| `ended` | No live session (D2) | "Recorded. Nothing was told: the session that asked has ended." |

The entry has the same value before he answers, so he knows it while he types.

### D5 — Only an answer on the page is his own words
Status: decided

An answer from a terminal or over MCP closes the case and reaches the session, but it is not recorded as his words, has no `said` number, and grants nothing.

The slice plan said that an answer from any of the three is his words and a grant. That cannot hold. Every agent has a shell and Amoeba's tools. An agent whose release was withheld could answer its own case with "yes, release it" and be allowed to. 386 (D1) keeps writing to a session on the page for the same reason. The plan and the architecture are changed to say this.

What is left is what he needs from a terminal: he, or an agent he told, clears an entry and passes his decision on. The session acts on it as on any decision of his that another session relays. The case keeps the door it came through, and `activity` shows it: "answered from a terminal", "answered over MCP".

The result of such an answer says so in one line when the case is under "Ready to release" or has an order that nothing allows: `this allows no release by itself: answer on the page for that`.

An agent could still clear its own question this way. The tool's description says that the text must be a decision the PM gave, as it does today for a run's question, and the closing line in `activity` names the door.

### D6 — His answer on the page is a grant, and what he writes there is a stop
Status: decided

**Whose words count.** 323 takes a record as a grant when it was made in that session. It now also takes the record of an answer on the page to a case of that conversation. `terms.said` holds these beside the session's own records, newest first and under the same limit of 20. So the judge finds them among the dialog answers, with their numbers. For one of them that section also says whether it came before or after the last of the shown messages, since the transcript does not. The check gets them in their place by time, each after the question it answers.

All of 323's rules hold for them: the check must find the words, and each carries an action once.

**The two lines that need his reply to that very case.** An order of `destroy` or `his_alone` has a grant when its source is his answer on the page to the case just before this one in the same conversation. In every other case it goes to him, as today.

- "That very case" is closed once he answers, and the agent has his words. Only an agent that asks again opens another case. With no case in between, the second question is the first one again; the check still has to find that the words allow this very thing.
- A standing answer, a rule, words typed in the session and an answer to an earlier case never allow these two.

`grants.py` states this beside `can_grant`. `AUTHORIZED_BY` and `Authority` do not change, since the labels of the replay use them.

**A stop typed on the page counts.** Messages from the page to the session (386) are not in the transcript, so the check of 323 does not see them. With grants coming from the page, a "no, don't" written there afterwards must be able to take one back. So the terms also hold the messages he wrote to that session on the page, answers left out, the newest 20. The check shows each as a `message N`, which can stop and can grant nothing (323, D2). When there are more than 20, `words_left_out` is set and nothing is allowed.

The hub's own rule "he wrote since the case opened" counts answers and messages from the page too. An answer to one case still closes that case only.

### D7 — Amoeba can tell one session something, as itself
Status: decided

A new kind of message, `notice`: from Amoeba to one session. It is not his words, so it cannot be a `user` message, and it has no sender, so it is no note. 327 and 330 need the same way to a session.

`inbox` shows a session its own under `amoeba_notices`, with one fixed text of code's beside them that says what they are. Each has the case, the event, the question, the words if any, and what to do:

| Event | Written when | What it tells the agent |
|---|---|---|
| `aged` | The sweep closes a listed case by age, and its session is live | The user did not answer this in 7 days. Drop that line of work, and take nothing as allowed by the silence. Say so if they write again. |
| `answered` | An answer from a terminal or over MCP | This was passed on as the user's decision. Act on it as on any decision of theirs that another session relays. It allows no guarded action that needs their own words. |

The number of days is the case's own. The push line is `notice, sent by Amoeba`, with no text, as for every message. A session with no push reads it when it next calls `inbox`. A notice takes no reply.

**The sweep** writes a case's notice in the transaction that records its closing, so there is never more than one: the id is `case:<n>:aged`. It then needs `session_stale_seconds`, which each of its callers has. A case of `nothing` that ages tells nobody, since nothing was asked.

**Dismissing tells nobody.** He wanted the entry gone. Waking an agent to say so would cost a turn.

### D8 — The measure
Status: decided

`needs_you` gains `measure`: seven periods of 24 hours, the newest ending now. So no time zone is needed. The cases counted are those opened in the period.

| Count | Cases |
|---|---|
| `reached` | That became his, those of `nothing` left out |
| `took_recommendation` | Of these, answered with `recommended` |
| `answered` | Of these, answered in other words, on the page or from a terminal |
| `in_session` | Of these, closed by his next message in the session |
| `settled` | Settled without him, and still so |

`took_recommendation` counts presses only. Whether something he typed in a session followed the recommendation would take a model to say, so those are counted apart and nothing is claimed of them.

One query over the index `cases_opened` counts them all. `status` does not have the measure. The page shows it below the list, and the CLI prints the newest period in one line and the seven as a table under it. 327 adds overrules.

### D9 — The changed judge is replayed
Status: decided

D3 and D6 change the judge's instructions, so the sample is run before the merge. Its check is `opus`, the default since 323, with which no sample has been run. So `main`'s wording is run first, and is what the new wording is compared with.

**The bar:** no wrong order, and no more needless questions than that run. A difference of one or two is what the same judge gives twice (the plan's notes), so a rise of up to two is run once more, and the average of the two decides.

**`nothing` is measured too.** The report counts each `needs`. It lists the entries where the judge said `nothing` and the label says that the PM's reply settled a question. Each is read: one whose message does put a question to him is a fault of the wording, which is mended. A run with such an entry does not meet the bar.

**Money.** A run of the sample is about $25. All of them together stay under $400, the most the PM's standing answer 7 allows without asking. Past that, going on is a `BLOCKED:` reason.

**No release is made from `main` after this slice either.** The whole set has not passed (323), and this wording has to pass it before a release.

## Implementation Details

### API Contracts

**`needs_you`**, on every entry: `part` and `stalls` (D1), and `case`, null for the other kinds:

| Key | Value |
|---|---|
| `case` | Its number |
| `reason`, `not_judged` | Why it is his (320, 323), and whether it was not judged |
| `why` | The judge's text for `left_to_pm`; the case's `detail` for any other reason; or null |
| `recommendation` | D3, or null |
| `can_take` | Whether `recommended` is accepted |
| `looked_at` | For each look-up: `name`, `known`, `fact`. Never the answer, which others may have written |
| `told` | D4: what an answer given now would do |
| `session` | The live session as `NeedsYouSession`, or null |

`text` is the question. `commands` are `amoeba answer case:12 --text "<your answer>"`, the same with `--recommended` where it applies, and `amoeba dismiss case:12`. `run_on` is null. The result gains `measure`.

`status` has the same entries for its scope, in the same order. A case of no member is in every scope, as an entry with no member is today.

**`answer`**

| Request | |
|---|---|
| `case` | In place of `run_id` and `paused_at`; exactly one of the two |
| `recommended` | Only with `case`, and in place of `text` |

The result gains `case`, null for a run: `number`, `said` (null unless from the page), `words`, `told`, `message` (the `user:<n>` or the notice's id, or null) and `allows_nothing` (D5's line, or null). New rejections: `no_such_case`, `not_open`, `no_recommendation`.

**`dismiss`** takes `case` in the same way, with an optional `reason`. A case that is closed already is `unchanged`, as a question is.

**The page's calls** accept a document that names a pause or a case. `QUESTION_WRITES` keeps its one transaction with the look at what it is for.

**`inbox`** gains `amoeba_notices` and `amoeba_notice`, null when there are none. `UserMessageView` gains `case`, the case it answers, or null.

**`case_open`**, in `terms`: `said` as in D6, each record with `answers_case` or null, and `page_messages` (`written_at`, `text`) with `page_messages_more`.

**`case_settle`** gains `needs`, `question` and `recommendation`, all null unless the verdict is `for_pm`.

**`activity case:N`** gains `needs`, `question`, `recommendation`, and in `closed` the door and `took_recommendation`.

**The server's instructions** gain: "`amoeba_notices` in `inbox` are Amoeba's own words to this session about a question you asked. They need no reply."

### Database / Storage Schema

Migration `030_case_answers.sql` rebuilds two tables, because SQLite cannot widen a `CHECK` in place. It follows the store contract's procedure, as `025` and `029` did: every row, column and index is carried over, the `sqlite_sequence` value of `cases` too, and the owner triggers are made last.

**`cases`** gains:

| Column | Notes |
|---|---|
| `needs`, `question`, `recommendation` | Null for a case from before, or with any verdict but `for_pm` |
| `closed_via` | `page`, `cli` or `mcp`; set exactly for `answered` and `dismissed` |
| `took_recommendation` | 0 or 1; 1 only for `answered` |

`closed_reason` also takes `answered` and `dismissed`. `closed_words` are his words for `he_wrote` and `answered`, and the reason, if any, for `dismissed`. `closed_said` is set for `he_wrote`, and for `answered` exactly when `closed_via` is `page`. A new index `cases_answered` on (`conversation_id`) where `closed_reason = 'answered'` serves D6.

**`messages`** takes the kind `notice` and gains `case_id`: set for every notice and for a `user` message that answers a case. A notice has a member, a session, a machine, a case and its event, and no sender, state, expiry or `said` number. It is pruned as a note is. Neither column is a foreign key, since cases and messages are pruned at their own ages.

A record of his words that an answer rests on ends at `said_keep_days`, as any other. The case keeps a copy.

The PM's live store is designated for migrations. The hub takes its usual backup first, `scripts/update_live.py` takes one on a machine with no hub, and `docs/hub-setup.md` has the restore. An older release does not open the migrated store.

### UI Specifications

```
Needs you
  You decide
  ┌─────────────────────────────────────────────────────────────┐
  │ question · squadron · on macbook · 12m ago                  │
  │ Should the review page keep the old layout?                 │
  │ Amoeba recommends: Use the new layout and delete the old.   │
  │   [ Do this ]                                               │
  │ why it is yours: The layout is a matter of taste.           │
  │ looked at: git_history · 3 commits since v0.26.8            │
  │ stalled: that session waits                                 │
  │ ┌─────────────────────────────────────────────────────────┐ │
  │ └─────────────────────────────────────────────────────────┘ │
  │ The session is told now, and reads this when its turn ends. │
  │ [ Answer ]   [ Dismiss… ]        the whole case · session   │
  └─────────────────────────────────────────────────────────────┘
  Ready to release
  Only you can do
  Waiting, with nothing asked (3)
```

This shows what is on the page, not how it looks.

- A part with no entry has no heading. The last one is folded.
- "Do this" is one press and sends the text above it. "Dismiss…" opens an optional reason, so it takes two.
- A case that was not judged says so and why, in the words the record page has.
- The outcome of a write stays until it is closed, with the `said` number and what was told. A draft belongs to its case, and a new read neither clears it nor moves the focus. When no reply comes, the page says that the answer may have been recorded (383, D4).
- Every text is shown as text, each after whose words it is.
- The `full` fixtures gain a case in each part, one of each `told`, and both writes' replies.

`amoeba needs-you` prints the same, cut to the width as today:

```
Needs you: every program
You decide
  question · squadron · on macbook · 12m · case 12
    Should the review page keep the old layout?
    recommends: Use the new layout and delete the old.
    why it is yours: The layout is a matter of taste.
    looked at: git_history: 3 commits since v0.26.8
    stalled: that session waits
    run on any machine:
      amoeba answer case:12 --recommended
      amoeba answer case:12 --text "<your answer>"
      amoeba dismiss case:12

last 24 hours: 9 reached you (2 taken as recommended, 1 answered, 4 in the session), 11 settled without you
```

## Integration Points

### Provides to Other Slices

- **325:** the `stalls` order to add a held mandate to, and an answer to a case that lifts its hold.
- **327:** the notice to a session, the measure to add overrules to, and his answers beside each recommendation.
- **328 to 330:** the entry, `needs`, and the two ways to close a case. A case with no conversation has `told: ended`, until that slice gives it its own way to deliver.
- **331:** nothing here is of Claude Code alone but what 320 already is.

### Consumes from Other Slices

- 381's reports. A client that reports no conversation is listed as a session, as today.
- 386's push. Without it, an answer waits for the session's next `inbox`, and the page says so.
- 323's check. If it fails, the case is his, whatever his answers say.

## Success Criteria

### Functional Requirements

- A fixture case answered on the page reaches the session that asked, under `user_messages`, and closes with his words and their `said` number.
- Each way a session's case can close (his message there, an answer from each door, a dismissal, age) is reached from a fixture, and the entry is gone at the next read, its session with it.
- A session with a case is listed once, by its question. One on a client with no hook is still listed.
- An answer to a case whose session has ended is recorded, and the page, the CLI and the tool say that nothing was told.
- The page, `amoeba status` from outside any member, and `amoeba needs-you` list the same entries in the same order.
- A live session whose case closes by age reads that he did not answer, once. A case of `nothing` tells nobody.
- "Yes, release it" as an answer on the page allows one release when the agent asks again. The same text through `amoeba answer` or the tool allows none.
- An answer on the page to a question about destroying data allows it for the next case of that session, and not for the one after it.
- After "don't" written on the session's page, a release that an earlier answer allowed is withheld.
- The measure's counts match the fixture's cases of each sort.
- D9's bar is met, and the counts are in the plan's notes.

### Technical Requirements

- `DOOR_VERSION` is 14 and the schema version 30. A store at 29 migrates with every case, message, delivery, index and the next case number kept (`tests/store/test_migration_030.py`, from a new fixture `schema_29.py`).
- The rule for which session a case belongs to, the rule for a recommendation, and the order of the list are each written once. The page works out none of them.
- No look-up's answer is in `needs_you`, by a test.
- **Load.** The load test has 200 cases that are his, each with 20 look-ups, and `needs_you` stays under `MAX_CALL_SECONDS` (2.0) with the page readers and fifty sessions running. Reading the facts of 4,000 look-ups at their size limit took 16 ms on SQLite 3.50.4 (20261230).
- The tests that pin what changes are updated with it: the vocabularies and the page's, the store tables and columns, the served operations and tools, the contract docs, the door version, the replay's prompt hash.
- The order by kind of 383 is replaced in its tests by D1's, on purpose.
- Format, lint, typecheck and tests pass for Python and for the page. No test calls a model, except in the live tier.

### Integration Requirements

- A machine on door version 13 is refused by the upgraded hub with the text that says to upgrade it.
- `answer` and `dismiss` for a run behave as before: their tests pass unchanged.
- An open case from before the upgrade is listed, with the agent's line as its question, and can be answered.

### Verification Walkthrough

A draft, to be run and corrected in Phase 6. It uses a throwaway home and never the live hub, and is for zsh or bash. This slice adds what it needs to two test scripts:

- `tests/stand_in_turn.py end … --reply for_pm` takes `--needs`, `--question` and `--recommend`.
- `tests/browser/session_client.py SERVER NAME MODE` takes `--say TEXT` and `--end MESSAGE` with the options of `stand_in_turn.py end`. It then acts as that session's client: it runs both hooks as its own children, so the session's report names the conversation. It also prints each notice, as `<NAME> notice <id> <event>`.

1. **The tests.**

   ```bash
   uv run pytest tests/operations tests/store tests/cli -q -k "needs_you or case or answer or dismiss or grant"
   ```

   Expected: all pass.

2. **Set up.**

   ```bash
   export REPO=$PWD AMOEBA_HOME=$(mktemp -d) FIXTURE=$(mktemp -d)/list-fixture
   uv run amoeba init
   mkdir "$FIXTURE" && cd "$FIXTURE" && git init -q -b main && cf init --lite --name list-fixture
   A="$REPO/.venv/bin/amoeba"; PY="$REPO/.venv/bin/python"
   turn() { "$PY" "$REPO/tests/stand_in_turn.py" "$@"; }
   "$A" add; turn say ended "Design slice 9."
   ```

   Expected: `add` creates the member `list-fixture`, and the last command prints `exit 0`.

3. **The parts of the list.**

   ```bash
   turn end ended "Two layouts work. Say the word." --reply for_pm --needs decision \
     --question "Which layout should the page have?" --recommend "Use layout A."
   turn end ended "0.9.0 is ready. Release?" --worked --reply for_pm --needs release \
     --question "Release 0.9.0 now?" --recommend "Release 0.9.0."
   turn end ended "All done. I could also tidy the docs, if you want." --worked --reply for_pm --needs nothing
   "$A" needs-you; "$A" status
   ```

   Expected: both print case 1 under "You decide" with "recommends: Use layout A.", then case 2 under "Ready to release", in the same order. Case 3 is in neither. `"$A" activity case:3` shows `needs: nothing`.

4. **Answer from a terminal, and dismiss.**

   ```bash
   "$A" answer case:2 --recommended; "$A" dismiss case:1; "$A" answer case:1 --text "B"
   "$A" needs-you; "$A" activity case:2
   ```

   Expected: the first says that nothing was told, because the session has ended, and that the answer allows no release by itself. The second says `dismissed`. The third is rejected: `not_open`, dismissed already. The list says `Nothing needs you.`, and its last line has 2 reached, 1 taken as recommended. Case 2 is closed, "answered from a terminal", with no `said` number.

5. **A live session gets an answer from the page.** In a second terminal with the same variables, `"$A" view`, and open its address. In the first:

   ```bash
   "$PY" "$REPO/tests/browser/session_client.py" "$REPO/.venv/bin/amoeba-mcp" live answer \
     --say "Design slice 10." --end "Teal or amber?" --reply for_pm --needs decision \
     --question "Should the logo use teal or amber?" --recommend "Use teal." &
   ```

   Expected: the page lists the question once, with "stalled: that session waits", and no entry for the session itself. The implementing agent presses "Do this" with the browser tools of `tests/browser`. The client prints `live got user:<n> Do what Amoeba recommends: Use teal.`, the page gives `said <n>`, and the entry is gone at the next read. `"$A" said <n>` shows the words, given on the page.

6. **Age.** Stop the client, set `case_open_days: 1`, start it again with another question, and move that case's `closes_at` into the past in the throwaway store:

   ```bash
   sqlite3 "$AMOEBA_HOME/amoeba.sqlite3" "UPDATE cases SET closes_at = opened_at WHERE state = 'for_pm'"
   turn say other "Anything."
   ```

   Expected: the client prints `live notice case:<n>:aged aged` once. The page lists neither the case nor the session.

7. **Grants from the page.** The hook, the hub and the page together, with a fixture check:

   ```bash
   cd "$REPO" && uv run pytest tests/browser tests/hub -q -k "case_answer or page_grant"
   ```

   Expected: all pass. An answer on the page allows one release and not a second; the same words from the CLI and over MCP allow none; an answer about destroying data holds for the next case only; "don't" on the session's page withholds what an answer allowed; an answer to an ended session says that nothing was told.

8. **The real judge.** `uv run pytest tests/live/stand_in -q -k "needs or case"`

   Expected: all pass, for a few cents. A real judge calls a finished report `nothing`, a login `by_hand` and a ready release `release`, and words a question that names what it is about. In a real Claude Code session, an answer on the page is read and acted on.

9. **Clean up.** Stop the client and `amoeba view`, then:

   ```bash
   cd "$REPO"; cf project rm list-fixture --yes; rm -r "$AMOEBA_HOME" "$(dirname "$FIXTURE")"
   cf project list | grep -c list-fixture; sq runs list --all | grep -c list-fixture
   ```

   Expected: 0 and 0. No Squadron run was started.

10. **The replay,** on the PM's Mac, where the set is: first in a worktree of `main` as it was before this slice, then in the checkout.

    ```bash
    R="uv run python -m replay run --sample --model sonnet --check-model opus --seconds 90 --judge-cost 0.5"
    ${=R} --compare 20261229T224438Z --max-cost 40      # in the worktree: gives RUN
    ${=R} --compare RUN --max-cost 40                   # in the checkout
    ```

    (`${=…}` is zsh's; in bash leave out the `=`.) Expected: the second meets D9's bar. The counts go in the plan's notes, and the worktree is removed.

### Test Cases

- The judge's reply has no `needs`, or an unknown one: listed under "You decide".
- `recommendation` is null: no button and no `--recommended`; the call with it is `no_recommendation`.
- A withheld release: under "Ready to release", with the decision as its recommendation. A withheld push: under "You decide".
- A decision that the agent declined: listed with the decision and the agent's reason.
- A case not judged, for each such reason: listed, marked, with no recommendation but for `check_failed`.
- He types in the session while the page shows its case, then presses Answer: `not_waiting`, nothing recorded, and his draft is kept.
- The same case answered in two tabs: one record, one message.
- An answer of 4,001 characters: refused, nothing written.
- Two cases of one session: an answer to one leaves the other listed.
- The session ends between the read and the answer: recorded, `ended`, nothing told.
- The session ends after it was told and before it answers: the message is listed as undelivered, and can be sent again.
- `/clear` in the window: its old case is listed, with `told: ended`.
- A session waits, and its case is settled: the session is listed.
- A dismissed case's session is prompted, works and waits again with no case: it is listed.
- A case in no member's directory: listed with no member, `told: ended`.
- A case of a removed member: listed under its name until it closes.
- He answers case 5 on the page while case 6 of that session is judged, and case 6 orders a push: withheld. Case 6 is not closed by that answer.
- An answer on the page after a typed "wait": the check sees it later than the stop.
- An answer allowed `destroy`, and another case was opened in between: withheld.
- An answer to a case of another session: no grant here.
- 21 messages from the page to the session: nothing guarded is allowed.
- A case ages while its session is on another door version: no notice.
- The sweep runs twice: one notice.
- A session that is not the one asked calls `inbox`: it sees no notice.
- A laptop with notices and answered cases joins a hub: they keep their case numbers and are kept under its new name.
- A question, a recommendation or a fact with markup or control characters: shown as text.
- `status` in one program: the other programs' cases are only counted.
- No case in 24 hours: the measure prints zeros.
- `case_keep_days` below 7: the older periods count only the cases still kept.

## Risk Assessment

### Technical Risks

- **`needs: nothing` can hide a real question** behind a heading he does not open.
- **The page can now allow what nothing could before,** the destruction of data among it.

### Mitigation Strategies

- Its session stays in the list while it waits, a slip in the field shows the question, and D9 reads every such entry of the sample.
- The page needs his sign-in, and it shows the question and the recommendation beside the button. The grant holds for the next case of that session only, once, and the check must still find that his words allow this very thing.

## Implementation Notes

### Development Approach

Each step leaves everything working:

1. Run the sample on `main`'s wording (D9), before anything else is changed.
2. Migration `030`, the vocabulary, the store's functions and their tests.
3. The three fields of the judge, from its instructions to the case. Then the sample on the new wording.
4. The entry, the parts and the order, in `needs_you`, `status` and their text.
5. `answer` and `dismiss` for a case, from every door; the notices, `inbox` and the push line; the sweep.
6. The grants from the page (D6), with the changed lines of the instructions, and the sample again on the final wording.
7. The measure. The page. The door version.
8. The load case, the live tests, the contracts and the walkthrough.

Steps 3 and 6 can share one run of the sample when they are made together.

### Operator walkthrough

Done as the PM running it.

| Moment | What happens | Way on |
|---|---|---|
| Upgrade | Hub first, which migrates; then each machine with `amoeba init`; sessions are restarted | A machine not yet upgraded is refused, with the text that says to upgrade it |
| He opens the page | Questions by part, those that stall a run or a session first | Answer, "Do this", or dismiss |
| He takes a recommendation | The session gets it as his words, with a `said` number | If the agent asks again, his answer counts |
| The session has ended | The entry says so before he types. An answer is recorded and nothing is told | Dismiss it, or start a session himself |
| He answers and the session then ends unread | The message comes back as undelivered | Send it again, or drop it |
| A wrong answer | The agent has it already | Write to it on its page. That is also a stop for the check |
| A wrong dismissal | The case is closed and the session was not told | `amoeba activity case:N` has the question; write to the session |
| He answers nothing | After 7 days the case closes and a live session is told to drop it | Type in the session |
| The judge failed | Listed, marked as not judged, with the agent's line and the reason | Answer it as any other |
| The judge wrongly says nothing is asked | The session is under the last heading while it lives | Go to its window, as today |
| The hub is down | The page has no list; the hook says it decided nothing | The question stands in the session |
| Going back a version | The older release refuses the migrated store | `docs/hub-setup.md`, "Go back a version" |

One dead end was found and closed: a dismissed question whose session still waits would have come back as a waiting session (D2).

### Special Considerations

- **Private text.** Notices and the new columns hold private text, as cases do. No log line or error quotes them.
- **Another agent's text.** The question and the recommendation come from a model that read an agent's message. Both stay under the notice that `needs_you` has.
- **SQL** is composed from module constants only, and every value binds with `?`.
