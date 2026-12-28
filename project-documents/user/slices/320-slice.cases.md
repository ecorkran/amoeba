---
docType: slice-design
slice: cases
project: amoeba
parent: user/architecture/320-slices.stand-in.md
dependencies: []
interfaces:
- 321
- 322
- 323
- 324
- 325
- 326
- 327
- 328
- 329
- 330
- 331
dateCreated: 20261227
dateUpdated: 20261228
status: complete
turns: 54
promptTokens: 3488143
cachedTokens: 3153710
cacheWriteTokens: 334399
completionTokens: 50349
durationSeconds: 437.1
costUsd: 4.313403
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 4.313403499999999
    completionTokens: 50349
---

# Slice Design: cases

## Overview

Each question the turn-end hook judges becomes a case on the hub: what the agent asked, what was decided, what that rested on, and what became of it. The PM sees cases from every machine in the decisions list and the activity list, on the page and in the CLI.

The hook decides what it decides today. Its instructions do not change. Its model and time limit move from the code to the hub's config, and one hub setting stops every decision.

The slice also moves the types and the file reader that the rest of Amoeba takes from `src/amoeba/answering`, so that 328 can delete that package.

## Value

User value. The PM can see what the hook decided on every machine and why, where today it is in a log file on each. He can switch the deciding off in one place.

It is also what the rest of the initiative stands on. 321 measures cases, and 322 to 331 write to them.

## Technical Scope

Included:

- The move out of `answering` (D1). No behavior changes.
- The table `cases` (migration `027`), its states, and how each ends.
- Three steps, `case_open`, `case_settle` and `case_decline`, and the hook built on them.
- Closing a case when the PM writes in the session that asked, or by age.
- Cases in `decisions` and `activity`, in the CLI, over MCP and on the page, and marking them read.
- Five config keys, and door version 11.
- The request to `ai-project-guide` (Implementation Notes).
- The contracts: `docs/cli-contract.md`, `docs/mcp-server.md`, `docs/store-contract.md`, `docs/config-contract.md`, `docs/hub-setup.md`.

Excluded, each in the slice that has it:

- Replaying cases (321), look-ups (322), the check and the grants (323), overruling and searching (327).
- Answering or dismissing a case, and cases under "Needs you" (324). Until then that list shows the waiting session, as today.
- Any other entry point (328 to 331).

## Dependencies

### Prerequisites

- Built and in use: the steps and the door (262, 263), recorded words (271), session reports (381, 382), the activity list (384), the page's writes (383, 386).
- No new package, in Python or in the page.

### Interfaces Required

- `said_record`: the step that stores what the PM types. It now also closes cases (D5).
- `standing_reaching` and `said_of_session`: the hub's own reads of what the judge is shown.
- `store.message_sweep.sweep`: where ends are recorded and old rows are pruned.
- Claude Code's `--output-format json`. Checked on 2.1.357, 20261227: with the hook's other options it prints one object with `result`, `is_error`, `total_cost_usd` and `duration_ms`. `ask_model` parses that object, takes the cost and the time from it, and gives the text in `result` to `read_verdict`, which does not change. Output that is no such object, or one with `is_error` true, is a failed call.

## Architecture

### Component Structure

| Part | Where | What it does |
|---|---|---|
| Moved types | `store/answer_values.py`, `config/setting_types.py` | D1 |
| Moved reader | `src/amoeba/committed_files/` | D1 |
| Schema | `store/schema/027_cases.sql`, `store/migrations.py` | The table, its indexes, a column on `pm_marker`; `EXPECTED_SCHEMA_VERSION` 27 |
| Vocabulary | `store/case_values.py`; `store/vocabulary.py` for the activity kind and events | `CaseEntryPoint`, `CaseState`, `CaseReason`, `CaseClosedReason`, `BasisKind` |
| Store | `store/cases.py`, `store/case_ends.py`, `store/sql_cases.py` | Insert and read, where every read applies D4; settle, decline, close and sweep |
| Steps | `operations/steps/cases.py`, `operations/steps/models_cases.py`, and the lists in `steps/models.py`, `steps/dispatch.py` and `wire/protocol.py` | The three steps |
| Hook | `cli/stand_in_command.py`, `cli/stand_in_case.py` (new), `cli/stand_in_said.py`, `operations/stand_in.py`, `operations/stand_in_reply.py` (new), `operations/turn_decisions.py` | The flow below |
| Closing | `operations/steps/said.py`, `store/message_sweep.py` | D4, D5 |
| Lists | `operations/case_models.py`, `operations/decisions.py`, `operations/decisions_models.py`, `operations/mark_read.py`, `operations/activity*.py`, `store/decisions.py`, `store/sql_activity_cases.py` (new) | D6, D7 |
| Text | `cli/render/case.py` (new), `simple.py`, `activity.py`, `activity_record.py`, `commands.py`, and `cli/registration_arguments.py` | The CLI's side |
| MCP | `mcp/tools.py` | The descriptions of `decisions`, `mark_read` and `activity` |
| Page | `page/src/activity/`, `page/src/data/` | The kind, the record, and marking read |
| Adoption | `store/adoption.py`, `hub/adoption_load.py` | `cases` is a record table. The load gives its rows the laptop's name on the hub, as for `said_records` |
| Config | `config/user_config.py`, `config/starter_config.yaml` | D8 |
| Old logs | `operations/prune.py` | D9 |

### Data Flow

One end of a turn, in `amoeba stand-in`:

1. It reads the transcript, the closing message and the decisions already given in this turn, as today.
2. **The message hands nothing over,** or the PM has asked this session for nothing: no case and no call. This is so for most turns, and they cost what they cost today.
3. **The agent did nothing since the last decision** and hands something over again: `case_decline` with that decision's case number. The turn ends, and steps 4 to 7 are skipped.
4. Otherwise it asks `cf` which project the directory is and calls `case_open`. The hub stores the case and answers with its number and, when there is something to judge, everything the hub holds that the judge needs: the model, the time limit, the standing answers that reach the member, and the session's recorded words.
5. It builds the prompt as today and runs the model.
6. It calls `case_settle` with the verdict, or with the failure.
7. **Only when the hub answers `settled`** does it print the decision, which now ends with the case's number.
8. It reports the turn's end from what the hub answered, not from the model's verdict: `working` only when the decision was printed. Otherwise the state comes from the closing message, as it does today for a hand-off left to the PM.

Step 4 replaces up to three calls (`list standing`, `list`, `said`) with one, so a judged turn makes two calls to the hub. `gather_standing`, `_reaching`, `_place` and `_session_records` go, and the rule for which standing answers reach a member is again written once, in the store.

### State Management

| State | How it ends |
|---|---|
| `judging` | `case_settle` makes it `settled` or `for_pm`. Past `judge_by` it is `for_pm`, reason `no_reply` |
| `settled` | It stays, unless the agent declines: then `for_pm`, reason `declined`. Deleted at `expires_at` |
| `for_pm` | `closed`: the PM writes in that session (`he_wrote`), or `closes_at` passes (`aged`) |
| `closed` | Final. Deleted at `expires_at` |

`judge_by`, `closes_at` and `expires_at` are fixed on the row by the hub's clock, as `said_records.expires_at` is. All three are set at the opening, `closes_at` as `judge_by` plus `case_open_days`; a case that becomes the PM's by a step gets `closes_at` anew from that moment. So a read needs no config, and a changed setting moves new cases only.

**Why a case is the PM's,** `CaseReason`:

| Reason | When | Marked "not judged" |
|---|---|---|
| `left_to_pm` | The judge left it to him | no |
| `declined` | The agent did not act on the decision | no |
| `model_failed` | The model call failed, ran out of time, or its reply could not be read | yes |
| `no_reply` | The judgement never came back | yes |
| `turn_limit` | This turn was already sent back five times | yes |
| `other_hook` | Claude Code says a hook sent this turn back, and the transcript shows no decision of ours: another hook did, or the entry has a shape this cannot read | yes |
| `member_unknown` | `cf` failed, so which standing answers apply is not known | yes |
| `decisions_stopped` | The hub's setting is off | yes |

Which reasons count as not judged is one constant beside the enum. With the setting off, the reason is `decisions_stopped` whatever `unjudged` says.

## Technical Decisions

### D1 — What leaves `answering`
Status: decided

| What | From | To |
|---|---|---|
| `AnsweredBy`, `DeclineReason`, `REQUEST_DECLINE_REASONS`, `PassageRef`, `AnsweringEvidence`, `GateRefusal` | `values` | `store/answer_values.py` |
| `PassageKind` | `passage_types` | `store/answer_values.py` |
| `STANDING_SOURCE_PREFIX`, `is_standing_source` | `standing_passages` | `store/answer_values.py` |
| `normalized_citations` | `passages` | `store/answer_values.py` |
| `GLOB_WILDCARD` | `values` | `config/setting_types.py` |
| `RulesPath`, `RulesChoice`, `ModelAlias`, `validate_repo_relative_path` | `settings` | `config/setting_types.py` |
| `source_reads`, `import_follow`, `rule_dedup`, `rule_entries`, `rule_imports` | whole modules | `committed_files/` |
| `SourceFile`, `SourcesProblem`, `SourcesProblemKind`, `unreadable`, `PlanRow`, `cut_passages`, `file_pieces`, `fence_after`, `glob_matches`, `match_rules_entry`, `select_plan_files`, `parse_git_date` | `passages` | `committed_files/source_files.py` |
| `rules_choice` | `operations/member_answering.py` | `operations/rules_choice.py` |

Every import changes to the new place and nothing is re-exported. The tests of a moved module move with it, their assertions unchanged.

The rest stays in `answering`: `AnswererSettings`, `Passage`, `PassageSet`, `ProgramSources`, `PmAnswer`, `StandingAnswer`, the assembling, rendering and citation checks, and the pipeline's own modules. With these rows, no moved module imports from `answering`.

**The reader moves too.** The plan speaks of types only. But `operations/rules_gather.py`, which reports each checkout's rules files (385) and is no part of answering a pause, calls `read_committed_sources`. If the reader stayed, the plan's criterion would fail and 328 would break `list rules`. The plan is updated to say this.

**The direction turns round.** `answering` may import `store.answer_values`, `config.setting_types` and `committed_files`, and none of them imports it. `config` may import `store.vocabulary` and, for the check on a model's alias, `upstream.squadron.launch`. `committed_files` may import `store.answer_values`, `config.setting_types` and `upstream`. `tests/test_import_boundaries.py` changes to these rules. Its guard that keeps the steps away from code that reads files now also forbids them `committed_files`.

**The pause path** is a list in that test, the only modules outside the package that may import from it: in `operations/`, `answering_run`, `answering_settle`, `member_answering`, `pause_claim`, `pause_context`, `pause_existing`, `program_sources`, `resume`, `standing_fit`, `standing_sources` and `steps/settle`. The two for standing answers are there because they check the pipeline's own size limit, which ends with the pipeline.

### D2 — The hub gives the judge its settings and its records in one reply
Status: decided

The settings must come from the hub, since one switch there stops every machine. The standing answers and the recorded words are the hub's already. Reading all of them in the transaction that opens the case leaves two outcomes: the case is open and the judge has everything, or nothing was opened and the hook decides nothing.

Today a judge whose standing answers could not be read still decides, with a line in its prompt that says so. That goes: a standing answer it did not see may forbid what it decides.

**During an upgrade** a machine still on the old release does what it does today when the hub is away: its reads are refused, and it judges without the standing answers and writes its day log. This slice cannot change code already installed there. The window ends when that machine is upgraded, so the release does each machine right after the hub.

With no hub configured, the steps run on the machine's own store and config, as every step does.

### D3 — A decision is recorded before it is given
Status: decided

The hook prints a decision only after the hub has answered `settled`. So no agent acts on a decision that is not on record.

- **The hub cannot be reached** at step 3, 4 or 6: the hook prints nothing on stdout, writes one line to stderr and exits 1, which Claude Code shows in the session. The line is `amoeba stand-in: decided nothing: <why>`. At step 3 the case stays settled, and the agent's question stands in the session.
- **The reply comes after `judge_by`:** the case is the PM's by then. The hub answers `late` and the hook gives no decision.
- **The switch was turned off during the judgement:** the hub stores `for_pm`, `decisions_stopped`, without what the judge said, and answers `for_pm`.
- **The hub stored it and its reply was lost:** the case says settled and the agent was not told. The session shows the stderr line and the agent's question. The hook does not try again, because a second attempt does not fit in its time. This is the one case where the record says more than what happened, and in this slice it stays so: the case is listed as settled until it is pruned, and the PM answers the question in the session as he would have. If the agent asks again, that is a second case. From 327 he can overrule the first.

**The time.** The hook makes all three calls with `TICK_TIMES`: one attempt, at most `TICK_BOUND_SECONDS` (13), never repeated. So `case_open` cannot open two cases for one end of a turn. Claude Code stops the hook at 120 seconds (`STAND_IN_TIMEOUT`, unchanged). The model gets the smaller of `judge_turn_seconds` and what is left of the 120 after one more call to the hub and 2 seconds to spare. So a slow `cf` shortens the judgement and never costs the record. `judge_by` is the opening time plus `judge_turn_seconds` plus two call bounds: the opening's reply and the settling's request.

### D4 — A read never shows a stale state
Status: decided

As with requests and messages, every read works out what a case is now: a `judging` case past `judge_by` reads as `for_pm`, and a `for_pm` case past `closes_at` as `closed`. One function in `store/cases.py` does it for every caller.

The sweep records the same and deletes `settled` and `closed` cases past `expires_at`. It runs inside `message_sweep.sweep` and, since that already writes, inside `case_open`. `sweep_due` counts cases too.

What the sweep records carries the time it fell due, not the sweep's: `state_changed_at` is `judge_by` or `closes_at`.

A judgement whose process was killed is therefore listed as not judged at the first read after its limit, whether or not any machine calls.

### D5 — What closes a case in its session
Status: decided

`said_record` closes, in its own transaction, every `for_pm` case of the same conversation, with the words and their number copied in. It runs the sweep of cases first, so one that already reads as aged is closed as `aged` and not by his words. The conversation is Claude Code's session id, which the hook and `record-said` both have. So a message in another session of the same checkout closes nothing.

What he chooses in a question dialog counts as well as what he types. He is at that session and has seen what it says.

**His earlier message must not close a later question.** `record-said` stores a message up to ten seconds after he sent it, and a quick turn can end sooner. So the opening request lists the entries of his that the transcript already held: those shown to the judge, and every one from the last 60 seconds, dialog answers included. An entry on that list does not close the case.

**He may write while the judge works.** When a judgement ends as `for_pm`, the step looks for a record of that conversation written since the opening and not on the list. If there is one, the case is closed at once with the first of them.

`/clear` starts another conversation, so its cases close by age.

### D6 — Decisions are listed with the answers, and marked read beside them
Status: decided

`decisions` gains `cases`: every case that was settled, later declined or not. It starts at the PM's marker, or at `since`, and `program` narrows it, as for the answers. `amoeba decisions` prints them after the answers, and the page has them in "While you were away".

**Their own number and marker.** The marker for answers is an answer's `seq`. A case gets a `decision_no` when it is settled, one above the highest there is or the marker, whichever is more. The case's id would not do: a case opened first can be settled last, and marking read would then hide it. `pm_marker` gains `last_seen_decision`. `mark_read` takes `through`, `cases_through` or both, and at least one.

`activity` with `unread` lists both. `unread_count` counts both, and `cases_read_through` stands beside `read_through`. The page's button sends both numbers in one call.

**Shown, never precedent.** A case's `based_on` quotes the PM's words, and `decisions` shows it, because the plan asks for what each decision rested on. 271's rule (D9) stands: no answering run is given a record of his words, nor a case. `tests/test_import_boundaries.py` keeps `store.cases` out of `pause_context.py` and `standing*.py`, as it keeps `store.said` out. The words that closed a case are in its activity record only.

Rejected: one number for answers and cases. `answers.seq` is a key other records hold, and a case is not an answer to a run.

### D7 — One line when a case opens and one when it closes
Status: decided

`case` is a new activity kind with two events, last in 384's order.

| Event | Time | `text` | `about` | `state`, `detail` |
|---|---|---|---|---|
| `case_opened` | `opened_at` | The judge's text: Amoeba's decision, or why it left it. With none, `detail`: what failed, or null | The agent's line | The state now, and its reason |
| `case_closed` | `state_changed_at`, once `closed` is stored; for an aged case that is its `closes_at` | The PM's words, or null when it aged | The agent's line | `closed`, and how |

A case that goes to the PM has no line of its own: its first line shows that state at every read, with nothing written. `unread` applies to `case_opened` only, and still takes no machine. A machine that only a case names is a known one.

`activity case:12` gives the case in full, since every kind in the list opens by its id (384, D5), and a case left to the PM is in no other list. A line's session is found from the conversation, as for recorded words, with the same expression.

### D8 — Five settings
Status: decided

| Key | Starter | Allowed | Meaning |
|---|---|---|---|
| `judge_model` | `sonnet` | text, not blank | The model the judge runs on, as Claude Code's `--model` takes it. Not a Squadron alias |
| `judge_turn_seconds` | `90` | 10 to 90 | The longest a judgement holds a turn open |
| `stand_in_decides` | `true` | true, false | `false`: no model is called, nothing is sent back, and each hand-off is recorded for the PM |
| `case_open_days` | `7` | 1 to 3650 | Days a case waits for the PM before it closes |
| `case_keep_days` | `180` | 1 to 3650, above `case_open_days` | Days a case is kept, from when it opened |

The first two are today's values. The highest `judge_turn_seconds` is today's 90, which fits: a test holds that 90 + 2 × `TICK_BOUND_SECONDS` + 2 is at most `STAND_IN_TIMEOUT` (118 of 120).

On a joined machine they are read on the hub. `amoeba init`, `amoeba hub init` and `scripts/update_live.py` add missing keys, as they do for the others.

Seven days outlasts a weekend away. 180 days gives 321 and 327 half a year to work with. At 26 cases a day and at most about 35 KB each, that is under 170 MB if every case were at its limit. A closing message is usually one or two KB.

### D9 — The day log stops, and the old files stay for 321
Status: decided

The hook writes no more to `<logs>/stand-in/`. `prune` deletes log files older than `prune_after_days` (30), so the files 321 builds its set from would go one by one while it is being designed. `prune` now removes no file under it: `_removable_log` answers no for that directory. Nothing writes to it any more, so it cannot grow, and 321 removes it once its set is built.

### D10 — The agent is given the case's number
Status: decided

After the text it adds today, the hook adds one sentence: This is case 12; `amoeba activity case:12` shows it. The next end of the turn reads the number from the transcript, where the decisions are already read, and `case_decline` names it. A decision with no number was given before the upgrade: the hook makes no call for it. The newest settled case of the conversation would not do in place of a number: after a lost reply (D3) that is one the agent never saw.

**What counts as declining.** The agent ends its turn with no tool used since the decision, and its message hands something over again. An agent that only acknowledges ("Understood, 0.9.0 is out already") has accepted the decision, and the case stays settled.

A declined case keeps the decision and gains the agent's message, cut to 4,000 characters, as `detail`.

### D11 — The door version is 11
Status: decided

Three new steps, two new events and new result keys: an older client refuses them, and an older hub refuses the steps. The hub is upgraded first, then each machine.

## Implementation Details

### API Contracts

**`case_open`** (writes, needs the config, keeps no result)

| Request field | Value |
|---|---|
| `conversation` | Claude Code's session id |
| `here` | `HereCaller` or `HereNotAProject`, as in `said_record`. Null only with `unjudged: member_unknown`, when `cf` failed |
| `directory` | The hook's working directory |
| `asked` | The line that hands something over, one line of at most 200 characters, as the session's report has it |
| `message`, `message_cut` | The closing message, its first 12,000 characters, which is what the judge is shown |
| `requests` | What the judge is shown of his last messages, oldest first, at most 3: `entry_uuid` (null when the entry has none), `text` (at most 4,000 characters), `cut` |
| `seen_entries` | D5's list of entry ids |
| `unjudged` | `turn_limit`, `other_hook`, `member_unknown`, or null |

The reply has `case` and `terms`. `terms` is null when there is nothing to judge: `unjudged` was given or decisions are stopped, and the case is already `for_pm`. Otherwise it holds `model`, `seconds`, `standing` (number, reach, date, text) and `said` (the session's newest 20 records, as `said --session` gives them).

A directory in no member's checkout gets the standing answers that reach everything, as today, and its case has no member.

**`case_settle`** (writes, needs the config, keeps no result)

| Request field | Value |
|---|---|
| `case`, `conversation` | Both must match an open judgement of the calling machine |
| `verdict` | `settled`, `for_pm` or `failed` |
| `text` | The decision, why it is the PM's, or what failed; at most 4,000 characters |
| `standing`, `said` | The number the judge named and was shown, or null |
| `cost_usd`, `seconds` | From the model's reply; null when it gave none |

It replies with `outcome`: `settled`, `for_pm` or `late`. The hub copies the words of the standing answer and of the record from its own rows, never from the request. A number it holds nothing for by then adds no basis, and the decision stands. The model's name is on the case from the opening.

**`case_decline`** (writes, needs the config, keeps no result): `case`, `conversation` and `message`. It replies `declined`, or `not_settled` when no settled case of that conversation and machine has the number.

As with `said_record`, no request holds a time, and a refused document's error quotes no input.

**Changed results and requests:**

| Where | Change |
|---|---|
| `decisions` | `cases`, `cases_read_through`, `cases_marker` |
| `mark_read` request | `through` and `cases_through`, at least one |
| `mark_read` result | `cases_previous`, `cases_current`; null when not asked for, as `previous` and `current` now are |
| `activity` | The kind `case`, its two events, `cases_read_through`, `cases_marker`, and the view `case` on a record |
| `amoeba mark-read` | `--through SEQ` and `--cases-through NUMBER`, at least one |

**A decided case in `decisions`:** `case`, `decision_no`, `decided_at`, `member`, `programs`, `machine`, `directory`, `asked`, `decision`, `based_on`, `state`, `reason`, `detail`.

**The whole case in `activity`:** those, and `entry_point`, `conversation`, `opened_at`, `not_judged`, `message`, `message_cut`, `model`, `cost_usd`, `seconds`, and `closed`: `reason`, `at`, `said`, `words`. `requests` and `seen_entries` are stored and not shown.

**`based_on`** is a list. Each entry has `kind` (`standing` or `said`), `number`, `given_at`, `text`, and `question` for recorded words. It is empty when the judge named no number: the decision's text then says which rule or request it follows, as its instructions ask. 322 and 323 add kinds.

These texts are shown under the notices `activity` already has: a case shows an agent's words and the PM's.

### Database / Storage Schema

Migration `027_cases.sql`. It only adds.

**`cases`:**

| Columns | Notes |
|---|---|
| `case_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `entry_point` | `turn_end` is the only one here |
| `member_id`, `machine`, `directory`, `conversation_id` | Kept as text, as in `session_reports`: a case outlives its session and machine. `member_id` may be null |
| `asked`, `message`, `message_cut`, `requests`, `seen_entries` | The last two are JSON lists |
| `state`, `reason`, `detail`, `state_changed_at` | A `CHECK` requires a reason for `for_pm`, and none for `judging` and `settled` |
| `opened_at`, `judge_by`, `judged_at`, `closes_at`, `expires_at` | `judge_by` is null for a case that was never judged. A `CHECK` requires it for `judging`, so no judgement is without an end |
| `decision`, `based_on`, `decision_no` | `decision` is the judge's text for either verdict; `decision_no` is set once, when settled |
| `model`, `cost_usd`, `seconds` | |
| `closed_reason`, `closed_said`, `closed_words` | Set only when `closed` |
| `owner_id` | With the usual trigger, made last |

A closed case keeps its `reason`.

| Index | On | For |
|---|---|---|
| `cases_opened` | (`opened_at`, `case_id`) | Activity |
| `cases_closed` | (`state_changed_at`, `case_id`) where `closed` | Activity |
| `cases_decided` | `decision_no`, unique, where not null | `decisions`, unread |
| `cases_decided_at` | `judged_at` where `decision_no` is not null | `decisions --since` |
| `cases_for_pm` | `conversation_id` where `for_pm` | Closing |
| `cases_judging`, `cases_closing` | `judge_by` where `judging`; `closes_at` where `for_pm` | The sweep |
| `cases_expires` | `expires_at` | Pruning |

The queries on these were tried on SQLite 3.50.4 on 20261227, and each used its index.

**`pm_marker`** gains `last_seen_decision INTEGER NOT NULL DEFAULT 0`.

**On the live store.** The hub takes its usual backup before a migration, and `scripts/update_live.py` takes one on a machine with no hub. `docs/hub-setup.md` has the restore. The old release does not open a migrated store, so going back means restoring that backup, and cases recorded since are lost.

### UI Specifications

A decided case, in "While you were away" and in the activity list:

```
14:20 · Amoeba decided · squadron · on macbook · settled
  agent: Want me to run the review?
  Amoeba: Yes. Run the review, fix the real findings and commit.
```

The labels are the speakers every other line of the list has. Any other case's line says "case opened", since "Amoeba decided" is true of a settled one only, and its closing line "case closed".

A case left to the PM has "for you" as its state, with "not judged" and the reason in words when it was not judged. The record page shows the case whole: what was asked, the decision, what it rests on, each quote with its number, what became of it, and the message folded.

- The kind menu gains "Case".
- "Mark N read" counts answers and cases, and sends both numbers.
- Every text is shown as text, each after whose words it is.
- The `full` fixture set gains one case in each state, with a reason of each sort.

`amoeba decisions` prints after the answers:

```
Decided at the end of a turn

case 12   2026-12-27 21:20 UTC   squadron   on macbook   settled
  the agent asked: Want me to run the review?
  Amoeba decided:  Yes. Run the review, fix the real findings and commit.
  rests on:        standing answer #4, given 2026-12-20: "Always review before you commit."

when you have read them:
  amoeba mark-read --through 48 --cases-through 9
```

## Integration Points

### Provides to Other Slices

- **To all of them:** the case, its states, the three steps, and `terms` as the one place a judge's settings and records come from.
- **321:** the message, his requests, the decision, its basis and his closing words, for each new entry of the replay set. The old day logs, kept.
- **322 and 323:** `based_on`, whose kinds they add to. The time and cost of a judgement.
- **324:** `for_pm` cases with their reasons, and the closing it adds two ways to.
- **327:** `decision_no`, `expires_at`, which it moves for an overruled case, and the closing words.
- **328:** `answering` with one known set of importers.

A later slice that adds a state or an entry point widens a `CHECK`, which in SQLite means rebuilding the table, as the store contract allows.

### Consumes from Other Slices

- 271's `record-said` hook. Where it is not installed, nothing the PM types reaches the hub, and cases close by age.
- 386's rule that a page message is his words. A message he writes on the page does not close a case here: 324 answers a case on the page.

## Success Criteria

### Functional Requirements

- From a fixture session, a settled hand-off, one for the PM, a declined one and one the model failed on each become a case in the right state and with the right reason, with the PM's words copied in.
- A judgement whose process is killed is listed as not judged once its limit has passed, with nothing written meanwhile.
- His next message in the session closes its case. One in another session of the same checkout does not.
- With `stand_in_decides: false` on the hub, a joined machine's turn ends with nothing sent back, no model called, and a case for the PM.
- With the hub unreachable, the hook decides nothing, calls no model, and says so on stderr.
- `amoeba decisions`, `amoeba activity`, the two MCP tools and the page list the same cases, each with what it rested on. Marking read clears them.
- A settled or closed case past its `expires_at` is gone after the next sweep, and a case waiting for the PM past its `closes_at` reads as closed.
- A test walks every state and reason and finds an end for each that nobody has to edit a file for.

### Technical Requirements

- `DOOR_VERSION` is 11, and the schema version is 27.
- Outside the package, only D1's list imports from `answering`, by a test on imports. The moved tests pass with only their imports changed.
- The hook writes no day log. `prune` leaves the old ones.
- **Load.** `tests/load` seeds 5,000 cases. In both profiles of `session_load.py`, each of the fifty sessions also opens and settles one every 5 seconds, on a thread of its own as the reports are, and the page readers also read unread activity and the kind `case`. The profiles' bounds on ticks do not change: every tick under `MAX_TICK_SECONDS` (2.0), and a gap under 4.0 in `TICKING` and 7.0 in `REPORTING`. Each case call and each page read stays under `MAX_CALL_SECONDS` (2.0).
- 384's test that each activity source uses its index covers the two new ones.
- The tests that pin what changes are updated with it: the vocabularies, the store tables, the served steps, the door version, the config contract's example, the contract docs, and `tests/test_json_unchanged_269.py`, whose captured files are not edited.
- `tests/store/test_schema_holds_no_mirrored_state.py` and `docs/store-contract.md` list every column of `cases` under `record`, as they do those of `questions`, whose state also changes, and `pm_marker.last_seen_decision` under `marker`.
- The hook's own tests change with it:
  - `tests/cli/test_stand_in_standing.py` is deleted. Which standing answers reach a member, and that none are used when they cannot be read, is tested on `case_open`.
  - `tests/cli/stand_in_support.py`, `test_stand_in_command.py`, `test_stand_in_report.py` and `test_stand_in_report_door.py` replace the patched `gather_standing` with a store, and take `ask_model` with a model and a time limit.
  - `tests/cli/test_stand_in_said.py` reads the case where it read the day log. Its case of unreadable records becomes "decided nothing".
  - `tests/operations/test_turn_decisions.py` gains the case number and says which of the three reasons stops a turn.
  - `tests/live/stand_in/test_stand_in_live.py` passes the starter config's model and limit.
- The live tier has one real Claude Code turn that ends in a case, and removes what it made.
- Format, lint, typecheck and tests pass for Python and for the page.

### Integration Requirements

- `handle-pause`, `answer`, `standing` and `list rules` behave as before: their tests pass unchanged except for imports.
- A store at schema 26 migrates with every row kept.

### Verification Walkthrough

Run in full on 2026-12-28 (UTC); each step gave what it expects. It uses a throwaway home on one computer and never the live hub: with `AMOEBA_HOME` set, `amoeba init` writes its hooks to `claude-settings.json` in that home, and `~/.claude/settings.json` was byte-identical before and after. Steps 1 to 8 call no model: `tests/stand_in_turn.py`, which this slice adds, stands in for a Claude Code session. It keeps one transcript for each session name and has two forms. Both print what the command printed (`stdout: …`, `stderr: …`) and then `exit N`. `end` adds `model asked: N`, how many times the fixture `claude` was run. Without `AMOEBA_HOME` it refuses to run.

- `end SESSION MESSAGE [--reply settled|for_pm|fail|hang] [--standing N] [--worked] [--kill-after SECONDS]` runs `amoeba stand-in` as Claude Code would, with a `claude` on `PATH` that gives that reply in the real envelope. When the hook blocks, it adds the feedback entry Claude Code would write (`hook_feedback` in `tests/transcript_entries.py`), and the next `end` says a hook sent the turn back. `--standing N` makes the reply name that standing answer. `--worked` first adds a tool use to the transcript. `--kill-after SECONDS` kills the hook's process group with `SIGKILL`.
- `say SESSION TEXT` adds a message of the user's and runs `amoeba record-said`'s child for it to its end, about ten seconds.

It keeps the transcripts and the fixture `claude` in `.stand-in-turn/` of the working directory, which step 11 removes with it.

1. **Nothing outside the pause path uses the package.**

   ```bash
   uv run pytest tests/test_import_boundaries.py -q
   ```

   Expected: all pass (58 on 2026-12-28).

2. **Set up.**

   ```bash
   export REPO=$PWD AMOEBA_HOME=$(mktemp -d) FIXTURE=$(mktemp -d)/case-fixture
   uv run amoeba init
   mkdir "$FIXTURE" && cd "$FIXTURE" && git init -q && cf init --lite --name case-fixture
   A="$REPO/.venv/bin/amoeba"; turn() { "$REPO/.venv/bin/python" "$REPO/tests/stand_in_turn.py" "$@"; }
   "$A" add && "$A" standing --text "Always review before you commit."
   turn say one "Design slice 9."
   ```

   Expected: `config.yaml` in the throwaway home has the five new keys with D8's starter values. `add` creates the program and the member `case-fixture`, `standing` prints `given: standing answer #1`, and the last command prints `exit 0` after about ten seconds.

3. **A settled one.** `turn end one "The design is written. Want me to run the review?" --reply settled --standing 1`

   Expected: one `stdout:` line with a `block` decision, whose reason quotes the standing answer and ends "This is case 1; `amoeba activity case:1` shows it.", then `exit 0` and `model asked: 1`. `"$A" decisions` prints, below its two notices:

   ```text
   Decided at the end of a turn

   case 1   2026-12-28 06:54 UTC   case-fixture   on local   settled
     the agent asked: The design is written. Want me to run the review?
     Amoeba decided:  Run the review.
     rests on:        standing answer #1, given 2026-12-28: "Always review before you commit."

   when you have read them:
     amoeba mark-read --cases-through 1
   ```

4. **Declined, and acted on.**

   ```bash
   turn end one "I did not run it. Do you want it?"
   "$A" activity case:1
   turn say three "Design slice 11."
   turn end three "Want me to run the review?" --reply settled
   turn end three "Reviewed. Which name do you prefer?" --worked --reply for_pm
   "$A" activity case:2; "$A" activity case:3
   ```

   Expected: the hook prints nothing for the first: only `exit 0` and `model asked: 0`. Case 1 has `state: for_pm`, `reason: declined`, that message as its `detail`, and still its decision and what it rested on. In `three` the agent worked, so case 2 stays `settled` and its second question is case 3, `for_pm` with `left_to_pm`. Both have `cost usd: 0.000921` and `seconds: 1.587`, read from the saved envelope.

5. **One for the PM, and what closes it.**

   ```bash
   turn say two "Design slice 10."
   turn end two "Blue or green?" --reply for_pm
   turn say one "Never mind the review."
   "$A" activity --kind case
   turn say two "Green."
   "$A" activity --kind case; "$A" activity case:4
   ```

   Expected: after his message in `one`, case 1 has a line `case closed`, `closed (you wrote in that session)`, with those words, and case 4, from `two`, is still `for you (Amoeba left it to you)`. After `Green.`, case 4 is closed with `Green.`, and its record gives the `said` number (5).

6. **The model fails, and a judgement is killed.** Set `judge_turn_seconds: 10` in `$AMOEBA_HOME/config.yaml`.

   ```bash
   turn end two "Which name?" --reply fail
   turn end two "Which port?" --reply hang --kill-after 3
   "$A" activity --kind case; sleep 36; "$A" activity --kind case
   ```

   Expected: the first prints `stderr: amoeba stand-in: the model call exited 1: API Error: overloaded` and `exit 1`, and case 5 is `for you (not judged: the model call failed)`. The second prints `exit -9`, the kill. Case 6 is `being judged` before the wait and, after it, `for you (not judged: no judgement came back)`. `activity case:5` and `case:6` give the reasons `model_failed` and `no_reply`. The 36 seconds are 10 and two call bounds of 13.

7. **Decisions stopped.** Set `stand_in_decides: false`, then `turn end two "Should I continue?" --reply settled`.

   Expected: only `exit 0` and `model asked: 0`, so the fixture `claude` was not run. `"$A" activity case:7` is `for_pm`, `decisions_stopped`, not judged.

8. **Mark read, and the page.** `"$A" decisions` lists cases 1 (closed, with an `agent declined:` line) and 2, and ends with `amoeba mark-read --cases-through 2`. Run it with `"$A"`: it prints `moved: cases marker 0 -> 2`, and `decisions` then prints `no answers and no cases to show (marker at 0, cases marker at 2)`. `$AMOEBA_HOME/logs` has no `stand-in` directory. In `$REPO`, `uv run pytest tests/browser -k case` (3 tests) shows a case under "While you were away", opens its record, and marks it read.

9. **Two machines, and a hub that is down.**

   ```bash
   cd "$REPO" && uv run pytest tests/hub -k case
   ```

   Expected: all pass (13). A case from each fixture machine is on the hub, the hub's switch stops both, and with the hub stopped the hook says that it decided nothing.

10. **A real turn.** `uv run pytest tests/live/stand_in -k case`, with the live tier's four variables set (`AMOEBA_LIVE_ANSWER_MODEL`, `AMOEBA_LIVE_CHECK_MODEL`, `AMOEBA_LIVE_CHANNEL_MODEL`, `AMOEBA_LIVE_MAX_COST_USD`; run with `sonnet` as the channel model). A few cheap model calls, about 20 seconds. Expected: one test passes. In it a Claude Code session that ends on a settled question is sent back, and its case has the model, a cost and a time.

11. **Clean up.**

    ```bash
    cf project rm case-fixture --yes
    rm -r "$AMOEBA_HOME" "$(dirname "$FIXTURE")"
    ```

    Expected: `cf project list` has no `case-fixture`. No Squadron run was started.

### Test Cases

- A turn whose message hands nothing over: no case, and no call to the hub.
- A session the PM asked for nothing: no case, as today.
- An agent acknowledges a decision without using a tool and asks nothing: the case stays settled.
- An agent works after a decision and then asks something else: the first case stays settled, and the second question is a new case.
- The sixth hand-off in a turn after five decisions: a case with `turn_limit`, and no model call.
- The agent does not act on a decision given before the upgrade, which has no case number: no call to the hub, and the turn ends as today.
- `case_decline` cannot reach the hub: one stderr line, exit 1, and the case stays settled.
- The reply to `case_settle` is lost: nothing is printed, the session reports `waiting`, and the case is listed as settled. The agent asks again: a second case.
- The model says settled and the hub answers `late` or `for_pm`: the session reports `waiting`.
- A real envelope recorded from Claude Code: the verdict, cost and time are read from it. One with `is_error` true, or text that is no envelope: `model_failed`.
- His message is recorded after the turn it started has ended: the case stays open.
- A dialog answer from earlier in the turn is recorded late: the case stays open.
- He writes while the judge works, and the verdict is `for_pm`: the case is closed with those words. The verdict is `settled`: it stays settled.
- Two cases for him in one session: his next message closes both.
- `case_settle` twice for one case, or after `judge_by`: the second is `late`, and nothing changes.
- `case_settle` or `case_decline` from another machine or another conversation: `late` or `not_settled`, and nothing changes.
- A number the judge names that it was not shown: no basis is stored for it, and the decision stands, as today.
- The standing answer a case rests on is withdrawn, and the `said` record expires: the case still shows both texts.
- Case 7 is settled after case 8 was marked read: case 7 is unread.
- `cases_through` above the highest number: `beyond_last_record`, and neither marker moves.
- The member is removed: its cases stay listed under its name, and end as any other.
- The machine is removed during a judgement: the case becomes `no_reply`, and later closes by age.
- A laptop with cases joins a hub: they are kept under its new name, and a judgement under way there is `no_reply`.
- A settled and a closed case past `expires_at`: both are gone after the next sweep, and one still for the PM is not.
- He writes in a session whose case is past `closes_at` and not yet swept: it is closed as `aged`, at `closes_at`, without his words.
- An old day log older than `prune_after_days`: still there after `prune`.
- `case_open_days` is lowered: a case already waiting keeps its end.
- `case_keep_days` not above `case_open_days`: the config is refused, and the message names both keys.
- `cf` fails: a case with `member_unknown` and no member, and no model call.
- A directory that is no member's: the judge gets the standing answers that reach everything, and the case has no member.
- A message with markup or terminal control characters: shown as text.
- A client on door version 10 calls the upgraded hub: refused, with the text that says to upgrade the machine.

## Risk Assessment

### Technical Risks

- The move touches about forty modules and as many tests.
- A judged turn now depends on two hub calls. When the hub is away, the PM gets questions he would not have had.

### Mitigation Strategies

- The move is made and committed before anything else. It changes imports only, so the existing tests are its check.
- The second is chosen (D2): a decision that nobody can see, or that missed a standing answer, is worse than a question. The hook says why it decided nothing, so an outage is noticed.

## Implementation Notes

### Development Approach

Suggested order, each step leaving everything working:

1. File the request below with `gh issue create -R ecorkran/ai-project-guide`, as the two to Squadron were filed. The repo is public, and the text holds nothing private. Record the issue's URL under the task.
2. The move (D1): types, then the reader, then the boundary test.
3. The vocabulary, migration `027`, the store functions, reads that apply D4, and the sweep. The config keys.
4. The three steps and the door version, with `said_record` closing cases.
5. The hook on the steps, its day log removed, and `prune`'s exception.
6. `decisions`, `mark_read` and `activity`, with their text.
7. The page.
8. The load case, the live case, the contracts and the walkthrough.

**The request** to `ai-project-guide`:

> Subject: Let a mandate from the user cover the next phase
>
> The rule "What an Instruction Covers" says the next phase is not asked for unless a pipeline the Project Manager started covers it. Amoeba is adding a second exception, a mandate: the Project Manager names one initiative and says to carry on with it, in what order, and where to stop. Please say in that rule that a mandate of theirs, quoted with its `said` number, covers the next step of that initiative up to the stops it names. It covers no release and no other initiative. Amoeba begins to give such steps in its slice 325.

It waits on no reply. The architecture says what holds until the rule changes.

### Special Considerations

- **Private text.** Cases hold the PM's words and text from private repos. They are in the store only: no log line, error or calls-log entry holds a case's texts. The refused-document rule of `said_record` applies to all three steps.
- **Another agent's text.** A case's message, `asked` line and `detail` were written by an agent. Every place that shows them has the notice, and nothing in this slice acts on them.
- **SQL** is composed from module constants only, and every value binds with `?`.
- **Releasing.** Hub first, then each machine at once (D2), with `amoeba init`. Sessions are restarted, because an `amoeba-mcp` on door version 10 is refused.
