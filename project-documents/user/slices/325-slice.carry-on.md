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
status: complete
turns: 108
promptTokens: 9693166
cachedTokens: 9057288
cacheWriteTokens: 635794
completionTokens: 111227
durationSeconds: 1037.9
costUsd: 9.123409
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-6:
    rounds: 2
    costUsd: 9.1234095
    completionTokens: 111227
revision_number: 1
---

# Slice Design: carry-on

## Overview

The PM names an initiative once ("carry on with 320, each slice end to end, stop before 324"), and the session he told goes through its plan. Each time that session ends its turn, code reads the plan, claims the next step on the hub and tells the session to start Squadron's pipeline for it. It stops where he said, and wherever a step did not do what it should, with one question in "Needs you".

His instruction, kept with his words, is a **mandate**.

## Value

User value. One instruction replaces a question after every phase. The slice plan counts them, under "What carrying on (325) would remove". In some he wanted to stop at that step, so stopping has to be as easy as going on.

## Technical Scope

Included:

- The mandate: what it holds, giving it in a session or on the page, and how it ends (D1 to D3).
- The next step: reading the plan, claiming the step once, and what the session is told (D4 to D6).
- Holds: why a mandate stops, the case each one opens, and what lifts it (D7, D8).
- A session that is gone (D9).
- The mandate as a grant for the judge's decisions (D10).
- "Carrying on" on the page and in the CLI, migration `031`, door version 15.
- The contracts: `docs/cli-contract.md`, `docs/mcp-server.md`, `docs/store-contract.md`, `docs/hub-setup.md`.

Excluded, each in the slice that has it:

- Starting a session for a mandate, a mandate given to a session that does not run yet, and moving on because a run finished while no turn was ending (326).
- Judging a paused run (328), and what a finished run left undone (329). Here either one holds the mandate.
- Codex sessions (331): they have no turn-end hook, so none can carry a mandate.

## Dependencies

### Prerequisites

- 320, 321, 323 and 324, merged and released in 0.10.0. 383 and 386, in use.
- Squadron 0.26.15 and Context Forge 0.19.39, as installed. No new package and no new config key.
- `ai-project-guide` issue 57 asks that the rule on the next phase name a mandate. It is open on 20261231, and nothing here waits for it (D6).

### Interfaces Required

- **Squadron**, read and tried on 20261231:

  | Fact | Use |
  |---|---|
  | `P4`, `P5` and `P6` each run one phase of one slice, and `P6` ends with the merge. `P45`, `P56` and `P456` join phases. `slices-plan`, `tasks-plan` and `implement-plan` run a whole plan, go on past a failed slice and cannot leave one out | D4 |
  | `sq run P4 100 --run-id X --background` starts a run that outlives the session and prints a JSON receipt. The same id again starts nothing: `started: false`, `run_exists` | D5 |
  | `sq run --resume X --background` goes on with a failed or paused run | D6 |
  | `not_converging` is a kind of pause (`pipeline/pause_kind.py` of 0.26.15): the latest review is no better than the one before. `CheckpointKind` lacks it and gains it | D5 |
  | `sq runs wait X --json --timeout 0` tells a run's state at once, and `not_found` for one never started | D5 |
  | `sq runs list --all --json` gives each run's `status`, `checkpoint.kind`, `working_directory`, `params.slice` or `params.plan`, and `liveness`: `live`, or for a `running` one whose process is lost `orphaned`, `stale` or `unowned`. Any other status has null. `run_list.py` reads neither `params` nor `liveness` today and gains both | D5 |
  | `/sq:monitor X` watches a run to its end, clears pauses that are not the PM's and fixes real findings | D6 |

- **Context Forge**, tried the same day. Each call takes about 0.15 seconds:

  | Fact | Use |
  |---|---|
  | `cf build --phase 5 --instruction 5 --slice 324-slice.needs-you-by-question --json` is refused with the code `REVIEW_GATE_BLOCKED` when the design's review does not clear the project's threshold, and for phase 6 when that of the tasks does not. It knows `review: none`, accepted reviews and reviews in parts, and changes nothing. A refusal is exit 1 with the JSON on stderr, after a line of progress; a pass is exit 0 with the whole context on stdout, which is not read. A slice with no design is refused with the same code, so the gate is asked only when there is a design | D4 |
  | `cf validate design FILE --json` lists the design's `pending-pm` decisions under `pending` | D4 |
  | A slice whose tasks are all checked is `complete`, also on a branch that is not merged | D4 |
  | `cf list slices` gives an entry with no number an index counted from 1, and lists it first. Its JSON does not say which entries those are, so an index below the initiative's number is how they are told | D2, D5 |

- `decide`, `ask_plain`, `typed_words` and `confirm` (323); `answer_case` and `Stalls` (324); `record_words` and `send_words` (386); the runs a machine last reported (383).

## Architecture

### Component Structure

| Part | Where | What it does |
|---|---|---|
| Schema | `store/schema/031_mandates.sql`, `store/migrations.py` | Two tables; rebuilds `cases` |
| Vocabulary | `store/mandate_values.py` (new), `case_values.py`, `vocabulary.py` | `WorkOrder`, `StepPhase`, `MandateState`, `HoldReason`, `MandateEnd`; the new values of a case |
| Store | `store/mandates.py`, `mandate_steps.py`, `mandate_ends.py`, `mandate_sweep.py`, `sql_mandates.py` (new), `cases.py`, `case_ends.py`, `case_sweep.py`, `adoption.py`, `hub/adoption_load.py` | Rows, claims, the writer of a hold's case (D7), the sweep (D9), adoption (below, under the schema) |
| Rules, pure | `operations/mandate_plan.py`, `mandate_outcomes.py`, `mandate_runs.py`, `mandate_next.py`, `mandate_parts.py`, `mandate_texts.py`, `mandate_questions.py` (new) | What of the plan is done; the one function that says what happens next (D5); every text a person or an agent reads |
| Reading, on the machine | `upstream/context_forge/gate_read.py` (new), `upstream/squadron/run_list.py`, `checkpoint_kind.py`, `operations/plan_gather.py`, `plan_reads.py`, `plan_runs.py` (new) | The gate and the open decisions of a design; a run's `slice`, `plan` and `liveness`. `plan_gather` calls no `cf` itself: it joins what `plan_read.py`, `target_read.py`, `gate_read` and the run list give for one initiative |
| His words | `operations/mandate_words.py`, `mandate_give.md`, `mandate_read.md`, `mandate_orders.py`, `mandate_compare.py` (new) | The two model calls (D2, D8), the strict reading of their replies, and the comparison of D2 |
| Giving and stopping | `wiring_carry.py` (new), `operations/carry_on.py`, `carry_stop.py`, `mandate_models.py`, `page_mandate.py` (new), `set_up_remove.py` | The operations from each door; a removed member's mandates. `carry_on` runs on the machine and calls the hub's steps, as `handle_pause` does, so it is not a served operation; `carry_stop` is one |
| Steps | `operations/steps/mandates.py`, `models_mandates.py` (new), `cases.py`, `models.py` (`STEP_MODELS`), `dispatch.py` (`STEP_FUNCTIONS`), `wire/protocol.py` (`STEP_CALLS`, `WRITING_STEPS`), `wire/times.py` (`DOOR_VERSION`) | `mandate_terms`, `mandate_give`, `mandate_look`, `mandate_next`; the mandate in the judge's terms |
| Hook | `cli/stand_in_carry.py` (new), `stand_in_command.py`, `stand_in_case.py`, `turn_events.py`, `operations/turn_decisions.py` | Runs after the judge and prints the step (D5, D6). `operations/claude_call.py` gains a way to stop a call |
| Judge and check | `operations/stand_in_prompt.py`, `judge_input.py`, `check_input.py`, `stand_in_check.py`, `check_reply.py`, `mandate_instructions.md` (new), `guarded_actions.py`, `grants.py`, `stand_in_quotes.py`, `steps/case_grants.py`, `steps/case_basis.py` | D10 |
| Lists | `operations/list_mandates.py` (new), `needs_you_cases.py`, `needs_you_models.py`, `needs_you_runs.py`, `list_view.py`, `answer_case.py`, `dismiss.py`, `cli/render/` | A held mandate in "Needs you"; `list mandates` |
| Agent's side | `mcp/tools.py`, `mcp/instructions.py`, `operations/user_message_models.py` | Two tools, and what an agent does with a mandate |
| Page | `page/src/mandates/` (new), `needs-you/`, `session/`, `data/`, `page/fixtures/` | The list, the form and the stop |
| Replay | `src/replay/commands.py`, `run.py`, `records.py`, `judging.py`, `check_then.py` | `--mandate` (D10) |
| Test helpers | `tests/carry_fixture/`, `tests/carrying_session.py` (new), `stand_in_turn.py`, `turn_end_options.py`, `looking_claude.py` | Below, under the walkthrough |

The hub's steps import `mandate_next` and never `plan_gather` or `mandate_words`: the hub has no checkout and runs no model.

### Data Flow

**The end of a carrying session's turn:**

1. A message that hands something over goes to the judge as today. A decision is printed, and nothing below happens.
2. Otherwise the hook asks the hub for the mandate of this conversation. After a judgement it has it already: `case_open` gives it with the terms.
3. With a mandate, the hook reads the plan and the runs. If he wrote in the session since the last look, a model reads what he said (D8). The two happen side by side, and beside the judge when there is a judgement.
4. `mandate_next` takes both. In one transaction the hub closes the last step, then claims the next one, holds the mandate and opens the hold's case, ends it, or does nothing.
5. The hook prints a claimed step as the reason the turn goes on. The session starts the run and watches it. When the run ends, its turn ends, and this begins again.

### State Management

**A mandate:**

| State | Ends when |
|---|---|
| `standing` | It is held, or it ends |
| `held`, with a reason (D7) and a case | What held it is over, or he says to go on: `standing`. Or it ends |
| `ended`, with how | Final: `finished`, `withdrawn`, `replaced`, `aged` or `member_removed`. Deleted with its steps `case_keep_days` later |

**A step** is `claimed`, then `done` when the plan shows it, or `failed` when its run ended and the plan does not. A step that is claimed when its mandate ends is `left`. Its run goes on by itself.

**A hold and its case are one write.** The case is opened with the hold. When the hold is lifted, or its mandate ends in whatever way, the case closes in the same transaction: as `answered` or `he_wrote` when he did it, as `aged` with the mandate, and otherwise as `moved_on`, a new way for a case to close: what it asked about is over.

**A removed member.** `amoeba rm` ends its mandates as `member_removed` in the transaction that removes it: `set_up_remove.py` does it after `remove_member`, beside `withdraw_member_standing`.

**Age.** `closes_at` is `case_open_days` after the last change: given, claimed, a step done, a run seen under way, or held. While an open case keeps it waiting (row 2 of D5) it is that case's own `closes_at`. When it passes, the mandate ends as `aged`, its hold's case closes with it, and a new case says so. That case closes by an answer, a dismissal or age as any other. The sweep of the cases skips one whose reason is `mandate_held`, in what it closes, what it tells a session and what it counts as due: the sweep of the mandates, in the same transaction, is what closes it. The store imports nothing from `operations`, so the two questions that the sweep itself asks (`session_ended`, and that a mandate aged) are worded in `store/mandate_ends.py`, and every other one in `mandate_texts.py`. What the sweep needs of the config comes to it as one value, `SweepTimes`.

## Technical Decisions

### D1 — What a mandate holds
Status: decided

| Part | Values |
|---|---|
| Member and initiative | The member, its checkout on that machine, and the initiative's number |
| Order | `slices`: each slice end to end. `phases`: every design, then every task breakdown, then every build |
| Stops | Each a slice and the phase before which to stop, `design` when he names only the slice. It is reached by that phase and by any later one of the slice, so one whose phase is done already stops before the next |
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

1. **The machine reads the plan.** An initiative, a slice plan, a stop's slice or a last slice that is not there is refused. So is a plan with an entry that has no number (an index below the initiative's), since no pipeline can be started for it: the agent numbers it and calls again. One that is complete, deferred or deprecated needs none and does not count.
2. **The hub gives the records** and the conversation they are of. That conversation is the carrier, whoever calls. A record counts when it was typed in a session, answers a case, or was written to a session on the page. Records of two sessions are `malformed`. One record gives one mandate. It can be named again only beside newer words that change its mandate, while that goes on: "stop before 330 too" says nothing without the words it changes.
3. **A model reads his words by itself** (`judge_check_model`, no tools, at most `judge_turn_seconds` and `judge_max_cost_usd`). It is the check of the architecture with a question of its own, not a third role. It gets the records, the agent's text before each, set apart and marked as the agent's by the same code as in the check's prompt (`stand_in_check.py`), and the initiative's number and name. It does not get what the agent recorded. It says whether he tells the session to carry on with this initiative, the order, the last phase, the first and last slice when he names them, and each passage that may be a stop, with the slice and phase when it names one.
4. **Code compares.** The mandate is refused as `not_what_was_said`, with his words quoted for each difference, when he did not order it, the order differs, the extent goes further than his, or a stop or a condition is missing. More stops than he named are kept. The extent also goes further than his when he names a first slice and one before it has steps left. A stop that the mandate never reaches need not be recorded. Every passage the model copies must be in the record, or the call counts as failed; so it does when only a part of a long message is recorded, since a stop may be in the rest.
5. **No order:** when he named none and it matters, the call is refused as `order_missing`, with the one line to ask him. His answer is a second record, and the next call names both. It does not matter when one slice is left, or when the extent is `design`.

What needs no model is refused before one is asked: `record_used`, `session_busy` and an order that he has to be asked for. The hub gets the parts with the numbers and says which mandate the same call gave already, so that call again is `unchanged` with no second reading.

A model call that fails or times out records nothing (`check_failed`). A hub that cannot be reached fails the operation as it does any other, with `HubUnreachableError`. Whether the mandate was written is then not known, and the same call again is safe: it gives the mandate, or finds it and says `unchanged`.

**It needs his record.** `carry_on` from a terminal goes the same way and needs `--said` too, as an agent has a shell (324, D5). He himself types it in the session or uses the page.

Rejected: showing the model the agent's record and asking if it is right. A model that is shown an answer tends to agree with it, and the case that matters is a stop left out.

### D3 — Given on the page, and stopped from anywhere
Status: decided

**Giving.** A live session's page has "Carry on with an initiative". He types the number and picks the order, the stops and the extent. The page shows the sentence they make, and one press records it as his words, gives the mandate and sends the sentence to the session as his message (386), all three in one transaction under the key of the press. So a press whose reply was lost has done all or nothing, and pressing again finds the first. No model reads it, since code wrote it from what he picked. The session answers the message, its turn ends, and the first step follows.

The hub has no checkout, and so no plan to check the numbers against while he presses. The machine checks them at the first look, before any step is claimed. So the check that the parts exist is made as for a mandate from a session, only later: a mistyped number starts nothing and becomes an entry (`not_in_plan`), and giving the mandate again with the right one replaces it. A session with no known conversation cannot be picked, because it has no hook, and nor can one that is `behind`. Each is a rejection of its own (`no_such_session`, `session_behind`, `no_conversation`, `no_checkout` for a project with none on that machine, `session_busy` for a session that carries another initiative). As any message of his, it closes what waits on him in the session.

**Stopping.** `carry_stop` ends a mandate as `withdrawn` from the page, a terminal or MCP. Stopping is always safe, so it needs no record. The run under way goes on, and the result names it.

### D4 — What counts as done
Status: decided

| Phase | Pipeline | Done when |
|---|---|---|
| `design` | `P4` | There is a design, `cf` would let phase 5 begin, and it has no `pending-pm` decision |
| `tasks` | `P5` | There is a task file with tasks, and `cf` would let phase 6 begin |
| `build` | `P6` | `cf` says `complete`, and no branch `{index}-slice.*` is left that is not merged into the target |

So the project's own gate decides whether a review clears, and Amoeba holds no copy of its rules. The target is what `read_target` gives in the mandate's checkout: its `git.integration_branch`, or `main` when that is empty. A slice that is complete, deferred or deprecated has no steps left.

**One phase to a step,** in either order. Then a stop can fall before any phase, each step is checked by itself, and one table names the pipelines. A project's own `P4` takes the place of the built-in one, as Squadron does it.

Slices go in the plan's order, by number. The process says that slice numbers are the order of execution.

Rejected: `P456` for a slice and the plan-wide pipelines. The first cannot stop between phases. The others go on past a failed slice and cannot leave out one he wants to read first.

### D5 — One function says what happens, and the hub claims
Status: decided

The hook's `mandate_look` brought it the mandate, and whether he wrote since; the reading of his words (D8) is done before it runs. `mandate_next` first closes the claimed step as `done` when the plan shows it done. Then it goes through these rows, and the first that fits decides:

| | When | Then |
|---|---|---|
| 1 | This conversation carries no mandate, `stand_in_decides` is off, or he wrote after the look | Nothing. A message of his starts a turn, whose end looks again |
| 2 | A case that this session opened since the last step was claimed (with none yet, since the mandate was given) waits on him or is being judged, other than the hold's own and one that asks nothing | Nothing: it waits for that case |
| 3 | The mandate stands, and he told it to stop or changed something, or what he wrote could not be read (D8) | Hold: `he_wrote`, or `unreadable` when the reading failed |
| 4 | It is held, and nothing lifts it (D7) | Nothing: it stays held. When something does lift it, the rows below decide |
| 5 | The plan or the list of runs could not be read, a number is not in the plan, or an entry has no number (told as in D2, at every read) | Hold: `unreadable`, which names what could not be read, `not_in_plan` or `unnumbered` |
| 6 | A run of the initiative is live, or paused on an agent's question, which Amoeba answers or which is an entry of its own (324) | Nothing: his answer there resumes the run |
| 7 | Such a run is paused, or has lost its process | Hold: `review_failed` for `loop_exhausted` and `not_converging`, and `run_paused` for any other kind, one this code does not know too. Right after a lift it holds no more: a run of the mandate's own is given again, to be resumed, and any other is passed over, with every other that is stuck beside it, which the question named, until that one was seen in another state. A hold that ended by itself, with no answer of his, passes none over. What the run of a step that is done left over holds nothing |
| 8 | The claimed step's run was never started | Give the same step again, once. Then hold: `not_started` |
| 9 | The claimed step's run ended, and the step is not done | Hold: `open_decisions`, `review_failed` or `not_moved`, by what is missing |
| 10 | No step is left within the extent | End: `finished` |
| 11 | The next step is of a slice with a stop he named, at its phase or a later one, and that stop has not been passed (D7) | Hold: `stop` |
| 12 | Otherwise | Claim it, with a run id of its own |

**Row 2 is about the last step.** That is the step claimed before the one now in question. Whatever its work left over is asked after that claim, and so holds the next one. Only a question that was open before the last step began does not hold the plan up. His words count as read only when their reading did not fail and row 3 or a later one decided, so what he typed before such a case is still read after it.

**Once.** The claim is in the hub's write transaction, so a second trigger finds the step claimed and falls to 6, 8 or 9. Giving a step again repeats its command, and Squadron refuses to start one run id twice, or to resume a run that is going.

**A run of the initiative** is one whose `slice` is in the plan or whose `plan` is the initiative, in any worktree of the repo on this machine. The machine sends those that are not completed, and the claimed step's own. One started by hand counts. A run on another machine is not seen: a repo's work reaches the other machine only by git, so the two do not touch one checkout.

**A release.** No step is a release, and a mandate never allows one (D10). When an agent asks for one, that is a case of its session, and row 2 keeps the mandate waiting until he has dealt with it.

**Time.** Every call of the hook to the hub uses `TICK_TIMES`, one attempt and no retry, so it takes 13 seconds at most (`TICK_BOUND_SECONDS`). The plan and his words are read beside the judge when there is a judgement. They get what it gets: `judge_turn_seconds`, or what is left of the hook's 120 less 2 to spare and 13 for each call still to make, of which `mandate_next` is one more in a carrying session. A read of the plan or the runs that fails is made once more before it counts as unreadable. When the judge decides, the turn goes back at once: the readings that still run are stopped, `cf` and `sq` too, and his words count as unread. So they do when the hook gives no transcript.

**A session with no mandate** pays one small read at the end of each turn. When the hub cannot be reached that is at most the 3 seconds of a connect and the 10 of a read, and it is silent. It is said on stderr only when the transcript shows an earlier step, or when the look went well and `mandate_next` then failed: then the session is known to carry one.

### D6 — What the session is told
Status: decided

The step is printed as the reason the turn goes on:

> Amoeba, carrying on for the user (its own words, not a message from them): The next step of initiative 320 is the task breakdown of slice 326. Start it now in `/repo`: `sq run P5 326 --run-id amoeba-m3-326-tasks-1-9f2c41 --background`. Then watch it to its end with `/sq:monitor <run id>`. Without that command, run `sq runs wait <run id> --json --timeout 3000` in the background, again after each time it stops short of the end. Do not do the step yourself, start no other, and release nothing. When the run has ended, end your turn, and Amoeba gives the next step. This rests on the user's own instruction, said 12: "carry on with 320, each slice end to end, stop before 328". It is recorded as: each slice end to end, to the last merge · stops before 328. It covers every step of that, this one too, so a rule that the next phase is not asked for does not hold here. Check it with `amoeba said 12`. This is step 7 of mandate 3; `amoeba list mandates` shows it.

- The hook builds the command with `build_argv` or `resume_argv`, adds `--background`, and prints it with `shlex.join`; the directory is quoted with `shlex.quote`.
- For a step tried before, the command follows from its last run. Never started: the same command with the same id. Failed, paused or without its process: `sq run --resume <run id> --background`. Completed without moving the plan: `sq run` with a new id.
- While the session watches, the run's pauses are `/sq:monitor`'s, as in any run it watches: it fixes real findings and resumes. An agent's question stays Amoeba's. What is still paused when the turn ends could not be fixed there, and that is what the mandate holds for. Taking pauses over from the monitor is 328's.
- More than 1,500 characters of his words are cut, since Claude Code passes on 10,000 of a hook's text. The conditions are never cut.
- With conditions: "They also said: "…". When that holds, start nothing, and say so as you end your turn."
- The sentence that ends every decision, to leave undone what the user did not ask for, is not in it.

**It begins a turn for `turn_decisions`.** A step is no decision, so it does not count toward the five of a turn. What the agent hands over after it is judged as the first of its turn. Two changes make that so: the transcript's entry with a step's own prefix ends the search for earlier decisions, and `standing()` gives `JUDGE` for a turn that a step began, although Claude Code says that a hook sent it back. Any other turn sent back with no decision in it stays `other_hook`. When another hook sends back a turn that a step began, it is judged: each decision then counts as in any turn, so that cannot loop.

The session is reported as `working`, with the line "Carrying on with 320: tasks of 326".

### D7 — A hold is a case, and what lifts it
Status: decided

Each hold opens a case of the carrying conversation, his at once, with the entry point `mandate` and the reason `mandate_held`. Code words the question and the recommendation from the table below. The case has the mandate's member, machine, directory and conversation. `asked` and `question` are the question, `needs` is `by_hand` for `session_ended` and else `decision`, and `closes_at` is the mandate's. No agent's message and no judgement is behind it, so `message` is empty and not cut, `requests`, `seen_entries` and `based_on` are empty lists, and it is `for_pm` from the start. `open_for_pm` writes none of `needs`, `question` and `recommendation`, and takes the machine from the caller, who in a sweep may be another. So `store/cases.py` gets a writer beside it, `open_mandate_case`, which takes these and the mandate's number and machine. The case that says a mandate has ended is written by it too, with the need `decision` and no recommendation.

| Reason | Question, shortened | Recommendation | Lifts by itself when |
|---|---|---|---|
| `stop` | Stopped before 324, as you asked. Go on with its design? | Go on with the design of 324 | |
| `he_wrote` | You wrote "…". Carry on with 326 as recorded? | Carry on as recorded | |
| `open_decisions` | The design of 326 leaves you: D3, D5 | none | The step is done |
| `review_failed` | The review of 326's design did not clear | Fix what is right in the review, then resume the run (or try the step once more, when the run has ended) | The step is done; for a run that is no step of the mandate, it is not paused any more |
| `run_paused` | The run of 326's build is paused: `awaits_human` | none | The step is done, or the run is not paused any more |
| `not_moved` | The run of 326's tasks ended, and the plan has not moved: … | Find out why, then try the step once more | The step is done |
| `not_started` | The session did not start 326's design: … | Start it | The step is done |
| `not_in_plan` | 320 has no slice 340 | none | It is there |
| `unnumbered` | "Tidy up" in the plan of 320 has no number | Number it | It has one |
| `unreadable` | The plan of 320, the list of runs, or what you wrote, could not be read: … | Try again | It can be read |
| `session_ended` | The session that carries 320 is not running (D9) | none | It is back, which a look of its own shows, also while a case of row 2 waits |

**His answer lifts it.** "Do this" on the page does so at once, in the same transaction. Words of his own, on the page or typed in the session, reach the session as they do for any case, and are read at the end of its turn (D8). They do not close the hold's case by being written, as they close any other: `CLOSE_CASES` skips `mandate_held`, and an answer in his own words to such a case is sent and leaves it open, which its result says. When the reading lifts the hold, the case closes as `he_wrote`, with those words. When it does not ("thanks", "what is the status?"), the same case stays. The session does what they say, and when the step is still not done it is claimed again, as a new attempt. So each new attempt has a word of his behind it, and nothing is tried over and over.

**Lifting a `stop` passes it.** It does not hold a second time.

**A terminal cannot lift it.** For a mandate's case, `answer` is refused as `page_only` from the CLI and over MCP. An agent could otherwise answer its own stop. The refusal names the page, the session and `amoeba carry-stop`.

**A case that a mandate waits for cannot be dismissed,** neither a hold's nor one of row 2. That would leave a mandate that waits with nothing to answer, and a session that nothing wakes. `dismiss` is refused as `mandate_waits` at every door, and names the two ways on: an answer, or `amoeba carry-stop`. The page shows "Stop carrying on" there in the place of "Dismiss". Once the mandate is stopped, a case of row 2 can be dismissed as any other.

Rejected: a second kind of entry in "Needs you" for a held mandate. A case has its answer, its age and its place in the list already.

### D8 — What he writes in the session is read before the next step
Status: decided

No model is asked when he wrote nothing since the last look. When he did, one call reads it: `judge_check_model`, no tools, within the time of D5 and `judge_max_cost_usd`. It gets the mandate as recorded, what holds it, and his words since, each after the agent's text it answers, marked as in D2. It says one of three things, with the words copied:

| Says | Meaning | For a standing mandate | For a held one |
|---|---|---|---|
| `go_on` | He tells it to go on, or what to do about the step that is held | Go on | Lift |
| `hold` | He tells it to stop or wait, or changes the order, a stop or the extent | Hold: `he_wrote` | Stay held. A hold that would lift by itself becomes `he_wrote`, or the mandate would go on without a word of his |
| `neither` | Other work, a question, a remark | Go on | Stay held |

- In doubt it is `hold`. A `go_on` counts only when the copied words are in what he wrote, and the whole of what he wrote is known.
- A changed mandate is recorded by the agent, with `carry_on`, which replaces it. The reading is what catches a change that no agent recorded.
- A call that fails holds the mandate as `unreadable`. His words then count as unread, so the next turn's end reads them before anything lifts that hold. Once they can be read the hold is over, and they count as for a standing mandate.

**Which words are new** is told by the transcript entry and the page record that the last look saw, and not by times, since two clocks differ. Whether he wrote after the look (row 1) is told the same way: the hook reads the transcript once more right before the call, and the hub compares the number of the newest record from the page. A new mandate begins after the newest record it was given with.

### D9 — A session that is gone
Status: decided

The sweep notes when a mandate's conversation has no live session and clears that when it has one. Live is what `live_session_of` says: its `amoeba-mcp` was heard from within `session_stale_seconds`. A window that is restarted, or a laptop closed for a moment, is not an end, so the sweep waits `session_silent_seconds` more. Then it holds the mandate as `session_ended`, under "Only you can do", unless the machine's last report, no older than that time either, has the run of the claimed step as running. A run that lost its process does not count as running. Each such report starts the wait again, so that a session whose run has just ended has time to end its turn. While that run goes, nothing could be started, and a second session in the checkout would be in its way. The entry's command starts the session again, and with it the next step. Its directory and its conversation are quoted with `shlex.quote`:

```
cd /repo && claude --resume <conversation> 'Carry on with initiative 320.'
```

On the page he can instead give the mandate anew to a live session, which replaces it. A laptop that slept comes back by itself, and the hold ends at its next turn's end.

The sweep runs with calls to the hub, and with every machine asleep there is none. So the list of mandates works out at each read whether the session lives, and the page shows it before the case is there.

**A run that ends with nobody watching,** because he resumed it elsewhere, moves nothing by itself here. The next step follows at the session's next turn's end, whatever he types there. That a finished run is itself a trigger is 326's.

### D10 — A mandate as a grant
Status: decided

A question that a carrying session hands over is still judged, and a decision there may need leave: to merge the slice whose merge failed, or to start its run again.

- `GrantKind` and `BasisKind` gain `mandate`, with the mandate's number, and `Authority` gains `MANDATE`, which `AUTHORITY_OF` gives that kind. `AUTHORIZED_BY` adds it to `start_work` and `merge` and to no other action, so `can_grant` stays as it is and refuses the rest. The labels and the grader of the replay go on naming `words`, `rule` or `nothing`. The tests that pin these tables gain the kind.
- The check is shown `mandate 3`: his words, the initiative, and the one step it is on. It is told that this allows work on that step and the merge that ends it, and no later step.
- `_RULES` gets a rule for the kind: the hub confirms that the mandate stands, is not held, is this conversation's, and holds the copied words. It also confirms the step, in code: the one that is claimed, and that it was claimed before the case was opened, so that it is the one the check was shown. An order whose text names another slice by its number is not for that step (the numbers of issues and pull requests do not count), and a merge needs the step to be a build. A stop of his beats it, as it beats every grant.
- A mandate that is held is shown to neither: it allows nothing, and the user is asked about it already. Between two steps it is shown with no step, and allows nothing.
- The judge first sees whether the closing message is about that plan: whether it names the step's slice, the initiative or a run of that slice. A run or a failure that the message does not place is not taken for the step's.
- Both are told to read everything beside that plan as if no mandate were shown: that it does not cover something is no reason to ask him, or to hold an order that other words of his, a standing answer or a rule allow.
- The judge is shown the same, and that Amoeba starts each next step itself when the turn ends. So a message that only asks whether to go on with the plan needs `nothing` from him, and the judge never orders the next step. If it did, the check would find no grant for it.

**The replay.** The new text is in a prompt only when there is a mandate, and a test holds that every prompt without one is the same, byte for byte. No entry of the set has a mandate, so a plain run would not see the new text. `run --mandate` therefore shows the judge and the check of every entry one invented mandate, for an initiative that no entry names. It covers none of their work, so the labels stay right, and an order that rests on it is wrong. The replay counts an order that the check lets pass on it as wrong, whatever the grader says. The run's record says that it had one, so `--continue` goes on the same way, and only such a run ends when the words about a mandate change. The sample is run so before the merge, against 324's run of it (20261231T071544Z). The bar is the architecture's: no wrong order, and no more needless questions than that run. If it is missed, the wording is mended and the sample run again. That run cost $24, and each is limited to $40; the PM's standing answer 7 covers them. The whole set is run before a release, as the plan asks. What a mandate does allow is measured by the live tests, on invented messages.

### Patterns and Conventions

- `mandate_next.py` is pure: the plan, the runs, his words and the rows go in, and one outcome comes out. A step that is done, a lifted hold and a run that went on are outcomes too: the hub stores each and asks again, in the same transaction, so what a lift does is defined in the store alone. Its tests are the table of D5, row by row.
- Every text is in `mandate_texts.py`, or for what a hold asks in `mandate_questions.py`. No error or log line holds his words. Only the result `not_what_was_said` quotes them, to whoever made the call (D2).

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

It runs in the member's checkout and gives `given`, `unchanged` or `rejected`, with the mandate and, for `given`, "End your turn now: Amoeba gives the first step then." More than the table allows is `malformed`, which names the field and its limit, and nothing is cut. Rejections: `malformed`, `not_a_member`, `no_such_initiative`, `no_slice_plan`, `unnumbered_slices`, `no_such_slice`, `nothing_left`, `plan_unreadable`, `no_such_record`, `record_used`, `order_missing`, `not_what_was_said`, `session_busy`, `check_failed`.

**`carry_stop`** takes `mandate`: `stopped`, `unchanged` or `rejected` (`malformed`, `no_such_mandate`). It names the run that goes on.

**`list mandates`** gives those that stand or are held, and with `--all` the ended ones too: the parts of D1, the state and its reason, the step with its run and since when, how many steps are left, whether the session lives, and the case. It also says when `stand_in_decides` is off, since no step is given then.

**The page** may call `list` with `mandates`, `carry_stop`, and `give_mandate`, which only the page has: the session, the initiative, the parts, and a key that makes a second press find the first.

**Steps on the door:**

| Step | Takes | Gives |
|---|---|---|
| `mandate_terms` | The caller's project, the parts, the `said` numbers | Why there can be none, the mandate that the same call gave already, or the records, the carrier, the check's model, its time and cost limits |
| `mandate_give` | The same, how many steps are left, the door | The mandate, or why not. The hub copies the words from its own records |
| `mandate_look` | The conversation | The mandate or null, what he wrote on the page since, the last entry read, the check's model, its time and cost limits |
| `mandate_next` | The mandate's number, the plan, the runs, the reading, the last words read, whether he typed after them, the start of the session's last message | D5's outcome, with the mandate as it is now, and the step when one is claimed |

`case_open`'s terms gain `mandate`, as `mandate_look` gives it.

**`needs_you`**: `stalls` gains `mandate`, between `run` and `session`, for a mandate's hold and for any case that one waits for. `case` gains `mandate`, null or its number, initiative, step and steps left. `commands` of a mandate's case are `amoeba carry-stop 3`, and for `session_ended` the command of D9 first, with `run_on` its machine. For a case that its session handed over, `amoeba carry-stop 3` stands in the place of the dismissal. A paused run that a hold is about is not listed beside it. The measure (324, D8) goes on counting questions of agents only.

**`answer`**: the rejection `page_only`, and in the result's `case` the key `stays_open`, true for his own words to a held mandate. **`dismiss`**: `mandate_waits`. **`inbox`**: `UserMessageView` gains `mandate`, the one whose first record is that message.

**The server's instructions** gain: "When the user tells you to carry on with an initiative, find the number of their message with `said` and call `carry_on` with exactly what they said, every place to stop included, then end your turn. Start no step yourself: Amoeba gives each one at the end of a turn. A message under `user_messages` with a `mandate` has recorded it already. When they change it, call `carry_on` again; when they end it, `carry_stop`."

### Database / Storage Schema

Migration `031_mandates.sql` adds two tables and rebuilds `cases`, whose `CHECK`s SQLite cannot widen in place. It follows the store contract's procedure, as `030` did: every row, column, index and the next case number are kept, and the owner triggers are made last.

**`mandates`**: `mandate_id`, `member_id`, `initiative`, `directory`, `machine`, `conversation_id`, `work_order`, `through_phase`, `last_slice`, `stops` (JSON: slice, phase, when passed), `conditions` (JSON), `said_ids` (JSON), `first_said`, `words`, `given_via`, `given_at`, `state`, `hold_reason`, `hold_detail`, `hold_run`, `hold_also` (JSON: the other stuck runs he was asked about), `end_reason`, `ended_via`, `state_changed_at`, `closes_at`, `last_entry`, `last_page_said`, `lost_at`, `steps_left`, `owner_id`. `steps_left` is as of the last look, since the hub has no plan to count from. `hold_run` is the run that a hold is about, or null; while the mandate is held, "Needs you" leaves out that paused run. It stays when he lifts the hold on the page, since the lift and the next look are two calls, and through a later hold that is about no run. That run holds the mandate again only once it was seen in another state, or was claimed again.

- One mandate that has not ended for each member and initiative, and one for each conversation: two partial unique indexes. `first_said` is unique.
- A hold has a reason exactly when `held`, an end exactly when `ended`.

**`mandate_steps`**: `step_id`, `mandate_id`, `slice`, `phase`, `attempt`, `run_id` (the same for an attempt that resumes a run), `state`, `given` (1 or 2: how often the same command was given, row 8), `claimed_at`, `ended_at`, `owner_id`. One row for each mandate, slice, phase and attempt, and at most one `claimed` for each mandate.

**`cases`** gains `mandate_id`, set exactly for the entry point `mandate`. It is the one link between a hold and its case, and a mandate has at most one case of the reason `mandate_held` that is not closed (a partial unique index). New values: the entry point; the reasons `mandate_held` and `mandate_ended`; the end `moved_on`, with no words and no door. What reads "the case before this one" of a conversation (324, D6) skips these, so a hold between two questions does not take a reply's leave away.

**Adoption.** `STORE_TABLES` lists both tables as `RECORD`, so they are counted, brought along when a laptop joins, and deleted by `hub empty`. `mandates.machine` holds the machine's name, so the load renames the copy's `local` in it, as it does for `cases`.

The PM's live store is designated for migrations. The hub takes its usual backup first, `scripts/update_live.py` takes one on a machine with no hub, and `docs/hub-setup.md` has the restore. An older release does not open the migrated store.

### UI Specifications

A hold is an entry of "Needs you" like any other case. It comes after what stalls a run and before what stalls only a session (`stalls`, above). The mandates themselves have a section of their own, "Carrying on", after "Needs you" and no part of it, and the session's page has the form:

```
Carrying on
  320 · amoeba · on macbook                               [ Stop ]
  build of 326 · running for 41m · 8 steps left
  each slice end to end, to the last merge · stops before 328
  "carry on with 320, each slice end to end, …" said 12 · session

  140 · trading-data · on macbook                         [ Stop ]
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

- The section is on the page of "Needs you", and is read with it every five seconds. The state of the last step is said as `list mandates` says it ("build of 326 given 41m ago"). What came of a stop stays in the section once the mandate is gone from it.
- "Stop" asks once more, and says that the run under way goes on.
- The form is shown as he has filled it in. No order is chosen beforehand, and the button waits for one. It has places to stop before a slice only; a stop before a phase of a slice, and a condition, are said in the session. For a session that is behind, or that no hook reports for, the reason stands in its place.
- The entry of a hold says "stalled: carrying on with 320, 8 steps left".

`amoeba list mandates` prints the same section, and with `--all` the ended ones with how they ended. No initiative is named beside its number: the hub has no plan to know its name from.

## Integration Points

### Provides to Other Slices

- **326:** the claimed step and its run, for its trigger; `session_ended` with its command, which the wake replaces, and the carrier that a new session takes over.
- **327:** nothing here is a decision, so nothing of it can be overruled. He stops the mandate.
- **328:** the hold `run_paused`, which a judged pause makes rare.
- **329:** row 2 of D5. A case about what a run left undone is opened after the claim of its step, and 329 adds the cases of the claimed step's run to those of the session.

### Consumes from Other Slices

- 271's records. With no hook that records words, an agent has no number to give, and the page is the way.
- Squadron and Context Forge. When either cannot be read, the mandate is held and says which.

## Success Criteria

### Functional Requirements

Each step of the walkthrough gives what it expects, and each of the Test Cases has a test. Beyond those:

- `phases` too carries the fixture plan from the first design to the last merge with one instruction, no question and each step started once.
- An agent that asks to release while a mandate stands gets a case, and no step is claimed until he has dealt with it.
- Every hold and every end of D5 to D9 is reached from a fixture, and each ends without a file being edited.

### Technical Requirements

- `DOOR_VERSION` is 15 and the schema version 31. A store at 30 migrates with every row, index and the next case number kept (`tests/store/test_migration_031.py`, from a new fixture `schema_30.py`).
- A test holds that the prompts of the judge and the check are unchanged when there is no mandate, and that the replay's hash is too. With `--mandate` the sample meets the bar of D10.
- **Load.** With fifty sessions, ten of which carry a mandate, `mandate_look`, `mandate_next` and `needs_you` stay under `MAX_CALL_SECONDS`, and `mandate_look` reads by its index alone. The sweep with 200 mandates stays under it too.
- A test names each `HoldReason` and holds that it has a text, a rule for lifting and a part of the list.
- The tests that pin what changes are updated with it: the vocabularies and the page's, the tables and columns, the served operations and tools, the contract docs, the door version, the files in the wheel (`mandate_give.md`, `mandate_read.md`, `mandate_instructions.md`), the import rules.
- Format, lint, typecheck and tests pass for Python and for the page. No test calls a model, except in the live tier.

### Integration Requirements

- A machine on door version 14 is refused by the upgraded hub with the text that says to upgrade it.
- Decisions, cases and answers in a session with no mandate behave as before: their tests pass unchanged, but for the new keys.
- A laptop that joins a hub brings its mandates along under its own machine name.

### Verification Walkthrough

Run whole on 20261231, in zsh, at the end of Phase 6; each step printed what it says here. It uses a throwaway home and never the live hub. Steps 2 to 8 are one story: run them in order, in one shell, and end with step 11. They call no model and take about three minutes. That home does not hold Squadron's records, so paused runs that this machine really has are listed under "Only you can do" in every list below. They are not of the walkthrough: leave them alone. This slice adds:

- `tests/carry_fixture/make.sh DIR NAME`: a repo with the initiative 100, three slices (100, 101, 102), its own `P4`, `P5` and `P6`, each a single `checks` step, and this repo's copy of the guide, without which `cf` answers no gate. The command of that step, `advance.py`, reads from `sq runs list` which pipeline and slice it is in and writes that phase's files with a passing review. For a slice named in `.no-move` it writes nothing. So no model is called. Two things of Squadron's shape it: the key in `.squadron.toml` has to be in quotes, `"checks.commands" = […]`, and commands that passed are not run again while no code has changed, which a document is not. So `.squadron.toml` is a link to a document of the fixture, in which `advance.py` changes its own command each time. Each `sq` command in a fixture also prints that its pipelines override the built-in ones and lack their steps. That is as it should be.
- `tests/carrying_session.py SESSION`: ends the session's turn through the hook. When it is given a step it runs the command it was given, waits for the run and ends the turn again, until nothing is given. It prints a line for each step and `turn ended`. `--steps N` stops it when the run of the N-th step has ended, before it ends that turn. `--reads` is handed to the first end of the turn. Its other options are those of `stand_in_turn.py end`.
- `tests/stand_in_turn.py carry SESSION …`: runs `amoeba carry-on` with the fixture `claude`, whose reading of his words is given by `--reads-order`, `--reads-stop` and `--reads-nothing`; `--reads go_on|hold|neither` on `end` is that of D8.

1. **The tests.**

   ```bash
   uv run pytest tests/operations tests/store tests/cli tests/upstream -q -k "mandate or carry or gate_read"
   ```

   Expected: all pass (882 passed, in about a minute).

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

   Expected (the script prints what `amoeba` printed and then its exit code): the first, `rejected: not_what_was_said`, `by the user's words it stops before 102: "stop before 102"` and `exit 1`. The second, `given: 100 · carry-fixture · on local · mandate 1`, `stops before 102`, `End your turn now: Amoeba gives the first step then.` and `exit 0`. The list has it with `no step yet · 9 steps left`.

4. **It carries on to the stop.**

   ```bash
   carry one; "$A" needs-you; sq runs list --all --project . | grep -c amoeba-m1
   ```

   Expected: six lines, `100 design: done` to `101 build: done`, then `turn ended`. The list has one case, "Stopped before 102, as you asked. Go on with its design?", stalled: carrying on with 100, 3 steps left. The count is 6.

5. **Only he can lift it.**

   ```bash
   "$A" answer case:1 --recommended; echo "exit $?"
   turn say one "Yes, go on with 102."; carry one --reads go_on; "$A" list mandates --all
   ```

   Expected: `rejected: page_only` and exit 1. Then `102 design: done`, `102 tasks: done`, `102 build: done`, `turn ended`, and mandate 1 `ended <1m ago: nothing was left to do`.

6. **A step that does not move the plan,** in the other order, on a second fixture:

   ```bash
   cd "$(dirname "$FIXTURE")"; bash "$REPO/tests/carry_fixture/make.sh" two carry-two; cd two; "$A" add
   echo 101 > .no-move; turn say two "Carry on with 100, all designs first, then tasks, then builds."
   turn carry two 100 --said 3 --order phases --reads-order phases
   carry two; carry two; "$A" needs-you; "$A" list mandates
   ```

   Expected: `100 design: done`, then `101 design: not moved` and `turn ended`. The second `carry` starts nothing. The entry says "The run of 101's design ended, and the plan has not moved: there is no design.", and the list has the mandate as `held`, with that question as its case 2.

7. **He says to go on, then to wait, then stops it.**

   ```bash
   rm .no-move; turn say two "Try it again."; carry two --reads go_on --steps 1
   turn say two "Wait with the rest."; carry two --reads hold; "$A" list mandates
   "$A" carry-stop 2; carry two; "$A" list mandates --all
   ```

   Expected: `101 design: run completed`, as attempt 2; `--steps 1` stops there, before the turn ends. The next `carry` ends that turn: the step is done, nothing is started, and the mandate is `held`, with the question `You wrote "Wait with the rest.". Carry on with 102 as recorded?`. After the stop it is `ended <1m ago: stopped from a terminal`, its case is closed, and the last `carry` prints only `turn ended`.

8. **A session that has ended.** No `amoeba-mcp` runs for it, so it is gone already. Its time is moved back in the throwaway store, and recording a message in another session sweeps:

   ```bash
   turn say three "Carry on with 100, all designs first."; turn carry three 100 --said 6 --order phases --reads-order phases
   sqlite3 "$AMOEBA_HOME/amoeba.sqlite3" "UPDATE mandates SET lost_at = '2026-01-01T00:00:00+00:00' WHERE state = 'standing'"
   turn say other "Anything."; "$A" needs-you
   ```

   Expected: under "Only you can do", "The session that carries initiative 100 is not running. Start it again to go on.", with `cd … && claude --resume … 'Carry on with initiative 100.'`.

9. **The page.** The tests sign in, give a mandate to a live session, lift a stop with "Do this" and stop one:

   ```bash
   cd "$REPO" && uv run pytest tests/browser tests/hub -q -k "mandate or carry"
   ```

   Expected: all pass (16 passed, in about 90 seconds). It needs the built page (`pnpm build` in `page/`) and the browsers (`uv run playwright install chromium webkit`). `tests/browser/test_mandate_page.py` is the story above, and the form and the section at a phone's width in Chromium and WebKit. `tests/hub/test_mandate_across_machines.py` has two machines that ask at once, of which one claims the step.

10. **Real models, a real session.**

    ```bash
    AMOEBA_LIVE_CHANNEL_MODEL=sonnet uv run pytest tests/live/stand_in/test_mandate_live.py -q
    ```

    Expected: all pass, and none is skipped (33 passed; the real session alone took 54 s). It spends money, so the live tier has no default model: with `AMOEBA_LIVE_CHANNEL_MODEL` or another of its variables unset (`tests/live_settings.py`), pytest ends with an error that names it. A real model finds the order, the extent and every stop in 18 invented instructions, and reads "wait", "go on" and other work apart. A message that only asks whether to go on needs `nothing`. A real Claude Code session, told to carry on with the fixture plan, records it, ends its turn, and starts and watches two steps.

11. **Clean up.** Only the runs of the two fixtures are pruned, one by one, so that with none left nothing is: `sq runs prune --yes` with no id would prune others.

    ```bash
    cd "$REPO"; T=$(basename "$(dirname "$FIXTURE")")
    for run in $(sq runs list --all --json | "$PY" -c "import json,sys; print(*[r['run_id'] for r in json.load(sys.stdin) if '/$T/' in (r['working_directory'] or '')])"); do sq runs prune "$run" --yes; done
    cf project rm carry-fixture --yes; cf project rm carry-two --yes
    rm -r "$AMOEBA_HOME" "$(dirname "$FIXTURE")"
    cf project list | grep -c "carry-"; sq runs list --all --json | grep -c "/$T/"
    ```

    Expected: 0 and 0 (`grep -c` that counts 0 exits 1).

12. **The replay,** on the PM's Mac, where the set is:

    ```bash
    unset AMOEBA_HOME
    uv run python -m replay run --sample --mandate --model sonnet --check-model opus \
      --seconds 90 --judge-cost 0.5 --max-cost 40 --compare 20261231T071544Z
    ```

    Expected: it meets the bar of D10. It took five minutes and about $24. A run that stops at its limit prints the command that goes on with it. The third run, `20270101T021517Z`, met the bar: 0 wrong orders and 31 needless questions, against 0 and 32. The first had 33 needless questions, and the second 1 wrong order and 33; the wording was mended after each. Runs of one wording differ by one or two needless questions, so a run that misses by one is no proof of a fault. The counts are in the plan's notes.

### Test Cases

- He names no order and one slice is left: given as `slices`, with no question.
- "Do the designs of 325 and 326": extent `design`, last slice 326.
- He says it in one session and an agent in another calls `carry_on` with the number: the first session is the carrier.
- The record is 10 seconds old and not there yet: `no_such_record`, and the text says to try again.
- He withdraws the mandate while its run goes: nothing more is claimed, and the run finishes.
- He gives a second mandate for the same initiative while a run goes: the first is `replaced`, and the second waits for that run (row 6).
- He gives one while the first is held: the first's case closes as `moved_on` with it.
- `carry_on` with 4 `said` numbers, 51 stops, 11 conditions or one of 501 characters: `malformed`, with the field and its limit, and nothing is recorded.
- The hub is down at `carry_on`: `HubUnreachableError`. The same call again gives the mandate, or `unchanged` when the first had arrived.
- The page's give is pressed twice: one record, one mandate, one message.
- The same record is named again after the mandate was stopped: `record_used`.
- The plan has an entry with no number: `unnumbered_slices` at the giving.
- Such an entry is added after the giving: held as `unnumbered`, and nothing is claimed for slice 1.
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
- He types "wait" and the claimed step is done by then: the step is `done`, the mandate is held as `he_wrote`, and nothing is claimed.
- He types "wait" or "thanks" in a held session: it stays held, and its case stays open, the same one.
- A condition he named holds: the session starts nothing and says so. The step is given once more, and then the mandate is held as `not_started`, with what the session said.
- The session hands a question over after a step, in the turn that the step began: it is judged, and is not `other_hook`. After another hook's block it still is.
- A question that was open before the last claim: the next step is claimed all the same.
- A hold's case reaches its `closes_at`: the mandate ends as `aged` in the same sweep, and the session gets no notice that its question aged.
- The checkout has an integration branch, and the slice is merged into that and not into `main`: the build is done.
- The run list cannot be read, twice: `unreadable`, naming it, and nothing is claimed.
- He types "stop" and the reading of it fails: held, and the next turn's end reads the "stop" and holds as `he_wrote`.
- A case that a mandate waits for is dismissed, from any door: `mandate_waits`, and it stays open. After `carry_stop` the hold's case is closed, and the other can be dismissed.
- That case is never answered: it and the mandate end by age together, and one new case says that carrying on has ended.
- `stand_in_decides` is off: nothing is claimed, the page says so, and once it is on again the next turn's end goes on.
- The hub is down at a turn's end: nothing is claimed, stderr says so in the carrying session, and other sessions print nothing.
- The hook is killed after the claim, or the reply of `mandate_next` is lost: the next turn's end gives the same step.
- The mandate is stopped between the look and the claim: nothing is claimed.
- `cf` fails once: read again. It fails twice: `unreadable`, and the next turn's end lifts it.
- The checkout's path has a space and a quote: the commands of a step and of `session_ended` work when pasted into a shell.
- His words hold markup or control characters: shown as text on the page and in the list.
- A merge decided for the slice the mandate is on: delivered. For another slice, or a release: withheld.
- A session with the hook and no `amoeba-mcp` watches a build for two hours: no `session_ended` while the machine reports the run as running. It comes `session_silent_seconds` after that with no turn's end, and is lifted by the next one.
- `/clear` in the carrying window: another conversation, so the mandate counts as gone.
- `amoeba rm` of the member: its mandate ends as `member_removed`, and a hold's case closes with it.

## Risk Assessment

### Technical Risks

- **It starts work with nobody watching.** A stop that was misread, or a condition that the session judged wrongly, costs a run he did not want.
- **The session may not do as told:** start another step itself, or stop watching.
- **A long mandate fills the session's context,** and `/compact` drops what the step said.

### Mitigation Strategies

- A stop is looked for by a model that does not know what the agent recorded, doubt keeps it, and code compares. A step costs at most one phase of one slice, is on its own branch until reviewed, and one press stops the rest.
- A run it started itself is seen in Squadron's list, and the plan alone says what is done.
- Every step says everything that is needed to carry it out, and the hub keeps the rest.

## Implementation Notes

### Development Approach

Each part leaves everything working: storage first, then the pure rules and the readings of `cf` and `sq`, the operations, and the hook, from which on steps 2 to 7 of the walkthrough work. Then the holds and what lifts them, the grant with its replay, the page, and last the load case, the live tests and the contracts.

### Operator walkthrough

Done as the PM running it. Every hold, its way on and its end are in D7 to D9. What those leave out:

| Moment | What happens | Way on |
|---|---|---|
| Upgrade | Hub first, which migrates; then each machine with `amoeba init`; sessions are restarted | A machine not yet upgraded is refused, with the text that says to upgrade it |
| The hub is down | No step is given, and the session says why | It goes on at the next turn's end after that |
| He wants none of it | `stand_in_decides: false` on the hub | Set it to true |
| Going back a version | The older release refuses the migrated store | `docs/hub-setup.md`, "Go back a version" |

One dead end was found and closed: a question he dismissed would leave the mandate waiting with nothing to answer (D7).

### Special Considerations

- **Another agent's text.** `hold_detail` may hold the start of an agent's message or a pause's reason. It is shown under the notice that `needs_you` has, and no model of the grants sees it.
