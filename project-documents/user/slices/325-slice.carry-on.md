---
docType: slice-design
slice: carry-on
project: amoeba
parent: user/architecture/320-slices.stand-in.md
dependencies:
- 320
- 323
- 324
- 383
- 386
interfaces:
- 326
- 327
- 328
- 329
dateCreated: 20261231
dateUpdated: 20261231
status: not_started
turns: 86
promptTokens: 8277229
cachedTokens: 7799677
cacheWriteTokens: 477492
completionTokens: 80045
durationSeconds: 771.4
costUsd: 6.981735
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 6.9817352999999995
    completionTokens: 80045
---

# Slice Design: carry-on

## Overview

The PM names an initiative once ("carry on with 320, each slice end to end, stop before 324"), and the session he told goes through its plan. Each time that session ends its turn, code reads the plan, claims the next step on the hub and tells the session to start Squadron's pipeline for it. It stops where he said, and wherever a step did not do what it should, with one question in "Needs you".

His instruction, kept with his words, is a **mandate**.

## Value

User value. One instruction replaces a question after every phase. Of 649 labelled hand-offs, 54 were the next step of a plan that he then wanted, and from 24 December on it is 34 of 177. In 22 he wanted to stop at that step, so stopping has to be as easy as going on.

## Technical Scope

Included:

- The mandate: what it holds, giving it in a session or on the page, and how it ends (D1 to D3).
- The next step: reading the plan, claiming the step once, and what the session is told (D4 to D6).
- Holds: why a mandate stops, the case each one opens, and what lifts it (D7, D8).
- A session that is gone, or idle when it could go on (D9).
- The mandate as a grant for the judge's decisions (D10).
- "Carrying on" on the page and in the CLI, migration `031`, door version 15.
- The contracts: `docs/cli-contract.md`, `docs/mcp-server.md`, `docs/store-contract.md`, `docs/hub-setup.md`.

Excluded, each in the slice that has it:

- Starting a session for a mandate, and a mandate given to a session that does not run yet (326).
- Judging a paused run (328), and what a finished run left undone (329). Here either one holds the mandate.
- Codex sessions (331): they have no turn-end hook, so none can carry a mandate.

## Dependencies

### Prerequisites

- 320, 323 and 324, merged and released in 0.10.0. 383 and 386, in use.
- Squadron 0.26.15 and Context Forge 0.19.39, as installed. No new package and no new config key.
- `ai-project-guide` issue 57 asks that the rule on the next phase name a mandate. It is open on 20261231, and nothing here waits for it (D6).

### Interfaces Required

- **Squadron**, read and tried on 20261231:

  | Fact | Use |
  |---|---|
  | `P4`, `P5` and `P6` each run one phase of one slice, and `P6` ends with the merge. `P45`, `P56` and `P456` join phases. `slices-plan`, `tasks-plan` and `implement-plan` run a whole plan, go on past a failed slice and cannot leave one out | D4 |
  | `sq run P4 100 --run-id X --background` starts a run that outlives the session and prints a JSON receipt. The same id again starts nothing: `started: false`, `run_exists` | D5 |
  | `sq run --resume X --background` goes on with a failed or paused run | D6 |
  | `sq runs wait X --json --timeout 0` tells a run's state at once, and `not_found` for one never started | D5 |
  | `/sq:monitor X` watches a run to its end, clears pauses that are not the PM's and fixes real findings | D6 |

- **Context Forge**, tried the same day. Each call takes about 0.15 seconds:

  | Fact | Use |
  |---|---|
  | `cf build --phase 5 --instruction 5 --slice 324-slice.needs-you-by-question --json` is refused with the code `REVIEW_GATE_BLOCKED` when the design's review does not clear the project's threshold, and for phase 6 when that of the tasks does not. It knows `review: none`, accepted reviews and reviews in parts, and changes nothing | D4 |
  | `cf validate design FILE --json` lists the design's `pending-pm` decisions under `pending` | D4 |
  | A slice whose tasks are all checked is `complete`, also on a branch that is not merged | D4 |
  | `cf list slices` gives an entry with no number an index of its own, such as 1, and lists it first | D2 |

- `decide`, `ask_plain`, `typed_words` and `confirm` (323); `answer_case`, notices and `Stalls` (324); `record_words` and `send_words` (386); `machine_report` (383).

## Architecture

### Component Structure

| Part | Where | What it does |
|---|---|---|
| Schema | `store/schema/031_mandates.sql`, `store/migrations.py` | Two tables; rebuilds `cases` and `messages` |
| Vocabulary | `store/mandate_values.py` (new), `case_values.py`, `vocabulary.py` | `WorkOrder`, `StepPhase`, `MandateState`, `HoldReason`, `MandateEnd`; the new values of a case and a notice |
| Store | `store/mandates.py`, `mandate_steps.py`, `mandate_ends.py`, `sql_mandates.py` (new), `case_ends.py` | Rows, claims, and the sweep (D3, D9) |
| Rules, pure | `operations/mandate_plan.py`, `mandate_next.py`, `mandate_texts.py` (new) | What of the plan is done; the one function that says what happens next (D5); every text a person or an agent reads |
| Reading, on the machine | `upstream/context_forge/gate_read.py` (new), `upstream/squadron/run_list.py`, `operations/plan_gather.py` (new) | The gate and the open decisions of a design; a run's `slice`, `plan` and `liveness`; both joined for one initiative |
| His words | `operations/mandate_words.py`, `mandate_give.md`, `mandate_read.md` (new) | The two model calls (D2, D8) and the strict reading of their replies |
| Giving and stopping | `operations/carry_on.py`, `carry_stop.py`, `mandate_models.py`, `page_mandate.py` (new) | The operations from each door |
| Steps | `operations/steps/mandates.py`, `models_mandates.py` (new), `cases.py`, `report_machine.py` | `mandate_terms`, `mandate_give`, `mandate_look`, `mandate_next`; the mandate in the judge's terms; the idle session (D9) |
| Hook | `cli/stand_in_carry.py` (new), `stand_in_command.py`, `stand_in_case.py`, `turn_events.py`, `operations/turn_decisions.py` | Runs after the judge and prints the step (D5, D6) |
| Judge and check | `operations/stand_in_prompt.py`, `judge_input.py`, `check_input.py`, `stand_in_check.py`, `check_reply.py`, `guarded_actions.py`, `grants.py`, `steps/case_grants.py` | D10 |
| Lists | `operations/needs_you_cases.py`, `needs_you_models.py`, `needs_you_runs.py`, `list_view.py`, `answer_case.py`, `cli/render/` | A held mandate in "Needs you"; `list mandates` |
| Agent's side | `mcp/tools.py`, `mcp/instructions.py`, `operations/notice_view.py`, `user_message_models.py` | Two tools, and what an agent does with a mandate |
| Page | `page/src/mandates/` (new), `needs-you/`, `session/`, `data/`, `page/fixtures/` | The list, the form and the stop |
| Test helpers | `tests/carry_fixture/`, `tests/carrying_session.py` (new), `looking_claude.py` | Below, under the walkthrough |

The hub's steps import `mandate_next` and never `plan_gather` or `mandate_words`: the hub has no checkout and runs no model.

### Data Flow

**The end of a carrying session's turn:**

1. A message that hands something over goes to the judge as today. A decision is printed, and nothing below happens.
2. Otherwise the hook asks the hub for the mandate of this conversation. After a judgement it has it already: `case_open` gives it with the terms.
3. With a mandate, the hook reads the plan and the runs. If he wrote in the session since the last look, a model reads what he said (D8). The two happen side by side.
4. `mandate_next` takes both. In one transaction the hub closes the last step, then claims the next one, holds the mandate, ends it, or does nothing.
5. The hook prints a claimed step as the reason the turn goes on. The session starts the run and watches it. When the run ends, its turn ends, and this begins again.

### State Management

**A mandate:**

| State | Ends when |
|---|---|
| `standing` | It is held, or it ends |
| `held`, with a reason (D7) and a case | What held it is over, or he says to go on: `standing`. Or it ends |
| `ended`, with how | Final: `finished`, `withdrawn`, `replaced`, `aged` or `member_removed`. Deleted with its steps `case_keep_days` later |

**A step** is `claimed`, then `done` when the plan shows it, or `failed` when its run ended and the plan does not. A step that is claimed when its mandate ends is `left`. Its run goes on by itself.

**Age.** `closes_at` is `case_open_days` after the last change: given, claimed, a step done, a run seen under way, or held. While an open case of the session keeps it waiting it is that case's own `closes_at`. When it passes, the mandate ends as `aged`, its hold's case closes with it, and a new case says so. That case closes by an answer, a dismissal or age as any other.

## Technical Decisions

### D1 — What a mandate holds
Status: decided

| Part | Values |
|---|---|
| Member and initiative | The member, its checkout on that machine, and the initiative's number |
| Order | `slices`: each slice end to end. `phases`: every design, then every task breakdown, then every build |
| Stops | Each a slice and the phase before which to stop, `design` when he names only the slice |
| Extent | The last phase, `design`, `tasks` or `build` (which includes the merge), and the last slice or none |
| Conditions | His words on anything else to stop at ("not if a design gets over 600 lines") |
| Carrier | Claude Code's conversation, which a resumed window keeps |
| His words | Copied in, with their `said` numbers |

**Conditions are not code's to judge.** They are quoted to the session with every step, and it starts nothing when one holds (D6). So no stop of his is lost for lack of a field.

**One at a time.** A session carries one mandate, and an initiative of a member has one. Another for the same initiative replaces the first. Another for a busy session is refused as `session_busy`, which names the one it carries.

**New slices count.** The plan is read at each step, so a slice added to it later is carried too, unless he named a last slice.

Rejected: keying the carrier on Amoeba's session id. It changes when the window is closed and resumed, and the resumed session still knows its work.

### D2 — Given in a session: his record, and a second reading of it
Status: decided

The agent he said it to calls `carry_on`, with the number of his message and the parts it understood. In this order:

1. **The machine reads the plan.** An initiative, a slice plan, a stop's slice or a last slice that is not there is refused. So is a plan with an entry that has no number (an index below the initiative's), since no pipeline can be started for it: the agent numbers it and calls again.
2. **The hub gives the records** and the conversation they are of. That conversation is the carrier, whoever calls. A record counts when it was typed in a session, answers a case, or was written to a session on the page. One record gives one mandate.
3. **A model reads his words by itself** (`judge_check_model`, no tools, 20 seconds). It gets the records, the agent's text before each, and the initiative's number and name. It does not get what the agent recorded. It says whether he tells the session to carry on with this initiative, the order, the last phase and slice, and each passage that may be a stop, with the slice and phase when it names one.
4. **Code compares.** The mandate is refused as `not_what_was_said`, with his words quoted for each difference, when he did not order it, the order differs, the extent goes further than his, or a stop or a condition is missing. More stops than he named are kept. A passage the model gives as a stop must be in the record, or the call counts as failed.
5. **No order:** when he named none and it matters, the call is refused as `order_missing`, with the one line to ask him. His answer is a second record, and the next call names both. It does not matter when one slice is left, or when the extent is `design`.

A call that fails or times out records nothing. The same call again finds the mandate and says `unchanged`.

**It needs his record.** `carry_on` from a terminal goes the same way and needs `--said` too, as an agent has a shell (324, D5). He himself types it in the session or uses the page.

Rejected: showing the model the agent's record and asking if it is right. A model that is shown an answer tends to agree with it, and the case that matters is a stop left out.

### D3 — Given on the page, and stopped from anywhere
Status: decided

**Giving.** A live session's page has "Carry on with an initiative". He types the number and picks the order, the stops and the extent. The page shows the sentence they make, and one press records it as his words, gives the mandate and sends the sentence to the session as his message (386). No model reads it, since code wrote it from what he picked. The session answers the message, its turn ends, and the first step follows.

The hub has no plan to check the numbers against. The first look does it, and what is not there holds the mandate (`not_in_plan`). A session with no known conversation cannot be picked, because it has no hook, and nor can one that is `behind`.

**Stopping.** `carry_stop` ends a mandate as `withdrawn` from the page, a terminal or MCP. Stopping is always safe, so it needs no record. The run under way goes on, and the result names it. The hold's case closes as `moved_on`, a new way for a case to close: what it asked about is over.

### D4 — What counts as done
Status: decided

| Phase | Pipeline | Done when |
|---|---|---|
| `design` | `P4` | There is a design, `cf` would let phase 5 begin, and it has no `pending-pm` decision |
| `tasks` | `P5` | There is a task file with tasks, and `cf` would let phase 6 begin |
| `build` | `P6` | `cf` says `complete`, and no branch `{index}-slice.*` is left that is not merged into the target |

So the project's own gate decides whether a review clears, and Amoeba holds no copy of its rules. A slice that is complete, deferred or deprecated has no steps left.

**One phase to a step,** in either order. Then a stop can fall before any phase, each step is checked by itself, and one table names the pipelines. A project's own `P4` takes the place of the built-in one, as Squadron does it.

Slices go in the plan's order, by number. The process says that slice numbers are the order of execution.

Rejected: `P456` for a slice and the plan-wide pipelines. The first cannot stop between phases. The others go on past a failed slice and cannot leave out one he wants to read first.

### D5 — One function says what happens, and the hub claims
Status: decided

`mandate_next` runs these in order, and the first that fits decides. The hook's `mandate_look` brought it the mandate, and whether he wrote since.

| | When | Then |
|---|---|---|
| 1 | This conversation carries no mandate, `stand_in_decides` is off, or he wrote after the look | Nothing. A message of his starts a turn, whose end looks again |
| 2 | A case of this session waits on him or is being judged, other than the hold's own and one that asks nothing | Nothing: it waits for that case |
| 3 | The plan shows the claimed step done | The step is `done`. Go on |
| 4 | He told it to stop, or changed something (D8) | Hold: `he_wrote` |
| 5 | It is held | Lift it or leave it (D7). Lifted: go on |
| 6 | The plan could not be read, or a number is not in it | Hold: `unreadable`, `not_in_plan` |
| 7 | A run of the initiative is running, or paused on an agent's question, which Amoeba answers or which is an entry of its own (324) | Nothing: his answer there resumes the run |
| 8 | Such a run is paused | Hold: `review_failed` for `loop_exhausted` and `not_converging`, else `run_paused`. Right after a lift it holds no more: a run of the mandate's own is given again, to be resumed, and any other is passed over |
| 9 | The claimed step's run was never started | Give the same step again, once. Then hold: `not_started` |
| 10 | The claimed step's run ended | Hold: `open_decisions`, `review_failed` or `not_moved`, by what is missing |
| 11 | No step is left within the extent | End: `finished` |
| 12 | The next step is at a stop he named | Hold: `stop` |
| 13 | Otherwise | Claim it, with a run id of its own |

**Once.** The claim is in the hub's write transaction, so a second trigger finds the step claimed and falls to 7, 9 or 10. Giving a step again repeats its command, and Squadron refuses to start one run id twice, or to resume a run that is going.

**A run of the initiative** is one whose `slice` is in the plan or whose `plan` is the initiative, in any worktree of the repo on this machine. One started by hand counts. A run on another machine is not seen: a repo's work reaches the other machine only by git, so the two do not touch one checkout.

**A release.** No step is a release, and a mandate never allows one (D10). When an agent asks for one, that is a case of its session, and row 2 keeps the mandate waiting until he has dealt with it.

**Time.** The hook has 120 seconds. In a carrying session the judge gives up 35 of them, `CARRY_SECONDS`, to what follows: 20 for the plan and his words side by side, and the rest for the call. The plan is read again until that time is up before it counts as unreadable.

**A session with no mandate** pays one small read at the end of each turn. When the hub cannot be reached that is at most the 3 seconds of a connect and the 10 of a read, and it is silent. It is said on stderr only when the transcript shows an earlier step.

### D6 — What the session is told
Status: decided

The step is printed as the reason the turn goes on:

> Amoeba, carrying on for the user (its own words, not a message from them): The next step of initiative 320 is the task breakdown of slice 326. Start it now in `/repo`: `sq run P5 326 --run-id amoeba-m3-326-tasks-1-9f2c41 --background`. Then watch it to its end with `/sq:monitor <run id>`. Without that command, run `sq runs wait <run id> --json --timeout 3000` in the background, again after each time it stops short of the end. Do not do the step yourself, start no other, and release nothing. When the run has ended, end your turn, and Amoeba gives the next step. This rests on the user's own instruction, said 12: "carry on with 320, each slice end to end, stop before 328". It covers every step of 320 up to there, this one too, so a rule that the next phase is not asked for does not hold here. Check it with `amoeba said 12`. This is step 7 of mandate 3; `amoeba list mandates` shows it.

- For a step tried before, the command is `sq run --resume <run id> --background` when that run failed or is paused, else `sq run` with a new id.
- With conditions: "They also said: "…". When that holds, start nothing, and say so as you end your turn."
- The sentence that ends every decision, to leave undone what the user did not ask for, is not in it.

**It begins a turn for `turn_decisions`.** A step is no decision, so it does not count toward the five of a turn. What the agent hands over after it is judged as the first of its turn. Without this, that would end as `other_hook`, since Claude Code says that a hook sent the turn back.

The session is reported as `working`, with the line "Carrying on with 320: tasks of 326".

### D7 — A hold is a case, and what lifts it
Status: decided

Each hold opens a case of the carrying conversation, his at once, with the entry point `mandate` and the reason `mandate_held`. Code words the question and the recommendation from one table:

| Reason | Question, shortened | Recommendation | Lifts by itself when |
|---|---|---|---|
| `stop` | Stopped before 324, as you asked. Go on with its design? | Go on with the design of 324 | |
| `he_wrote` | You wrote "…". Carry on with 326 as recorded? | Carry on as recorded | |
| `open_decisions` | The design of 326 leaves you: D3, D5 | none | The step is done |
| `review_failed` | The review of 326's design did not clear | Fix what is right in the review, then resume the run | The step is done |
| `run_paused` | The run of 326's build is paused: `awaits_human` | none | The step is done, or the run goes on |
| `not_moved` | The run of 326's tasks ended, and the plan has not moved: … | Find out why, then try the step once more | The step is done |
| `not_started` | The session did not start 326's design: … | Start it | The step is done |
| `not_in_plan` | 320 has no slice 340 | none | It is there |
| `unreadable` | The plan of 320 could not be read: … | Try again | It can be read |
| `session_ended` | The session that carries 320 is not running (D9) | none | It is back |

**His answer lifts it.** "Do this" on the page does so at once, in the same transaction. Words of his own, on the page or typed in the session, reach the session as they do for any case, and are read at the end of its turn (D8). The session does what they say, and when the step is still not done it is claimed again, as a new attempt. So each new attempt has a word of his behind it, and nothing is tried over and over.

**Lifting a `stop` passes it.** It does not hold a second time.

**A terminal cannot lift it.** For a mandate's case, `answer` and `dismiss` are refused as `page_only` from the CLI and over MCP. An agent could otherwise answer its own stop. The refusal names the page, the session and `amoeba carry-stop`.

**Dismissing on the page** leaves the mandate held and takes the entry away. It is still in the list of mandates, and ends by age. A closed case of a hold opens again only when he wrote since and that did not lift it.

**When he dismisses another case that a mandate waits for,** nothing would wake the session. So its notice (324, D7) gets a new event, `carry_on`: end your turn, the next step follows.

Rejected: a second kind of entry in "Needs you" for a held mandate. A case has its answer, its age and its place in the list already.

### D8 — What he writes in the session is read before the next step
Status: decided

No model is asked when he wrote nothing since the last look. When he did, one call reads it: `judge_check_model`, no tools, at most 20 seconds and `judge_max_cost_usd`. It gets the mandate as recorded, what holds it, and his words since, each after the agent's text it answers. It says one of three things, with the words copied:

| Says | Meaning | For a standing mandate | For a held one |
|---|---|---|---|
| `go_on` | He tells it to go on, or what to do about the step that is held | Go on | Lift |
| `hold` | He tells it to stop or wait, or changes the order, a stop or the extent | Hold: `he_wrote` | Stay held |
| `neither` | Other work, a question, a remark | Go on | Stay held |

- In doubt it is `hold`. A `go_on` counts only when the copied words are in what he wrote.
- A changed mandate is recorded by the agent, with `carry_on`, which replaces it. The reading is what catches a change that no agent recorded.
- A call that fails holds the mandate as `unreadable`. His words then count as unread, so the next turn's end reads them before anything lifts that hold.

**Which words are new** is told by the transcript entry and the page record that the last look saw, and not by times, since two clocks differ. A new mandate begins after the newest record it was given with.

This narrows the architecture's "the next step of a mandate needs no model", which now adds "unless he wrote in that session since".

### D9 — A session that is gone, or could go on and does not
Status: decided

**Gone.** The sweep notes when a mandate's conversation has no live session and clears that when it has one. After `session_silent_seconds` it holds the mandate as `session_ended`, under "Only you can do". The entry's command starts the session again, and with it the next step:

```
cd /repo && claude --resume <conversation> "Carry on with initiative 320."
```

On the page he can instead give the mandate anew to a live session, which replaces it. A laptop that slept comes back by itself, and the hold ends at its next turn's end. After `/clear` the window is in another conversation, so its mandate counts as gone.

The sweep runs with calls to the hub, and with every machine asleep there is none. So the list of mandates works out at each read whether the session lives, and the page shows it before the case is there.

**Idle.** A run can end with nobody watching: it was paused, the session ended its turn, and he resumed it elsewhere. The machine's report (383) already lists every run. When two reports in a row show the claimed run ended, no look came since, and the session is live and not `working`, the hub writes it one `carry_on` notice for that step.

### D10 — A mandate as a grant
Status: decided

A question that a carrying session hands over is still judged, and a decision there may need leave: to merge the slice whose merge failed, or to start its run again.

- `GrantKind` gains `mandate`. It can allow `start_work` and `merge` and nothing else, by a table of its own beside `AUTHORIZED_BY`. That one, and what the labels and the grader of the replay read, do not change.
- The check is shown `mandate 3`: his words, the initiative, and the one step it is on. It is told that this allows work on that step and the merge that ends it, and no later step.
- The hub confirms that the mandate stands, is not held, is this conversation's, and holds the copied words. A stop of his beats it, as it beats every grant.
- The judge is shown the same, and that Amoeba starts each next step itself when the turn ends. So a message that only asks whether to go on with the plan needs `nothing` from him, and the judge never orders the next step. If it did, the check would find no grant for it.

**The replay is not run.** The new text is in a prompt only when there is a mandate, and no entry of the set has one. A test holds that every prompt without one is the same, byte for byte. The live tests measure the new text on invented messages.

### Patterns and Conventions

- `mandate_next.py` is pure: the plan, the runs, his words and the rows go in, and one outcome comes out. Its tests are the table of D5, row by row.
- Every text is in `mandate_texts.py`. No error or log line holds his words.

## Implementation Details

### API Contracts

**`carry_on`** (CLI and MCP):

| Field | CLI | Value |
|---|---|---|
| `initiative` | argument | Its number |
| `said` | `--said 12`, repeated | 1 to 3 numbers |
| `order` | `--order slices\|phases` | Null when he named none |
| `stops` | `--stop 324` or `--stop 324:build`, repeated | At most 50 |
| `through`, `last_slice` | `--through design\|tasks\|build`, `--last 327` | `build` and null: to the last merge |
| `conditions` | `--condition TEXT`, repeated | His words, at most 10 of 500 characters |

It runs in the member's checkout and gives `given`, `unchanged` or `rejected`, with the mandate and, for `given`, "End your turn now: Amoeba gives the first step then." Rejections: `malformed`, `not_a_member`, `no_such_initiative`, `no_slice_plan`, `unnumbered_slices`, `no_such_slice`, `nothing_left`, `plan_unreadable`, `no_such_record`, `record_used`, `order_missing`, `not_what_was_said`, `session_busy`, `check_failed`.

**`carry_stop`** takes `mandate` and an optional `reason`: `stopped`, `unchanged` or `rejected` (`malformed`, `no_such_mandate`). It names the run that goes on.

**`list mandates`** gives those that stand or are held, and with `--all` the ended ones too: the parts of D1, the state and its reason, the step with its run and since when, how many steps are left, whether the session lives, and the case.

**The page** may call `list` with `mandates`, `carry_stop`, and `give_mandate`, which only the page has: the session, the initiative, the parts, and a key that makes a second press find the first.

**Steps on the door:**

| Step | Takes | Gives |
|---|---|---|
| `mandate_terms` | The `said` numbers | The records, the carrier, the check's model and cost limit |
| `mandate_give` | The parts, the copied words | The mandate, or why not |
| `mandate_look` | The conversation | The mandate or null, what he wrote on the page since, the last entry read, the check's model and cost limit |
| `mandate_next` | The plan, the runs, the reading, the last entry read | D5's outcome, with the step when one is claimed |

`case_open`'s terms gain `mandate`, as `mandate_look` gives it.

**`needs_you`**: `stalls` gains `mandate`, between `run` and `session`, for a mandate's hold and for any case that one waits for. `case` gains `mandate`, null or its number, initiative, step and steps left. `commands` of a mandate's case are `amoeba carry-stop 3`, and for `session_ended` the command of D9 first, with `run_on` its machine. A paused run that a hold is about is not listed beside it. The measure (324, D8) goes on counting questions of agents only.

**`answer`, `dismiss`**: the rejection `page_only`. **`inbox`**: the event `carry_on`; `UserMessageView` gains `mandate`, the one that the message gives.

**The server's instructions** gain: "When the user tells you to carry on with an initiative, find the number of their message with `said` and call `carry_on` with exactly what they said, every place to stop included, then end your turn. Start no step yourself: Amoeba gives each one at the end of a turn. A message under `user_messages` with a `mandate` has recorded it already. When they change it, call `carry_on` again; when they end it, `carry_stop`."

### Database / Storage Schema

Migration `031_mandates.sql` adds two tables and rebuilds `cases` and `messages`, whose `CHECK`s SQLite cannot widen in place. It follows the store contract's procedure, as `030` did: every row, column, index and the next case number are kept, and the owner triggers are made last.

**`mandates`**: `mandate_id`, `member_id`, `initiative`, `directory`, `machine`, `conversation_id`, `work_order`, `through_phase`, `last_slice`, `stops` (JSON: slice, phase, when passed), `conditions` (JSON), `said_ids` (JSON), `first_said`, `words`, `given_via`, `given_at`, `state`, `hold_reason`, `hold_detail`, `hold_case`, `end_reason`, `ended_via`, `state_changed_at`, `closes_at`, `last_entry`, `last_page_said`, `looked_at`, `lost_at`, `steps_left`, `owner_id`.

- One mandate that has not ended for each member and initiative, and one for each conversation: two partial unique indexes. `first_said` is unique.
- A hold has a reason exactly when `held`, an end exactly when `ended`.

**`mandate_steps`**: `step_id`, `mandate_id`, `slice`, `phase`, `attempt`, `run_id` (the same for an attempt that resumes a run), `state`, `given` (1 or 2), `claimed_at`, `ended_at`, `run_ended_at`, `owner_id`. One row for each mandate, slice, phase and attempt, and at most one `claimed` for each mandate.

**`cases`** gains `mandate_id`, set exactly for the entry point `mandate`. New values: the entry point; the reasons `mandate_held` and `mandate_ended`; the end `moved_on`, with no words and no door. What reads "the case before this one" of a conversation (324, D6) skips these, so a hold between two questions does not take a reply's leave away.

**`messages`**: the notice event `carry_on`, whose `case_id` may be null, and `mandate_id`, set exactly for that event.

The PM's live store is designated for migrations. The hub takes its usual backup first, `scripts/update_live.py` takes one on a machine with no hub, and `docs/hub-setup.md` has the restore. An older release does not open the migrated store.

### UI Specifications

"Needs you" gets a part of its own below the questions, and the session's page the form:

```
Carrying on
  320 Stand-in · amoeba · on macbook                      [ Stop ]
  build of 326 · running for 41m · 8 steps left
  each slice end to end, to the last merge · stops before 328
  "carry on with 320, each slice end to end, …" said 12 · session

  140 Quotes · trading-data · on macbook                  [ Stop ]
  held: stopped before 144, as you asked · the question
```

```
Carry on with an initiative
  Initiative [ 320 ]
  Order      (•) each slice end to end   ( ) all designs, all tasks, all builds
  Stop before slices [ 328, 330 ]
  As far as  (•) the merge  ( ) the tasks  ( ) the design    last slice [     ]
  You say: "Carry on with initiative 320: each slice end to end, to the
  last merge. Stop before 328 and 330."
  [ Carry on ]
```

- "Stop" asks once more, and says that the run under way goes on.
- The form is shown as he has filled it in. No order is chosen beforehand, and the button waits for one.
- The entry of a hold says "stalled: carrying on with 320, 8 steps left".
- Mandates that ended in the last seven days are listed folded, with how they ended.

`amoeba list mandates` prints the same.

## Integration Points

### Provides to Other Slices

- **326:** the claimed step and its run, `session_ended` with its command, which the wake replaces, and the carrier that a new session takes over.
- **327:** nothing here is a decision, so nothing of it can be overruled. He stops the mandate.
- **328:** the hold `run_paused`, which a judged pause makes rare.
- **329:** row 2 of D5: a case about leftovers keeps the mandate waiting.

### Consumes from Other Slices

- 271's records. With no hook that records words, an agent has no number to give, and the page is the way.
- 383's reports, for an idle session only. Without them it goes on at its next turn.
- Squadron and Context Forge. When either cannot be read, the mandate is held and says which.

## Success Criteria

### Functional Requirements

- On the fixture plan, with a fixture pipeline for each phase, one instruction carries `slices` and `phases` each from the first slice to the end of the extent, with no question and each step started once.
- It stops before a slice he named and before a phase he named. "Do this" on the page moves it on, and so does a typed "go on". The same through `amoeba answer` or the tool is refused.
- An agent that asks to release while a mandate stands gets a case, and no step is claimed until he has dealt with it.
- Two ends of a turn at once claim a step once. While a run of the initiative goes, or a case of the session waits on him, nothing is claimed.
- A step that leaves the plan as it was holds the mandate, and its pipeline is not started again until he answers. The same for a review that does not clear and a design with an open decision.
- A mandate he did not give is refused. One that leaves out a stop he named is refused with his words. One with no order asks once.
- "Wait with this" typed in the session holds the mandate at the next turn's end, and so does a new stop that no agent recorded.
- Stopping it ends the next step, and the run under way finishes.
- When the session has ended, the case names a command that starts the next step in it.
- Every hold and every end of D5 to D9 is reached from a fixture, and each ends without a file being edited.

### Technical Requirements

- `DOOR_VERSION` is 15 and the schema version 31. A store at 30 migrates with every row, index and the next case number kept (`tests/store/test_migration_031.py`, from a new fixture `schema_30.py`).
- A test holds that the prompts of the judge and the check are unchanged when there is no mandate, and that the replay's hash is too.
- **Load.** With fifty sessions, ten of which carry a mandate, `mandate_look`, `mandate_next` and `needs_you` stay under `MAX_CALL_SECONDS`, and `mandate_look` reads by its index alone. The sweep with 200 mandates stays under it too.
- A test names each `HoldReason` and holds that it has a text, a rule for lifting and a part of the list.
- The tests that pin what changes are updated with it: the vocabularies and the page's, the tables and columns, the served operations and tools, the contract docs, the door version, the files in the wheel (`mandate_give.md`, `mandate_read.md`), the import rules.
- Format, lint, typecheck and tests pass for Python and for the page. No test calls a model, except in the live tier.

### Integration Requirements

- A machine on door version 14 is refused by the upgraded hub with the text that says to upgrade it.
- Decisions, cases and answers in a session with no mandate behave as before: their tests pass unchanged, but for the new keys.
- A laptop that joins a hub brings its mandates along, as it does its cases.

### Verification Walkthrough

A draft, refined in Phase 6. It uses a throwaway home and never the live hub. This slice adds:

- `tests/carry_fixture/make.sh DIR NAME`: a repo with the initiative 100, three slices (100, 101, 102), its own `P4`, `P5` and `P6`, each a single `checks` step, and this repo's copy of the guide, without which `cf` answers no gate. The command of that step, `advance.py`, reads from `sq runs list` which pipeline and slice it is in and writes that phase's files with a passing review. For a slice named in `.no-move` it writes nothing. So no model is called. (Tried on 20261231: the key in `.squadron.toml` has to be in quotes, `"checks.commands" = […]`.)
- `tests/carrying_session.py SESSION`: ends the session's turn through the hook. When it is given a step it runs the command it was given, waits for the run and ends the turn again, until nothing is given. It prints a line for each step and `turn ended`. Its options are those of `stand_in_turn.py end`.
- `tests/stand_in_turn.py carry SESSION …`: runs `amoeba carry-on` with the fixture `claude`, whose reading of his words is given by `--reads-order`, `--reads-stop` and `--reads-nothing`; `--reads go_on|hold|neither` on `end` is that of D8.

1. **The tests.**

   ```bash
   uv run pytest tests/operations tests/store tests/cli tests/upstream -q -k "mandate or carry or gate_read"
   ```

   Expected: all pass.

2. **Set up.**

   ```bash
   export REPO=$PWD AMOEBA_HOME=$(mktemp -d) FIXTURE=$(mktemp -d)/carry-fixture
   uv run amoeba init; bash tests/carry_fixture/make.sh "$FIXTURE" carry-fixture; cd "$FIXTURE"
   A="$REPO/.venv/bin/amoeba"; PY="$REPO/.venv/bin/python"
   turn() { "$PY" "$REPO/tests/stand_in_turn.py" "$@"; }; carry() { "$PY" "$REPO/tests/carrying_session.py" "$@"; }
   "$A" add; turn say one "Carry on with 100, each slice end to end, but stop before 102."
   ```

   Expected: `add` creates the member `carry-fixture`, and `"$A" said 1` shows the words.

3. **A stop left out, then the right one.**

   ```bash
   turn carry one 100 --said 1 --order slices --reads-order slices --reads-stop "stop before 102:102"
   turn carry one 100 --said 1 --order slices --stop 102 --reads-order slices --reads-stop "stop before 102:102"
   "$A" list mandates
   ```

   Expected: the first exits 1 with `rejected: not_what_was_said` and quotes "stop before 102". The second prints `given: mandate 1` and that the turn is to be ended. The list has it as `standing`, 9 steps left.

4. **It carries on to the stop.**

   ```bash
   carry one; "$A" needs-you; sq runs list --all --project . | grep -c amoeba-m1
   ```

   Expected: six lines, `100 design: done` to `101 build: done`, then `turn ended`. The list has one entry, "Stopped before 102, as you asked. Go on with its design?", stalled: carrying on with 100, 3 steps left. The count is 6.

5. **Only he can lift it.**

   ```bash
   "$A" answer case:1 --recommended; echo "exit $?"
   turn say one "Yes, go on with 102."; carry one --reads go_on; "$A" list mandates --all
   ```

   Expected: `rejected: page_only` and exit 1. Then `102 design: done`, `102 tasks: done`, `102 build: done`, and mandate 1 is `ended: finished`.

6. **A step that does not move the plan,** in the other order, on a second fixture:

   ```bash
   cd "$(dirname "$FIXTURE")"; bash "$REPO/tests/carry_fixture/make.sh" two carry-two; cd two; "$A" add
   echo 101 > .no-move; turn say two "Carry on with 100, all designs first, then tasks, then builds."
   turn carry two 100 --said 3 --order phases --reads-order phases
   carry two; carry two; "$A" needs-you; "$A" list mandates
   ```

   Expected: `100 design: done`, then `101 design: not moved` and `turn ended`. The second `carry` starts nothing. The entry says that the run of 101's design ended and the plan has not moved, and the mandate is `held: not_moved`.

7. **He says to go on, then to wait, then stops it.**

   ```bash
   rm .no-move; turn say two "Try it again."; carry two --reads go_on --steps 1
   turn say two "Wait with the rest."; carry two --reads hold; "$A" list mandates
   "$A" carry-stop 2; carry two; "$A" list mandates --all
   ```

   Expected: `101 design: run completed`, as attempt 2; `--steps 1` stops there, before the turn ends. The next `carry` ends that turn: the step is done, nothing is started, and the mandate is `held: he_wrote`. After the stop it is `ended: withdrawn`, its case is closed, and the last `carry` prints only `turn ended`.

8. **A session that has ended.** No `amoeba-mcp` runs for it, so it is gone already. Its time is moved back in the throwaway store, and recording a message in another session sweeps:

   ```bash
   turn say three "Carry on with 100, all designs first."; turn carry three 100 --said 6 --order phases --reads-order phases
   sqlite3 "$AMOEBA_HOME/amoeba.sqlite3" "UPDATE mandates SET lost_at = '2026-01-01T00:00:00+00:00' WHERE state = 'standing'"
   turn say other "Anything."; "$A" needs-you
   ```

   Expected: under "Only you can do", that the session carrying 100 is not running, with `cd … && claude --resume … "Carry on with initiative 100."`.

9. **The page.** The tests sign in, give a mandate to a live session, lift a stop with "Do this" and stop one:

   ```bash
   cd "$REPO" && uv run pytest tests/browser tests/hub -q -k "mandate or carry"
   ```

   Expected: all pass. Two ends of a turn at once claim one step, across two machines too.

10. **Real models, a real session.**

    ```bash
    AMOEBA_LIVE_CHANNEL_MODEL=sonnet uv run pytest tests/live/stand_in/test_mandate_live.py -q
    ```

    Expected: all pass, and none is skipped. A real model finds the order, the extent and every stop in about 20 invented instructions, and reads "wait", "go on" and other work apart. A message that only asks whether to go on needs `nothing`. A real Claude Code session, told to carry on with the fixture plan, records it, ends its turn, and starts and watches two steps.

11. **Clean up.** `RUNS` are the ids that the first command lists:

    ```bash
    sq runs list --all --json | "$PY" -c "import json,sys; print(*[r['run_id'] for r in json.load(sys.stdin) if 'carry-fixture' in (r['working_directory'] or '') or r['run_id'].startswith('amoeba-m') and (r['working_directory'] or '').endswith('/two')])"
    sq runs prune RUNS --yes; cf project rm carry-fixture --yes; cf project rm carry-two --yes
    rm -r "$AMOEBA_HOME" "$(dirname "$FIXTURE")"
    cf project list | grep -c "carry-"; sq runs list --all | grep -c amoeba-m
    ```

    Expected: 0 and 0 (`grep -c` that counts 0 exits 1).

When the hub is upgraded, `amoeba list mandates` on it is run once from each machine. That happens at the release.

### Test Cases

- He names no order and one slice is left: given as `slices`, with no question.
- "Do the designs of 325 and 326": extent `design`, last slice 326.
- He says it in one session and an agent in another calls `carry_on` with the number: the first session is the carrier.
- The record is 10 seconds old and not there yet: `no_such_record`, and the text says to try again.
- He gives a second mandate for the same initiative while a run goes: the first is `replaced`, and the second waits for that run (row 7).
- The same record is named again after the mandate was stopped: `record_used`.
- The plan has an entry with no number: refused at the giving, and `not_in_plan` when it is added later.
- A stop before a slice whose design exists already: it stops before its tasks.
- A stop on a slice that is completed by hand: passed over.
- All tasks of a slice are checked on its branch and the merge failed: the build is not done.
- The merge is done and a task is unchecked: `not_moved`, and the detail says so.
- The project's threshold is `pass` and the review says CONCERNS: `review_failed`.
- The design says `review: none`: done with no review.
- He interrupts the session (no hook runs) and types other work: when that ends, the same step is given again with the same run id.
- The session answers the step without starting it, twice: `not_started`, with the start of its last message.
- The session starts the run under another id: it is a run of the initiative, so nothing is claimed while it goes, and the plan then shows the step done.
- A run is paused, and he types only "go on": the session is given the command that resumes it, and it is not held again at once.
- A usage limit pauses the run and the session ends its turn: `run_paused`, which lifts itself once the run goes on.
- Amoeba answers a paused run's question by itself, or leaves it to him: nothing is held, and that question is listed once.
- He types "stop" and the reading of it fails: held, and the next turn's end reads the "stop" and holds as `he_wrote`.
- An ordinary case of the session is dismissed on the page: one `carry_on` notice, and the next step at the end of that turn.
- That case is never answered: it and the mandate end by age together, and one new case says that carrying on has ended.
- `stand_in_decides` is off: nothing is claimed, the page says so, and once it is on again the next turn's end goes on.
- The hub is down at a turn's end: nothing is claimed, stderr says so in the carrying session, and other sessions print nothing.
- The hook is killed after the claim: the next turn's end gives the same step.
- The mandate is stopped between the look and the claim: nothing is claimed.
- `cf` or `sq` is slow once: read again within the time. Slow to the end of it: `unreadable`, and the next turn's end lifts it.
- His words hold markup or control characters: shown as text on the page and in the list.
- A merge decided for the slice the mandate is on: delivered. For another slice, or a release: withheld.
- `amoeba rm` of the member: its mandate ends as `member_removed`.

## Risk Assessment

### Technical Risks

- **It starts work with nobody watching.** A stop that was misread costs a run he did not want.
- **The session may not do as told:** start another step itself, or stop watching.
- **A long mandate fills the session's context,** and `/compact` drops what the step said.

### Mitigation Strategies

- A stop is looked for by a model that does not know what the agent recorded, doubt keeps it, and code compares. A step costs at most one phase of one slice, is on its own branch until reviewed, and one press stops the rest.
- A run it started itself is seen in Squadron's list, the plan alone says what is done, and an idle session is told once.
- Every step says everything that is needed to carry it out, and the hub keeps the rest.

## Implementation Notes

### Development Approach

Each step leaves everything working:

1. Migration `031`, the vocabulary, the store's functions and the sweep, with their tests.
2. `mandate_plan` and `mandate_next`, tested row by row; the readings of `cf` and `sq`, tested on recorded output.
3. The fixture plan and pipelines, tried by hand with `sq run`.
4. `carry_on`, `carry_stop`, `list mandates`, the reading of his words, and the door version.
5. The hook: the look, the claim, the step's text, `turn_decisions`. Steps 2 to 7 of the walkthrough work from here.
6. Holds in "Needs you", what lifts them, `page_only`, the notices, the session that is gone or idle.
7. The grant, and the new text of the judge and the check.
8. The page.
9. The load case, the live tests, the contracts and the walkthrough.

### Operator walkthrough

Done as the PM running it.

| Moment | What happens | Way on |
|---|---|---|
| Upgrade | Hub first, which migrates; then each machine with `amoeba init`; sessions are restarted | A machine not yet upgraded is refused, with the text that says to upgrade it |
| He types "carry on with 320" | The agent asks him once for the order | He answers in one word |
| He names a stop | It is in the list, and the entry says so when it is reached | "Do this", or type "go on" |
| He looks what goes on | "Carrying on" has the step, its run and how many are left | "Stop" |
| He wants to read a design first | "Wait" in the session, or "Stop" | "Go on", or give it again |
| He changes his mind on the order | He says so, and the agent records it anew | If it does not, the next turn's end holds and asks |
| A run pauses on something of his | The entry says which run and why | He answers, and the session resumes it |
| A review does not clear | Held, with "fix what is right, then resume" | One press |
| He closes the window | After an hour an entry names the command that goes on | Run it, or give it to another session on the page |
| The laptop sleeps | The page says that the session is not running | It wakes and goes on |
| He answers nothing | After `case_open_days` it ends, and an entry says so | Give it again, or dismiss that |
| The initiative is finished | It is listed as finished | Nothing to do |
| The hub is down | No step is given, and the session says why | It goes on at the next turn's end after that |
| He wants none of it | `stand_in_decides: false` on the hub | Set it to true |
| Going back a version | The older release refuses the migrated store | `docs/hub-setup.md`, "Go back a version" |

Two dead ends were found and closed. A question he dismissed left the session with nothing to wake it (D7), and so did a run that ended with nobody watching (D9).

### Special Considerations

- **Another agent's text.** `hold_detail` may hold the start of an agent's message or a pause's reason. It is shown under the notice that `needs_you` has, and no model of the grants sees it.
- **Money.** A step costs what its pipeline costs, under Squadron's own cap for a run (`pipeline.max_cost_usd`). The mandate is his order for those runs, and for no other spending.
- **Private text.** `words` and `conditions` are his words, as cases hold them.
- **SQL** is composed from module constants only, and every value binds with `?`.
