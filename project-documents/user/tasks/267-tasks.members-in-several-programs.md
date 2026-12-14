---
docType: tasks
slice: members-in-several-programs
project: amoeba
lld: user/slices/267-slice.members-in-several-programs.md
dependencies:
- 260
- 261
- 263
- 264
- 266
- 269
projectState: amoeba 0.3.8 plus slice 266, merged to main and unreleased. A member
  row holds one program in `members.program_id`; `add --program` on a registered member
  of another program is refused `member_of_other_program`. The store is at schema
  16 and `DOOR_VERSION` is 5.
dateCreated: 20261213
dateUpdated: 20261214
status: complete
turns: 52
promptTokens: 3402687
cachedTokens: 3037876
cacheWriteTokens: 364781
completionTokens: 47490
durationSeconds: 418.2
costUsd: 4.476074
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 4.476073600000001
    completionTokens: 47490
---

# Tasks: members-in-several-programs (slice 267)

## Context Summary

- Working on slice 267: membership becomes its own record (`memberships`, one row per member and program), so a member can be in any number of programs. Every read of a member's one program reads its memberships, and `members.program_id` is dropped.
- The design (D1 to D9, Migration Plan, Test Cases, Verification Walkthrough) is the reference; tasks point at it and do not repeat it. The architecture amendment it names is already committed; no task here.
- Dependencies 260, 261, 263, 264, 266 and 269 are merged.
- **Order.** The design suggests the engine before the reads and views. This file does the reads (section 3), the views (section 4) and leaving (section 5) first and joining (section 6) last, so at every commit nothing can put a member in two programs before everything handles one. The earlier tests seed the second membership through the store.
- Branch `267-slice.members-in-several-programs` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- Next planned slice: 271, per `user/architecture/260-slices.the-hub.md`.

Code facts checked on 20261213 (the tasks rely on them):

- `Member` is in two step replies (`PauseBeginReply.member`, `PauseSourcesReply.members`, `operations/steps/models_pause.py`), so removing its `program_id` changes the door's shape.
- `tests/store/test_members_queried_in_one_place.py` allows SQL that names the `members` table in `store/sql.py` only, and requires each active-only read to hold `sql.ACTIVE_MEMBER`.
- `tests/test_contract_docs.py` fails until `docs/cli-contract.md` names every `RejectCode` and `SetUpProblemCode` value, every `RemoveRequest`, `ClosedNowEntry` and `SettledEntry` field, and the `MemberRow` and `DependencyRow` fields in model order. `tests/store/test_schema_holds_no_mirrored_state.py` compares `docs/store-contract.md` with the schema's columns. So those documents change in the task that changes the code.
- `message_rejections.code` has no `CHECK`: a new `RejectCode` needs no migration.
- `uv run pytest` ignores `tests/live`.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass. They apply to every task but 2.1 to 2.11, which are checked together at 2.12. At each `**Commit**:` marker the whole `uv run pytest` suite passes.
- **Existing tests.** Mechanical updates (a changed type, signature or field name, a moved name, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. The design's Migration Plan table names the known ones; it is not the whole list.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.
- **SQL** composes from module constants only; values bind with `?`.
- New files and functions stay inside the size guide. The eight files the design lists as over it are not split.

---

## 1. The schema-16 fixture (test infrastructure; effort 2)

- [x] **1.1 Confirm the number.** `ls src/amoeba/store/schema`: the last file is `016_join_by_code.sql`. If `017` is taken, use the next number everywhere the design's D9 lists, and update the design

- [x] **1.2 `tests/store/schema_16.py`**
  - [x] Modeled on `schema_15.py`: migrate with the migration list cut at 16, then insert rows by plain SQL, so the fixture does not depend on store functions this slice changes
  - [x] Rows: two programs (one with a concept), at least three active members with a `name` and an `origin` each, one removed member, one removed member whose `name` is null (drop `members_name_required` around the insert and recreate it), pairs in both `consumed` modes, and at least one row in every table that references `members` (`checkouts`, `releases`, `questions`, `messages`, `deliveries`, `message_rejections`, `sessions`, `wakes`, `standing_answers`) plus `answers`
  - [x] Export the member-to-program map as constants, for the value check in 2.2
  - [x] Success: building the store raises nothing, `PRAGMA foreign_key_check` is empty and the stamp is 16; a short test in `tests/store/test_migration_017.py` asserts this

**Commit**: `test: add the schema-16 store fixture`

## 2. Membership in the store (D1, D2, D3, D8, D9; effort 5)

One commit at the end of the section: dropping the column breaks every statement and caller that names it, so nothing between leaves the suite passing. Behavior does not change here: a member can still be in one program only. The work is in two parts.

### Part A: the schema and the store functions (2.1 to 2.5)

At the end of part A, `uv run pytest tests/store/test_migration_017.py` and `uv run pyright src/amoeba/store` pass. Failures anywhere else are expected until 2.8, because the callers and the seeding helpers still use the dropped column; a failure in those two is a mistake.

- [x] **2.1 Migration `017` and the table lists**
  - [x] `store/schema/017_memberships.sql`: the statements of D9 in its order, with the DDL of D1 and D9 as written. Keep D9's order for `members`: copy into `members_new`, drop, rename, then recreate the triggers. A store from before `012` can hold a member with no name, and the copy must go into a table that has no name trigger yet
  - [x] Take the text of the recreated indexes and triggers from `011_hub_and_door.sql` and `012_members_by_name.sql`, unchanged. The header comment says why the tables are rebuilt and that rows are only copied
  - [x] `store/migrations.py`: `EXPECTED_SCHEMA_VERSION` 17. `store/adoption.py`: `("memberships", TableKind.RECORD)` in `STORE_TABLES`, after `members`

- [x] **2.2 Migration tests** (`tests/store/test_migration_017.py`)
  - [x] Every assertion of the design's Migration Plan, "Data": the `memberships` count equals the `members` count, each (member, program) is what the column held, pairs unchanged, every other table's count unchanged, `foreign_key_check` empty
  - [x] Definitions: `PRAGMA table_xinfo` of `members` and `dependency_pairs` matches D9 column by column; the `sqlite_master` text matches D9 with whitespace normalized and the renamed table's quoted name allowed for; `members` has the same named indexes and triggers as before, `dependency_pairs` the same triggers, and `memberships` its index and trigger
  - [x] The member with no name is copied. A name typed in another letter case is found by `SELECT ... WHERE name = ?`. An insert into `members` with no name, and one into each of the three tables with no owner, is refused
  - [x] A statement that fails partway (patch `migration_files` to append a bad statement to `017`) leaves the store at 16 with its rows and tables unchanged
  - [x] The design's Test Case of a schema-17 store opened by the previous release needs no new test: `test_a_newer_stamp_error_tells_the_operator_to_upgrade_then_restart` (`tests/store/test_migrations.py`) and `test_a_newer_store_is_two_plain_lines_at_a_terminal` (`tests/cli/test_terminal_errors.py`) cover it for any newer stamp. Confirm both pass
  - [x] Success: this file passes now, before the store code changes

- [x] **2.3 `store/memberships.py` and `store/sql_memberships.py`**
  - [x] The functions of D3 with the names and results it gives: `programs_of`, `is_in_program`, `add_membership`, `leave_program`, `keep_only_program`, `programs_of_pair`, `active_members`
  - [x] The SQL for `memberships` goes in `sql_memberships.py`. The statements that read the `members` table (`SELECT_MEMBERS_OF`, now through `memberships`, and the one behind `active_members`) stay in `sql.py`, because `test_members_queried_in_one_place` requires it; add the new constant to that test's `ACTIVE_READS`
  - [x] `add_membership` binds the owner from `transaction.acting("memberships")`
  - [x] Add `sole_program(programs: tuple[str, ...]) -> str`: the one program, and a `StoreRowError` for none or several. Its docstring says it is temporary and that task 6.2 deletes it

- [x] **2.4 `Member`, the member and pair functions**
  - [x] `store/models.py`: `Member` loses `program_id`. `store/sql.py` and `store/programs.py`: the column lists, `member_from_row`'s positions, `INSERT_MEMBER` and `REREGISTER_MEMBER` lose the program; `upsert_member` loses the parameter and its "belongs to another program" error
  - [x] `get_pair`, `upsert_pair`, `remove_pair`, `SELECT_PAIR`, `UPDATE_PAIR` and `DELETE_PAIR` take the program id. `pairs_consumed_by` and `pairs_provided_by` order by the other end, then by program id
  - [x] `remove_member` still deletes the member's pairs in every program and deletes no membership row

- [x] **2.5 Standing answers, decisions and settled questions**
  - [x] `standing_reaching(transaction, project_id)`: no program argument, the subselect of D3; correct the module docstring and the constant's comment
  - [x] `DecisionRow.program_id` and `SettledQuestion.program_id` become `programs: tuple[str, ...]`, read with `programs_of` in the same transaction. `SELECT_SETTLED_SINCE` and `_SELECT_DECISIONS` stop selecting the column, and drop the join to `members` that only it used. The positions after it move down one: `SELECT_SETTLED_SINCE` ends `ORDER BY 6 DESC, 2, 3`, `_settled` reads `row[0]` to `row[5]`, and `_decision` reads the prior answer at `question_end`. `DECISIONS_PROGRAM_CLAUSE` becomes the `EXISTS` of D3

### Part B: callers, tests and the store contract (2.6 to 2.12)

- [x] **2.6 The callers keep today's behavior**
  - [x] Written in their final form now: `status.resolve_scope` (one scoped program per id in `programs_of`), `standing_fit` (`active_members()` for reach `all`, no program argument), `set_up_remove._member_of_program` (`is_in_program`), `set_up_state.working_directory_of` (its pairs from `pairs_consumed_by`), `list_view._in_scope` (the `--program` is one of the item's `programs`)
  - [x] `set_up._write_member`: after `upsert_member`, call `add_membership` with the request's program; when the plan's `reregister` is true, then call `keep_only_program`, so `rm` then `add --program other` still moves the member (D4, rule 5). `_write_pairs` and `apply_removal` pass the program id
  - [x] `set_up_checks`: the other-program check refuses a registered member for which `is_in_program` is false
  - [x] `members_view` sets `program` from the program it is listing. Through `sole_program(programs_of(...))` until their own tasks: `add.py`, `add_member.py`, `rm.py`, `steps/sources.py`, `here_entry`, the `program` of `WorkingDirectoryMember`, and the `program` of a decisions record and a settled entry (from the row's `programs`)

- [x] **2.7 The door version (D8)**: `wire/times.py` `DOOR_VERSION` 5 → 6 and the pin in `tests/wire/test_times.py`. It is raised here because `Member` is in step replies; sections 3 and 4 change more of the shape under the same version
  - [x] The existing version-mismatch tests pass, and one covers a client one version behind the hub: refused with both versions and the upgrade command (check `tests/hub/test_call.py` and `test_access.py` first; add it only if it is missing)

- [x] **2.8 Test helpers and raw SQL**
  - [x] `tests/store/seed.py`: `insert_member` keeps its signature and also inserts the membership (`added_at` from `registered_at`); add `insert_membership(transaction, *, member_id, program_id, added_at)`. `set_up_support.row_counts` counts `memberships`
  - [x] Raw SQL on `members.program_id` at the current schema: the three files the design names, and `tests/store/test_machines.py:115` and `tests/store/test_migrations.py:377`. `test_migrations.py`'s `MEMBER_OLD_COLUMNS` is read after a migration to the latest version: compare the program through `memberships` there
  - [x] Tests that call `upsert_member` directly no longer get a membership from it. Add `add_membership` after the call in `tests/operations/pause_support.py`, `tests/operations/gather_rig.py`, `tests/mcp_server/presence_rig.py`, `tests/cli/test_pause_cli.py`, `tests/store/test_message_cascade.py`, `tests/store/test_member_removal.py` (its test of a return in another program also calls `keep_only_program`), and wherever `tests/store/test_programs.py` or `tests/store/test_acting_machine.py` reads the member's program, pairs or `members_of` afterward
  - [x] `tests/scripts/test_update_live.py`, `lose_a_member`: delete the member's `memberships` row before its `members` row, which the new foreign key otherwise refuses
  - [x] Tests that build a `Member` or read `member.program_id` move to `programs_of` (for example `test_rm.py`'s revival tests, `program_rig.py`, `gather_rig.py`)
  - [x] `tests/store/test_schema.py`: `memberships` in `TABLES`; "a member needs an existing program" is now about the membership row. `test_store_tables.py`: 22 tables, thirteen record tables. `test_acting_machine.py`: `memberships` in its tuple and `_inserts`
  - Note: also changed beyond the files listed: `tests/store/schema_11.py` `TABLES` gained `memberships` (its count helper refuses an unlisted table; the schema-11 store it builds is unchanged), `test_migration_012.py` inserts into the migrated schema without the column, `test_read_side_cli.py` re-keys the membership with the member, `test_contract_docs.py` counts 22 tables, and the pinned row-count dictionaries include `memberships`.

- [x] **2.9 Store tests** (new `tests/store/test_memberships.py`, and the touched files)
  - [x] Each function of 2.3, with a member in two programs and with a removed member. `add_membership` twice: `False` and one row. `leave_program` deletes the pairs in that program only, and the same pair in another program stays. `keep_only_program` leaves one row. `active_members` gives a member in two programs once
  - [x] The same pair in two programs: `upsert_pair`, `get_pair` and `remove_pair` touch only the named program's. A pair whose program one end is not in is refused by the foreign key, and so is deleting a membership a pair names
  - [x] `remove_member` on a member in two programs: both rows stay, no pair is left
  - [x] `standing_reaching` for a member in P and Q: rows for P, for Q, for all and for the member; not one for R
  - [x] `answers_since(program=P)` lists a member in P and Q, with both programs, and a removed member's answer with the programs its rows name. `settled_since` gives both programs
  - [x] Delete `test_a_member_in_a_second_program_is_refused` (`tests/store/test_programs.py`) and `test_an_active_member_in_another_program_is_still_refused` (`tests/store/test_member_removal.py`): D3 deletes the error
  - Note: the two tests of the deleted "another program" error are gone, as the design's Migration Plan says.

- [x] **2.10 No code reads a program from the member row** (new `tests/store/test_no_program_on_members.py`)
  - [x] Scan the string constants (`tests/ast_strings.py`) of every `.py` file under `src/` and `tests/` for `members.program_id`, and for a statement that selects `program_id` from `members` or names it in an `INSERT INTO members` or `UPDATE members`. The scan resolves aliases per file: it collects each `<alias>` of `FROM` or `JOIN members AS <alias>` (with or without `AS`) and refuses `<alias>.program_id` in any string of that file, since a clause can be its own constant
  - [x] Exempt: `tests/store/schema_NN.py`, the migration tests (`test_migrations.py`, `test_migration_NNN.py`), this file, and `tests/scripts/test_update_live.py`, which builds a schema-10 store. The design's list lacks the last one: add it there
  - [x] Self-tests: one sample of each forbidden form is caught, `JOIN members AS m` with `m.program_id` included; a statement on `memberships`, `programs` or `dependency_pairs` is not

- [x] **2.11 `docs/store-contract.md`**
  - [x] The changes of the design's "Database / Storage Schema": the `memberships` table, `members` without `program_id`, the `dependency_pairs` key and references, the **ownership** and **membership** column groups (with `COLUMN_REASONS` in the test), and a sentence for migration `017` in the owner section with the number of tables that now carry `owner_id`
  - [x] The `project_id` row says "A member belongs to one program", and "The reach read" says `program_id` is bound as a parameter: correct both. Say that a removed member keeps its rows

- [x] **2.12 Success**: checks pass; `grep -rn "sole_program" src` finds only the callers 2.6 names; `tests/hub/test_hub_empty.py` and the adoption tests pass with `memberships` counted and emptied

**Commit**: `feat: store memberships as their own record`

## 3. Reads follow every membership (D6; effort 4)

The new behavior is tested in `tests/operations/test_membership_reads.py` (the walkthrough names it), with two-program members seeded through `insert_membership`.

- [x] **3.1 A program note is sent by a member of that program**
  - [x] `reject_codes.py`: `SENDER_NOT_IN_PROGRAM = "sender_not_in_program"`. `send_note._recipients`: after the unknown-program check, refuse when the sender has no row in the program; the detail lists the sender's programs. The resend check stays first, so a retry of a note already sent is `unchanged` even after its sender left
  - [x] `docs/cli-contract.md`: the code in the request rejection table and the rule in the notes section. The `send` tool description (`mcp/message_tools.py`) and the `--to-program` help say a program note is sent by a member of that program
  - [x] Tests: the refusal names the sender's programs, writes no note and records the rejected call; a sender in two programs can send to each; a member in two programs gets a note to either one exactly once; an unknown program is still `unknown_recipient`

- [x] **3.2 `changes` and release notes**
  - [x] A helper both `changes` and `set_up_state.working_directory_of` use: merge a consumer's pairs by provider, in provider id order, with the sorted programs; `consumed` is `from_source` when any of the pairs is. `DependencyState` gains `programs` (the design's D7 table), so a provider shared by two programs is one entry of the working directory's `depends_on` that names both; under a `ProgramState` it holds that program
  - [x] `ProviderPair` gains `programs`; its releases are read once, with the merged mode. The text of `changes` does not change. `release_note_recipients` returns each consumer once
  - [x] `docs/cli-contract.md`: `programs` in the `changes` result and in a `depends_on` entry of an `add` or `rm` result
  - [x] Tests: a member in two programs sees a report from a provider in each; two members that share two programs with the pair in both, `from_release` in one and `from_source` in the other: the provider is listed once with `from_source` and both programs, the working directory's `depends_on` says the same, and one release note is written
  - Note: the helper is `operations/merged_pairs.py` (added to the design's component table). The `depends_on` test reads `working_directory_of` (moved onto it in 4.1, which gave that result `programs`).

- [x] **3.3 `pause_sources` returns every program**
  - [x] `steps/models_pause.py`: a step model with `program`, `members` and `concept_checkout`; `PauseSourcesReply` has `programs`, a tuple of it in program id order, and loses the three single fields. `steps/sources.py` builds one entry per `programs_of`
  - [x] `program_sources.py`: a function that runs `read_program_sources` once per entry and returns the tuple of `ProgramSources` or the first problem. A concept with the same member and path as an earlier entry's is not read again and that entry's `concept` is `None`; each concept read is allowed `max_chars` less the characters of the concepts already read
  - [x] Every problem's prefix names the program as well as the concept member, so a `missing` problem says which program it is about
  - [x] `answering/passages.py`: `assemble` takes a sequence of `ProgramSources` and offers each one's files in order. `pause_context._assemble` drops the asker's own file for each program whose concept the asker holds. Add `answering/passages.py` and `answering/answering.yaml` to the design's component table
  - [x] `answering.yaml`: both descriptions of `program_concept` and `program_members` say "a program this project belongs to" and that there can be more than one; keep every kind and rule
  - [x] Success: a member in one program gets the same passages, in the same order, as before
  - Note: `ProgramRead.concept_checkout` moved to the end with a `None` default, since `read_every_program` takes it from each entry. The pinned kind sentences in `test_pipeline_yaml.py` and the `PREFIX` in `test_program_sources.py` follow the new wording.

- [x] **3.4 Answering-run tests**
  - [x] `tests/operations/test_settle_step.py`: two entries in id order, each with its own concept checkout on the calling machine
  - [x] Through `gather_rig`: a member in two programs is given both member lists and both concepts; the same concept in two programs is read once and appears once; the second of two different concepts is allowed only what the first left (`too_large`); a second program whose concept member has no checkout here is `missing` and named
  - [x] A standing answer for either program reaches the run, and one for a third does not
  - [x] `standing` with reach `all`: the size check measures a member in two programs once
  - Note: the gather cases are in `test_gather_two_programs.py`; the standing-answer and reach `all` cases are in `test_membership_reads.py`, which the walkthrough names.

**Commit**: `feat: follow every membership in notes, changes and answering runs`

## 4. Results and views (D7; effort 4)

- [x] **4.1 The result fields**
  - [x] Rename `program` to `programs: tuple[str, ...]`, sorted, keeping each field's position: `HereEntry` (empty for a directory that is no member), `MemberRow`, `WorkingDirectoryMember`, `DecisionsRecord`, `SettledEntry`, `ClosedNowEntry`. Each holds every program the member's rows name, not only those in scope
  - [x] `DependencyRef` and `DependencyRow` gain `program`, as their last field. `ProgramStatus`, `ProgramRow`, `StandingRow` and `to_program` do not change
  - [x] `members_view`: one row per member, in today's order (programs in id order, then members by id; a member already listed is skipped). `depends_on` is every pair of the member, each with its program. `--program` keeps the members in that program, with all their programs
  - [x] Bare `list` keeps a row when any of its programs is in scope. `status` lists a member under each of its programs in scope; `closed_now` has one entry per question
  - [x] Delete the `sole_program` uses these fields had

- [x] **4.2 Field tests**
  - [x] With a member in two programs: `status` from its checkout covers both and lists it under each with the same runs, questions and sessions; `--program` narrows to one; `here.programs` has both
  - [x] `list members` has it once with both programs, with and without `--program`; `list programs` has it under each; bare `list` from its checkout has the members of both, each once
  - [x] `decisions --program P` lists its answers with both programs; a removed member's answer has the programs its rows name; a closure appears once in `closed_now` with both
  - Note: the field tests are in `test_membership_views.py`.

- [x] **4.3 The text**
  - [x] `here.py`: the line of D7, plural with several programs, unchanged with one. `registry.py`: the members table's column is `Programs`, the ids joined with `, `
  - [x] The dependencies table gains a `Program` column when its rows are in more than one program, so a store with one program prints what it does today
  - [x] `scope.py`, `listing.py`, `dispatch.py` and `table.py` change only if a test shows they must: the status tables already print one row per program entry
  - Note: `scope.py`, `waiting.py` and `waking.py` changed: the status text's blocks are not tables, so a shared member's two blocks read the same. Their heading names the program (design D7 updated). `listing.py`, `dispatch.py` and `table.py` did not change.

- [x] **4.4 Text tests** (`tests/cli/render/`)
  - [x] The `Here` line with one program and with two. The members table matches the design's UI example. The dependencies table with pairs in one program (no `Program` column) and in two
  - [x] `status` with a member in two programs: its session, and a question waiting on you, is one row under each, with the program in the Program column
  - Note: tests in `tests/cli/render/test_memberships.py`. A question waiting on you is a block, so the program is in its heading rather than a column.

- [x] **4.5 The captured 269 documents**
  - [x] Run `uv run python tests/readable_baseline.py`, then read `git diff tests/fixtures/before_269`. The only differences may be the D7 fields and the door version values. Anything else is a defect to fix in the code, not in the capture
  - [x] `tests/test_json_unchanged_269.py`: `CAPTURED_DOOR_VERSION` goes from 4 to 6, with the new capture and not before it. Its docstring and `readable_baseline.py`'s say the files were captured again in slice 267 and why
  - [x] Success: the test passes; the differences found are listed under this task
  - Differences found: `here.program: null` → `here.programs: []` and a member's `program` → `programs` (`list members`, `status`); `program` added to each `depends_on` entry and each `list dependencies` row; `door_version` and `hub_door_version` 4 → 6 (the capture was at 4, and it has been 5 since before this slice). Nothing else.

- [x] **4.6 `docs/cli-contract.md`**: the renamed and added fields in the `list`, `status` and `decisions` sections and in `add`'s `working_directory`; the scope of `status` and bare `list` from a member's checkout (every program it is in); the `Here` line; the `Programs` and `Program` columns; and that counts are per program, so adding them up counts a shared member's items once for each
  - [x] `grep -rnE "\"program\"|\.program\b" tests/live`: these tests are not in the default run, so update any that reads a renamed field
  - Note: the live tests read `program` from a `SetUpResult` and a status `ProgramStatus` only, which did not change.

**Commit**: `feat: show every program a member is in`

## 5. The engine without a program, and `rm` (D4, D5; effort 4)

`rm` comes before `add`: at this section's commit nothing can join a second program yet, so `add` may still use `sole_program`. Tests seed the second membership.

- [x] **5.1 Which program a call means** (new `operations/set_up_programs.py`)
  - [x] One function for `add` and `rm` (D4, rules 1, 3 and 4): the program given; else the member's only one; else none, when it is in several. One function that builds the `program_required` problem: what needs a program, the member's name, its programs, and that `--program ID` is the way on
  - [x] `SetUpProblemCode.PROGRAM_REQUIRED`, also in `WRAPPED_DETAIL_CODES` (`cli/render/registration.py`), since its detail holds the way on and must not be cut
  - [x] The text keeps the renderer's format, `rejected: <code>:` and then the detail. The design's UI example shows another layout: correct it there

- [x] **5.2 An optional program in the engine**
  - [x] `SetUpRequest.program` is optional. With none, `_write_concept`, `add_membership` and the pair writes are skipped and the result's `program` is null. `ResolvedRequest.program_id`, `_working_entry`, `rejected`, `check_request`, `_member_problems`, `check_removal` and the functions it calls take an optional program
  - [x] `check_request`: a request with no program that carries a concept (given, null included), a `depends_on`, `remove.pairs` or an entry that would create a member is `program_required`. A removed member coming back with no program is allowed: it returns to the programs its rows name
  - [x] With no program the other checks do this: the `empty_program`, provider, concept-member and pair checks and `members_after` are skipped, since what they check was already refused; the authorize keys are checked as today; `remove.members` needs only a member row, removed or not, and keeps the open-question check
  - [x] Tests (`test_set_up_validation.py`, `test_set_up_checks.py`): each of those cases; a request with no program that changes a registered member's rules is applied and changes no membership. Known reversal: the `test_set_up_validation.py:61` case, a request with no program that would create a member, is `program_required` instead of `malformed`
  - Note: `unknown_program` is added here as well as in 6.1: a request that only removes, naming a program that does not exist, is that one problem (D4, rule 1), rather than `empty_program` beside a `not_a_member` for each reference. `rm --concept --program` on an unknown program stays `malformed`

- [x] **5.3 `remove.memberships` in the engine**
  - [x] `RemoveRequest.memberships`: member references to take out of the request's program. In a request with no program it is `program_required`
  - [x] `set_up_remove_resolve.py`: resolve it like `remove.members`. An active member whose only program is the request's becomes a whole removal, so every check and write of removal applies (D5, the last program). A problem's path names the list the reference was given in
  - [x] Contradictions are `malformed`, as for `remove.members`: the same member under `members`, under both removal lists, or as the end of a pair in the request
  - [x] Checks: a member with no row in the program is `not_a_member` and the detail lists its programs; a removed member with a row there is no change, and its row stays; open questions block only a whole removal. `members_after` excludes members that leave
  - [x] Write: `leave_program`, then the record `removed membership NAME in program ID` with the new `ChangeSubject.MEMBERSHIP`. Nothing else of the member is touched

- [x] **5.4 The concept member**
  - [x] One check for both removals: a member leaving P may not hold P's concept, and a member removed whole may not hold any program's, unless this request clears or moves that concept. One problem names every such program and, for each, `amoeba rm --concept --program ID`
  - [x] `SetUpProblem` gains `concept_programs: tuple[str, ...] = ()`, filled as `open_questions` is, so the renderer prints one command line per program without reading the detail. `clear_concept_command` takes the program

- [x] **5.5 Engine removal tests** (`test_set_up_remove.py`, `test_set_up_remove_request.py`, `tests/cli/render/test_registration.py`)
  - [x] Leaving one of two programs: the member, its inbox, requests, member-reach standing answers, checkouts and other membership are unchanged; its pairs in that program are gone and those in the other stay
  - [x] Leaving the last program: the member is removed, its open requests are cancelled as `member_removed`, its checkouts are gone and its membership row stays
  - [x] `remove.memberships` with no program is `program_required`. Each contradiction of 5.3 is `malformed` and writes nothing. The text of a concept refusal over two programs has both commands, uncut
  - Note: the engine tests for 5.2 to 5.4 are in a new `tests/operations/test_set_up_memberships.py`, seeded by `tests/operations/shared_members.py`. The `program` case of `test_set_up_validation.py` moved there as `program_required`. The wrap may break a long detail at a hyphen, as for the other wrapped codes

- [x] **5.6 `rm` builds the request from D4's cases**
  - [x] A new `operations/rm_request.py` replaces `_program_of` and `_remove_request`: one function each for what the members, the pairs and the concept mean, and a short one that `rm` calls to put them together
  - [x] Members with no `--program`: removed whole, the request has no program. Members with `--program`: `remove.memberships`. A bare `rm --program ID` is the caller's member leaving `ID`
  - [x] Pairs with no `--program`: the program from `programs_of_pair`. Several, or pairs in different programs: `program_required`, listing them. A pair in no program is dropped from the request; when nothing else is left the result is `unchanged`, with the state of the program its two ends share when they share exactly one (as today), else null. An end that was never a member is `not_a_member`, as today
  - [x] `--concept` with no `--program`: the program of the pairs when pairs are given, else the one program of the members named, or of the caller's member. Several: `program_required`, listing them
  - [x] Members with a pair or `--concept` and no `--program`: the request has the program those resolve to, and the members are removed whole
  - [x] A `--concept` with a program that does not exist stays `malformed` (`test_rm.py:244`)

- [x] **5.7 `rm` tests** (`test_rm.py`, `test_rm_by_name.py`, `test_rm_cascade.py`, `tests/cli/test_rm_cli.py`)
  - [x] The design's Test Cases for `rm`, one test each
  - [x] Known reversals to note: `test_rm.py:166-170`, `:174-178` and `:196-199` (the design's table), and tests that read `program` from the result of `rm NAME` (D5: null) or expect the concept command without `--program` (D5)
  - Note: the multi-program cases are in a new `tests/operations/test_rm_memberships.py`; the three reversed tests of `test_rm.py` were rewritten in place

- [x] **5.8 Docs and help for `rm`**: `docs/cli-contract.md`'s `rm` section and the request document (`program` optional, `remove.memberships`, the last program, the pair and concept rules), `program_required`, the `membership` change subject, `concept_programs` and the concept command; the `--program` help; the `rm` tool description. `member_of_other_program` stays in the document's code list until section 6 deletes the code
  - [x] Success: checks pass; `grep -n "sole_program\|MEMBER_OF_OTHER_PROGRAM" src/amoeba/operations/rm*.py` finds nothing

**Commit**: `feat: let a member leave one program`

## 6. `add`: joining a program (D4, D5; effort 3)

- [x] **6.1 Joining in the engine**
  - [x] Delete the other-program check in `set_up_checks.py` and `SetUpProblemCode.MEMBER_OF_OTHER_PROGRAM`
  - [x] `SetUpProblemCode.UNKNOWN_PROGRAM`, also in `WRAPPED_DETAIL_CODES`. `check_request`: a program that does not exist is `unknown_program` (the text of `unknown_program_problem`) for each entry that is an active member (D4, rule 1), whatever else the request holds. With no members it stays `empty_program`. A request whose entries are all created or brought back still creates its program
  - [x] `_write_member` adds the record `added membership NAME in program ID` when `add_membership` wrote a row for a member that was already active; a created or returning member's membership stays part of its `added member` record
  - [x] `keep_only_program` runs only when the request has a program and the member is coming back (D4, rule 5)

- [x] **6.2 `add`**
  - [x] `_add_one` takes the program from 5.1's function for a registered member, from the plan for a new one, and from the removed member's rows for one coming back. With none, and a `depends_on` or a concept in the request, it refuses with the fuller `program_required` before the engine runs; otherwise it sends the request with no program
  - [x] `MemberPlan.program_id` is `None` for a member coming back with no `--program`. Correct the docstrings of `add.py` and `add_member.py`
  - [x] Delete `sole_program` and its tests; `grep -rn "sole_program" src tests` finds nothing

- [x] **6.3 Tests** (`test_add.py`, `test_add_member.py`, `test_set_up_*.py`, `tests/cli/`)
  - [x] The design's Test Cases for `add`, for the bulk request, and for a removed member that comes back, one test each. The unknown-program case also asserts that no row of any table changed
  - [x] `add --program P` joins from the member's checkout and with `--project`; the change line is as in D5. `add --rules` with no `--program` on a member in two programs changes the rules and no membership, and its result has `program` null
  - [x] `add --depends-on X` with no `--program` on a member in two programs: `program_required`, listing both. With `--program` the pair is in that program only
  - [x] A bulk file that names a program that does not exist, with one entry that would create a member and one registered member, is `unknown_program` and writes nothing
  - [x] Join, then `rm NAME --program`: the store's rows are what they were before the join
  - [x] Known reversals to note: `test_add.py:188` and `test_set_up_checks.py:77-84`. Neither creates the program it names, so each becomes two tests: `unknown_program` as it stands, and the member joins when the program is there
  - Note: the multi-program cases are in a new `tests/operations/test_add_memberships.py`. `test_add_member.py`'s "comes back in its program" now expects no program in the plan (6.2)

- [x] **6.4 Docs and help for `add`**: `docs/cli-contract.md`'s `add` section (the `--program` row with the rules of D4, `unknown_program` in the code list, `program` null) and "Which member" step 3. The `--program` help and the `add` tool description say the same
  - [x] Success: checks pass; `grep -rn "member_of_other_program\|MEMBER_OF_OTHER_PROGRAM" src docs tests` finds nothing

**Commit**: `feat: let a registered member join another program`

## 7. The hub and adoption (effort 2)

- [x] **7.1 Two machines** (`tests/hub/test_members_door.py`): a member joined to a second program from one machine is listed with both programs from the other, and leaves it from the other. The refusals `unknown_program` and `sender_not_in_program` read the same over the door as locally
  - Note: the local side of the comparison is the same machine after `amoeba leave` and `amoeba init`, running the same commands on its own store

- [x] **7.2 Adoption**: `tests/store/seed_all.py` puts one member in a second program. `tests/hub/test_adopt.py` asserts that the hub's `memberships` count and rows match the laptop's; `test_hub_empty.py` asserts the table is emptied

- [x] **7.3 A hub at schema 16** (`tests/hub/`): a fixture hub whose store is the schema-16 fixture starts, has one backup for version 16 under `pre-migration/` in its `backup_dir`, and is at 17 with every membership. Started from that backup, it migrates again and has the same rows
  - [x] Write the backup path, relative to `backup_dir`, into the design's Migration Plan under "A hub", which asks for it
  - Note: the second start is given a later time, since its own pre-migration backup is named by it. The rows compared leave out `members.updated_at`, which the hub stamps when it names a nameless member on open

**Commit**: `test: cover shared members over the hub and in adoption`

## 8. The remaining documents (effort 1)

- [x] **8.1 `docs/program-rules.md`**: removing a repo from its last program is what cancels its requests, and leaving one of several does not; a program note is sent by a member of that program. The four pasted blocks do not change

- [x] **8.2 `docs/mcp-server.md`**: the `add`, `rm` and `send` rows and the notes bullet; the changed result fields; that `bulk`'s `program` is optional and `remove.memberships` is new

- [x] **8.3 `CHANGELOG.md`**, under `[Unreleased]`: a member can be in several programs (`add --program` joins, `rm NAME --program` leaves one); the renamed `-j` fields; `sender_not_in_program`; and that the hub is upgraded before its clients, because the door version changed

- [x] **8.4 Success**: read the four documents of the design's Technical Scope once against the code: every field, code and flag they give for this slice exists, and the last Technical Requirement about documents holds. Checks pass

**Commit**: `docs: describe members in several programs`

## 9. Walkthrough and final validation (effort 2)

- [x] **9.1 The design's Verification Walkthrough**
  - [x] Run steps 1 to 13 as written, all under one `mktemp -d` directory. When a step fails, still run those that do not depend on it, fix the cause and run it again
  - [x] Replace the quoted outputs in the design with the real ones, and drop the word "Draft"
  - [x] Run step 13 whatever happened in steps 1 to 12. Confirm afterward that the temporary directory is gone, and that `~/.local/state/amoeba` and `~/.config/amoeba` have no file newer than the start that the walkthrough wrote
  - Note (20261214): step 6 showed the text output cutting `sender_not_in_program` before the sender's programs, so `send_note.py` now puts them first in the detail, with a test in `tests/cli/test_send_note_cli.py`. Every other step gave the designed result.

- [x] **9.2 Live tests**: `uv run pytest tests/live/program tests/live/notes tests/live/answering tests/live/pause/test_status_walkthrough_live.py`. They need the `AMOEBA_LIVE_*` variables (`tests/live_settings.py`) and are pre-authorized. They cover changes, notes, the answering prompt changed in 3.3 and the status fields
  - [x] Afterward `sq runs list --all` shows none of the runs they started; prune any that is left with `sq runs prune <run_id>... --yes`
  - Note (20261214): program, notes and status walkthrough tests: 8 passed. `tests/live/answering`: `test_answering_run.py` passed 6 of 6 on its own run, and the other 8 tests passed in the folder runs. The two folder runs failed 5 and 3 of its cases: the pipeline model answered the question instead of echoing it (the stored questions show this; filed as #56), plus one `check_said_no` that did not recur. No run was left behind.

- [x] **9.3 Final validation**
  - [x] `uv run ruff format --check`, `uv run ruff check`, `uv run pyright` and `uv run pytest` (which includes `tests/load`) pass
  - Note (20261214): all pass; the suite ran in chunks, 6779 tests.
  - [x] Confirm that each Success Criterion of the design is covered by a check recorded above
  - [x] With no client file, the operation tests of sections 3 to 6 run on the local store, which is the last Integration Requirement

**Commit**: `docs: complete slice 267, members in several programs`
