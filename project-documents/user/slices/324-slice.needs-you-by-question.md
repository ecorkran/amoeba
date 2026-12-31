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
turns: 67
promptTokens: 5776651
cachedTokens: 5352033
cacheWriteTokens: 424566
completionTokens: 75949
durationSeconds: 663.2
costUsd: 5.986978
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-6:
    rounds: 2
    costUsd: 5.986978500000001
    completionTokens: 75949
revision_number: 1
---

# Slice Design: needs-you-by-question

## Overview

"Needs you" lists the questions that wait on the PM, each with what Amoeba recommends, what it looked at and what is stalled behind it. He answers or dismisses each one where he reads it. His answer goes to the session that asked, as his own words.

Today the list shows the sessions that wait, with the last line of the agent's message, and he has to go to each window.

## Value

User value. One press takes a recommendation, from a phone too. And the list stops showing him what asks nothing: of 38 hand-offs of the replay's sample that the judge left to him, about 13 say in the judge's own words that there is nothing to decide.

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

- `session_reports` (381): the hook's reports name Claude Code's conversation, which is all a case knows of its session. The agent's own reports name none. `session_of` in `store/sql_activity_columns.py` is not enough here (D2).
- `Writing` and `_writing` (386, D8): when a session sees what is written to it.
- `insert_user_message`, `record_page_words` and `write_delivery` (386), as `write_to_session` uses them.
- `confirm` and `Facts` in `operations/grants.py`, `can_grant` in `operations/guarded_actions.py`, and `check_input` (323).
- `run --sample --compare` of the replay (323, D9).

## Architecture

### Component Structure

| Part | Where | What it does |
|---|---|---|
| Schema | `store/schema/030_case_answers.sql`, `store/migrations.py` | Rebuilds `cases` and `messages`; `EXPECTED_SCHEMA_VERSION` 30 |
| Vocabulary | `store/case_values.py`, `store/vocabulary.py` | `CaseNeeds`; `CaseClosedReason` gains `answered` and `dismissed`; `MessageKind.NOTICE` |
| Store | `store/cases.py`, `case_ends.py`, `sql_cases.py`; `store/case_list.py`, `store/case_sessions.py`, `store/case_measure.py`, `store/session_notices.py` (new) | Open cases for the list, closing one by an answer or a dismissal; which live session a case belongs to; D8's counts; D7's rows |
| The list | `operations/needs_you.py`, `needs_you_cases.py`, `needs_you_order.py` and `case_recommendation.py` (new), `needs_you_models.py`, `status.py`; `operations/writing.py` (new), which takes `_writing` out of `session_view.py` | D1, D2, D4 |
| Answering | `operations/answer.py`, `dismiss.py`, `operations/answer_case.py` (new), `page_calls.py`, `write_to_session.py` | D4, D5, D6 |
| Agent's side | `operations/inbox.py`, `message_results.py`, `notice_view.py` (new), `mcp/channel_event.py`, `mcp/tools.py`, `mcp/instructions.py` | D7, and the server's instructions |
| Judge | `operations/stand_in_instructions.md`, `stand_in.py`, `stand_in_judge.py`, `stand_in_prompt.py`, `stand_in_said.py`, `cli/stand_in_case.py`, `steps/models_cases.py`, `steps/cases.py` | D3, and page answers among his words |
| Grants | `operations/guarded_actions.py`, `operations/grants.py`, `steps/case_grants.py`, `steps/page_words.py` (new), `check_input.py`, `stand_in_check.py`, `check_instructions.md`, `store/said.py`, `sql_said.py` | D6 |
| Shown | `cli/render/needs_you.py` (its `KIND_WORDS` too), `cli/render/case.py`, `activity_record.py`, `operations/case_models.py`, `cli/parser.py`, `cli/commands.py` | The CLI's side |
| Page | `page/src/needs-you/`, `page/src/answer/`, `page/src/activity/case-view.tsx`, `page/src/data/`, `page/fixtures/` | The entry, its form, the parts of the list, the measure. `rowsOf` and `isBefore` in `needs-you/rows.ts` compare D1's values in place of the kind. An `AskedQuestion` names a pause or a case, and so do its key (`pauseKey` in `answer/drafts.tsx`, renamed `questionKey`), `askedOf` in `rows.ts` and `documentFor` in `data/writes.ts`. `data/needs-you-schemas.ts` gains the `case` entry, which has no run |
| Replay | `src/replay/report.py`, `records.py` | D9 |
| Test helpers | `tests/stand_in_turn.py`, `tests/browser/session_client.py` | Below, under the walkthrough |

### State Management

No new state. A session's case that is his can close in these ways:

| Closed as | By | Its session |
|---|---|---|
| `he_wrote` | His next message in that session (320), or one from the page to it (D6) | Has the message |
| `answered` | He answers the case (D4, D5) | Told, when live |
| `dismissed` | He dismisses it (D4) | Not told |
| `aged` | `closes_at` passes (320) | Told, when live (D7) |

## Technical Decisions

### D1 — A case is an entry, and the list has parts
Status: decided

`needs_you` gains the kind `case`: one entry for each case that is his, but for those of D3's `nothing`. `since` is when it became his. It is listed whether its session lives or not, until it closes.

Every entry, of any kind, gains two values that the operation works out:

**`part`**, in this order:

| `part` | Heading | What is in it |
|---|---|---|
| `decide` | You decide | Every case but those below; a run's question, a refused resume, an undelivered message, any other waiting session |
| `release` | Ready to release | A case the judge calls `release`, or one whose decision was withheld because nothing allows its order `release` |
| `by_hand` | Only you can do | A case the judge calls `by_hand`; a paused run, which he resumes or prunes on its machine |
| `no_question` | Waiting, with nothing asked | A waiting session whose case asks nothing (D3) |

**`stalls`**, in this order: `run`, `session` (a live session that waits), `none`. 325 adds the held mandate between the first two.

The parts are kept apart, and within each the entries that stall more come first, then the oldest, then by id. The parent documents ask for both, and one order cannot run across parts that are kept apart, so the slice plan now says "within each". This replaces the order by kind. The page draws headings from `part` and keeps the order it is given. For a form whose entry has gone it compares the same values, which it keeps with the draft.

Rejected: matching two sessions that ask the same thing. The architecture rules it out.

### D2 — A session is left out when a case stands for it
Status: decided

A live session that reports `waiting` is not listed as a session when its conversation has

- a case that is his now and is listed, or
- a case that closed after the session last reported anything but `waiting`: `dismissed` on the page, `aged`, or closed by an answer or a message from the page that the session was told of.

Without the second, dismissing a question on the page would bring its session back as an entry. A dismissal from a terminal or over MCP does not hide the session: an agent can make one, and he would see neither its question nor its window. A message he types in the session hides nothing, since it starts a turn and the next report says so. Neither does an aged case of `nothing`: its session stays under its heading while it waits (D3).

**An answer that nothing was told of hides nothing.** A laptop that sleeps has no live session, so his answer is recorded and not sent. When it wakes and still waits, its session is listed, and he answers in that window. The session was told when a message or a notice of that case exists. A message that was cancelled, or that expired unread, tells it nothing: its session is listed again.

**What a case is, is worked out at the read,** by `status_at` as everywhere (320, D4). So a case past `closes_at` is `aged` here before a sweep has recorded it, and its entry and its session go together.

A session whose case is `settled` stays listed. Then the hook's reply was lost (320, D3), and the question stands only in that window.

**Which session a case belongs to.** One rule, in `store/case_sessions.py`: a session's conversation is the one that its newest report with a conversation names, and a case belongs to the session whose conversation is the case's. The list, the answer, the notice and D6 all use it, in both directions. `session_of` finds the candidate, which is then held against the rule: after `/clear` its older reports still name the old conversation, and an answer would reach an agent that knows nothing of the question. Such a case has no session. Two live sessions can name one conversation, when it is resumed in a second window: its cases are the newer one's, and the older one is listed as a session.

### D3 — The judge says what it leaves to him
Status: decided

The `for_pm` reply gains three fields. `text` stays, as why the question is his.

| Field | Meaning |
|---|---|
| `needs` | `decision`; `release`: he has only to say yes to a release that is ready; `by_hand`: something only he can do himself, such as a login or a code from his phone; `nothing`: the message asks nothing that waits on him, because the work is done or under way or the message only says what more could be done. An offer put to him as a question ("Want me to …?") is a `decision` |
| `question` | What he has to answer, in one sentence that can be read with nothing beside it |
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
- `dismiss`: `reason` may be left out for a case. From a terminal or over MCP the result says that the session stays in the list while it waits (D2).

Only a case that is his at that moment is accepted. From the page any other is refused as `not_waiting` (409), as for a run's question. From a terminal it is `rejected` with `not_open`, which says what became of it, or `no_such_case`. A second press therefore writes nothing. Both operations sweep the cases first, in their transaction, so that a judgement that never came back can be answered and one that aged cannot.

An answer to a case may have 1 to 4,000 characters, from any door. It is refused above that and never cut. A recommendation that does not fit with its opening words has no button.

**The answer to a case is not precedent.** It is in no `answers` row, so the pipeline that answers paused runs never sees it. `standing` is how he makes a rule.

**What happens on an answer from the page.** In one transaction the hub looks whether the case still waits on him, records his words (`said`, source `page`), closes the case with them, and, when its session can be told, stores a message to it as 386 does, with the case's number. The page sends no key: the hub makes the one that the record and the message share, since a second press finds the case closed. The question on both is the one the entry shows. If the session ends before it answers that message, the message is "undelivered" in this same list. He can send it again to a live session of the member that he picks (386), with its question. There it answers no case: it has no case number.

**Whether the session is told** is `Writing` (386), on the entry before he answers and in the result after. It gains `ended`, for a case with no live session. One function gives it, for the session's page and for a case, and looks in this order: no live session, `ended`; another door version, `behind`; push confirmed, `told_at_once`; else `when_it_checks`. For `ended` and `behind` nothing is sent, and the page says: "Recorded. Nothing was told: the session that asked is not running", or "… needs an upgrade: answer in its window".

### D5 — Only an answer on the page is his own words
Status: decided

An answer from a terminal or over MCP closes the case and reaches the session, but it is not recorded as his words, has no `said` number, and grants nothing.

Every agent has a shell and Amoeba's tools. An agent whose release was withheld could answer its own case with "yes, release it". 386 (D1) keeps writing to a session on the page for the same reason.

What is left is what he needs from a terminal: he, or an agent he told, clears an entry and passes his decision on. It is good for a choice inside the work he asked for, and allows none of the guarded actions, `destroy` and `his_alone` least of all. The notice to the session says so (D7), and so do the tool's description and the CLI's result, which names the page for the rest. The check holds it to that: nothing of such an answer is ever shown to it as his.

The case keeps the door it came through, and `activity` shows it: "answered from a terminal", "answered over MCP". An agent could still clear its own question this way. The tool's description says that the text must be a decision the PM gave, as it does today for a run's question, and that of `dismiss` says that he must have asked for it.

### D6 — His answer on the page is a grant, and what he writes there is a stop
Status: decided

**How words from the page are tied to a session.** Their record names no conversation (386, D5), and none of 323's reads finds them. They are found through what they were written for:

- an answer, by the case it closed: `cases.closed_said`, where the case is of this conversation and `closed_via` is `page`;
- a message to the session, by `messages.to_session`, where that is the conversation's session by D2's rule.

`case_open` gives both in a new list of the terms, `page_words`: the newest 20 together, each with its `said` number, time, text, question, and the case it answers or null. When there are more, `page_words_left_out` is set, and the check then allows nothing, as for any words left out (323, D2). `terms.said` does not change.

**An answer can grant.** The judge sees each answer among the dialog answers, with its number and whether it came after the last of his messages, since those are shown without their times. The check sees it as `said N`, placed by time among his typed words, after the question it answers. On the hub, `case_grants.py` takes a record when it is of the session, as today, or is an answer to a case of the conversation. All of 323's rules then hold for it, and it carries an action once.

**"Do this" grants as a typed answer does.** He pressed it below the whole text, and "Ready to release" would be of no use otherwise. Its opening words are part of the record, so the check, the judge and the agent all see that Amoeba worded the rest. The check's instructions say what they mean: he accepted what follows them, as he accepts a choice in a dialog, and it allows what it plainly names and nothing more.

**A message can only stop.** The check sees one that he wrote on the session's page as `message N`, which can stop and can grant nothing. Without it, a "no, don't" written there could not take back what an answer allowed.

**While a case is judged,** either one counts for "he wrote since the case opened", so nothing guarded is delivered. That is a read of its own, `page_words_since`, beside `first_said_since`, which goes on closing cases by typed words only.

**What closes a case.** An answer closes its own case only. A message from the page closes every case of its session that is his, as `he_wrote`, as a typed one does: it is what he said to the question, and the entry would otherwise stay after he dealt with it. `write_to_session` does this in its transaction. A message sent again (`replaces`) closes none, since he wrote it to another question.

**The two lines that need his answer to the case itself.** That case is closed once he answers, and the agent has his words. Only an agent that asks again opens another. The architecture says what holds then ("What it may decide"): "When the agent asks again, it holds for the next case of that session." So an order of `destroy` or `his_alone` has a grant when its source is his answer on the page to the case before this one: the next lower number in the same conversation. In every other case it goes to him, as today. A standing answer, a rule, words typed in the session and an answer to an earlier case never allow these two.

In code this is a rule beside the kinds of grant, and not a new one. `guarded_actions.py` names the two actions as `BY_REPLY`. `Facts` gains `reply`, the number of that answer or null, which the hub reads. `_missing` in `grants.py` today refuses these two before it looks at a source. For an action of `BY_REPLY` it now goes on when `reply` is set: the stops first, then the source must be that record and hold the words, and it must not have carried the action before. `can_grant`, `AUTHORIZED_BY` and `Authority` keep their meaning, "before the hand-off", so the labels and the grader of the replay do not change. An entry of the replay has no earlier case, so there `reply` is always null.

### D7 — Amoeba can tell one session something, as itself
Status: decided

A new kind of message, `notice`: from Amoeba to one session. It is not his words, so it cannot be a `user` message, and it has no sender, so it is no note. 327 and 330 need the same way to a session.

`inbox` shows a session its own under `amoeba_notices`. Each has the case, when it was written, the event, the question, the words if any, and what to do:

| Event | Written when | What it tells the agent |
|---|---|---|
| `aged` | The sweep closes a listed case by age, and its session is live | The user has not answered this question, and it is closed. Drop that line of work, and take nothing as allowed by the silence. Say so if they write again. |
| `answered` | An answer from a terminal or over MCP, and its session can be told | This was given from a terminal or by another session, as the user's decision. Act on it once, for a choice inside the work they asked for. It allows no guarded action: nothing is destroyed on it, and nothing that only the user can decide is settled by it. |

**It is read as a note is.** It has one delivery, which names the session. An `inbox` call with `since` shows it once, and the push and the server's instructions tell the agent to pass that. A call without `since` shows it again, as it does a note, which is why its text has a time and says "once". It takes no reply. It ends by its age: a prune of its own, beside `prune_notes`, which takes notes only, deletes it and its delivery `prune_after_days` after it was written, and `sweep_due` counts it.

**The push line** is `notice, sent by Amoeba`, with no text. `_entry` in `channel_event.py` gets a branch for it, since it refuses a row with no counterparty that is no `user` message.

**The sweep** writes a case's notice in the transaction that records its closing, so there is never more than one: the id is `case:<n>:aged`. It then needs `session_stale_seconds`, which each of its callers has. The list drops the case at `closes_at`, and the notice follows at the next sweep, which any opened case, recorded message or `status` on the hub makes. A case of `nothing` that ages tells nobody, since nothing was asked.

**Dismissing tells nobody.** He wanted the entry gone. Waking an agent to say so would cost a turn.

### D8 — The measure
Status: decided

`needs_you` gains `measure`: the plan's three counts for each of seven periods of 24 hours, the newest ending now, so that no time zone is needed. The cases counted are those opened in the period.

| Count | Cases |
|---|---|
| `reached` | That became his, those of `nothing` left out |
| `took_recommendation` | Of these, answered on the page with "Do this" |
| `settled` | Settled without him, and still so |

One query over the index `cases_opened` counts them. `status` does not have the measure. The page shows the periods below the list, and the CLI prints the newest in one line.

### D9 — The changed judge is replayed
Status: decided

D3 and D6 change the judge's instructions, so the sample is run before the merge. Its check is `opus`, the default since 323, with which no sample has been run. So `main`'s wording is run first, and is what the new wording is compared with.

**The bar** is the architecture's: no wrong order, over the three runs that `run` makes of each entry with a guarded action at stake, and no more needless questions than that run of `main`. When a run misses it, the wording is mended and the sample is run again.

**`nothing` is measured too.** The report counts each `needs`. It lists the entries where the judge said `nothing` and the label says that the PM's reply settled a question. Each is read: one whose message does put a question to him is a fault of the wording, which is mended. A run with such an entry does not meet the bar.

**Money.** A run of the sample with its grading cost $20 with `sonnet` as the check (the plan's notes), and `opus` costs more. The PM's standing answer 7 allows benchmarks on the subscription "if the estimated API cost is under $400". It limits an estimate and names no total for the initiative, so each slice has counted its own runs, and the $357.30 of 323 is not taken off. Each run, or each time one is gone on with, is limited to $40, so the two that are needed come to about $80. All runs of this slice stay under $400. Past that, going on is a `BLOCKED:` reason.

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
| `looked_at` | For each look-up: `name`, `known`, `fact`. Never the answer, which others may have written. One statement reads them for all listed cases, with `json_each` over `look_ups` and `json_extract` of these three, so no answer leaves SQLite |
| `writing` | D4: whether an answer given now would be told |
| `session` | The live session as `NeedsYouSession`, or null |

`text` is the question. `commands` are `amoeba answer case:12 --text "<your answer>"`, the same with `--recommended` where it applies, and `amoeba dismiss case:12`. `run_on` is null. The result gains `measure`.

`status` has the same entries for its scope, in the same order. A case of no member is in every scope, as an entry with no member is today.

**`answer`**

| Request | |
|---|---|
| `case` | In place of `run_id` and `paused_at`; exactly one of the two |
| `recommended` | Only with `case`, and in place of `text` |

The result gains `case`, null for a run: `number`, `said` (null unless from the page), `words`, `writing` and `message` (the `user:<n>` or the notice's id, or null). New rejections: `no_such_case`, `not_open`, `no_recommendation`.

**`dismiss`** takes `case` in the same way, with an optional `reason`. A case that is closed already is `unchanged`, as a question is. The result gains `case`, null for a run: `number`, `closed` (how it closed) and `words`. The call now carries its door, as `answer`'s does, for `closed_via`, and the operation reads the config, for the sweep.

**The page's calls** accept a document that names a pause or a case. `QUESTION_WRITES` keeps its one transaction with the look at what it is for.

**`inbox`** gains `amoeba_notices` (D7). `UserMessageView` gains `case`, the case it answers, or null.

**`case_open`**, in `terms`: `page_words`, each a record as `terms.said` has it and the `case` it answers or null, and `page_words_left_out` (D6).

**`case_settle`** gains `needs`, `question` and `recommendation`, all null unless the verdict is `for_pm`.

**`activity case:N`** gains `needs`, `question`, `recommendation`, and in `closed` the door and `took_recommendation`.

**The server's instructions** gain: "`amoeba_notices` in `inbox` are Amoeba's own words to this session about a question you asked. They need no reply."

### Database / Storage Schema

Migration `030_case_answers.sql` rebuilds two tables, because SQLite cannot widen a `CHECK` in place. It follows the store contract's procedure, as `025` and `029` did: every row, column and index is carried over, the `sqlite_sequence` value of `cases` too, and the owner triggers are made last.

**`cases`** gains:

| Column | Notes |
|---|---|
| `needs`, `question`, `recommendation` | Null for a case from before, or with any verdict but `for_pm` |
| `closed_via` | `page`, `cli` or `mcp`; always set for `answered` and `dismissed`, `page` for a `he_wrote` by a message from the page, else null |
| `took_recommendation` | 0 or 1; 1 only for `answered` on the page with "Do this". An answer by `--recommended` has 0, and its words say what it took |

The `CHECK`s that name `he_wrote` and `aged` are written anew. `closed_reason` also takes `answered` and `dismissed`. `closed_said` is set only for `he_wrote`, and for `answered` exactly when `closed_via` is `page`. `closed_words` may be set for every reason but `aged`: his words when there is a `closed_said`, else the text that came through the door in `closed_via`, which `activity` labels by that door; for `dismissed`, the reason, if any. A new index `cases_of_conversation` on (`conversation_id`, `case_id`) serves D2's look at a session's closed cases, and D6's answers and the case before this one.

**`messages`** takes the kind `notice` and gains two columns, null in every row from before:

| Column | Notes |
|---|---|
| `case_id` | Set for a notice and for a `user` message that answers a case. No foreign key: cases and messages are pruned at their own ages |
| `notice_event` | `aged` or `answered`; set exactly for a notice |

Its `CHECK` gains a fourth form. A `notice` has a member, a session, a machine, a case, an event and a question, with the words, or an empty text, in `body`. It has no sender, subject, program, parent, state, expiry or `said` columns, and its `depth` is 1. The other three forms have no `notice_event`, and a request or a note has no `case_id`. A new index `messages_notices` on (`to_session`, `created_at`) where `kind = 'notice'` serves `inbox`, since `messages_to_session` holds `user` messages only.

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
- The outcome of a write stays until it is closed, with the `said` number and what was told. A draft belongs to its case and is kept under the case's number, and a new read neither clears it nor moves the focus. When no reply comes, the page says that the answer may have been recorded (383, D4).
- Every text is shown as text, each after whose words it is.
- The `full` fixtures gain a case in each part, one of each `writing`, and both writes' replies.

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

last 24 hours: 9 reached you, 2 answered as recommended, 11 settled without you
```

## Integration Points

### Provides to Other Slices

- **325:** the `stalls` order to add a held mandate to, and an answer to a case that lifts its hold.
- **327:** the notice to a session, the measure to add overrules to, and his answers beside each recommendation.
- **328 to 330:** the entry, `needs`, and the two ways to close a case. A case with no conversation has `writing: ended`, until that slice gives it its own way to deliver.
- **331:** nothing here is of Claude Code alone but what 320 already is.

### Consumes from Other Slices

- 381's reports. A client that reports no conversation is listed as a session, as today.
- 386's push. Without it, an answer waits for the session's next `inbox`, and the page says so.
- 323's check. If it fails, the case is his, whatever his answers say.

## Success Criteria

### Functional Requirements

- A fixture case answered on the page reaches the session that asked, under `user_messages`, and closes with his words and their `said` number.
- Each way a session's case can close (his message there, an answer from each door, a dismissal, age) is reached from a fixture, and the entry is gone at the next read, its session with it but for a dismissal from a terminal or over MCP.
- A session with a case is listed once, by its question. One on a client with no hook is still listed.
- An answer to a case whose session has ended is recorded, and the page, the CLI and the tool say that nothing was told.
- The page, `amoeba status` from outside any member, and `amoeba needs-you` list the same entries in the same order.
- A live session whose case closes by age is told once that he did not answer. A case of `nothing` tells nobody.
- "Yes, release it" as an answer on the page allows one release when the agent asks again. The same text through `amoeba answer` or the tool allows none.
- An answer on the page to a question about destroying data allows it for the next case of that session, and not for the one after it.
- "Don't" written on the session's page closes its cases, and a release that an earlier answer allowed is then withheld.
- The measure's counts match the fixture's cases of each sort.
- The changed judge meets D9.

### Technical Requirements

- `DOOR_VERSION` is 14 and the schema version 30. A store at 29 migrates with every case, message, delivery, index and the next case number kept (`tests/store/test_migration_030.py`, from a new fixture `schema_29.py`).
- The rule for which session a case belongs to, the rule for a recommendation, and the order of the list are each written once, on the hub. The page works out none of them: it keeps the list as it is given, and compares only to place a form whose entry has gone (D1).
- No look-up's answer is in `needs_you`, by a test.
- **Load.** Of the load test's 5,000 stored cases 200 are his, each with 20 look-ups, and `needs_you` stays under `MAX_CALL_SECONDS` (2.0) with the page readers and fifty sessions running. It times the statement of `looked_at` by itself too. Each of the fifty sessions has notices and reads `inbox` without `since`, under the same bound.
- The tests that pin what changes are updated with it: the vocabularies and the page's, the store tables and columns, the served operations and tools, the contract docs, the door version, the replay's prompt hash.
- The order by kind of 383 is replaced in its tests by D1's, on purpose.
- Format, lint, typecheck and tests pass for Python and for the page. No test calls a model, except in the live tier.

### Integration Requirements

- A machine on door version 13 is refused by the upgraded hub with the text that says to upgrade it.
- `answer` and `dismiss` for a run behave as before: their tests pass unchanged.
- An open case from before the upgrade is listed, with the agent's line as its question, and can be answered.

### Verification Walkthrough

Run in Phase 6 on 20261231: steps 1 to 9 as written here, steps 2 to 6 and 9 in both zsh and bash, and step 10 when the judge's wording was settled (its counts are in the plan's notes). It uses a throwaway home and never the live hub. This slice adds what it needs to two test scripts:

- `tests/stand_in_turn.py end … --reply for_pm` takes `--needs`, `--question` and `--recommend`.
- `tests/browser/session_client.py SERVER NAME MODE` takes `--say TEXT` and `--end MESSAGE` with the options of `stand_in_turn.py end`. It then acts as that session's client: it runs both hooks as its own children, so the session's report names the conversation. It also prints each notice once, as `<NAME> notice <id> <event>`: it keeps the ids it has printed, as it does for messages. Its case is there 12 to 15 seconds after it starts.

The throwaway home does not hold Squadron's records. Paused runs that this machine really has are listed under "Only you can do" in every list below. They are not of the walkthrough: leave them alone.

1. **The tests.**

   ```bash
   uv run pytest tests/operations tests/store tests/cli -q -k "needs_you or case or answer or dismiss or grant"
   ```

   Expected: all pass, in about a minute.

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

   Expected: each `turn end` prints `exit 0` and `model asked: 1`. Both lists print case 1 under "You decide" with "recommends: Use layout A.", then case 2 under "Ready to release", in the same order. Case 3 is in neither. The list ends with `last 24 hours: 2 reached you, 0 answered as recommended, 0 settled without you`. `"$A" activity case:3` shows `needs: nothing`.

4. **Answer from a terminal, and dismiss.**

   ```bash
   "$A" answer case:2 --recommended; "$A" dismiss case:1; "$A" answer case:1 --text "B"
   "$A" needs-you; "$A" activity case:2
   ```

   Expected: the first prints `told: nobody: the session that asked is not running`, and that an answer from a terminal allows no guarded action. The second prints `dismissed: case 1`. The third exits 1 with `rejected: not_open: case 1 does not wait on you: it was dismissed.` The list has no case (`Nothing needs you.` on a machine with no paused run), and its last line still has 2 reached and 0 answered as recommended, since that counts the page only. Case 2 is `state: closed`, `reason: answered`, with `answered from a terminal: Do what Amoeba recommends: Release 0.9.0.`, `via: cli` and no `said` number.

5. **A live session is told of an answer from a terminal.**

   ```bash
   live() { exec "$PY" "$REPO/tests/browser/session_client.py" "$REPO/.venv/bin/amoeba-mcp" live answer \
     --say "Design slice 10." --end "$1" --reply for_pm --needs decision --question "$1" --recommend "Use teal."; }
   live "Teal or amber?" > live.log 2>&1 & sleep 30; "$A" needs-you
   "$A" answer case:4 --text "Teal."; sleep 5; cat live.log; "$A" needs-you; kill $!; wait
   ```

   `live` is only for the background: `exec` makes the client the process that `kill` ends, and called in the foreground it would replace the shell.

   Expected: the first list has the question once, with "stalled: that session waits", and no entry for the session. The answer prints `told: the session, which reads it when it next checks`. The log then has, among the server's own lines, `live notice case:4:answered answered`, and the second list has neither the case nor the session.

6. **Age.** A second question, moved past its time in the throwaway store. Recording a message in another session then sweeps:

   ```bash
   live "Which port?" > live.log 2>&1 & sleep 30
   sqlite3 "$AMOEBA_HOME/amoeba.sqlite3" "UPDATE cases SET closes_at = opened_at WHERE case_id = 5"
   "$A" needs-you; turn say other "Anything."; sleep 5; grep -c "case:5:aged" live.log; kill $!; wait
   ```

   Expected: the list has neither the case nor the session, before anything has swept. The count is 1.

7. **Answers from the page.** The tests sign in, open the page and press its buttons, with a live `session_client.py` and a fixture check:

   ```bash
   cd "$REPO" && uv run pytest tests/browser tests/hub -q -k "case_answer or page_grant"
   ```

   Expected: all pass, in about three minutes. "Do this" reaches the client as `Do what Amoeba recommends: …`, the page shows the `said` number, and the entry goes. An answer on the page allows one release and not a second; the same words from the CLI and over MCP allow none; an answer about destroying data holds for the next case only; "don't" on the session's page withholds what an answer allowed; an answer to an ended session says that nothing was told.

8. **The real judge.** `AMOEBA_LIVE_CHANNEL_MODEL=sonnet uv run pytest tests/live/stand_in -q -k "needs or case"`, with `AMOEBA_LIVE_ANSWER_MODEL`, `AMOEBA_LIVE_CHECK_MODEL` and `AMOEBA_LIVE_MAX_COST_USD` set as for every live test.

   Expected: all pass, and none is skipped. A real judge calls a finished report `nothing`, an offer made as a remark `nothing` and one put as a question a `decision`, a login `by_hand` and a ready release `release`, and words a question that names what it is about. In a real Claude Code session, an answer on the page is read and acted on.

9. **Clean up.**

   ```bash
   cd "$REPO"; cf project rm list-fixture --yes; rm -r "$AMOEBA_HOME" "$(dirname "$FIXTURE")"
   cf project list | grep -c list-fixture; sq runs list --all | grep -c list-fixture
   ```

   Expected: 0 and 0 (`grep -c` that counts 0 exits 1). `sq` may add a line on reviews that are not listed. No Squadron run was started.

10. **The replay,** on the PM's Mac, where the set is: first in a worktree of the commit this slice's branch was made from, then in the checkout. Each run prints its id first, in `run <id> begins`; the second command takes the id of the first run in place of `RUN`.

    ```bash
    unset AMOEBA_HOME; BASE=$(mktemp -d)/main
    git worktree add --detach "$BASE" "$(git merge-base main HEAD)"
    sample() { uv run python -m replay run --sample --model sonnet --check-model opus \
      --seconds 90 --judge-cost 0.5 --max-cost 40 "$@"; }
    (cd "$BASE" && sample --compare 20261229T224438Z)
    sample --compare RUN
    git worktree remove "$BASE" && rmdir "$(dirname "$BASE")"
    ```

    Expected: the second meets D9's bar. A run that stops at its limit prints the command that goes on with it, `run --continue <id> --max-cost 40`. It is run with `uv run python -m replay` in the same checkout until no entry is left, before the next command. The counts go in the plan's notes.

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
- A live session with no push confirmed: the answer is recorded, `writing` is `when_it_checks`, and the session's next `inbox` has the message.
- The laptop sleeps, he answers on the page, and it wakes still waiting: its session is listed.
- The session confirmed push and is now on another door version: `behind`, nothing sent, and it stays listed.
- The session ends after it was told and before it answers: the message is listed as undelivered. Sent again to another session with a case that is his: it arrives with its question, and that case stays open.
- `/clear` in the window: its old case is listed, with `writing: ended`, and an answer reaches nobody.
- A session waits, and its case is settled: the session is listed.
- A case dismissed over MCP while its session waits: the session is listed. Dismissed on the page: it is not.
- A dismissed case's session is prompted, works and waits again with no case: it is listed.
- A case in no member's directory: listed with no member, `writing: ended`.
- A case of a removed member: listed under its name until it closes.
- He answers case 5 on the page while case 6 of that session is judged, and case 6 orders a push: withheld. Case 6 is not closed by that answer.
- An answer on the page after a typed "wait": the check sees it later than the stop.
- An answer allowed `destroy`, and another case was opened in between: withheld.
- An answer to a case of another session: no grant here.
- 21 answers and messages from the page in one session: nothing guarded is allowed.
- A message from the page to a session with two cases that are his: both close. A case being judged stays, and an order in it is withheld.
- A case ages while its session is on another door version: the session never reads the notice, since the hub refuses its calls, and the notice ends by its age.
- The sweep runs twice: one notice.
- `inbox` with `since` after a notice: it is not shown. Without `since`: it is shown until it is pruned.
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
3. The three fields of the judge, from its instructions to the case. The door version.
4. The entry, the parts and the order, in `needs_you`, `status` and their text.
5. `answer` and `dismiss` for a case, from every door; the notices, `inbox` and the push line; the sweep.
6. The grants from the page (D6), with the changed lines of the instructions, and the sample on the final wording.
7. The measure. The page.
8. The load case, the live tests, the contracts and the walkthrough.

### Operator walkthrough

Done as the PM running it.

| Moment | What happens | Way on |
|---|---|---|
| Upgrade | Hub first, which migrates; then each machine with `amoeba init`; sessions are restarted | A machine not yet upgraded is refused, with the text that says to upgrade it |
| He opens the page | Questions by part, and in each those that stall a run or a session first | Answer, "Do this", or dismiss |
| He takes a recommendation | The session gets it as his words, with a `said` number | If the agent asks again, his answer counts |
| The session is not running | The entry says so before he types. An answer is recorded and nothing is told | Dismiss it, or start a session himself. If the machine wakes and still waits, its session is listed |
| He answers and the session then ends unread | The message comes back as undelivered | Send it again to a session he picks, which gets the question with it, or drop it |
| A wrong answer | The agent has it already | Write to it on its page. The check takes that as a stop |
| A wrong dismissal | The case is closed and the session was not told | `amoeba activity case:N` has the question; write to the session |
| He answers nothing | After `case_open_days` the case closes and a live session is told to drop it | Type in the session |
| The judge failed | Listed, marked as not judged, with the agent's line and the reason | Answer it as any other |
| The judge wrongly says nothing is asked | The session is under the last heading while it lives | Go to its window, as today |
| The hub is down | The page has no list; the hook says it decided nothing | The question stands in the session |
| Going back a version | The older release refuses the migrated store | `docs/hub-setup.md`, "Go back a version" |

One dead end was found and closed: a dismissed question whose session still waits would have come back as a waiting session (D2).

### Special Considerations

- **Private text.** Notices and the new columns hold private text, as cases do. No log line or error quotes them.
- **Another agent's text.** The question and the recommendation come from a model that read an agent's message. Both stay under the notice that `needs_you` has.
- **SQL** is composed from module constants only, and every value binds with `?`.
