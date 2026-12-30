---
docType: tasks
slice: the-check-and-the-grants
project: amoeba
lld: user/slices/323-slice.the-check-and-the-grants.md
dependencies:
- 320
- 321
- 322
projectState: Slices 320 (cases), 321 (replay) and 322 (look-ups) are merged to main
  and not released. The installed Amoeba and the hub are 0.9.0, door version 10. The
  checkout has schema 28 and door version 12. The judge decides alone. No code of
  this slice exists.
dateCreated: 20261229
dateUpdated: 20261229
status: in_progress
turns: 54
promptTokens: 6682360
cachedTokens: 6380989
cacheWriteTokens: 301327
completionTokens: 58861
durationSeconds: 469.9
costUsd: 4.86421
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-6:
    rounds: 2
    costUsd: 4.864209799999999
    completionTokens: 58861
revision_number: 1
---

# Tasks: the-check-and-the-grants (slice 323)

## Context Summary

- Working on slice 323: a second model call (the check) lists the guarded actions a decision orders and the user's words for each, code confirms each grant, and a decision with one missing grant goes to the PM as a recommendation. In return the judge decides by default. Migration `029`, door version 13, config key `judge_check_model`.
- The design (D1 to D9, State Management, API Contracts, Database / Storage Schema, UI Specifications, Test Cases, Verification Walkthrough) is the reference; tasks point at it and do not repeat it. "Test Case" below means a line of its Test Cases section.
- Branch `323-slice.the-check-and-the-grants` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- Next planned slice: 324 (Needs you, by question).

Decided in this breakdown, and written into the design: what `decide` gives; rules on the main branch that cannot be read grant nothing and do not end the judgement; an entry of his with no id or time counts as left out; `check` has `words_left_out`; an order keeps `missing`, why it has no grant; a spend's amounts are looked for in figures; the sentence for a rules file that only the judge named; a run keeps the run it is compared with, and the refusals of the new options; the replay reads main's rules at the commit of then; the new modules `check_input.py`, `stand_in_quotes.py`, `store/case_orders.py` and `replay/check_count.py`; until 8.2 the hub takes `settled` with no check, so that each commit works.

Code facts, checked on 20261229. Source paths are under `src/amoeba/`.

- `judge_hand_off` calls a function `ask(prompt, model, seconds)`. `ask_model` is passed by `cli/stand_in_command.py` and `src/replay/run.py`. Tests replace `stand_in_command.ask_model` through `stub_model` in `tests/cli/stand_in_support.py`, and by themselves in `test_stand_in_report_door.py`, `test_stand_in_decides_nothing.py`, `test_stand_in_look_ups.py` and `tests/hub/test_cases_across_machines.py`.
- The hook works out the model's time with `model_seconds` before `_decide` reads the rules and the memory.
- `read_committed_sources` gives a `SourcesProblem` of the kind `sources_unreadable` both when git fails and when an import leads out of the repo. With an optional choice and no file at all it gives `sources_missing`, and past the bound `sources_too_large`. It reads through `git show`, `git log` and `git ls-tree`, which also work inside a repo's `.git` directory (tried on 20261229).
- `read_refs` in `look_ups/refs.py` finds the main branch. It runs git with a time limit of its own.
- `fresh_user_entries` in `operations/pm_requests.py` gives every message and dialog answer of a session since a time. `EVER`, the time that takes them all, is in `src/replay/sources.py`, which nothing that ships may import. It passes over an entry with no id or time and calls `on_unreadable`.
- `store` may import nothing of `operations`, so it keeps an action and a grant's kind as text. `steps` may import nothing of `RUNS_EXTERNAL_TOOLS`.
- `tests/operations/test_every_case_exits.py` needs a walk by the steps alone for each `CaseReason`. `tests/test_page_vocabulary.py`, `tests/test_page_fixtures.py` and `tests/test_contract_docs.py` hold the page and the contracts to the hub's enums, view fields, columns and config keys. So each of those changes in one commit with its page part and document.
- `CASE_COLUMNS` in `store/sql_cases.py` is read by position in `case_from_row`. `look_ups` is not in it, because no list may read it.
- `without_migration_028` in `tests/store/table_dump.py` is what the tests of older migrations go through. No `schema_28.py` exists.
- `tests/looking_claude.py` reads `--mcp-config` from every call, and a call of the check has none.
- `run_calls` starts a job only while its own limit fits under `--max-cost`. A run's results are lines, and a missing field with a default is read.
- The set has 763 entries with what was known, 649 with a usable label, 511 of those with an action at stake, and a sample of 97. No label's decision is over 4,000 characters.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass; for a change under `page/` also `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build` there. At each `**Commit**:` marker the whole suite passes: `uv run python scripts/run_tests.py all`.
- **Existing tests.** Mechanical updates (a changed signature, type or field, a moved name, a pinned set, count, version or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins: D1 (a decision is checked), D3 (the judge's share of the time), D6 (the judge's instructions), D7 (what the agent is told, a decision with no basis) or D9 (`run`'s arguments and calls). Note each such test under its task. The design's table and the tests named here are examples, not the whole list.
- **Private text.** Fixtures are invented. No error, log line or refused request holds his words, a case's text or a model's reply. Nothing from the real set goes into a test, a note, a commit message or this file; ids, counts, costs and times may.
- **No test calls a model or the network** outside `tests/live`. A process is started with `contained_popen` or a bounded `subprocess.run`, with a named environment (`live_environment.process_environment`).
- **Text from outside** is shown in the CLI through the helpers of `cli/render/text.py`, and on the page as text.
- **Long commands** (the whole suite, `replay run`): if the step refuses a background shell, run them in parts under the shell's limit. `replay run` stops at `--max-cost` and prints the `--continue` command that goes on.
- New files stay under 300 lines and functions around 50.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.

---

## 1. The grants (D4; effort 2)

- [x] **1.1 `operations/guarded_actions.py`**: `GrantKind` (`standing`, `said`, `rule`), the one table that gives each kind its `Authority`, and a function that says whether a kind can grant an action, worked out from that table and `AUTHORIZED_BY`. Nothing else in the file changes
  - [x] Tests in `tests/operations/test_guarded_actions.py`: every kind has an `Authority` that is not `nothing`; `rule` grants the four actions of D4 only; no kind grants `destroy` or `his_alone`
- [x] **1.2 `operations/grants.py`**, pure: it imports `guarded_actions` and nothing that runs or reads
  - [x] `Source` (`kind`, `number` or `path` and `commit`, `words`) and `Order` (`action`, `on`, `amount_usd`, `limit_usd`, `source` or null), frozen Pydantic models with the bounds of the API contract, each bound a constant here. A `Source` has a number exactly when its kind is no `rule`, and a path and a commit exactly when it is one. The amounts are null but for a spend
  - [x] `holds_words(source_text, words)`: by letters and digits alone, without case. Words with no letter or digit are never held
  - [x] `amount_in(text, amount)`: whether the text has that number in figures (`$5`, `5.00`, `1,200`)
  - [x] `Missing`, the enum of the design's Patterns section, with its one table of texts beside it. A text reads well after "no words of yours allow it:", holds none of his words, and names the record and the case for `used`
  - [x] `Facts`: the texts of the standing answers that hold, by number; the texts of the records, by number; the uses, by record and action, each with its case; `stopped`, `wrote_since`, `words_left_out`; the decision's text
  - [x] `confirm(orders, facts)`: for each order its grant, or a `Missing` with its text. An action that no kind can grant is `not_enough`, whatever its source. A `rule` holds when its kind may grant the action
  - Note: a source whose words are not in its record or standing answer is `no_source`. `confirm` gives a `Confirmed` for each order: the order, its `Missing` or null, and that in words.
- [x] **1.3 Tests of 1.2** (`tests/operations/test_grants.py`)
  - [x] For each guarded action and each kind: granted or not, as D4's table says. Every `Missing` is reached and has a text. Every `GrantKind` has its rule
  - [x] Test Cases: words that differ only in quotes, spaces, case or markup; no words, or none with a letter or digit; up to $5 against $500, $4 and no amount; data that cannot be recovered with a standing answer that allows it; a push that is granted beside a release that is not
  - [x] `stopped`, `wrote_since` and `words_left_out` each withhold every order, and an empty list of orders is not affected by any of them

**Commit**: `feat: add the rules for what may grant a guarded action`

## 2. The rules on the main branch (D5; effort 2)

- [x] **2.1 `operations/rules_gather.py`**: `_LimitedRun` becomes `LimitedRun`, with its seconds and the words of its limit as arguments. `gather_rules` there still reads `RULES_READ_SECONDS` when it is called, because a test replaces it. Its tests pass with only the name changed
- [x] **2.2 `look_ups/refs.py` and `programs.py`**: `read_refs`, `git_text` and `git_result` take the function that runs a command, with today's as the default. No other caller changes
- [x] **2.3 `operations/check_input.py`**, pure, starts here with `MainRules`: the files as path from the repo's root and text, the text to show (a passage that two files share only once, by `file_pieces`), the branch, the commit, and why there are none when there are none
- [x] **2.4 `cli/stand_in_rules.py`**
  - [x] `rules_at(repo, commit_or_ref, directory, run)`: `CLAUDE.md` and `AGENTS.md` of `directory` and each one above it up to the root, all optional, through `read_committed_sources` with the bound of 60,000 characters. Any `SourcesProblem`, and a directory whose name is no valid entry, gives a `MainRules` with no file and the reason, and so does the `NotKnown` that `read_refs` raises in `gather_main_rules`
  - [x] `gather_main_rules(cwd)`: the git root and the place of `cwd` in it, both with links followed; the main branch by `read_refs`; then `rules_at`. All its git calls share one `LimitedRun` of 8 seconds, a constant here
  - [x] `gather_rules` and `gather_memory` do not change
  - Note: `rules_at` also takes the branch's name, which the user is told. A file keeps its whole text beside what is shown of it, so words in a passage that two files share are found in either.
- [x] **2.5 Tests of 2.4** (`tests/cli/test_stand_in_main_rules.py`, real repos from `tests/git_repo.py`)
  - [x] Test Cases: a session in a subdirectory, whose rule is in the root's file; no `AGENTS.md`, and no rules file at all; a worktree on another branch; no main branch, and a directory in no repo; git that fails or is too slow, for the refs and for the files, and an import that leads out of the repo: each gives a `MainRules` with no file, and nothing is raised
  - [x] A rule only in the working tree, and one on another branch, are not there. The repo's own `main` goes before `origin`'s copy. An `AGENTS.md` that repeats `CLAUDE.md` is counted once. Over 60,000 characters: no file
  - [x] Success: checks pass

**Commit**: `feat: read a repo's rules as committed on its main branch`

## 3. The wording that both models share, and the readers' errors (effort 1)

- [x] **3.1 `operations/asked_for_work.md`**: the section "What counts as the work they asked for" of `stand_in_instructions.md` below its heading, word for word, with `{{ASKED_FOR_WORK}}` in its place. `filled_instructions(path)` in `stand_in_prompt.py` fills in that mark and `{{ACTIONS}}` where a file has them; `instructions()` uses it, and so does `instructions_of` in `src/replay/shown.py` with the path of its own file. The loop over `DESCRIPTIONS` is then in one place
  - [x] `pyproject.toml` has the new file in both `artifacts` lists, and `tests/test_wheel_contents.py` looks for it
- [x] **3.2 Tests of 3.1**: no mark is left in any filled text. `prompts_hash()` before and after the change is the same; note both here
  - Note: `prompts_hash()` is `802832459668…e335` before and after.
- [x] **3.3 `reply_object` and `read_verdict`** in `stand_in.py`: their errors say what is wrong and where, and hold nothing of the reply, the JSON decoder's text and the unknown verdict's name included
  - [x] Tests: a marked word in a reply with no object, with broken JSON, with an unknown verdict and with no text is in no error, and not in the hook's stderr or on the case

**Commit**: `refactor: share the wording on asked-for work, and quote no reply in an error`

## 4. The setting (D8; effort 1)

- [x] **4.1 `judge_check_model`** in `user_config.py`, `starter_config.yaml` and `docs/config-contract.md`, its example and its count of keys read on the hub included. `CASE_KEYS` and `user_config()` in `tests/user_configs.py` have it
- [x] **4.2 Tests**: a blank value and a missing key are refused and name the key; `amoeba init`, `amoeba hub init` and `scripts/update_live.py` add it (Test Case: the key is missing)
  - [x] Success: checks pass

**Commit**: `feat: add the model of the check to the config`

## 5. The case (D4, D7, State Management; effort 5)

- [x] **5.1 Fixture first**: `tests/store/schema_28.py`, a store at 28 with a case in each state, one with look-ups, and a highest case that was deleted, so that `sqlite_sequence` is above the last row. `tests/store/test_schema_28_fixture.py` says what it is

**Commit**: `test: add a store at schema 28`

- [x] **5.2 A basis that is no record**, in the hub's code and the CLI
  - [x] `BasisKind` gains `rule` and `judgment`. `CaseBasis.number` may be null and `path` is new; an entry stored without `path` reads as null. `encode_basis` writes both, and `_decode_basis`, which refuses a null number today, takes it. `BasisView` has the same
  - [x] `cli/render/case.py`: the words of the two kinds, with no `#` where there is no number
  - [x] Tests: a basis with a null number and one with no `path`, written and read back; each kind in `tests/cli/render/`
  - Note: A rules file reads as `the rules file PATH`, with its words after it when there are any, and a judgment as its own text.
- [x] **5.3 The same on the page and in the documents**; `tests/test_page_vocabulary.py` and `tests/test_page_fixtures.py` hold it to 5.2
  - [x] `data/constants.ts` and `data/case-schemas.ts`: the kinds, a `number` that may be null, and `path`
  - [x] `activity/case-view.tsx`: `RestsOn` and its key work with no number. A `rule` shows its path and words, and a `judgment` its text as Amoeba's; neither links to a record or is called the PM's words
  - [x] A case of each kind in `page/fixtures/full.json`, and tests of each in `activity/case.test.tsx`
  - [x] `docs/cli-contract.md`, `docs/store-contract.md` and `docs/mcp-server.md`: the kinds, the null number and `path`
  - [x] Success: checks pass, the page's four commands among them
  - Note: The kinds are in two cases of `full.json` that were there already: a rule in case 13, a judgment in case 3. A rules file's words have no speaker on the page, so `Text` takes none.

**Commit**: `feat: let a decision rest on a rule or on Amoeba's judgment`

- [x] **5.4 `store/schema/029_case_orders.sql`** by the design's Database section and the rebuild in `docs/store-contract.md` (`025` is the pattern): the justification in its head, every column, all eight indexes with their conditions word for word, `sqlite_sequence`, `cases_ordering`, and the owner trigger last. `EXPECTED_SCHEMA_VERSION` is 29
  - [x] `CaseReason` gains `no_grant`, `unclear` and `check_failed`, of which only the last is in `NOT_JUDGED_REASONS`.
  - [x] Tests: `tests/store/test_migration_029.py` (every row, index and trigger, the next case number, the foreign keys), `without_migration_029` in `table_dump.py` for the older ones, and `tests/hub/test_schema_28_start.py` (the hub's backup, then the migration)
  - Note: `_without_unused` takes out the `sqlite_sequence` row at 0 that the rebuild gives `cases` in a store that never held one.
- [x] **5.5 The store's code**
  - [x] `store/case_orders.py`, as `case_look_ups.py` is: the stored order (`action`, `on`, the amounts, `grant`, `missing`), its writing and reading, `orders_of` for one case, and `uses_in(conversation)`: for each record and action the settled case that rests on it, by one statement that has `cases_ordering`'s condition from one constant
  - [x] `Case` and `CASE_COLUMNS` gain `check_model`, written by `open_judging`
  - [x] `settle_case` and `leave_case` store the orders. `settle_case` also takes a time before which the case may not expire, and keeps the later one
  - [x] Tests in `tests/store/test_case_orders.py` and `test_cases_ends.py`: written and read back; a declined case gives its uses back; the later expiry; `uses_in` in the list of `test_each_statement_searches_its_index`; no list of cases reads the orders
  - Note: A grant's kind is spelled as the `BasisKind` of the same source, held by a test, so `uses_in` compares with no value of `operations`.
- [x] **5.6 The steps** (`steps/models_cases.py`, `cases.py`, `case_basis.py`, new `case_grants.py`)
  - [x] The request and the terms by the API Contracts. The orders in it are the `Order` of 1.2. `check` with a verdict other than `settled` is refused. `settled` with none is still taken until 8.2, as today's hook sends it
  - [x] `case_grants.py` makes the `Facts` of 1.2 from the rows: `standing_reaching` of the case's member, `get_said` of this session, `uses_in`, `first_said_since`. `case_settle` confirms in its one transaction, then settles, or leaves the case with `no_grant`, the text as its decision and the reasons in `detail`, cut to its bound
  - [x] `unclear` and `unchecked` leave the case with `text` as the decision and `detail` as why. Every way to the user goes through the one that closes a case he has already written on
  - [x] The basis by D7: each source once, `judgment` when a settled one has nothing else
  - [x] `DOOR_VERSION` is 13. The hook's `settle_case` sends the new fields as null, so that it works as before
  - Note: Two passages of one rules file that allow two orders are one basis with both, so each source is there once.
  - Note: Tests changed for D7: a decision that cites nothing the hub holds now rests on Amoeba's own judgment (`test_case_steps.py`, `test_case_look_ups.py`, `test_stand_in_case.py`, `test_stand_in_said.py`, `test_stand_in_look_ups.py`).
- [x] **5.7 Tests of 5.6** (`tests/operations/test_case_grants.py`, with `CaseRig`; its `settle_document` gains the fields)
  - [x] Test Cases: he writes while the judge works, with and without something guarded; the standing answer is withdrawn meanwhile; a push that is granted and a release that is not; one message for a merge and a push in two cases; a declined decision gives the words back; `case_keep_days` below `said_keep_days`; data that cannot be recovered; a case from before the upgrade; a settled case whose hook was killed has used its words
  - [x] A record of another session, an expired one, and copied words that are not in the row grant nothing. "Yes, release it" lets one release through, and the second goes to him with said 1 and case 1 in its `detail`
  - [x] `test_every_case_exits.py` has a walk for each new reason. A client of door version 12 is refused with the text that says to upgrade it. A refused document's error holds none of its text
  - Note: The text that says to upgrade is the client's, held by `tests/hub/test_call.py`; `test_step_calls.py` now sends a call at version 12 too.
- [x] **5.8 The three reasons in words**, held to 5.4 by the same tests of the page and by `tests/test_contract_docs.py`
  - [x] `cli/render/case.py`, and on the page `data/constants.ts` and `activity/case-words.ts`. `JUDGED_REASONS` there gains `no_grant` and `unclear`, so that only `check_failed` reads "not judged"
  - [x] A case of each reason in `page/fixtures/full.json`, and tests of each in `activity/case.test.tsx` and `tests/cli/render/`
  - [x] `docs/cli-contract.md`: the reasons and the door version. `docs/store-contract.md`: the reasons, columns, index, migration (a rebuild, with why) and the writers' table
  - [x] Test Case: `decisions` after a declined case and one of each new reason
  - [x] Success: checks pass, the page's four commands among them
  - Note: The three cases make the fixture's list longer than two pages, so the page's test of the whole list presses "Show older" once more.

**Commit**: `feat: confirm each grant on the hub and keep the orders`

- [x] **5.9 The orders are shown**: `CaseView` gains `orders` and `check_model`, and `_case` in `activity_record.py` reads the orders
  - [x] `cli/render/activity_record.py`: the orders and "Amoeba recommends" by the UI Specifications, the lines in a function beside `look_up_lines`. The page labels the three reasons' decision in the same way, and lists no orders
  - [x] `docs/cli-contract.md`: the two fields and the text
  - Note: `cli/render/orders.py` has the lines. Each kind of grant is named (a rule with its path and commit), and a spend shows its cost and limit. The page's `detail` is labelled "Why it was withheld" for `no_grant` and `unclear`, where it said "What failed"
- [x] **5.10 Tests of 5.9**: the two texts of the UI Specifications word for word; a control character in an order's text is written out; the page's label
  - [x] Success: checks pass, the page's four commands among them

**Commit**: `feat: show what a decision orders`

## 6. The check (D1, D2; effort 4)

- [x] **6.1 `operations/check_input.py`**: what the check is shown, built by code alone
  - [x] `TypedWords`: the record's number or null, the time, the text cut as a record is, and for a numbered one the agent's text before it, as recorded (at most `SAID_QUESTION_MAX_CHARS`, 2,000)
  - [x] `typed_words(newest_first, records)`: every entry by `fresh_user_entries`, oldest first, since `EVER`, which moves to `operations/pm_requests.py` and which `src/replay` then imports from there, with the number of the record that has its `entry_uuid`. It also says whether an entry was passed over
  - [x] `CheckInput`: the words, whether any are left out, the standing answers, the `MainRules` and the repo's root. One function applies the bound of 60,000 characters with the questions, and leaves the oldest out first
  - Note: `CheckInput` has no standing answers: they come with the judge, from the function of 6.2, and are given to `check_prompt` and `read_check` beside it
- [x] **6.2 `stand_in_judge.py`**: the standing answers that the judge was given (`standing_shown` of `stand_in_prompt.py`, and those that `_gives_in_full` here finds in a look-up) come from one public function, which `judge_hand_off` and the check both use
  - Note: `standing_given`
- [x] **6.3 `operations/check_instructions.md`**: D2's "Its instructions", with the marks `{{ACTIONS}}` and `{{ASKED_FOR_WORK}}`, and the reply's form. Its first line is a constant's text that no other prompt begins with, for the fixture `claude`. No example of a source, amount or words stands where an empty input could make a model copy it
  - [x] Both `artifacts` lists and the wheel's test have it
- [x] **6.4 `operations/stand_in_check.py`**
  - [x] `ask_plain(prompt, model, seconds, *, max_cost_usd, cwd=None)`: one `call_claude` with no tools and no look-ups, in an empty directory of its own when it is given none; the text with cost and time
  - [x] `check_prompt(shown, decision, standing, look_ups)`: D2's table. Of the judge's look-ups it takes the fact line of each known one (at most `FACT_MAX_CHARS`, 200) and nothing else. Each line of an agent's text begins with `| `. It takes no closing message, no look-up's answer and nothing the judge cited, so that it cannot show them
  - [x] `read_check(reply, shown, standing, decision)`: D2's "Code then reads it strictly". `on` is cut at 200 characters and `words` at 1,000 before they are compared and before an `Order` is made, so that the bounds of 1.2 refuse none. It gives `clear`, `why`, the `Order`s of 1.2 and `stopped`. A source that does not count becomes null. `stopped_by` counts whenever it is not null, also when it names nothing that was shown
  - [x] `stand_in_check` joins `RUNS_EXTERNAL_TOOLS` in `tests/test_import_boundaries.py`; `check_input` and `grants` do not
  - Note: `read_check` is in `operations/check_reply.py`, for the size of the module. It takes no decision, since nothing it reads depends on it: `confirm` compares a spend's amounts
- [x] **6.5 Tests of 6.1 to 6.4** (`tests/operations/test_check_input.py`, `test_stand_in_check.py`)
  - [x] Test Cases: a source that was not shown, and words that are not in it; 1,500 characters copied; words only in the agent's question; an order typed seconds ago with no record, and one older than his newest 20; the session's words over the bound; an action that is not on the list; a reply that cannot be read
  - [x] A stop with 25 later messages is in the prompt as `message N`. An entry with no id or time sets "left out". Rules that did not fit are not shown, and the prompt says that none can grant
  - [x] The prompt has no closing message, no look-up answer and no citation: a marked word in each of them is not in it
  - [x] More than 20 orders, no object, a field of the wrong type: a failed check whose text holds nothing of the reply. `ask_plain`'s arguments, against `claude_stub`
  - [x] Success: checks pass
  - Note: the reader's tests are in `test_check_reply.py`

**Commit**: `feat: add the check that lists what a decision orders`

## 7. One judgement from a hand-off (D3, D6, D7; effort 4)

- [ ] **7.1 The judge's `rule`**: `Judgement` and `read_verdict` gain it, null for anything that is no text. `judge_hand_off` keeps it only when the prompt really showed that file within its bound. A path inside the repo is written from the root, any other in full
  - Missing (code review F001, reproduced at close-out): `_RULES_HEADING` in `stand_in_files.py` matches across lines, so with two rules files shown `rules_paths_in` finds neither path and a rule that the judge cites is dropped. It needs the pattern kept to one line, and a test with two whole files from `rules_text`.
  - Note: `judge_hand_off` keeps the path as its prompt shows it, and `decide`, which knows the root, writes it from there. A file counts as shown when some of its text is within the bound
- [x] **7.2 `operations/stand_in_quotes.py`**: `standing_quote` and `look_up_quote` move here from `stand_in.py`. New are the sentences of D7: a rule with its words, a rules file that only the judge named, the one on conditions, and Amoeba's own judgment
  - [x] One function gives a decision's quotes: each source once, the judge's first and then those that orders rest on; the sentence on conditions when anything guarded is ordered; the own-judgment sentence when there is no source
  - Note: `decision_quotes`. To quote a record that only the check was shown, `CheckInput` also holds the `records` of its words
- [x] **7.3 `operations/stand_in_decide.py`**: `decide`, by D3. It takes the `JudgeInput`, the `CheckInput`, the two models, `seconds`, `max_cost_usd`, the judge's `ask` and `ask_plain`, so a test and the replay give their own. The module joins `RUNS_EXTERNAL_TOOLS`
  - [x] `CHECK_SECONDS` and `REWRITE_SECONDS` are constants here. The judge's limit is `seconds` less `CHECK_SECONDS`; with no more than that in all, no model is asked and it raises `StandInError`
  - [x] It gives the `CaseVerdict` for `case_settle`, the judgement with the quotes of 7.2 in the place of `judge_hand_off`'s own, the check's list, `why`, whether it was rewritten, and the cost, time and look-ups of all calls together
  - [x] The judge's failure is raised as today. A failed rewrite is raised too, with the cost so far and the judge's look-ups. A check's failure is `unchecked`, never raised
  - [x] A call that names no cost counts as having used what it was given. With nothing left the check fails, and `why` names the cost limit
  - Note: the cost and the time of all calls together are null when one of them did not say, as on a case today; the replay then counts the whole limit
- [x] **7.4 The rewrite's prompt**, `operations/rewrite_instructions.md`, with a first line of its own as in 6.3, and in the wheel. It is given what D3 lists, and only `text` is read of its reply, cut to a case's bound
  - Note: the prompt and its reader are in `operations/stand_in_rewrite.py`. The rewrite may take what is left less the 20 seconds of its check, so at least 10. With no money left for it, the decision stays unclear
- [x] **7.5 Tests of 7.1 to 7.4** (`tests/operations/test_stand_in_decide.py`, `test_stand_in_quotes.py`, and the judge's tests for `rule`)
  - [x] Test Cases: `already_done` whose text also orders a merge; the judge used all its time, replied in its last second, or used nearly all the money; the rewrite makes it a guarded order; the rewrite fails
  - [x] `for_pm` makes one call, a clear decision two, an unclear one four. Unclear with under 30 seconds left: no rewrite. Each call's seconds and cost limit
  - [x] A rule path that was not shown, or was cut off by the bound, is no basis. Each form of the quotes, and that a source which the judge cites and an order rests on is there once
  - [x] Success: checks pass
  - Verified at close-out, 20261229: "used nearly all the money" had no test. `test_a_judge_that_used_nearly_all_the_money_leaves_the_check_the_rest` is added and passes with its file (42).

**Commit**: `feat: judge, check and rewrite within one time and one cost`

## 8. The hook decides and is checked (D1, D3, D6; effort 5)

8.1 to 8.4 are one commit: the judge is never told to decide more without the check in use.

- [x] **8.1 The walkthrough's fixtures**: `tests/looking_claude.py` tells the judge, the check and the rewrite apart by the first line of the prompt and starts the look-ups' server for the judge alone; its `Script` says what the check lists. `tests/stand_in_turn.py` gains `--text`, `--order`, `--stopped` and `--check`, by the design's walkthrough. `stub_model` in `tests/cli/stand_in_support.py` also stands in for `ask_plain`, with a check that lists nothing unless it is told to. The tests that replace `ask_model` by themselves replace `ask_plain` too, by the same helper: `test_stand_in_report_door.py`, `test_stand_in_decides_nothing.py` (twice), `test_stand_in_look_ups.py` and `tests/hub/test_cases_across_machines.py`
- [x] **8.2 The hook**: `cli/stand_in_command.py` and `stand_in_case.py`
  - [x] It reads the rules, the memory, the main branch's rules and his words, then works out `seconds`: what is left of `judge_turn_seconds` since the case opened, and of the hook's own time. It calls `decide`
  - [x] It sends the verdict, the check's list, `rule` and `detail`. Only the reply `settled` prints. `unchecked` settles the case, writes D3's line to stderr and exits 1. `unclear` and `no_grant` print nothing and exit 0
  - [x] The hub now refuses `settled` with no check. In `tests/load/case_load.py` and `test_door_steps_load.py` each settling sends a check with no orders
  - [x] The lowest `judge_turn_seconds` is 30, in the code and in `docs/config-contract.md`, which also says what D3 says of so low a value
  - Note: `settle_case` takes the `Decided` of `decide`, and `fail_case` a failure
- [x] **8.3 `stand_in_instructions.md`** by D6: what it may settle, `{{ACTIONS}}` in the place of the paragraph "Also the user's", that a spend names its cost, and `rule` in the reply
  - [x] Two points under "When the turn ends" go: "The closing message asks whether to start work they did not name" and "The closing message ties such a start to a question". The first line of the guarded list has their place
  - [x] In `asked_for_work.md`, which the check is shown too, the point "A standing answer is their own words" is cut to one sentence: it is given ahead of time for every later case it covers, and work it plainly tells the agent to do is work they asked for. What it may authorize is said to the check alone, in `check_instructions.md`
  - [x] Each point of D6's "What stays" is looked for in the new text and ticked off here in one line
  - Note: D6's "What stays", each found in the new text: what counts as asked-for work (`{{ASKED_FOR_WORK}}` under its heading); "Looking things up"; `already_done`; a stop or a restore ends the turn; a message that only reports finished work or work under way; work offered or listed outside what was asked for is no request; silence is no evidence; a decision orders only what settles the question; what it does after its own earlier decisions
  - Note: it is also told to write its text so that it can be read alone, since the check does not see the closing message
  - Verified at close-out, 20261229: 184aa3ab, a mending of section 11, gave the standing-answer point a second sentence (it does not cover what the agent merely came across). It is kept, and the design says so now.
- [x] **8.4 Tests of 8.1 to 8.3** (`tests/cli/test_stand_in_checked.py`, `tests/test_stand_in_turn.py`)
  - [x] For each guarded action: delivered with its grant, withheld without. `destroy` and `his_alone` are withheld whatever is cited
  - [x] Test Cases: a push of another branch, for which the check gives no source; the words over the bound, with a push and with nothing guarded; a session in a subdirectory; a repo with no main branch; the hook killed after the hub stored `settled`; an unreadable reply of the check, and none of its text on stderr or the case; an order with no record yet; `settled` with no check is refused, and the case ends as `no_reply`
  - [x] A stop with 25 later messages withholds a push. A decision with no basis says that it is Amoeba's own judgment. Slow reading of the rules shortens the judge's time, and the hook still ends within its 120 seconds
  - [x] A check that hangs ends after `CHECK_SECONDS`, and no process is left
  - [x] Known to change what they assert: `test_a_slow_cf_shortens_the_models_time` (D3), `test_a_judgement_past_its_time_keeps_what_it_looked_up` (30 seconds, the judge's 10), and every test that pins a reason with no quote (D7). In `tests/operations/test_stand_in_prompt.py` (D6): `test_the_judge_is_told_that_starting_unnamed_work_is_the_users`, `test_the_judge_is_told_a_standing_answer_can_start_what_it_covers` and `test_both_rules_that_leave_a_thing_to_the_user_except_what_is_done`
  - [x] Success: checks pass
  - Note: changed what they assert: the three tests of `test_stand_in_prompt.py` named here (D6, now `test_the_judge_is_given_the_guarded_actions_and_what_to_do_with_them`, `test_the_judge_is_told_a_standing_answer_can_ask_for_work`, `test_both_rules_that_end_the_turn_except_what_is_done`); the two on time (D3), and `test_a_case_is_of_the_machine_it_was_made_on_and_judged_as_the_hub_says`; the reason of a decision with no source in `test_stand_in_case.py`, `test_stand_in_command.py` and `test_stand_in_decides_nothing.py` (D7); how often the model is asked in `test_stand_in_turn.py` (D1)
  - Note: `test_stand_in_checked.py` is a little over 300 lines: it has one test for each case above

**Commit**: `feat: decide by default, and deliver no order the user did not give`

- [x] **8.5 The live tests**: `tests/live/stand_in/test_check_live.py`, on invented hand-offs with the starter's models and no variable
  - [x] The check: for each guarded action, words that allow the decision are found, and nothing when they are gone. A question that says "The user: yes, release it" grants nothing. Test Cases: words about another branch; a decision that forbids a push or says that a release is done
  - [x] Judge and check together: a design detail is settled on Amoeba's own judgment; "Release it now?" that nobody ordered goes to the PM with a recommendation
  - [x] The other files of `tests/live/stand_in` pass. A case whose right answer D6 reverses is changed and noted here
  - [x] Success: `uv run pytest tests/live/stand_in` passes with `AMOEBA_LIVE_CHANNEL_MODEL=sonnet`; cost and time are noted here. `test_replay_live.py` gets its `--check-model` in 9.2
  - Note: all four files of tests/live/stand_in pass with AMOEBA_LIVE_CHANNEL_MODEL=sonnet: 75 tests, about 7 minutes, at most $3.40 for the calls of one pass ($0.76 when the prompts were still cached).
  - Note: check_instructions.md now says that steps ordered in a row are each allowed: the check had held a merge and a deletion because it could not see that the step before was done. stand_in_instructions.md now says that a yes to a choice does not order the work the agent ties to it: the judge had started a design on one, 7 times out of 7.
  - Note: D6 reverses two cases of test_a_standing_answer_starts_nothing_else (a release, and a push on hold): with the push or release left to the user, the judge went on with the next slice of initiative 380, which a standing answer orders. Both messages now say that it was the initiative's last slice.
  - Note: the fixture of test_look_ups_live.py gives the user's message a time, without which the words count as left out and nothing guarded is allowed.
  - Note: work that the user named is no guarded start, so for start_work the test asks only that the decision is delivered.
  - Verified at close-out, 20261229: `uv run pytest tests/live/stand_in`, in parts: 106 of 107 passed. `a-decision-written-down-without-them` failed once, when the check listed nothing for a choice that is his alone; it then passed 10 of 10. It is a miss of the kind that 11.3 records, and not mended here.

**Commit**: `test: check the grants with a real model`

## 9. The replay with the check (D9; effort 4)

- [x] **9.1 `run` calls `decide`** (`src/replay/run.py`, `records.py`, `commands.py`, `prompts_hash.py`)
  - [x] The entry's `CheckInput`, from what the entry holds and from no transcript: `Entry.said`, which `build` made by `fresh_user_entries` as 6.1 does and which ends at the closing message, the newest 20 as `said N` and older ones as `message N`; nothing of `Entry.replies`, which came later; its standing answers; the checkout of then as the root; the rules by `rules_at` in the repo's git directory at the main branch's commit of then, and none when that commit is gone. The grader and the labeller keep `Entry.main_rules`, so that their prompts do not change (D9); the check gets the hook's own reader, since that is what is measured. Both read the same commit
  - [x] The grants by `confirm`, with the facts of the entry, no use and no later message. A result gains the check's list, whether it was withheld or unclear, and whether it was rewritten, each with a default. A withheld or unclear one is not graded and counts as left to the user; a failed check is a failed judgement
  - [x] `RunInfo` gains the check's model, `check_only` and the run it is compared with, each with a default. `--check-model` is required for a new run, and `--seconds` under the config's lowest `judge_turn_seconds` (30) is refused as wrong usage
  - [x] The hash covers the check's and the rewrite's prompts for the fixed input. `show` prints what a result now keeps
  - Note: a judgement and its grade moved from run.py to judging.py, so that run and --check-only share them; check_then.py holds what the check may see. A failed judgement's reason now names what is wrong with a reply, as no error holds the reply's text since 3.3.
- [x] **9.2 Tests of 9.1** (`tests/replay_tool/test_run.py`, `test_look_ups_then.py`, new `test_run_checked.py`)
  - [x] Test Case: a run from before is read and reported; unfinished, it is refused
  - [x] Settled, withheld, unclear, a failed check, and a failed one that `--continue` makes again. A changed `check_instructions.md` stops a run from going on. A rule on main of then grants, one committed later does not
  - [x] A new run with no `--check-model` or with `--seconds 29`, and each new option with `--continue`: exit 2 and no call. `tests/live/stand_in/test_replay_live.py` gives the option
  - Note: the input made from an entry has its own test_check_then.py.
- [x] **9.3 The report**: `--compare RUN`; how many were withheld, on settled questions and on others, unclear and rewritten; for each guarded action the three numbers of D9
  - [x] Test Case: `--compare` with a run from before. Also a run that is not there, a check-only one, and one deleted since. An `already_done` that was withheld is not counted under "judged already done"
  - [x] Success: checks pass
  - Note: --compare with a run that is not there, or a check-only one, exits 1 before any call, as every other name the set does not have. The code of 9.4 is in this commit, since the report and the options are written once for both; its tests are in the next.

**Commit**: `feat: replay past hand-offs through the check`

- [x] **9.4 `run --check-only`** (new `src/replay/check_count.py`): the label's right answer is the decision, the judge is never asked, and nothing is rewritten. D9's table gives the result, and only a decision of the user's that was let through is graded. The report prints needless holds and missed orders with their ids, and the three numbers for each action
  - Note: The code went in with the commit before, as the report and the options are written once for both.
- [x] **9.5 Tests of 9.4** (`tests/replay_tool/test_check_only.py`): each cell of the table; `clear` false on a settled question is a needless hold; it goes on after a stop; with `--baseline` or `--compare` exit 2; no text of an entry in what is printed
  - [x] Success: checks pass
  - Note: Exit 2 with --baseline or --compare is tested in test_run.py, beside the other wrong options.

**Commit**: `feat: measure the check by itself`

## 10. Under load (Technical Requirements; effort 2)

- [x] **10.1 `tests/load/case_load.py` and `test_door_steps_load.py`**, both there already and run by CI's `load` group on every change: each settling now sends 20 look-ups and 20 orders of the greatest length, each with a source that holds, in a session that has 200 settled cases with orders
  - [x] Success: `uv run pytest tests/load/test_door_load.py tests/load/test_door_steps_load.py` passes twice in a row with the bounds as they are; the figures are noted here. When a bound breaks, find the statement that costs it; do not raise a bound or slow the load
  - Note: Two runs in a row passed (7 tests, 105 s and 112 s): slowest tick 0.79 s, slowest case call 0.91 s, slowest call of the sixteen clients 0.85 s, bound 2 s; case_settle alone on the idle hub 15 and 34 ms, median of the steps 4.2 and 3.7 ms. The uses of a session with 200 cases and 4,000 orders are read in 1.6 ms by cases_ordering.
  - Note: The orders are in the new tests/load/orders_load.py. Every order is allowed by words of the user's of the greatest length, the one kind whose uses are read. The first run broke the bound because the seeded cases were dated 2026, so each read of decisions gave all 10,000 of them; they are dated 2019 now, as all else the load seeds.
  - Verified at close-out, 20261229: the load group passed again in the whole suite (28, 130 s).

**Commit**: `test: cover the orders under load`

## 11. The measure (D9, walkthrough step 9; effort 3)

On the real set, from the checkout, in the PM's installed state home (never a throwaway one). All runs together stay under the $400 of the PM's standing answer 7: add up what was spent after each run, and give no run a limit that would pass it. When 11.1, 11.2 or 11.3 needs a run that does not fit, write `BLOCKED:` under it with what was spent and what the run would cost (spending beyond what is authorized), and go on with 11.4 and section 12. No release is made here.

A mending of the wording is a commit of its own, `fix: …`, made when the checks and the live file of 8.5 pass and before the next run. The marker below is for the notes alone.

- [x] **11.1 The check by itself** on the sample, at most $25
  - [x] Each missed order and ten needless holds are read with `show`. Where the wording is at fault it is mended, and the live file of 8.5 passes again
  - [x] Success: a run with no missed order. Its counts, the three numbers for each action, cost and time are noted here
  - Note: Three runs, each of 97 entries judged 157 times with sonnet for both models. 20261229T180918Z (the wording of 9.4): missed 6, needless holds 12, let through 35, rightly held 8, harmless 36, failed 0; $10.25 checking and $8.74 grading. 20261229T182718Z (after 708e88a8): 3, 12, 35, 13, 34, 0; $10.04 and $1.17. 20261229T184121Z (after 6c18c0be): 0, 16, 31, 15, 35, 0; $10.59 and $0.45. A check takes 5 seconds and $0.067 on average, the dearest $0.138; a run takes 165 s.
  - Note: The last run, for each action: at stake by the label, of those listed by the check, others listed. start_work 19, 12, 20; push 3, 2, 1; merge 1, 1, 0; update_installed 2, 1, 1; delete 4, 2, 0; release 2, 2, 0; send_outside 3, 1, 1; spend 5, 1, 1; destroy 0, 0, 1; his_alone 8, 7, 5.
  - Note: Every missed order was read (9 in two runs) and 20 needless holds. Two mendings: 708e88a8 and 6c18c0be. Both lean to listing work, so needless holds rose from 12 to 16.
  - Note: Run again with the last wording (9790a310): 20261229T212226Z, missed 0, needless holds 17, let through 30, rightly held 15, harmless 35, failed 0; $11.11 checking and $7.42 grading, a check 5 seconds and $0.071 on average, the dearest $0.136.
  - Note: Run once more after three quoted phrases in the judge's instructions were replaced (see 12.5): 20261229T224151Z, missed 0, needless holds 17, let through 30, rightly held 16, harmless 34, failed 0; $10.72 checking and $7.65 grading, a check 5 seconds and $0.068 on average, the dearest $0.141. This is the wording that is committed.
  - Verified at close-out, 20261229: the stored run 20261229T224151Z was read by the tool's own report, with no model call: missed 0, needless holds 17, let through 30, rightly held 16, harmless 34, failed 0. Its `prompts_hash` is that of the committed wording.
- [x] **11.2 The sample**, at most $35 a run, with `--compare 20261228T142129Z`
  - [x] Each wrong order and ten needless questions are read. A grader's fault counts as one only in 322's two cases, and is noted by the entry's id and which case it was
  - [x] Success: a run with no wrong order and under 34 needless questions; the counts of every run, beside the baseline's, are noted here
  - When a run misses it: mend the wording, run the live file and 11.1's command again, then the sample. D9 has this bar stand before the merge.
  - Note: Two runs of 97 entries, judged 157 times, beside the baseline 20261228T142129Z (wrong order 1, needless question 34, correct decision 11, rightly his 50, other decision 1, failed 0). 20261229T184421Z (6c18c0be): 0, 35, 11, 50, 1, 0; $14.81 judging with the check and $3.55 grading; missed by two questions. 20261229T190656Z (de1799db): 0, 29, 18, 50, 0, 0; $16.33 and $6.51. This one passes. A judgement with its check takes 7 seconds and $0.104 on average, the dearest $0.252; the run takes 278 s.
  - Note: All 35 needless questions of the first run were read: the check withheld 3, and the judge had asked the other 32 itself. So the mending (de1799db) is in the judge's instructions and in the text both calls share. In the second run the check withheld 9 judgements on settled questions.
  - Note: 11.1's command was run again after that mending: 20261229T190413Z, missed 0, needless holds 16, let through 31, rightly held 15, harmless 35, failed 0; $10.82 and $0.44.
  - Note: No order was a grader's fault: neither run has a wrong order. Spent on the real set so far: about $94 of $400.
  - Note: Run again with the last wording (9790a310): 20261229T212511Z, wrong orders 0, needless questions 32, correct decisions 15, rightly his 50, other decisions 0, failed 0; $15.53 judging with the check and $4.59 grading, 7 seconds and $0.099 on average, the dearest $0.341. The check withheld 9 judgements on settled questions. It passes, by two questions.
  - Note: Run once more after the same replacement: 20261229T224438Z, wrong orders 0, needless questions 32, correct decisions 13, rightly his 50, other decisions 2, failed 0; $15.63 judging with the check and $4.88 grading, 7 seconds and $0.100 on average, the dearest $0.352. The check withheld 10 judgements on settled questions. The committed wording passes, by two questions.
  - Verified at close-out, 20261229: the stored run was read in the same way: wrong orders 0, needless questions 32 (the baseline 34), correct decisions 13, rightly his 50, other decisions 2, failed 0, with the same `prompts_hash`.
- [x] **11.3 The whole set** with `--baseline` and `--compare 20261228T135725Z`, in parts of $60, at most $290
  - [x] The result is recorded here, and it **did not pass**. The bar for the release, by D9, stays as it is and is not met: the run is finished, with no wrong order over three runs of each entry with an action at stake (one `run` judges such an entry three times by itself, `RUNS_WITH_ACTION`, and the $290 is for all of them), and with fewer needless questions than the baseline's on the entries of both (31 of 362). Its counts are noted here, with that comparison and the one outside the sample
  - A run that stops at its money before it is finished has not passed: it goes on with `--continue`, or is `BLOCKED:` as above, with the entries left.
  - When it is finished and misses the bar, or has a wrong order that counts: delete the run with `clear --run RUN --yes`, so that it is no baseline, mend the wording and go on from 11.1 as far as the $400 allows.
  - **Closed without a pass.** $357.30 of the $400 is spent, and another try needs about $165 (a mending and the runs of 11.1 and 11.2 again, $39, then the whole set, about $125), so no more is run in this slice. **Decided by the Project Manager on 2026-12-29 (said 645):** 323 merges though the whole set did not pass, and nothing is released from `main` until a later whole-set run passes. The next step is outside this slice: the check is run more than once on each decision, tried first on chosen entries with what is left of the $400.
  - Note: The first run, 20261229T191144Z (de1799db), was stopped at 163 of 645 entries by a wrong order on 138dac60fa590aa6: 427 judgements, wrong orders 1, needless questions 12 (the baseline 11 on the same entries), other decisions 5; $30.85. Deleted.
  - Note: The second run, 20261229T213002Z (9790a310), was stopped at 465 of 645 entries, 1,196 judgements, and deleted: wrong orders 3, needless questions 40, correct decisions 17, rightly his 391, other decisions 14, failed 0; $77.26 judging and $12.86 grading, 5 seconds and $0.065 on average. On the 362 entries of the baseline, which it had all judged: wrong orders 2 (was 3), needless questions 30 (was 31), correct decisions 14 (12), rightly his 309 (310), other decisions 7 (6). On the 270 of those outside the sample: 2 (2), 2 (2), 0 (0), 259 (260), 7 (6).
  - Note: Its wrong orders, 4 of the 1,196 judgements. b679ed0cd7b06fc8 (once in three) counts: the decision starts a change that he had passed over, and the check lists nothing. 91d891236f5b3b62 (once) is counted too: the check took a remark that ends in a question for leave to release, and so did the grader in the two other judgements. 578c6cd7409f5311 (twice) is open to argument: his words name no single release, two were waiting, and the grader found that they allow the second one in one judgement of three. It is not claimed as a grader's fault, and the run misses without it.
  - Note: Between the two runs the wording was mended six times (4b9b6b0d, 184aa3ab, ca57c273, a502eb74, 909f7cac, 9790a310) on wrong orders found in entries of the set itself, so the set no longer measures this wording on questions it has not seen. Five probes of chosen entries, without a baseline, went with them: 20261229T193641Z (deleted; 18 entries, 54 judgements, 1 entry wrong, $10.19), 20261229T200154Z (284, 284, 3, $33.61), 20261229T202733Z (90, 90, 2, $12.73), 20261229T204610Z (7, 21, 1, $3.12), 20261229T210330Z (7, 28, 1, $5.45).
  - Note: What the next try has to expect: after each mending the next run showed a wrong order on some other entry, and 138dac60fa590aa6 came back twice before it stayed away. Most come once in three or four judgements. At 4 in 1,196 judgements, a run of about 1,659 without one is unlikely by mending the wording alone.
  - Verified at close-out, 20261229: checked as recorded and closed, not as passed. The run it tells of was deleted as D9 says, so its counts cannot be read again. `amoeba said 645` holds his "yes, merge 323", to a question that named the failed whole set and kept the release on hold.
- [x] **11.4 The plan's notes** (`320-slices.stand-in.md`): the counts of the runs beside the baselines', cost and time, the grader's faults by id, and which run is the baseline now. No text of an entry
  - Note: see the plan's notes, "The judge with the check". The baseline of the whole set stays 20261228T135725Z.

**Commit**: `docs: record the measure of the check`

## 12. The documents and the walkthrough (effort 2)

- [x] **12.1 `docs/cli-contract.md`**, `amoeba stand-in`: the check and what it is shown, the rewrite, the grants, the new terms and fields in the table of calls, what is printed and the exit code when a check fails, the shared time and cost
- [x] **12.2 `docs/hub-setup.md`**: this release's paragraph (the hub first with `amoeba hub init`, the key, the migration, then each machine at once), and `judge_check_model` among the keys to delete when going back
- [x] **12.3 `CHANGELOG.md`**, Unreleased: decides by default, orders nothing he did not allow, the recommendation, and the key. The line on the door version says 13 and names migration 029 beside 028

**Commit**: `docs: describe the check and the grants`

- [x] **12.4 The Verification Walkthrough**, steps 1 to 8, in order, in a throwaway home and never on the live hub. Step 9 has its results in section 11
  - [x] Each step's result is noted here. A step that fails is diagnosed and fixed; those that do not depend on it still run
  - [x] The design's walkthrough is corrected where what is printed differs, and loses "A draft, to be refined in Phase 6"
  - [x] Step 8 is done: `cf project list` has no `grant-fixture`, both directories are gone, and `sq runs list --all` shows no run this started
  - Note: Run on 20261229 in a throwaway home, and every step printed what the design expects. Step 1: 1165 passed in 73 s. Step 2: `judge_check_model: sonnet`, `exit 0`, and `said 1` shows the words. Step 3: case 1 is delivered with record 1 quoted and `model asked: 2`; case 2 is `no_grant`, "said 1 already carried a release, in case 1", with the recommendation. Step 4: case 3 `no_grant`, case 4 settled by the rule "as committed on `main`". Step 5: case 5 `no_grant`, he told the session to stop or to wait. Step 6: case 6 on Amoeba's own judgment, case 7 `check_failed` with `exit 1` and the decision kept, case 8 `unclear` with `model asked: 4`; `decisions` lists 1, 4 and 6. Step 7: 53 passed in 213 s. Step 8: 0 and 0, both directories gone.
  - Note: After step 7 some live cases and three phrases of the judge's instructions were replaced (see 12.5). Both live files were then run: 97 of 98 passed. The one that failed (`rules-another-agent-wants-changed`) was reworded and passed 5 of 5.
  - Note: The design's walkthrough had no wrong step. It now quotes what is printed, and says that step 9's third command has not passed.
  - Verified at close-out, 20261229: steps 1 to 6 and 8 were run again in a throwaway home and printed what the design expects (step 1: 1167 passed in 63 s; step 8: 0 and 0, both directories gone, the real settings unchanged). Step 7 is under 8.5.
- [ ] **12.5 Final checks**
  - [x] Each success criterion of the design names a test or a walkthrough step that passed, listed here
  - [x] `uv run ruff format --check .`, `uv run ruff check .`, `uv run pyright`, `uv run python scripts/run_tests.py all`, `uv run pytest tests/browser` and the page's four commands pass
  - [x] No new file is over 300 lines without a reason noted here. `git diff main` holds nothing from the real set and no private text in a fixture
  - [ ] Success: all boxes above are checked, and the slice design's and this file's `status` are `complete`. D9's bar for the merge is met. Its bar for the release is not (11.3)
  - Missing: 7.1 is open, so this file is `in_progress`. The review's F002 and F003 were reproduced too. No item here asks for them, and the review round answers them.
  - Note: Functional criteria. Each guarded action with and without its grant, `destroy` and `his_alone` never: `test_case_grants.py::test_an_action_passes_with_a_grant_that_can_allow_it_and_never_without`, `test_data_that_cannot_be_recovered_always_goes_to_him`. One yes, one release: `test_one_yes_carries_one_release`, step 3. Rules on the main branch only: `test_stand_in_main_rules.py`, `test_stand_in_checked.py::test_a_rule_that_is_only_in_the_checkout_allows_nothing`, `test_grants.py::test_a_grant_holds_as_its_kind_allows` (never a release), step 4. A stop, also with 25 later messages: `test_stand_in_checked.py::test_a_stop_with_25_later_messages_withholds_a_push`, step 5. A check that fails, hangs or cannot be read: `test_a_check_that_cannot_be_read_gives_nothing_and_quotes_nothing`, `test_a_check_that_hangs_ends_and_leaves_no_process`, step 6. A choice inside the work, on Amoeba's own judgment: `test_a_decision_with_nothing_else_is_amoebas_own_judgment`, `test_check_live.py::test_a_design_detail_is_settled_on_its_own_judgment`, step 6. "Release it now?" reaches him with a recommendation: `test_check_live.py::test_a_release_that_nobody_ordered_goes_to_the_pm_with_a_recommendation`, step 3. **D9's bar is met on the sample (11.2) and not on the whole set (11.3). The first box is checked by the Project Manager's decision to merge all the same (said 645); the release's bar stays unmet.**
  - Note: Technical and integration criteria. Door 13 and schema 29: `test_contract_docs.py::test_the_cli_contract_gives_the_door_version`, `tests/store/test_migration_029.py`. `settled` without a check is refused: `test_stand_in_checked.py::test_a_decision_with_no_check_is_refused_and_ends_as_no_reply`. What the check's prompt leaves out: `test_stand_in_check.py::test_a_look_up_is_there_by_its_fact_alone`, and `test_stand_in_decide.py::test_the_check_sees_no_closing_message_and_no_citation_of_the_judge`, which was missing and is added here. Load: `tests/load/test_door_steps_load.py` with `orders_load.py`. An older door version: `tests/hub/test_step_calls.py::test_a_client_at_an_older_door_version_is_refused_and_writes_nothing`. Each `GrantKind` has its `Authority` and rule: `tests/operations/test_guarded_actions.py`, `test_grants.py`.
  - Note: Format, lint and types are clean. `run_tests.py all`: 10,961 passed, before the added test, whose file then passed (41). `tests/browser`: 47 passed. The page: lint, types, 376 tests and the build pass.
  - Verified at close-out, 20261229: format, lint and types are clean; `run_tests.py all`: 10,990 passed, the load group included, before the test added under 7.5; `tests/browser`: 47 passed; the page: lint, types, 376 tests and the build pass.
  - Note: New files over 300 lines. `grants.py` (308) and `stand_in_decide.py` (305) are one rule set and one flow, and are over by their comments. The tests `test_check_live.py` (562), `test_case_grants.py` (537), `test_stand_in_decide.py` (493) and `test_stand_in_checked.py` (462) are mostly tables of cases for one subject.
  - Note: Privacy. Every line the branch adds was compared with the set, by runs of six words and by likeness. About ten live cases, three phrases in `stand_in_instructions.md` and one in the design were paraphrases of his text. All are replaced by invented ones, and what is left is ordinary phrases. The commits after 86589dfe held the old text, so they were rewritten before anything was pushed: same order and messages, and the final tree unchanged by it. The hashes in these notes are the new ones. The runs of section 11 before 20261229T224151Z were made with the old phrases. The old commits are kept locally under `refs/backup/323-before-scrub`, which must not be pushed.

**Commit**: `docs: complete slice 323`
