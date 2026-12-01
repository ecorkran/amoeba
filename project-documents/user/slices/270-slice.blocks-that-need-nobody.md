---
docType: slice-design
slice: blocks-that-need-nobody
project: amoeba
parent: user/architecture/260-slices.the-hub.md
dependencies:
- 144
- 223
- 268
interfaces:
- 320
dateCreated: 20261201
dateUpdated: 20261201
status: not_started
turns: 49
promptTokens: 5906223
cachedTokens: 5652542
cacheWriteTokens: 253611
completionTokens: 56641
durationSeconds: 604.8
costUsd: 7.454817
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 7.454817400000001
    completionTokens: 56641
---

# Slice Design: blocks-that-need-nobody

## Overview

Agents stop and hand the user choices that are not the user's. On 20261130 the PM walked into a paused run in five of five projects, each waiting on an answer the agents already had (`ecorkran/amoeba#49`), and design sessions park 10 to 20 already-decided lists a day on him (`ecorkran/amoeba#50`).

This slice gives Amoeba one rule for what is the user's, and applies it at the two places a stop reaches the user:

1. **A paused pipeline run.** `amoeba handle-pause` judges the stop with the answering pair. A stop that is not the user's is answered with the option the asking agent or a monitor named, or with one the slice's documents settle, and the run is resumed.
2. **The end of a session's turn.** The stand-in applies the same rule to the closing message, including a `pending-pm` list and a monitor's "needs you".

A stop that is the user's still reaches the user, after the work that does not depend on it. Everything decided without the user is recorded and listed by `amoeba status`.

## Value

User value. The user stops being the relay between two agents that already agree. A run whose stop needed nobody keeps going, and the user reads what was decided instead of answering it.

## Technical Scope

Included:

- The rule, defined once (`operations/stop_rule.py`), used by the answering pipeline and the stand-in.
- `handle-pause`: the full text of the stop, two new reply kinds from the answering pair (`option`, `hold`), `awaits_human` pauses that come from a `BLOCKED:` line, and `--recommend`.
- The stand-in: the rule, the sort of a list handed to the user, and a store record of each hand-off it settles.
- `status`: a **Decided without you** section. `mark-read` clears it.
- A migration, the door version, and the contract documents.

Excluded:

- **No change to Squadron.** Three things the slice plan gave to Amoeba are already done by Squadron 0.24.47 (D1) and are not built here.
- **A pause for pending decisions in a design** (Squadron's `check_decisions`, before an implement step) is recorded and shown, not cleared: no agent runs when that step resumes, so an answer has nobody to act on it (D7).
- Checkpoints of kind `usage_limit`, `loop_exhausted`, `interactive_checkpoint` and `parent_conflict`, and failed runs. They are skipped as today.
- No config key. The rule is fixed in code; changing it is a code change.

## Dependencies

### Prerequisites

- The answering run (144), pause handling (223, 262), the stand-in (built 20261121) and the start gate (268): all complete.
- Squadron 0.24.46 or later for a writer's question to arrive as a pause (D1). On an older Squadron this slice changes nothing for such a run: it fails as before.
- None of 264 to 267.

### Interfaces Required

- `sq runs wait --json`: `checkpoint.kind`, `checkpoint.reason`, `checkpoint.question`, `checkpoint.step`, `checkpoint.paused_at`.
- Squadron's run file (`schema_version` 5): the paused step's `action_results[].outputs.response` and `metadata.agent_question`.
- `sq run --resume <id> --instructions <text>`, which dispatches a step again after an `awaits_human` or `agent_question` pause.
- The slice's task files in the run's checkout, at `project-documents/user/tasks/{slice}-tasks.*.md` (`PLAN_ROWS` in `answering/source_reads.py`).
- The served-operation path (`run_served`, in process or through the door) for the stand-in's record.

## Architecture

### Component Structure

| Module | Change |
|---|---|
| `operations/stop_rule.py` (new) | `HoldReason`, the rule text, the fixed answer texts. Pure. |
| `operations/stop_text.py` (new) | Builds the text of a stop from local files. Client side. |
| `upstream/squadron/run_file.py` | `read_paused_reply`: the paused step's full reply. |
| `answering/answering.yaml`, `pipeline_file.py`, `inputs.py` | `rule.md` as a fourth prompt file; the two new reply kinds in both prompts. |
| `answering/artifacts.py`, `decide.py`, `values.py` | Parse and decide `option` and `hold`; three new `DeclineReason` values. |
| `operations/pause_observed.py`, `pause_eligibility.py`, `pause_claim.py` | `awaits_human` is handled; the stop text and the recommendation reach the scratch. |
| `operations/steps/settle.py`, `steps/pause.py`, `answering/gate.py` | The basis of an answer, what the screen reads, the re-claim step. |
| `operations/stand_in.py`, `cli/stand_in_command.py` | The rule in the prompt, the hand-off words, the record before the block. |
| `operations/record_clear.py` (new), `store/session_clears.py` (new) | The served operation and its table. |
| `operations/status.py`, `status_models.py`, `cli/render/waiting.py` | The **Decided without you** section. |
| `operations/mark_read.py`, `store/decisions.py` | The second marker. |

### Data Flow

A pipeline pause:

```
sq run pauses ──> amoeba handle-pause <run_id>            (hook, or by hand, or --recommend)
  poll ──> kind agent_question | awaits_human
  stop_text: full reply | BLOCKED lines + their tasks  (+ the recommendation)
  scratch: question.md  passages.md  not_authorized.md  rule.md
  answering run:  answer step ──> answer.json   check step ──> check.json
  decide:  answer | option        ──> question_settle ──> resume with the answer
           hold, with work first  ──> question_settle ──> resume up to the held step
           hold, nothing first    ──> waiting_on_pm (held_for_user)
           decline, or a failed check ──> waiting_on_pm, as today
```

A session's turn end:

```
Stop hook ──> amoeba stand-in
  closing message hands something to the user ──> model, with the rule
  settled ──> write the start-gate marker ──> record_clear ──> print the block
  for_pm  ──> nothing printed; the turn ends
```

### State Management

No new question state. One new transition and one new table. Every state and limit, and how it ends:

| State or limit | Ends by |
|---|---|
| `claimed` (also after a re-claim) | Settled by its answering run; a stale claim is restarted or settled as today (223 D7, 262 D10). |
| `answered`, resume not done | The resume claim, as today (262 D6). |
| `waiting_on_pm` with `held_for_user`, `no_blocked_line` or `option_not_named` | `amoeba answer`, `amoeba dismiss`, or the close sweep when the run moves on, as every waiting question does today. |
| A run resumed up to a held step | It pauses again at that step, as a new question. If it never reaches it, the run ends and nothing waits. |
| `answer_limit` reached (3 in the starter config) | The next stop of that run waits on the user as `answer_limit_reached`, as today. This bounds a run that keeps stopping. |
| One recommendation per question | A second `--recommend` is skipped as `waiting_on_pm` and writes nothing. |
| A `session_clears` row | Deleted, read or not, once older than `prune_after_days`, in the transaction that records the next one. With no new record nothing grows. |
| An unread entry under **Decided without you** | `amoeba mark-read`, or the age limit above for a session entry. An answer row is kept, as answers are today, and leaves the section at `mark-read`. |

Nothing is written under `~/.config`. The new table is in the store; the scratch and logs are where they are today.

## Technical Decisions

### D1 — What Squadron already does, read 20261201
Status: decided

Read from the Squadron checkout at 0.24.47 and from `squadron#406` (closed 20261201):

- A dispatch that writes no artifact but says anything pauses the run as `agent_question`, whatever its punctuation (0.24.46). Only an empty reply fails as `artifact_missing`. So the slice plan's "Amoeba reads the step's output and treats a question there as a pause" is not built: the pause already arrives. The plan entry is edited to say so.
- A `BLOCKED:` line that names none of the five reasons no longer pauses a run: the implementer is sent back to the task. One that matches a reason by keyword pauses as `awaits_human`. The match is a word list (`access`, `auth`, `token`, `merge` and so on), so many of these are still not the user's. Those are this slice's.
- `sq:monitor` now clears and resumes `awaits_human` and review pauses outside its own hold list. It has no instruction left against resuming a run that waits on the user. It has no rule for an `agent_question` pause, and its hold list has a sixth item ("anything else that reaches outside this machine") that Amoeba's rule does not.
- After an `awaits_human` or `agent_question` pause, `sq run --resume` dispatches the step again, with `--instructions` prepended.

The task breakdown re-reads these four against the installed `sq` before it relies on them.

### D2 — The rule
Status: decided

`operations/stop_rule.py` holds `HoldReason` (`spend`, `access`, `release`, `irreversible`, `contract`) and one text, `HOLD_RULE_TEXT`, which says:

- A stop is the user's only when going on needs one of: spending beyond what is authorized; credentials or access this machine does not have; a deploy, a release, or a merge or push to the default branch that nobody authorized; an action that cannot be undone; a change of scope or of another slice's or repo's contract.
- These are not a change of scope: a correction that makes a slice's own design or task text match its code, its tests or its measurements; an edit to a parent document that the design has already decided; a precondition this machine cannot run; a defect in the slice's own code.
- A standing answer or rule that reserves the situation for the user is followed: the reply is a decline.

The text is written to the scratch as `rule.md` and is in the stand-in's prompt. Neither prompt restates it. The five reasons are the repo's `BLOCKED` list; the list is not read from `CLAUDE.md` at run time, because a rule the user cannot see change must not change with an edit to a rules file.

Rejected: a word list like Squadron's. It is what lets "cannot access the branch from this checkout" through as `access`.

### D3 — The text of a stop
Status: decided

Squadron prints the last 400 characters of the agent's reply as the question. A question with two options and a recommendation is longer than that, so the pair cannot see which option was named. `operations/stop_text.py` builds what the pair is given, and `question.md` holds it in place of the tail:

- **`agent_question`:** the paused step's full reply. `read_paused_reply(runs_dir, run_id, step)` returns `outputs.response` of the newest action in the checkpoint's step whose `metadata` holds `agent_question`. It checks `schema_version` as the reader does today. When the file has no such reply, the text is the tail under one line saying only the end of the reply is available, and the calls log says so.
- **`awaits_human`:** each `BLOCKED` line in the slice's task files, read from the working tree (an implementer's note is often uncommitted), each with the task item it sits under, then Squadron's `checkpoint.reason`.
- **A recommendation** (D8), when one was given, under its own heading that says a monitoring agent wrote it.

The end of the text is kept and it is cut to `STOP_TEXT_MAX_CHARS` (12,000, the stand-in's bound for a closing message). The stored `questions.question` stays what it is today: the tail, or for `awaits_human` the checkpoint's `reason`, cut to the stored bound. So the question's key, the precedent passages and `decisions` do not change.

The `BLOCKED` parser accepts what Squadron's accepts: any indent, a blockquote, a bullet with or without a checkbox, bold or italic, and `:` or a dash after the word. Its fixtures are the lines from #49's cases 4 and 5 as written.

### D4 — What the pair replies
Status: decided

`answer.json` gains two kinds beside `answer` and `decline`:

```json
{"kind": "option", "answer": "<the option, as an instruction>", "quote": "<the words that name it>"}
{"kind": "hold", "reason": "<a HoldReason>", "item": "<what is the user's>", "first": "<work to do before it>"}
```

`first` is null when nothing can be done before the held item.

The answer step is told: when the stop is on the rule's list, reply `hold`; otherwise, when the stop text names an option as the one to take, reply `option` with the words that name it; otherwise answer from the passages with citations, as today; otherwise decline.

The check step is told what to refuse for each kind. For `option`: the stop is on the list, the quote does not recommend that option, or the answer adds work the option does not hold. For `hold` with `first`: the first work depends on the held item, or is itself on the list.

`decide_answer` adds, after its existing checks:

- `hold` with no `first`: declined as `held_for_user`, with the reason and item as the detail. The check's verdict is not read: a wrong hold costs one answer from the user.
- `hold` with `first`: confirmed when the check says yes. Otherwise `held_for_user` for the whole stop.
- `option`: the quote must be found in the stop text, compared with whitespace collapsed and case folded (the gate's `_normalize`). Not found: declined as `option_not_named`. Found: confirmed when the check says yes, else `check_said_no`.

The quote check is what makes "an option the asker named" a fact and not the model's word. The settle reads the stop text from the scratch's `question.md`, so a later caller can settle a dead claim.

A hold reason outside `HoldReason` is `artifact_malformed`, as any bad reply is.

### D5 — Settling and resuming
Status: decided

`QuestionSettleRequest` gains `basis` (`passages`, `option`, `hold_first`) and, for `hold_first`, the reason, item and first work. `AnsweringEvidence` gains `basis`, `quote` and `hold_reason`; it is stored as JSON, so no column changes.

- The stored answer for `hold_first` is built on the hub from one template in `stop_rule.py`: the item is the user's and is not decided; do the first work now; then stop at the item and ask only that.
- The reserved-term screen reads the stored question and the answer for `passages` and `option`, as today. For `hold_first` it reads only the first work: the question names the held thing by design, and what must not be authorized is the work done now.
- The answer limit is unchanged and counts all three.
- The resume instructions for an answerer's answer end with one fixed sentence set from `stop_rule.py`: make the change; update the design or task text to match; write one line under the task saying what was decided and why; remove a `BLOCKED` line this answers. A PM answer's instructions are unchanged.

Amoeba runs `sq run --resume <id> --instructions <text>` itself, as it does today. The start gate (268) reads a session's shell commands, so it does not apply. Resuming a paused run is not starting one.

### D6 — A stop that is the user's waits alone
Status: decided

`hold` with `first` resumes the run with the first work and the instruction to stop at the held item. The run pauses again there. That pause is a new question; the pair replies `hold` with nothing first, and it waits on the user as `held_for_user`. `status` shows it under what needs the user, with the reason and the item. In #49's case 5 the first work is the fetch, the restore of the note and the review, and the held item is the merge.

Rejected: Amoeba holding the step itself. Only the run's agent knows which of its steps depend on the item.

### D7 — `awaits_human`
Status: decided

`classify_run_only` takes its kinds from one set, `HANDLED_KINDS` (`agent_question`, `awaits_human`). For `awaits_human` the observed question is the checkpoint's `reason`, in `handle-pause` and in `status` alike, so a missed hook shows as **Paused, not handled** with the command, as an agent question does.

After the membership checks, `handle-pause` looks for `BLOCKED` lines in the slice's task files:

- **Found:** the claim path runs as for an agent question.
- **None found** (the pending-decisions check, or a line already removed): the question is inserted as `waiting_on_pm` with `no_blocked_line` and Squadron's reason as the detail. No answering run is started.

The second case is the one stop this slice records and does not clear. Squadron's `check_decisions` is the first action of the implement step and runs no agent, so a resume with an answer pauses again. Its exits are the ordinary ones: the user (or a session the user asks) decides the items in the design, then `amoeba answer` or `sq run --resume`. The design session's own `pending-pm` list is caught earlier, by the stand-in (D9).

### D8 — A monitor's recommendation
Status: decided

`amoeba handle-pause <run_id> --recommend <text>`, CLI only, run in the run's checkout.

- No row yet: the claim path, with the text in the stop text.
- A row `waiting_on_pm` whose reason is not `held_for_user`, `no_blocked_line` or `answer_limit_reached`, and with no recommendation stored: one step, `question_reclaim`, moves it to `claimed` with a new answering run id and stores the text in `questions.recommendation`. The pair then runs as for any claim. A lost race is `already_claimed`.
- Any other row: handled as today, and the text is not used.

The pair can take the recommendation as an `option` (its quote is found in the recommendation part), so the answer is still the answerer's, still checked, still counted against the answer limit. The column is what lets a dead claim be restarted with the same text.

Rejected: letting a monitor resume with its own instructions. In a turn the stand-in kept going, the start gate refuses `sq run --resume --instructions` (268 D2), and an answer recorded with `amoeba answer` would read as the user's.

### D9 — The stand-in
Status: decided

- **The rule.** The prompt's own paragraph on what is the user's is replaced by `HOLD_RULE_TEXT`. A fact only the user has (a password, a preference stated nowhere) stays the user's. Starting work stays the user's (268).
- **A list handed to the user** (`pending-pm` items, "needs approval", open items). The stand-in sorts it and its `settled` text tells the agent, per item: a parent-document edit the design already decided, make it and commit it with the design; an item with no question in it, delete it; a precondition this machine cannot run, drop it and write one line in the design saying the check happens when the work reaches that host; a defect in the slice's own code, fix it in the slice and file no issue. What is left is asked at the end of the turn as one plain question per item, each saying what changes with the answer.
- **A paused pipeline run handed to the user.** The instruction is to pass the recommendation to Amoeba with `amoeba handle-pause <run_id> --recommend`, go back to waiting when it resumes, and end the turn with the one held question when it reports `held_for_user`.
- **The hand-off words** gain `pending-pm`, `BLOCKED`, `needs you` and `needs the pm`, so such a closing message is judged at all.
- **Some settled, some not** needs no new verdict: the text names both, the agent does the settled part, and its next turn end is not judged (`stop_hook_active`), so the remaining questions reach the user.

The existing live cases stay as they are; D11 of agent-kit slice 102 (from #50) and the monitor's hand-off from #49's case 2 are added to `tests/live/stand_in/`.

### D10 — What the user hears
Status: decided

- **A cleared pause** is its answer row, as today. Nothing more is stored.
- **A settled hand-off in a session** is a new row in `session_clears`, written by the served operation `record_clear` (no CLI command, no MCP tool). The stand-in calls it after the start-gate marker and before it prints the block. The call makes one attempt and does not retry, so the model's 90 seconds plus one attempt's 13 stay under the hook's 120. If it fails, the stand-in prints no block, writes one stderr line and exits 1, and the turn ends: nothing is decided that is not recorded.
- **`status`** gains a `cleared` field and a **Decided without you — every program** section, placed after what needs the user. It lists the answerer's answers above the answers marker and the session rows above the session marker, newest first: when, where (member and slice, or machine and directory), the question, what was decided and why (the cited passages, the quote, or the held item), and for a pause what came of the resume. Twenty are shown; a line gives the count of the rest and `amoeba status --all`, which shows all of them. The section is not narrowed by program, because the user needs every one.
- **Clearing it.** The section ends with the command, with both numbers filled in: `amoeba mark-read --through <n> --sessions-through <m>`. `mark_read` takes either or both. A number above the last record is refused, as today. `decisions` is unchanged and still lists every answer.

Rejected: one table for both kinds, with its own marker. An answerer's answer would then have to be marked read twice.

### D11 — The migration and the door version
Status: decided

One migration, taking the next free number when the slice is built (264's design names 015 and is not built; whichever is built second takes the next number and corrects its text):

- `questions.recommendation TEXT`, null for every existing row.
- `pm_marker.last_seen_session_clear_seq INTEGER NOT NULL`, set to 0.
- `session_clears`: `seq` (autoincrement), `recorded_at` (the hub's clock), `owner_id`, `machine_id`, `session_id`, `directory`, `message` (the closing message, end kept, 2,000 characters), `decision` (the stand-in's text).

It is an ordinary migration: the hub runs it at start after its before-migration backup, and a machine that is not joined runs it on its next command. The release's live update backs the live store and config up first; `scripts/update_live.py restore` is the way back. The slice tests it against a fixture store at the previous schema.

`DOOR_VERSION` goes to 6. The `status` reply, the settle request and the `pause_begin` request change shape, and an older client would fail to parse the reply with no advice.

### Technology Choices

Nothing new. The answering pipeline stays a two-step Squadron pipeline with no tools. The stand-in's model call is unchanged.

### Patterns and Conventions

- Reply kinds, hold reasons, the handled checkpoint kinds and the new decline reasons are each an enum or a set defined once.
- The rule's wording is in one constant. A test asserts that `answering.yaml` and the stand-in's instructions do not contain the five reasons' text themselves.
- Parsers stay lenient about what surrounds a value and strict about the value, as `read_answer` and `read_verdict` are.

## Implementation Details

### API Contracts

- `amoeba handle-pause <run_id> [--recommend TEXT]`. New skip detail for a second recommendation. New waiting reasons: `held_for_user`, `option_not_named`, `no_blocked_line`. Exit codes unchanged.
- `amoeba mark-read [--through N] [--sessions-through M]`, at least one. The MCP `mark_read` tool takes the same two.
- `status -j`: `cleared` holds `pauses` (the `decisions` record shape), `sessions`, `read_through`, `sessions_read_through` and `more`.
- `record_clear`: `session_id`, `directory`, `message`, `decision`. The machine comes from the token or the install's machine. The reply is the row's `seq`.
- Step `question_reclaim`: the question's key, the new answering run id, the recommendation, the passages. The reply says applied or not.

### Database / Storage Schema

In D11. `docs/store-contract.md` gets the table, the two columns and the marker rule.

### Documents

`docs/cli-contract.md` (the commands above, the section, the stand-in's sort), `docs/squadron-hook.md` (the two kinds handled, Squadron 0.24.46, the pending-decisions case), `docs/mcp-server.md` and the server's `instructions` (one line: `status` lists what was decided without the user, and `mark_read` takes both numbers).

## Integration Points

### Provides to Other Slices

- `stop_rule.py`: 320's stand-in is held to the same list.
- `session_clears` and the `cleared` field: 320 records its own settlements there.

### Consumes from Other Slices

- 268: the stand-in's marker write, which stays first. 264 changes how the stand-in reads standing answers; `record_clear` goes through the served path either way, and the two do not overlap.
- 269: the table renderer and the section order in `status`.
- 262: the pause steps. With the hub unreachable, `handle-pause` stops at the step that got no reply, as today.

## Success Criteria

### Functional Requirements

- Replays of #49's five stops, each from its stop text as a fixture: the D5 question resumes with option 1; the slice 102 Copilot step resumes with step 7 checked off; the D6 tag correction resumes; the aeon walkthrough resumes with the reworded character; trading-data 925 resumes through the fetch, the restore and the review and waits only at the merge. None leaves a question waiting on the user before that merge.
- A writer's question longer than 400 characters is judged from its full reply, and the option it names at the start is found.
- A fixture stop for each of the five hold reasons waits on the user as `held_for_user`, and one with work before it resumes first with that work.
- An `awaits_human` pause with a `BLOCKED` line is claimed and judged; one with none is recorded as `no_blocked_line` and starts no answering run.
- `handle-pause --recommend` on a waiting question re-claims it once and the pair can take the recommendation.
- A replay of #50's D11 through the stand-in: the verdict is `settled`, its text gives the five parent edits and the dropped ghe.com check, and names no question for the user.
- Every cleared pause and every settled hand-off appears under **Decided without you** with its question, what was decided and why, and is gone after the `mark-read` the section prints.

### Technical Requirements

- Format, lint, typecheck and the full default test tier pass. The existing answering, pause and stand-in tests pass with their assertions unchanged, apart from the stand-in prompt's replaced paragraph.
- The migration is tested against a fixture store at the previous schema, with row counts.
- The live tier holds the five #49 stops for the pair and the two new stand-in cases.
- The contract documents match, checked by `tests/test_contract_docs.py`.

### Integration Requirements

- A joined fixture client and hub at door version 6 run `handle-pause`, `status`, `mark-read` and the stand-in's record through the door.
- With no client file, the same run on the local store.

### Verification Walkthrough

Draft, to be run and corrected in Phase 6. None of the new tests or flags exists yet.

**1. The slice's tests.**

```bash
uv run pytest tests/operations/test_stop_rule.py tests/operations/test_stop_text.py \
  tests/answering tests/operations/test_handle_pause.py tests/operations/test_stand_in.py \
  tests/operations/test_record_clear.py tests/operations/test_status.py \
  tests/store/test_migrations.py tests/test_contract_docs.py
```

**2. Real models on the replayed stops.**

```bash
uv run pytest tests/live/stops tests/live/stand_in
```

Expected: the five #49 stops end `resumed` (case 5 with a held merge after it), and the two new stand-in cases end `settled`.

**3. A pause cleared by hand, in a throwaway home.** `AMOEBA_HOME` points at a temp directory, and a fixture pipeline (modelled on `tests/live/pause`) has a writer step whose agent ends on a two-option question that recommends the first.

```bash
export AMOEBA_HOME="$(mktemp -d)/home" && uv run amoeba init
sq run <fixture pipeline> <fixture slice>      # pauses; the hook starts handle-pause
uv run amoeba status                            # the run is running again
```

Expected in `status`: no question under what needs the user; under **Decided without you**, one row with the question, option 1, the quoted words and `resumed`; then the `mark-read` line. Run that line; the section is gone from the next `status`.

**4. A stop that is the user's.** The same pipeline with a step whose agent asks to merge to the default branch after a review it has not run.

Expected: the first `status` shows the answer that sends it to the review; after the run pauses again, the merge is listed under what needs the user as `held_for_user`, with `amoeba answer` as its command.

**5. A monitor's recommendation.** With a question waiting as `answerer_declined`:

```bash
uv run amoeba handle-pause <run_id> --recommend "Take option 2: it keeps the measured prompt."
uv run amoeba handle-pause <run_id> --recommend "again"   # skipped: waiting_on_pm
```

**6. The session path.** Pipe a `Stop` hook document whose closing message is #50's D11 into `uv run amoeba stand-in`. Expected: a `block` decision whose reason lists the edits to make, and one session row in `status`.

### Test Cases

- A reply of exactly 400 characters, and a run file with no stored reply: the tail is used and the text says so.
- A run file at another `schema_version`: the tail is used; `handle-pause` does not fail.
- An `option` whose quote differs from the stop text only in whitespace and case: found.
- An `option` whose quote is not in the stop text: `option_not_named`, no resume.
- A `hold` with an unknown reason: `artifact_malformed`.
- A `hold` with first work containing a screened phrase: `reserved_term`, no resume.
- A `hold` with first work and a held item that names a screened phrase: resumed.
- A `BLOCKED` line as a blockquote, as a checkbox bullet, in bold, and with a dash: each found. A task titled "BLOCKED tasks cleanup": not found.
- A `BLOCKED` line in an uncommitted task file: found.
- `--recommend` on a `held_for_user` question, and a second one on any question: skipped, nothing written.
- Two `--recommend` calls at once: one re-claims, the other is `already_claimed`.
- The fourth stop of a run with `answer_limit` 3: `answer_limit_reached`.
- A resume refused because a monitor resumed first: recorded as it is today, and nothing waits on the user.
- `record_clear` with the hub stopped: no block is printed and the stand-in exits 1.
- A `session_clears` row older than `prune_after_days`: deleted by the next record, read or not.
- `mark-read --sessions-through` above the last session row: refused.
- `status -j` with nothing cleared: `cleared` is present with empty lists.

## Operator Walkthrough

Done as the user who runs it.

1. **Start.** Nothing to set up. The pause hook and the stand-in's hook are the ones already installed. After the release, the store migrates on the first command (or at the hub's start).
2. **Normal path.** A run pauses on a question that names an option. The hook answers it and the run goes on. The next `amoeba status` lists it under **Decided without you**; the user reads it and runs the printed `mark-read`.
3. **The pair cannot settle it.** The question waits, as today, with the reason. A monitoring session that has a recommendation passes it with `--recommend`, once.
4. **It is the user's.** The run does what it can first, then waits at that step. `amoeba answer` resumes it.
5. **The user disagrees with a cleared stop.** The decision is one line under the task and an edit on the slice branch, so it is changed there, in a session. To keep that kind of stop for themselves from then on, the user records a standing answer (`amoeba standing`); the pair then declines it. To keep Amoeba out of one run: `sq run --no-pause-hook`.
6. **A run that keeps stopping.** After `answer_limit` answers the next stop waits on the user.
7. **The hub is down.** `handle-pause` stops and the pause shows as not handled, as today. The stand-in records nothing, so it blocks nothing and the turn ends with the question in front of the user.
8. **A monitor and Amoeba both resume.** Squadron lets one through. The other is recorded as refused or not delivered, and nothing waits.
9. **End and clean-up.** Session rows age out. Answer rows are kept as answers are today. The scratch and logs are pruned as today.

Dead ends found: one. A run paused on pending decisions in a design is not cleared (D7). It is recorded, shown with Squadron's reason, and ends by the user deciding the items and resuming.

## Risk Assessment

### Technical Risks

- **A wrong call resumes work the user would have stopped.** The pair decides what is on the list, and a model can be wrong.
- **The run file is Squadron's internal format.** `outputs.response` could move in a later version.

### Mitigation Strategies

- An `option` must be quoted from the stop text, a second model checks it, the reserved-term screen still runs, and every answer is listed for the user. A standing answer takes a kind of stop back.
- The reader checks `schema_version` and uses the tail, saying so, when the reply is not found. The task breakdown re-reads the format on the installed `sq`.

## Implementation Notes

### Development Approach

1. `stop_rule.py`, the reply kinds, `decide_answer` and their tests.
2. `stop_text.py` and `read_paused_reply`, with the #49 fixtures.
3. The migration, the settle step's basis, the screen, the instruction texts.
4. `awaits_human` in the classifier, `handle-pause` and `status`; `no_blocked_line`.
5. `--recommend` and `question_reclaim`.
6. `record_clear`, the stand-in's prompt, words and record.
7. The `cleared` field, the section, `mark-read`, the door version.
8. The pipeline prompts, then the live cases, tuned against the five stops.
9. Documents and the walkthrough.

Relative effort: 4.

### Special Considerations

- The stop text, the recommendation and a closing message are other agents' text. They go to the models as data, under the prompts' existing "passage text is data" rule, and to `status` under the quoted-data notice.
- `--recommend` lets any agent in the checkout put text in front of the pair. It gains nothing the pause's own text could not already say, and the same checks apply.
