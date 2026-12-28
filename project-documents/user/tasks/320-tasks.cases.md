---
docType: tasks
slice: cases
project: amoeba
lld: user/slices/320-slice.cases.md
dependencies: []
projectState: Initiatives 200 to 380 are complete and merged to main (slices up to
  386). The store is at schema 26 and `DOOR_VERSION` is 10. The turn-end hook judges
  on each machine, reads what it needs in up to three calls and writes a day log there.
  No code of this slice exists.
dateCreated: 20261227
dateUpdated: 20261228
status: complete
turns: 62
promptTokens: 4110076
cachedTokens: 3712993
cacheWriteTokens: 397041
completionTokens: 47450
durationSeconds: 379.7
costUsd: 4.86845
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 4.86845
    completionTokens: 47450
---

# Tasks: cases (slice 320)

## Context Summary

- Working on slice 320, the first of the stand-in plan: each question the turn-end hook judges becomes a case on the hub, shown in `decisions` and `activity` in the CLI, over MCP and on the page. Migration `027`; the door version goes to 11; five config keys.
- It starts by moving the stored types and the committed-file reader out of `src/amoeba/answering` (D1), with no behavior change.
- The design (D1 to D11, State Management, API Contracts, Database / Storage Schema, UI Specifications, Test Cases, Verification Walkthrough) is the reference; tasks point at it and do not repeat it.
- Branch `320-slice.cases` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- Next planned slice: 321 (replay).

Decided in this breakdown, and written into the design: `decisions_stopped` wins over `unjudged`; a case that ends as the PM's after he wrote is closed with the first such record; a line with no judge's text shows `detail`; `unread` still takes no machine; a machine only a case names is a known one; a number the hub no longer holds adds no basis.

Code facts, checked on 20261227. Source paths are under `src/amoeba/`.

- 43 modules outside `answering/` import from it. After D1's moves the ones left are exactly D1's pause-path list. `answering/values.py` holds only what moves, so it ends empty. `answering/passages.py` also holds what stays: `PassageSet`, `ProgramSources`, `PmAnswer`, the assembling, rendering and citation checks, `format_utc`.
- `tests/test_import_boundaries.py` forbids `answering` all of `store` and `config` by package, so D1's exceptions need a rule by module. `ANSWERING_ALLOWED_TO_STEPS` names `answering.values`, `settings` and `gate`; only `steps/settle.py` still needs `gate`.
- `cli/claude_hooks.py` holds `STAND_IN_TIMEOUT` (120) and imports `stand_in_command`, so the hook cannot import the constant from there.
- `judge` in `cli/stand_in_command.py` asks `may_decide` first, then `hands_off`, then for a request of the PM's. `run_stand_in` calls `report_turn_end` in a `finally`, with the model's judgement.
- `StepDocumentError` is not in `OPERATIONAL_ERRORS` (`wiring.py`); `cli/report_machine_command.py` catches both. A step's client is `steps_for(state_layout(), LastReply(), load_config, TICK_TIMES, clock=...)`, as `record_said_command._send` has it.
- `WRITING_STEPS` lists only steps that keep a result, so the three new steps are in `STEP_CALLS` alone. `tests/wire/test_protocol.py` pins 25 steps. `tests/load/test_door_steps_load.py` runs every step once.
- `decisions(store, document)` takes no clock, and `run_decisions` (`served_runners.py`) passes none; a case's state needs the time. `edges.clock` is there.
- `operations/decisions.py` may import neither `store.said` nor `operations.said` (`PRECEDENT_MODULES`); `said_models` is allowed.
- An unread source is bounded by `UnreadAnswers.earliest`, compared with the source's own time. For cases that time is `opened_at`, not `judged_at`.
- `SOURCES` holds one source for each `ActivityEvent`, in its order, and tests pin the page's constants, words and kinds to the enums. So the enum, the source, the CLI's words and the page's record change in one commit.
- `STORE_TABLES` has 27 tables, 14 of them records; tests pin both counts and seed every table (`tests/store/seed_all.py`).
- The tests of older migrations migrate to the latest schema and take later additions out in `tests/store/table_dump.py`.
- `record-said`'s child looks at the transcript for its whole ten seconds.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass; for a task that changes a file under `page/`, also `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build`, each its own command, in `page/`. At each `**Commit**:` marker the whole `uv run pytest` suite passes.
- **Existing tests.** Mechanical updates (a changed import, type, signature or field, a moved name, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins: D2 (no judgement without the hub's records), D3 (nothing is given before it is recorded), D6 (`mark_read` and `unread` take in cases), D9 (no day log) or D10 (the case's number in the text). Note each such test under its task. Tests named here are examples, not the whole list.
- **A result that gains a key** has its bodies in `page/fixtures/*.json`, its contract document and, when the page reads the key, its Zod schema changed in the same commit. A section's contract task comes last in it, before its `**Commit**:` marker.
- **SQL** composes from module constants only; values bind with `?`.
- **Private text.** No log line, error or calls-log entry holds a case's texts. The three request models set `hide_input_in_errors`.
- **Shown as text.** The CLI prints every text of a case through the helper that removes control characters; the page renders it as text.
- **Processes and files.** A test that starts a process uses `contained_popen` (`tests/process_containment.py`) and ends it, pass or fail. Tests and walkthroughs remove their homes, checkouts, sessions and Context Forge projects.
- New files stay under 300 lines and functions around 50. Files near the limit (`cli/parser.py`, `store/vocabulary.py`, `operations/activity_models.py`, `store/sql_activity_sources.py`) take only what must be there.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.

---

## 1. The request to `ai-project-guide` (Implementation Notes; effort 1)

- [x] **1.1 File the request**
  - [x] `gh issue list -R ecorkran/ai-project-guide --state all --search mandate` shows no earlier one. If one has this text, use its URL and file none
  - [x] `gh issue create -R ecorkran/ai-project-guide` with the subject and text in the design's Implementation Notes, unchanged. The repo is public
  - [x] Success: the URL `gh` printed is written under this task
  - Filed 20261227: https://github.com/ecorkran/ai-project-guide/issues/57

## 2. The move out of `answering` (D1; effort 4)

- [x] **2.1 `store/answer_values.py`**: the first four rows of D1's table, each definition and comment unchanged. Delete `answering/values.py` once 2.2 has taken `GLOB_WILDCARD`. The new module imports nothing of ours
- [x] **2.2 `config/setting_types.py`**: `GLOB_WILDCARD`, `RulesPath`, `RulesChoice`, `ModelAlias` and `validate_repo_relative_path`, with their private helpers. `AnswererSettings` stays in `answering/settings.py`
- [x] **2.3 Every import** in `src` and `tests` of a name moved in 2.1 and 2.2 goes to the new place. Nothing is re-exported from the old one
- [x] **2.4 `tests/test_import_boundaries.py`: the direction turns round**
  - [x] `answering` may import `store.answer_values` and `config.setting_types` and nothing else of the two packages; neither imports `answering`
  - [x] `config` may import `store.vocabulary` and `upstream.squadron.launch`
  - [x] The steps' allowed `answering` modules follow the move. The docstring's diagram and text say the new direction
  - [x] A test for each new rule shows that it catches a stray import
- [x] **2.5 Check it**
  - [x] `grep -rnE "answering\.values|answering import values" src tests docs scripts` gives nothing
  - [x] Success: checks pass, and no assertion changed outside `test_import_boundaries.py`

**Commit**: `refactor: move the stored answer and setting types out of answering`

- [x] **2.6 The package `committed_files/`**: move `source_reads`, `import_follow`, `rule_dedup`, `rule_entries` and `rule_imports` whole, with `git mv`; add `__init__.py` with one line saying what the package is
- [x] **2.7 `committed_files/source_files.py`**: the names D1 lists from `passages`, with their private helpers and patterns. `answering/passages.py` imports what it still uses
- [x] **2.8 `operations/rules_choice.py`**: `rules_choice`, used by `member_answering.py` and `steps/rules.py`
- [x] **2.9 The tests move with it**: to `tests/committed_files/` (with `__init__.py`), `rules_reads_support.py` and the tests of the five modules, and out of `test_passages.py` those of the functions that moved. `test_passages.py` keeps the rest. A test that uses both packages stays where it is with its imports changed
  - `sources_repo.py` and the frozen repos `fixtures/sources` and `fixtures/rules_repo` moved too: they stand for committed files, and tests of both packages and of `operations` use them. `expected_passages.md` stays, as rendering does. `test_rule_dedup.py` and `test_program_passages.py` use both packages and stay
- [x] **2.10 The boundary test, finished**
  - [x] `committed_files` may import `store.answer_values`, `config.setting_types` and `upstream` only; `answering` may import `committed_files`, and `upstream` and `store` may not import it
  - [x] D1's pause-path list is one constant, and a test finds that exactly those modules outside the package import from `answering`: one more, or one that no longer does, fails
  - [x] The steps' guard also forbids every module of `committed_files`
- [x] **2.11 Check it**
  - [x] `tests/operations/test_rules_gather.py`, `test_list_rules.py`, the tests of `handle-pause`, `answer` and `standing`, and `tests/test_wheel_contents.py` pass with only imports changed
  - [x] Docstrings and docs that name a moved module name its new place
  - [x] Success: checks pass; `git diff main --stat -M` shows the moved files as renames

**Commit**: `refactor: move the committed-file reader to a package of its own`

## 3. Migration `027` and the vocabulary (Database / Storage Schema; effort 3)

- [x] **3.1 `tests/store/schema_26.py`**, modeled on `schema_24.py`: build that file's schema-24 store with its rows, migrate it on to 26 with a helper like `migrate_to_twenty_four` that stops at 26, then insert by plain SQL one message of the user's with its page record, and set a marker above 0. `schema_24.py`'s rows cannot be inserted at 26 itself: `025` made `said_records.source` required, and fills it in for rows already there (tried on 20261227)
  - [x] Success: a short test asserts that the stamp is 26 and `PRAGMA foreign_key_check` is empty

**Commit**: `test: add the schema-26 fixture`

- [x] **3.2 `store/case_values.py`**: `CaseEntryPoint`, `CaseState`, `CaseReason`, `CaseClosedReason` and `BasisKind`, with the values in the design, and the constant set of the reasons that count as not judged
- [x] **3.3 `store/schema/027_cases.sql`** and `EXPECTED_SCHEMA_VERSION` 27
  - [x] `ls src/amoeba/store/schema`: the last file is `026_*`. If `027` is taken, use the next number everywhere the design names it, and update the design
  - [x] The table, its checks and indexes as the design gives them, the owner trigger last, and `pm_marker.last_seen_decision`. Each column with a vocabulary has a `CHECK` in the form `tests/store/test_vocabulary_pinning.py` reads
  - [x] The checks across columns: a reason for `for_pm` and `closed`, none for `judging` and `settled`; `closed_reason` set exactly when `closed`; `closed_said` and `closed_words` only when `he_wrote`
  - [x] The file only adds. Its head comment says what a row is and when it ends
  - One check more than the design had: a `judging` row needs `judge_by`. The design says so now
- [x] **3.4 `store/adoption.py` and `hub/adoption_load.py`**: `cases` is a record table, and the load renames the copy's `local` in it as it does in `said_records`
- [x] **3.5 Tests of the migration**
  - [x] `tests/store/test_migration_027.py`: the schema-26 store opens at 27 with every row unchanged, no case, and the new marker 0. Plain inserts: each state accepted in its form, and one refused for each broken rule, no owner included
  - [x] `tests/hub/test_schema_26_start.py`, modeled on `test_schema_24_start.py`: the hub starts, with a backup for 26 under `pre-migration/`
  - [x] `table_dump.py` takes out what `027` adds, for the tests of older migrations
- [x] **3.6 The pins and the contract**
  - [x] `test_vocabulary_pinning.py`; `test_store_tables.py` (28 tables, 15 records) and `seed_all.py` with one case; `test_schema_holds_no_mirrored_state.py`, with every column of `cases` under `record` and the marker's under `marker`
  - [x] `docs/store-contract.md`: the table, the marker's column, `027` in the migration list, 27 as the highest, and the columns under their reasons
  - [x] `tests/hub/test_adoption_load.py`: a laptop's case is kept under its new name; one being judged has the new name too, and stays `judging` in the store (Test Case; what it reads as is in 4.2)
  - [x] Success: checks pass

**Commit**: `feat: add migration 027 for cases`

## 4. Cases in the store (D4, D5, State Management; effort 4)

- [x] **4.1 `store/cases.py` and `store/sql_cases.py`: a case and its state**
  - [x] A frozen model of a row, and one function that gives the state, reason, close and time of change as they are at a moment (D4). Every read in the module applies it, and it is public for the activity lines
  - [x] Insert, for a case being judged and for one that is the PM's from the start. The machine is `acting_machine_name`, the owner `owner_for("cases")`
  - [x] `closes_at` and `expires_at` are given by the caller; nothing here reads a config or a clock
- [x] **4.2 Tests of it** (`tests/store/test_cases.py`)
  - [x] A row of each kind is read back whole. A judgement past `judge_by` reads as the PM's, `no_reply`, and past `closes_at` as closed, `aged`, each at the time it fell due, with nothing written
  - [x] At the very moment of `judge_by` and of `closes_at` the state is the later one
- [x] **4.3 Settling and declining**
  - [x] Settle: only an open judgement of this machine and conversation before its `judge_by`. `decision_no` is one above the highest there is or the marker, whichever is more. For the PM: the reason and a new `closes_at`
  - [x] Decline: only a settled case of this machine and conversation. The decision stays, `detail` is the message, the reason is `declined`, and `closes_at` is new
  - [x] Each says whether it found its case, and changes nothing when it did not
  - Settling, declining, closing and the sweep are in `store/case_ends.py`, so that neither file passes 300 lines by much. The design's component table names it.
- [x] **4.4 Closing and the sweep**
  - [x] Close every case of a conversation that is the PM's and does not hold the entry in `seen_entries`, with the words and the record's number (D5)
  - [x] Add a read to `store/said.py` that gives the first record of a conversation written at or after a case's `opened_at` whose entry is not in its `seen_entries`, or none. 6.3 uses it when a judgement ends as the PM's (D5)
  - [x] `sweep_cases(transaction, now)`: record lapsed judgements, then aged cases, each at the time it fell due, then delete `settled` and `closed` cases past `expires_at`. One pass brings a long-dead judgement to its end. `cases_due` asks whether there is anything to do, reading only
  - [x] `message_sweep.sweep` and `sweep_due` include both
- [x] **4.5 Tests of both** (`tests/store/test_cases_ends.py`)
  - [x] Settled twice, too late, from another machine, from another conversation: nothing changes (Test Cases). A decline from another machine or conversation: nothing changes (Test Case)
  - [x] Two of his cases in one conversation close with one message; an entry on a case's list leaves that case open; a case of another conversation stays (Test Cases)
  - [x] Past `expires_at`, a settled and a closed case go with the next sweep and one still his does not (Test Case). `sweep_due` is false on a store with nothing due and true for each of the three
  - [x] `decision_no` after the highest case was deleted is above the marker
  - [x] A removed member's cases end as any other (Test Case)
  - [x] The query plan of the sweep, of closing and of pruning names the design's index for each
  - [x] Success: checks pass

**Commit**: `feat: store cases with their ends`

## 5. The config keys (D8; effort 2)

- [x] **5.1 `config/user_config.py` and `starter_config.yaml`**: the five keys, their bounds as named constants, and the check that `case_keep_days` is above `case_open_days`, whose message names both. The comment on `judge_model` says it is Claude Code's name and no Squadron alias
- [x] **5.2 Tests and the contract**
  - [x] `tests/config/test_user_config.py`: each bound, a blank model, and the two keys compared (Test Case)
  - [x] `docs/config-contract.md`: the key table and the example. `tests/user_configs.py` and every config a test writes out
  - [x] `amoeba init`, `amoeba hub init` and `scripts/update_live.py` add the five keys to a config without them and change no other line
  - [x] Success: checks pass

**Commit**: `feat: add the config keys of the judge and its cases`

## 6. The three steps (D2, D3, D5, D11, API Contracts; effort 4)

- [x] **6.1 `operations/steps/models_cases.py`**: the requests, replies and `Step` handles of `case_open`, `case_settle` and `case_decline`, as the design's tables. All three write, keep no result and need the config
  - [x] `here` is null exactly with `unjudged: member_unknown`; the model refuses any other pairing. `conversation` and entry ids use `is_entry_id`, `directory` uses `is_session_directory`, `asked` uses `clean_line`. The text bounds are the constants that already hold those numbers
  - `seen_entries` holds at most 50 ids (`SEEN_ENTRIES_MAX`), so a request has a bound; the hook sends the newest.
- [x] **6.2 `operations/steps/cases.py`: `case_open`**
  - [x] Sweep the cases, find the member (`find_caller`), insert. With `stand_in_decides` off the reason is `decisions_stopped`, whatever `unjudged` says
  - [x] `judge_by` is now plus `judge_turn_seconds` plus twice `TICK_BOUND_SECONDS`; `closes_at` as State Management says and `expires_at` as D8 does
  - [x] `terms` from the same transaction: the standing answers from `standing_reaching` (for a directory that is no member's, only those that reach everything) and the records from `said_of_session` at `SAID_LIST_LIMIT`
- [x] **6.3 The same file: `case_settle` and `case_decline`**
  - [x] `based_on` is made from the hub's own rows (`get_standing`, `get_said`), with the question for recorded words. A record of another conversation, or a number that is not there, adds nothing
  - [x] The switch, read again at the settling: off means `for_pm`, `decisions_stopped`, with nothing of what the judge said stored (D3)
  - [x] A judgement that ends as the PM's looks for what he wrote since the opening and closes with it (D5)
- [x] **6.4 `said_record` closes cases**: in its transaction, sweep the cases, record the entry, then close the conversation's cases with it. Its reply does not change
  - A record closes only cases opened no later than it, so an entry recorded again closes no case opened since.
- [x] **6.5 On the door**: `STEP_MODELS`, `STEP_FUNCTIONS`, `STEP_CALLS`, and `DOOR_VERSION` 11. `docs/cli-contract.md` says 11 since slice 320 and why
- [x] **6.6 Tests of the steps** (`tests/operations/test_case_steps.py`, `test_case_steps_closing.py`)
  - [x] Opening: a judged case with its terms; each `unjudged` reason with no terms; the setting off; a directory that is no member's; `cf` failed. The standing answers of the member's own program and name, and no other's, by the cases of `tests/cli/test_stand_in_standing.py`
  - [x] Settling: each verdict; cost and time given and null; both kinds of basis; a basis that stays when its answer is withdrawn and its record expires; a number not held; the setting turned off meanwhile (Test Cases, D3)
  - [x] His words, each Test Case of D5: recorded while the judge works, for each verdict; the message that began the turn recorded late; a late dialog answer; two cases at once; a case past `closes_at` that no sweep has seen
  - [x] `case_open_days` lowered: a waiting case keeps its end (Test Case)
  - [x] A refused document's error and the hub's log hold none of a marker put in every text field
- [x] **6.7 The pins**: 28 steps in `tests/wire/test_protocol.py`, the version in `tests/wire/test_times.py`, and the three steps in `tests/load/test_door_steps_load.py`
- [x] **6.8 Every state has an end** (`tests/operations/test_every_case_exits.py`): for each `CaseState` and each `CaseReason`, a case is brought there by the steps and then to its end by his next message or by time. The test fails for a member of either enum it has no walk for
  - [x] Success: checks pass

**Commit**: `feat: add the steps that open, settle and decline a case`

## 7. The hook on the steps (Data Flow, D3, D9, D10; effort 4)

- [x] **7.1 `operations/turn_decisions.py`**
  - [x] It reads the case number of the newest decision from the sentence after `REASON_SUFFIX`, or none
  - [x] In place of a yes or no it says which it is: judge, declined, the limit, or another hook. `MAX_DECISIONS_PER_TURN` and what counts as work since a decision do not change. Until 7.6 `judge` goes on for the first and ends the turn for the other three, as today
- [x] **7.2 `operations/stand_in.py`**: `reason_for` takes the case's number and adds D10's sentence, built from `amoeba_command` and `record_text`. A test holds that `turn_decisions` reads back the number `reason_for` wrote. The number may be `None`, which adds no sentence; the command passes `None` until 7.6, which makes the number required
  - The kind `case` exists from 9.1 on, so until then `case_command` in `shown_commands.py` writes `case:12` from a constant; 9.1 puts `record_text` in its place
- [x] **7.3 Tests of both**: `test_turn_decisions.py` and `test_stand_in.py`; `tests/transcript_entries.py`'s `stand_in_feedback` takes the number, or none for an entry of the old release, which it builds from `REASON_PREFIX` and `REASON_SUFFIX`
- [x] **7.4 `ask_model`** takes the model and the seconds, runs with `--output-format json` and returns the judgement with its cost and time (Interfaces Required). Until 7.6 the command passes `JUDGE_MODEL` and `JUDGE_TIMEOUT_SECONDS`
  - [x] Save one real envelope as a test fixture: run `claude -p --output-format json` with the hook's options on a harmless prompt, and take out its session id and any path
  - [x] Tests: that envelope; `is_error` true; no object; an object with no `result` (Test Case); one with no cost, whose verdict is read and whose cost is null
  - [x] Success: checks pass
  - The reply is read in `operations/stand_in_reply.py`, new, so that `stand_in.py` stays near its size. A call that exits with an error now says the words Claude Code printed in its object

**Commit**: `refactor: give the hook's parts a case number, a model and a time limit`

- [x] **7.5 `cli/stand_in_case.py`**: the three calls through `steps_for` with `TICK_TIMES`, each one attempt
  - [x] What the opening sends: the shown requests with their entries, and `seen_entries` from those and `fresh_user_entries` of the last 60 seconds
  - [x] A failure is one error that says why: `OPERATIONAL_ERRORS`, `StepDocumentError`, a request that does not validate, or a hook input with no session id. Its text holds no text of the case
  - [x] `STAND_IN_TIMEOUT` moves here, and `claude_hooks.py` imports it. The model's time is the smaller of the terms' seconds and what is left of it since the hook started, after one `TICK_BOUND_SECONDS` and 2 seconds
- [x] **7.6 `cli/stand_in_command.py` in the order of the Data Flow**
  - [x] Hands nothing over, or no request of his: no call. Declined with a number: `case_decline`; with none: nothing. The limit or another hook: `case_open` with that reason and no model call
  - [x] `here` comes from `gather_caller(Path(cwd), cf_run)` (`operations/here.py`), asked before every `case_open`. `run_stand_in` takes `cf_run`, `subprocess.run` unless given, as `record-said` does. `ContextForgeError` becomes `here` null with `unjudged: member_unknown`, whatever the reason would have been
  - [x] Otherwise open, build the prompt, ask, settle. The number of a standing answer or record is sent only when it was shown. A failed model call is settled as `failed`, then reported as today
  - [x] It prints only after `settled`. The report of the turn's end gets the judgement only then, so it says `working` only when the decision was printed
  - [x] A failed call: one line, `amoeba stand-in: decided nothing: <why>`, exit 1
  - [x] The text the agent gets keeps its quotes: `standing_quote` of the answer in the terms that the judge named, then `choose_quote`. A number that was not shown adds neither
  - [x] `cli/stand_in_said.py` takes the records from the terms, and its `_session_records` goes. From `stand_in_command.py` go `gather_standing`, `_reaching`, `_place`, `JUDGE_MODEL`, `JUDGE_TIMEOUT_SECONDS`, `LOG_DIR_NAME` and the day log's line
  - The case is opened before the rules and memory files are read, so a file that cannot be read also settles it as `failed`. The decision is cut to 4,000 characters, the bound of the record, so the agent is told what is on record. A standing answer counts as shown when it begins within the bound of the prompt list (`standing_shown`)
- [x] **7.7 The hook's tests**, as the design's Technical Requirements list them, file by file
  - [x] `stand_in_support.py` gives a store and a config in place of the patched `gather_standing`, and its `ask_model` takes a model and seconds. `test_stand_in_command.py`, `test_stand_in_report.py` and `test_stand_in_report_door.py` follow
  - [x] `test_stand_in_said.py` reads the case where it read the day log (D9). `test_records_that_cannot_be_read_are_a_line_and_the_judgement_is_made` now asserts that nothing is decided and no model is called (D2). Its test of the hook's times is replaced by the one below
  - [x] `test_stand_in_standing.py` is deleted. Its reach cases are in 6.6. `test_a_decision_resting_on_a_standing_answer_quotes_it_in_full` and `test_a_standing_number_that_matches_no_answer_adds_no_quote` move to `test_stand_in_case.py`
  - [x] A number that was not shown (Test Case), for a standing answer that does not reach the member and for a record of the session past `DIALOGS_MAX_CHARS`: both are on the hub, `case_settle` is sent null for them, the case is settled with an empty `based_on`, and the agent gets the decision with no quote
  - [x] New (`tests/cli/test_stand_in_case.py`), each from the Test Cases: no case and no call for a message that hands nothing over and for a session he asked nothing; acknowledged with no tool; worked, then another question; the sixth hand-off; declined with no number; the hub away at each of the three calls; the settling's reply lost, then asked again; `late` and `for_pm` after the model said settled; the setting off, with no model call; `cf` failed
  - [x] The times: 90 + 2 × `TICK_BOUND_SECONDS` + 2 is at most `STAND_IN_TIMEOUT` for the highest value the config takes, and a slow `cf` shortens the model's time
  - [x] No file appears under `<logs>/stand-in/`
  - [x] `tests/live/stand_in/test_stand_in_live.py` passes the starter config's model and seconds
  - Two names differ from the text above: every assertion of `test_a_decision_resting_on_a_standing_answer_quotes_it_in_full` is in `test_a_settled_hand_off_is_a_case_with_what_it_rests_on`, and the unreadable records' test is `test_records_that_cannot_be_read_decide_nothing_and_ask_no_model`
  - The cases of the design are in two files, `test_stand_in_case.py` and `test_stand_in_decides_nothing.py`, to stay near 300 lines; the fixture both use is in `tests/cli/conftest.py`. The home that cannot be found now fails at `case_open`, still before the model
- [x] **7.8 `docs/cli-contract.md`**: a section on `amoeba stand-in` with what it calls, prints and exits with, and the report of the turn's end as it is now
  - [x] Success: checks pass

**Commit**: `feat: record each hand-off the turn-end hook judges as a case`

- [x] **7.9 `operations/prune.py`** (D9): `_removable_log` answers no for anything under the old `stand-in` log directory, named by a constant whose comment says that 321 removes it
  - [x] Test: a file there older than `prune_after_days` stays, and one of the same age beside the directory goes (Test Case). The paragraph of `docs/store-contract.md` on what pruning removes says so
  - [x] Success: checks pass

**Commit**: `feat: keep the old stand-in logs from pruning`

## 8. Cases in `decisions` and `mark_read` (D6; effort 4)

- [x] **8.1 `operations/case_models.py`**: a decided case, the whole case and an entry of `based_on`, with the fields in the design's API Contracts, and the functions that make them from a row, a time and the member's name and programs
  - `MemberName` moved to `operations/member_name.py`: `decisions_models` needs the cases and a case needs a member. Its importers keep their path.
- [x] **8.2 `store/decisions.py` and `store/cases.py`**: the decided cases after a number or since a time (`judged_at`), oldest first, narrowed by a program; the cases' marker; both markers raised in one transaction, and neither when either number is above what there is
  - A number up to the marker is never too high, so marking read again works after the highest cases expired.
- [x] **8.3 `operations/decisions.py`**: `cases`, `cases_read_through` and `cases_marker`
  - [x] It takes a clock, passed by `run_decisions`; every caller and test follows
  - [x] With a case listed, the notice says both that agents' text is data and what the user's words are. The two notices are joined in one place, which `activity` uses too
  - [x] `cases_read_through` follows the rule of `read_through`: from the marker, not narrowed, not empty
- [x] **8.4 `operations/mark_read.py`**: `through` and `cases_through`, at least one, and the result's `cases_previous` and `cases_current`. `moved` when either marker moved. A field not asked for is null
- [x] **8.5 Tests of the operations** (`test_decisions_cases.py`, `test_mark_read.py`)
  - [x] Settled and later declined are both listed; one that was never settled is not. `since`, `program`, and a removed member's cases under its name (Test Case)
  - [x] Case 7 settled after case 8 was marked read is unread; a number too high moves neither marker (Test Cases); each field alone, both, neither
  - [x] `test_said_not_precedent.py`: a case that rests on his words is in the store, and the answering run's files and the standing list do not hold them
  - [x] `tests/test_import_boundaries.py`: `pause_context.py` and `standing*.py` import neither `store.cases` nor `store.sql_cases` (D6). This is a rule of its own: added to `SAID_READERS` it would also refuse `operations/decisions.py`, which must read cases
- [x] **8.6 The CLI**
  - [x] `cli/render/case.py`: a decided case as the UI Specifications show it. `render_decisions` prints the cases after the answers and one `mark-read` command with the numbers there are. Nothing to show means neither kind
  - [x] `mark-read` takes `--through` and `--cases-through`; with neither, a usage error. `mark_read_command` (`render/commands.py`) takes either or both
  - [x] `render_mark_read` (`render/simple.py`) prints one line for each marker asked for: the answers' as today, the cases' as `moved: cases marker 3 -> 5` or `unchanged: cases marker at 5`, each by its own two numbers
  - [x] Tests, for `decisions` and for `mark-read`: only answers, only cases, both; one marker moved and the other not; markup and control characters shown as text (Test Case), the usage error
  - The line above the command stays "when you have read them:", as `activity` has it too; the design is updated. "no answers to show" becomes "no answers and no cases to show", with both markers.
- [x] **8.7 MCP and the contracts**: the descriptions of `decisions` and `mark_read` in `mcp/tools.py`, and the sentence on them in `mcp/instructions.py`; `docs/cli-contract.md` and `docs/mcp-server.md`
  - [x] The `markRead` body in `page/fixtures/*.json` and in `page/src/testing/page-hub.ts` gains the two new keys. `markReadResultSchema` holds neither marker today and does not change
  - [x] `tests/mcp_server/test_call_tool.py`, on a real store and not `_InProcess`: the tool `decisions` lists a settled case with what it rested on, and after `mark_read` with `cases_through` it does not
  - [x] Success: checks pass

**Commit**: `feat: list decided cases in decisions and mark them read`

## 9. The kind `case` in `activity` (D7, UI Specifications; effort 4)

- [x] **9.1 The enum and the sources**
  - [x] `ActivityKind.CASE`; `case_opened` and `case_closed` last in `ActivityEvent`, and in `KIND_OF_EVENT`
  - [x] `store/sql_activity_cases.py`: two sources as D7 and the indexes give them. The session is found by the expression recorded words use, made a function of the column and shared. Neither source has an unread clause yet, so `unread` lists answers only until section 10
  - [x] Both are imported into `store/sql_activity_sources.py` and put last in `SOURCES`, `case_opened` first, as `MESSAGE_SENT` and `MESSAGE_ENDED` are
  - [x] `CaseFacts` in `store/activity_lines.py`; `machine_is_known` also asks `cases`
  - `case_command` of 7.2 now uses `record_text`, and its constant is gone.
- [x] **9.2 The operation**: a line's state from the one function of 4.1; the view `case` on a record; both notices for the kind
- [x] **9.3 The CLI's text**: `event_text` for both events, whose words each text is (Amoeba's and the PM's), the state "for you", and "not judged" with the reason in words. The record prints every field, `based_on` as blocks
  - A line says "Amoeba decided" for a settled case only, and "case opened" for any other, whose texts keep the speakers every line has (`agent`, `Amoeba`, `PM`) in place of "Asked" and "Decided". A closed case's opening line keeps the reason it was the user's; its closing line says how it closed. The design is updated.
- [x] **9.4 The page's constants and record**, needed by the pins in the same commit
  - [x] `constants.ts`, `events.ts` (words and the menu's "Case") and the record schema in `activity-schemas.ts`
  - [x] A new `activity/case-view.tsx`: the whole case as the UI Specifications say, the message folded, each quote with its number and whose it is
  - [x] The `full` fixture set and `page/dev/`: one case in each state, with a reason of each sort, and the record of each
- [x] **9.5 Tests**
  - [x] Store: `seed_every_event` and `activity_random.py` make cases; `test_activity_plans.py` covers both sources, and `cases_opened` and `cases_closed` are among the needed indexes
  - [x] Operation: a case in each state as a line and as a record; a lapsed one with nothing written; the closing line of an aged case at its `closes_at` once the sweep has run; each filter; a case with no member; a machine only a case names
  - [x] CLI and page: the words for each state and reason, markup shown as text, and `tests/test_page_vocabulary.py` and `test_page_fixtures.py`
  - `RandomRows` ends its questions in seven ways in turn, no longer five: with ten kinds, five would always give the same one.
- [x] **9.6 The contracts**: the kind, its events and its view in `docs/cli-contract.md` and `docs/mcp-server.md`, and the tool's description
  - [x] `tests/mcp_server/test_call_tool.py`, on a real store: the tool `activity` lists a case and gives its record
  - [x] Success: checks pass

**Commit**: `feat: show cases in the activity list`

## 10. Unread cases and the page's button (D6; effort 3)

- [x] **10.1 `store/activity.py`, `sql_activity.py`, `sql_activity_cases.py`, `store/decisions.py`**: `case_opened` gets its unread clause, on `decision_no`. The filter holds the unread answers and the unread cases, and each source with an unread clause says which of the two it uses
  - [x] A source is left out when its own count is 0. The oldest time looked at is the earlier of the two; for cases it is the earliest `opened_at` of an unread one, which can be long before the case was settled
- [x] **10.2 `operations/activity*.py`**: `unread` lists both and also takes the kind `case`; `unread_count` counts both; `cases_read_through` and `cases_marker` stand beside today's fields
- [x] **10.3 Tests** (`test_activity_unread.py`, `tests/store/test_activity_filters.py`): answers only, cases only, both over several pages; a case opened before every unread answer and settled after them is listed; a narrowed list gives neither `read_through`; `decisions` and `activity` agree on what is unread
- [x] **10.4 The CLI**: the count's words name what is unread, and one command marks both. The help of `--unread`
  - The result has one count for both sorts, so the words are "4 answers and cases are not marked read (marker at 0, cases marker at 0)", and "1 answer or case is" for one.
- [x] **10.5 The page**
  - [x] The list schema and `activity-list.ts` take the new fields. The button shows when there is either number, and `sendMarkRead` sends those there are in one call
  - [x] `page/dev/fixture-activity.ts` and the fixtures give the new fields; `unread.test.tsx` covers answers only, cases only and both, and what is sent
- [x] **10.6 The contracts**: `docs/cli-contract.md` and `docs/mcp-server.md` say that `unread` and `unread_count` take in cases, and have `cases_read_through` and `cases_marker`
  - [x] Success: checks pass

**Commit**: `feat: count cases as unread and mark them read from the page`

## 11. Across machines, in a browser and under load (effort 4)

- [x] **11.1 Two machines and a hub that is down** (`tests/hub/test_cases_across_machines.py`, test names with `case`)
  - [x] The hook run on each fixture machine: its case is on the hub under that machine's name, with the hub's model and time limit
  - [x] The hub's setting off: nothing sent back on either, no model called, a case for the PM each
  - [x] The hub stopped: the hook says that it decided nothing, calls no model and exits 1 within its bound
  - [x] His next message on one machine closes that conversation's case and no other's
  - [x] A machine removed during a judgement: the case reads as `no_reply` and later ends by age (Test Case)
  - [x] A client on door version 10 is refused with the text that says to upgrade it (Test Case)
- [x] **11.2 The browser** (`tests/browser/test_cases_page.py`, test names with `case`): a case under "While you were away" opens its record, going back returns, and marking read clears it with the answers; the kind menu lists cases
  - [x] Success: `uv run pytest tests/browser -k case` passes. A bare `uv run pytest` does not run these tests
- [x] **11.3 The load case** (Technical Requirements)
  - [x] A new `tests/load/case_load.py`: 5,000 seeded cases, and a body for each session that opens and settles one every 5 seconds from its first tick, on its own thread. `session_load.py` runs it in both profiles
  - [x] The page readers' `read_activity` already reads unread activity. Some of the seeded cases are settled and unread, and `check_unread` finds the unread answers and those cases in the count. A read of the kind `case` is added to it, so `ACTIVITY_READS_PER_CYCLE` is 3
  - [x] The bounds are those in the design, unchanged; the case calls are held under `MAX_CALL_SECONDS` and to at least half the expected number, as the reports are
  - [x] When a bound breaks, find which statement holds the lock or reads too much and fix that. Do not raise a bound or slow the load
  - [x] Success: `uv run pytest tests/load/test_door_load.py tests/load/test_door_steps_load.py` passes twice in a row; its figures are noted here
  - Two runs in a row passed (7 tests each). TICKING: slowest tick 0.111 s and 0.114 s, longest gap 2.075 s and 2.039 s, 400 case calls, slowest 0.116 s and 0.118 s, activity reads slowest 0.043 s and 0.042 s. REPORTING: slowest tick 0.109 s and 0.095 s, longest gap 5.015 s and 5.035 s, 400 case calls, slowest 0.118 s and 0.103 s, activity reads slowest 0.085 s and 0.121 s.
  - The seeded cases are from 2019, as the old answers are, so that the `decisions` readers, who read from 2020 on, do not each fetch 2,500 decisions. `test_door_steps_load.py` seeded its cases with a member its store does not have, which `decisions` refuses since 8.3; they now have `CORE`.

**Commit**: `test: cover cases across machines, in the browser and under load`

- [x] **11.4 A real turn** (`tests/live/stand_in/test_case_live.py`, test name with `case`), on the harness of `tests/live/said/`
  - [x] A fixture checkout with every hook of `amoeba init`, one prompt that names a piece of work and makes the agent end on a question the prompt already settles. The session is sent back, and its case is settled with the model, a cost and a time
  - [x] It removes its session files, home and checkout, pass or fail
  - [x] Success: it passes with the live tier's variables set
  - Passed twice (27 s and 20 s) with `AMOEBA_LIVE_CHANNEL_MODEL=sonnet`, and `~/.claude/projects` held as many test folders after as before. The file reads the live tier's variables when it is collected, as `tests/live/said` does, so `uv run pytest tests/live/stand_in` now needs them set. That the session went on is checked by the file being in the last commit.

**Commit**: `test: add a live turn that ends in a case`

## 12. The walkthrough and the documents (effort 3)

- [x] **12.1 `tests/stand_in_turn.py`**: the two forms the design describes, with its files in `.stand-in-turn/` of the working directory
  - [x] The fixture `claude` gives its reply in the envelope saved in 7.4 and writes a line for each time it was run, so that "not run" can be seen
  - [x] `say` runs the child form of `record-said` to its end. `--kill-after` starts the hook in a process group of its own and kills the group
  - [x] Test (`tests/test_stand_in_turn.py`): a settled turn, then a declined one, in a throwaway home; a hung reply that is killed leaves no process
  - [x] Success: checks pass
  - `transcript_entries.py` gains `hook_feedback(reason)`, which `stand_in_feedback` now uses: the script adds the reason the hook printed, word for word. The script refuses to run without `AMOEBA_HOME`, and with no `--reply` a judge that is asked anyway fails. The suite without `tests/load` passed.

**Commit**: `test: add the script that stands in for a session`

- [x] **12.2 `docs/hub-setup.md`**: what is stored about you gains cases and how long they are kept; under Update, a paragraph for this release: the hub first, then each machine at once, what an older machine does in between (D2), `amoeba init` for the new keys, the sessions restarted, and that going back loses the cases since
  - The "Activity" paragraph and "Go back a version" name cases too: the second lists the config keys an older hub refuses, and these five are among them.
- [x] **12.3 `CHANGELOG.md`**, under Unreleased: cases, the two lists, the five keys, that the hook decides nothing without the hub, and that its day log stops

**Commit**: `docs: describe cases for the hub's operator`

- [x] **12.4 Run the Verification Walkthrough** of the design, steps 1 to 11, in order, in a throwaway home. Never on the live hub
  - [x] Note each step's result here. A step that fails is diagnosed and fixed; the steps that do not depend on it still run
  - [x] Correct the design's walkthrough where what is printed differs in form, and take out the word "Draft"
  - [x] Step 11's clean-up is done: `cf project list` has no `case-fixture`, the two directories are gone, and `sq runs list --all` shows no run this started
  - All eleven steps passed on 2026-12-28 (UTC) in a throwaway home, none needing a fix. 1: 58 passed. 2: the five keys, `~/.claude/settings.json` unchanged. 3: case 1 settled on standing answer #1. 4: case 1 declined with no model asked; cases 2 and 3. 5: case 1 closed by his words in `one`, case 4 only by `Green.` (`said` 5). 6: case 5 `model_failed`, case 6 judging and then `no_reply`. 7: case 7 `decisions_stopped`, no model asked. 8: the cases marker moved 0 to 2 and the list was empty; 3 browser tests passed. 9: 13 passed. 10: 1 passed. 11: the project and both directories are gone, and the run list is as it was.
  - The design's walkthrough now has what is printed, and shows cases 1 to 4 by command where it only described them.
- [x] **12.5 Final checks**
  - [x] Each success criterion of the design names a test or walkthrough step that passed
  - [x] `uv run ruff format --check .`, `uv run ruff check .`, `uv run pyright`, `uv run pytest`, `uv run pytest tests/browser`, and the page's four commands pass
  - [x] No new file is over 300 lines without a reason noted here
  - [x] Success: the slice design's and this file's `status` are `complete`, and all boxes above are checked
  - Functional criteria: the four outcomes, walkthrough 3 to 6 and `test_case_steps.py`; a killed judgement, 6; his next message, 5 and `test_his_next_message_closes_the_case_of_that_conversation_only`; the switch, 7 and `test_with_the_hubs_switch_off_neither_machine_is_sent_back`; the hub away, 9 and `test_with_the_hub_down_a_case_is_not_decided_within_the_bound`; the same cases everywhere and marking read, 8, `test_decisions_cases.py` and `test_cases_page.py`; expiry, `test_the_sweep_deletes_only_cases_that_ended` and `test_the_sweep_stores_what_a_read_says`; every state and reason, `test_every_case_exits.py`.
  - Technical and integration criteria: versions, `test_migration_027.py` and the contract tests; imports, `test_only_the_pause_path_imports_answering`; the old logs, `test_the_old_stand_in_logs_stay_and_a_file_beside_them_goes` and walkthrough 8; load, 11.3; the indexes, `test_a_source_searches_its_index`; the captured files of 269 are not edited; the live turn, 10; the pause path's own tests changed in their imports only.
  - Results: 9,570 tests outside `tests/load` and 28 in it (together what `uv run pytest` collects, run in parts), 47 in `tests/browser`, ruff and pyright clean, and the page's lint, typecheck, tests and build passed.
  - New files over 300 lines, blank lines left out as the project counts them: `store/cases.py` (306: the types of a case and their one reader and writer), `tests/operations/test_case_steps.py` (343: the three steps on one rig) and `tests/store/test_cases_ends.py` (314: every end on one fixture). Splitting each would put what is read together in two places.

**Commit**: `docs: record the walkthrough of slice 320`
