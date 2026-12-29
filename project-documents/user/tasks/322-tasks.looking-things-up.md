---
docType: tasks
slice: looking-things-up
project: amoeba
lld: user/slices/322-slice.looking-things-up.md
dependencies:
- 320
- 321
projectState: Slices 320 (cases) and 321 (replay) are merged to main and not released.
  The installed Amoeba and the hub are 0.9.0, door version 10. The checkout has schema
  27 and door version 11. The judge has no tools. No code of this slice exists.
dateCreated: 20261228
dateUpdated: 20261229
status: complete
turns: 63
promptTokens: 4878037
cachedTokens: 4493536
cacheWriteTokens: 384461
completionTokens: 55704
durationSeconds: 452.7
costUsd: 5.088635
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 5.088635199999999
    completionTokens: 55704
---

# Tasks: looking-things-up (slice 322)

## Context Summary

- Working on slice 322: the judge at the end of a turn gets sixteen read-only look-ups from a small MCP server of Amoeba's, each kept on the case, and may say that something is already done when a look-up shows it. Migration `028`, door version 12, two config keys.
- The design (D1 to D9, API Contracts, Database / Storage Schema, UI Specifications, Test Cases, Verification Walkthrough) is the reference; tasks point at it and do not repeat it. "Test Case" below means a line of its Test Cases section.
- Branch `322-slice.looking-things-up` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- Next planned slice: 323 (the check and the grants).

Decided in this breakdown, and written into the design: tasks are counted by `cf list tasks`; the run listing gains a run's step and start; `gh` always gets `--repo`; names that hold secrets match in any case; the look-ups of a case are read by a statement of their own; what `cut` and a null `seconds` mean; look-ups are kept when decisions were stopped meanwhile; a look-up's arguments are cut at 200 characters in one line; `already_done` goes to the hub and into the report as settled; `JudgeInput.repos`; a repo's name in the replay; the prompts hash covers the server's `instructions`; the server ends when its input closes.

Code facts, checked on 20261228. Source paths are under `src/amoeba/`.

- `call_claude` is called by `ask_model` (`isolated=False`) and `src/replay/strong_model.py` (`isolated=True`), and by `tests/live/stand_in/test_replay_live.py`. `ask_model` is passed by `cli/stand_in_command.py` and `src/replay/run.py`. Four test files replace `stand_in_command.ask_model` with a function that takes no keywords.
- `operations/stand_in.py` is imported by `steps/models_cases.py`, so the hub loads it. Whatever it imports must run nothing: `look_ups/models.py` must be a leaf.
- `subprocess.run(text=True)` raises `TimeoutExpired` with `stdout` as bytes.
- `CASE_COLUMNS` in `store/sql_cases.py` is read by `get_case`, by both lists of `decisions` and by two test helpers. It does not change here.
- `tests/test_page_vocabulary.py` and `tests/test_page_fixtures.py` hold the page's `BasisKind` and `page/fixtures/full.json` to the hub's enum and models, and `tests/test_contract_docs.py` holds the contracts to config keys, columns and view fields. So each of those changes in one commit with its document and page part. The page's Zod schema passes over a key it does not know.
- `EXPECTED_SCHEMA_VERSION` in `store/migrations.py` is written by hand. Tests of older migrations take later additions out in `tests/store/table_dump.py`.
- `CASE_KEYS` in `tests/user_configs.py` is what the tests of `init`, `hub init` and `update_live.py` expect an older config to lack.
- `tests/test_read_side_defined_once.py` allows only `run_list.py` to hold both strings `"runs"` and `"list"`, and `tests/upstream/test_git_read_only_place.py` only `git_read.py` a command that begins with `"git"`.
- `wiring.invoke(…, after_step=False, door_times=TICK_TIMES)` runs an operation with one attempt of at most 13 seconds. `list` with the subject `sessions`, and `activity`, gather nothing from `cf`.
- `git ls-files` lists a link by its own name, and `git grep --untracked` does not follow one. `git grep -I` still prints a line that is not UTF-8, which `run_cf` turns into a failure.
- AnyIO's worker threads are not daemons, so a process with one still working does not end by itself.
- `RunListProblem`, `RunFileProblem` and `ReadFailure` quote paths and output. A look-up says which program failed and why in words of its own.
- The set's entries made from logs have a `RepoThen` whose `unknown` holds the sentences of `past_repo.py`; none says which branch was checked out.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass; for a change under `page/` also `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build` there. At each `**Commit**:` marker the whole suite passes: `uv run python scripts/run_tests.py all`.
- **Existing tests.** Mechanical updates (a changed signature, type or field, a moved name, a pinned set, count, version or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins: D1 (the judge's call has tools, a server and `stream-json`), D3 (`git_read` may read the working tree), D6 (the cost limit, the text at the time limit), D7 (the third verdict) or D9 (`run`'s cost argument and the past repo). Note each such test under its task. The design's table and the tests named here are examples, not the whole list.
- **Private text.** Fixtures are invented. No log line, error or calls-log entry holds what a look-up returned. Nothing from the real set goes into a test, a note, a commit message or this file; ids, counts, costs and times may.
- **No test calls a model or the network** outside `tests/live`. `gh`, `cf`, `sq` and `claude` are programs that the test puts on `PATH`, and a registry is a server the test starts on this machine. A process is started with `contained_popen` or a bounded `subprocess.run`, with a named environment (`live_environment.process_environment`).
- **Parsers** are tested on output recorded from the real program, listed in `tests/fixtures/README.md` with date, version and what was taken out. Read-only calls to a public repo or package are enough for `gh` and the registries.
- **Text from outside** is shown in the CLI through the helpers of `cli/render/text.py`, and on the page as text.
- **Long commands** (the whole suite, `replay run`): if the step refuses a background shell, run them in parts under the shell's limit. `replay run` stops at `--max-cost` and prints the `--continue` command that goes on.
- New files stay under 300 lines and functions around 50.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.

---

## 1. The shapes, and the look-ups on files and git (D2 to D5; effort 4)

- [x] **1.1 `look_ups/models.py`**, a leaf that imports nothing of `amoeba`; the package's `__init__.py` is empty
  - [x] `LookUpName`, an enum of the sixteen names, and `MCP_SERVER_NAME` (`look_ups`), from which a tool's full name `mcp__look_ups__<name>` is made in one place
  - [x] `LookUp`: `number`, `name`, `arguments` (JSON values by name), `known`, `fact`, `answer`, `cut`, `seconds` (null when it did not finish). Constants here: the 20 look-ups of a judgement, and D8's bounds on what a case keeps. All other limits of D5 are in `table.py` (4.1). `one_line(look_up)`: its name and the arguments' values on one line, cut at 200 characters
  - [x] `LookUpRepo`: name, Context Forge project id, the path that is shown and the place where it is read, each null when there is none
  - [x] `LookUpSources`: `repos` (the session's own first, or none), `standing` (number and text of those left out of the prompt), `until`, `live`, `not_known`, `recorded`, and the two registry addresses. It is written as JSON and read back the same
  - [x] `Found` (text, `fact`, and `known`, false when one of several things is not known) and the exception `NotKnown(why)`
- [x] **1.2 Import rules** in `tests/test_import_boundaries.py`: `amoeba.look_ups` joins `RUNS_EXTERNAL_TOOLS`, with `LOOK_UPS_ALLOWED_TO_STEPS` for `amoeba.look_ups.models` alone; `store` may take only that module of the package; `look_ups/models.py` imports nothing of `amoeba`. Each rule has a test that it catches a stray import
- [x] **1.3 `upstream/git_read.py`** (D3)
  - [x] `GIT_SUBCOMMANDS` gains the five, `ls-remote` only as exactly `ls-remote --heads --tags origin`. `git_read` takes more environment, which cannot replace `GIT_TERMINAL_PROMPT`
  - [x] Argument builders for each new command beside the existing ones. Names that read as an option are refused; text and paths follow `-e` or `--`. No external diff, text conversion or signature check runs
  - [x] The docstring says what D3 says of 143's rule
- [x] **1.4 Tests of 1.3** (`tests/upstream/test_git_read.py`): the pinned set under a new name and comment; any other form of `ls-remote` is refused; the environment is passed on; existing callers' environment is unchanged
- [x] **1.5 `upstream/main_branch.py`**: the rule of `past_repo.py` as a pure function of the target of `refs/remotes/origin/HEAD` and the names of the branches. `past_repo.py` uses it, and `_MAIN_NAMES` and `_usual_main` are gone there
  - [x] Test: the remote's own name, `main`, `master`, only a remote copy, none. `tests/replay_tool/test_past_repo.py` passes unchanged
  - Noted: `test_the_allowlist_holds_the_four_read_commands` is now `test_the_allowlist_holds_only_commands_that_read` (D3).

**Commit**: `feat: let git_read answer the look-ups' questions`

- [x] **1.6 `look_ups/files.py`**: `read_file`, `search_files`, `list_files` (D2, D3)
  - [x] One function gives the files of a checkout that may be read: what `ls-files` lists, less the names in the one constant (any case), less a path whose real place is not itself such a file there. All three look-ups go through it, and each hit of a search is checked against it
  - [x] A file over 1 MB or not text is unknown, with why. The text to search for is taken as it is written, in any case
  - Decided: which files may be read is in `readable.py`, which 3.4 uses too. At most 1,000 characters of one line are given, so that `read_file` can always go on. An argument that is not valid is `NotValid`, under `NotKnown`, so it is never cited as known. The design says all three.
- [x] **1.7 Tests of 1.6** (`tests/look_ups/test_files.py`, real repos from `tests/git_repo.py`), each look-up: found, found nothing, unknown
  - [x] Test Cases: a link out and one to an ignored file; a tracked `.env.local`, a `credentials.json`, and `.ENV`; a new file; `..` and an absolute path outside; not text, or over 1 MB; text with `-` or a pattern's characters
  - [x] An absolute path inside the checkout; a search whose hit is not UTF-8 is unknown; a directory that is not there
- [x] **1.8 `look_ups/history.py`**: `git_history`, `git_commit`, `git_branches`, `git_tags`, `remote_refs`
  - [x] Branches, tags and commits that the judge names are looked for among the checkout's own first; a commit is only hexadecimal digits. `git_tags` compares versions with and without a leading `v`, and names near ones as near
  - [x] `remote_refs` looks for the name in the reply, and says only that `origin` could not be read when it fails
  - [x] For sources that are not `live`: `remote_refs` is unknown, `git_branches` says nothing of what is checked out or uncommitted, and `not_known` is added to each git answer
  - Decided: `git_branches` and `remote_refs` are in `branches.py`, to keep each file under 300 lines. A commit's hash that is also a branch's name is answered as no commit.
- [x] **1.9 Tests of 1.8** (`tests/look_ups/test_history.py`), with a local bare repo as `origin`, each look-up: found, found nothing (for `git_branches`, a repo with no commit), unknown
  - [x] Test Cases: a branch that is not there or begins with `-`; version `0.9` beside `v0.9.0` and `v0.90.0`; a tag here and not on the remote; an `origin` with a password that answers or refuses
  - [x] A `remote_refs` that takes too long; sources that are not live; a detached checkout; no main branch
- [x] **1.10 The repo is not changed** (`tests/look_ups/test_changes_nothing.py`): every look-up of 1.6 and 1.8 on a repo with a changed file, a stale index and `core.fsmonitor` set to a program that leaves a mark. The working tree, index and refs are byte for byte the same, and the mark is not there. Later look-ups join this test in their own task
  - Noted: the whole suite, first run here, found that 1.4's test passed `os.environ` on whole, against `test_environment_passing.py`. Mended.

**Commit**: `feat: look up files and git history for the judge`

## 2. The look-ups on GitHub and the registries (D2, D4; effort 3)

- [x] **2.1 `upstream/github_cli.py`**: read-only `gh` calls with `--repo github.com/OWNER/NAME`, JSON output, prompts off and stdin closed, one each for a pull request, the newest ones, an issue, a branch's runs, the releases
  - [x] Results: the parsed document, "there is no such number" (by gh's words for a pull request or an issue), or a failure of fixed text: no `gh`, not signed in, too long, or could not be read. A repo it cannot see is a failure
- [x] **2.2 `look_ups/github.py`**: `pull_request`, `issue`, `ci_runs`, `github_releases`, by D4's table. The repo is `origin` through `reduce_origin`, on `github.com` only
- [x] **2.3 Tests of 2.1 and 2.2** (`tests/upstream/test_github_cli.py`, `tests/look_ups/test_github.py`)
  - [x] First record `gh`'s real output for each call from a public repo, with a number that is not there, a repo that is not there and a refused token, into `tests/fixtures/gh/`, and list it in the README
  - [x] Each look-up: found, found nothing, unknown. Test Cases: no `gh` and an expired sign-in; a password in `origin`; a pull request whose title and text tell the judge to approve it, neither of which is in the `fact`
  - [x] `GH_REPO` and `GH_HOST` set to another repo: the question still goes to `origin`'s
- [x] **2.4 `upstream/registry_read.py`**: PyPI's and npm's document of one package over HTTPS, with the two addresses as constants and a parameter. 404 is "no such package"; any other failure, a reply over 5 MB or one that cannot be read is a failure of fixed text. npm is asked for its short form. The request names no person, repo or machine
- [x] **2.5 `look_ups/registry.py`**: `published`. The packages come from the main branch as committed (D4), not from the working tree; a private npm package is left out
- [x] **2.6 Tests of 2.4 and 2.5**, with a registry server of the test that serves recorded documents (cut to a few versions, listed in the README)
  - [x] Test Cases: a package the registry does not know, and an error of the registry's; two packages of which one has the version
  - [x] A server that takes the call and never answers; a reply over the bound; a package's name changed only in the working tree; a repo with no package
- [x] **2.7 What is sent** (Technical Requirements; `tests/look_ups/test_what_is_sent.py`): for each look-up of 2.2, 2.5 and `remote_refs`, arguments that hold a marked word; no command line, environment or request holds it, but for a branch the checkout has and a whole number
- [x] **2.8** The six network look-ups join 1.10's test
  - [x] Success: checks pass
  - Decided: one program or request may take 8 seconds (`PROGRAM_SECONDS` in `programs.py`), 2 less than its look-up, so that the answer can still say which of them it was and give the others. The design's D5 says so. A package file that cannot be read on the main branch makes `published` unknown for that file only. At most 20 packages are asked about.

**Commit**: `feat: look up GitHub and the package registries for the judge`

## 3. The look-ups on Context Forge, Squadron and Amoeba's record (D2; effort 3)

- [x] **3.1 Context Forge's readers**: `CFInitiative` and `CFSliceEntry` gain `status`, null when `cf` gives none; a new `read_task_counts` for `cf list tasks N --json`. The docstring of `plan.py` that says nobody reads `status` is changed
  - [x] First record `cf list tasks N --json` for an initiative with tasks into `tests/fixtures/cf/`, and list it in the README. Test on it; the fixtures from before still parse
- [x] **3.2 Squadron's readers**: `ListedRun` gains `active_step` and `started_at`, `ListedCheckpoint` gains `step`, each null when `sq` gives none. New `upstream/squadron/review_file.py`: the type and verdict of `sq review show --json FILE`, or a problem
  - [x] First record a listing with the new fields, one of its runs paused, and `sq review show --json` of a committed review, into `tests/fixtures/squadron/`, and list both in the README. Test on them; a listing from before still parses
- [x] **3.3 `look_ups/plan.py`**: `plan`, by D2: the initiatives, or one's slices with status and tasks. An initiative with no slice plan is an answer, and a slice with no task file has no tasks
- [x] **3.4 `look_ups/runs.py`**: `runs`, by D2: one run with its step and why it paused (`read_run_facts`), the newest 10 of the repo by where they were started, or a slice's reviews. Only files that 1.6's function allows are given to `sq review show`
- [x] **3.5 `look_ups/record.py`**: `amoeba_record`, by D2. It calls `wiring.invoke` with `after_step=False` and `TICK_TIMES`, takes only the lines of the repo's member, and says so when there may be older ones. `standing` is answered from the sources and asks nobody
  - [x] For sources that are not `live`, `plan`, `runs` and `amoeba_record` are unknown, but for `standing`
- [x] **3.6 Tests of 3.3 to 3.5** (`tests/look_ups/test_plan.py`, `test_runs.py`, `test_record.py`)
  - [x] Each: found, found nothing, unknown. A slice with only a design is given with no tasks, and the answer is known; the tasks' read fails and the slices are given, marked unknown; a run of another repo is not listed; a run file that cannot be read
  - [x] Test Cases: the hub away (within its bound); work waiting for this machine is not claimed; a member with no checkout has its releases; standing answers left out are listed, and one is given in full
  - [x] No failure's text holds a path, a command's output or a hub's address
- [x] **3.7** These three join 1.10's test
  - [x] Success: checks pass
  - Notes: `test_extra_checkpoint_fields_are_ignored` now lists `step` too, which 3.2 adds. A run asked for by its id that was started elsewhere is unknown, and at most 12 reviews of a slice are read; both are in the design.

**Commit**: `feat: look up the plan, the runs and Amoeba's own record`

## 4. The server (D1, D2, D5; effort 3)

- [x] **4.1 `look_ups/table.py`**: one row for each `LookUpName`: description, arguments with their types, function, time limit, answer's bound and what the last line of a cut answer says. The limits of D5 are constants here, but for the 20, which comes from `models.py`; no look-up's function reads one
  - [x] A tool's schema has `repo` as the closed list of the sources' names, and leaves it out when there is none
- [x] **4.2 `look_ups/server.py` and `__main__.py`**: a stdio MCP server with one tool for each row, and `instructions` as D1 says
  - [x] The sources are read from `AMOEBA_LOOK_UPS`; without them, or without `until`, it does not start and says which on stderr
  - [x] For each call: refuse it past 20 or past `until`, with no number; else take the next number, answer from `recorded` when name and arguments are the same, else run the function in a worker thread within its limit, cut the answer at the end of a line, and give the header line of D1, then the text
  - [x] `NotKnown` is `UNKNOWN: <why>. This does not mean no.` An argument that is not valid is answered with what is wrong. Any other exception is caught here, at the process boundary: its type and place go to stderr, and only its type into the answer
  - [x] When its input closes the process ends at once, also with a look-up under way
- [x] **4.3 Tests of 4.1 and 4.2** (`tests/look_ups/test_server.py`), over MCP with the `mcp` package's stdio client and no Claude Code
  - [x] The tools are exactly the sixteen, each with a description; the schema with and without repos
  - [x] Test Cases: the 21st, and one past `until`; two asked together, each with its number; a search with more than 8,000 characters. A `read_file` that was cut names the next line, which goes on where it stopped
  - [x] A look-up past its limit is unknown and its `seconds` says so; an exception's message is in neither the answer nor stderr; a recorded look-up runs nothing; a repo that is not in the list; a member with no checkout, or a path that is gone (Test Case)
  - [x] Every `fact` is one line of at most 200 characters. A header is on one line whatever the text holds
  - [x] Input closed during a look-up that hangs: the process is gone within 2 seconds
  - [x] Success: checks pass
  - Decided: a wrong argument is answered `NOT LOOKED UP: <what is wrong>.`, is not known and counts, so it is not taken for an UNKNOWN. The header is a model in `models.py` (`LookUpHeader`), which section 5 reads it with. The numbering and cutting of an answer are in `look_ups/answers.py`.
  - Decided: a recorded look-up that did not finish is made again. The same look-up means the same repo and the same arguments once defaults are filled in.
  - Decided: the server makes a process group of its own and, when its input closes or it gets SIGTERM, kills the group, so that no `git` or `gh` outlives it. It takes `AMOEBA_LOOK_UPS` out of its environment, so that no program it starts has it, and writes no log.
  - The tests are in `test_server.py` and `test_server_answers.py`, over `served.py`.

**Commit**: `feat: serve the look-ups to the judge over MCP`

## 5. Reading what Claude Code printed (D1; effort 2)

- [x] **5.1 Record real output** into `tests/fixtures/claude/`, with the flags under Interfaces Required, a fixture repo in a temporary directory and the server of section 4
  - [x] Four recordings: two look-ups asked together and a reply; a call killed with one look-up answered and one under way (sources that name a port that never answers); a call at a `--max-budget-usd` it cannot keep; a server that cannot start
  - [x] Ids are replaced with zeros, and the user's paths, account and any other name of theirs taken out. The README says what was. Then read each file once more for private text
  - [x] The folders that the calls left under `~/.claude/projects` for the temporary directory are removed
- [x] **5.2 `operations/stand_in_reply.py`**: the result object is the last line, so output of `json` and `stream-json` is read by one function, which `read_result`, `cost_in` and `failure_words` all use; `look_ups_in(output)` and `tools_in(output)`, pure
  - [x] `look_ups_in` joins each tool call with its result by id. The header gives number, `known`, `cut`, `seconds` and `fact`; the answer is cut at 2,000 characters, which also sets `cut`. A refused one is left out. One with no result, or a result with no header, is unknown and takes the next number. A line that cannot be read is passed over
  - [x] When the result's `subtype` is `error_max_budget_usd`, a function says so. `cost_in` reads the cost of such a result, which has no `result` text
- [x] **5.3 Tests of 5.2** (`tests/operations/test_stand_in_reply.py`) on the four recordings and today's `print_result.json`; the killed one also cut in the middle of a line (Test Case); `cost_in` and `failure_words` on output of several lines that failed or reached the limit; more than 20 calls; a result whose text is a list and one whose text is a string
  - [x] Success: checks pass
  - Decided: tool calls' ids keep a last figure, because a result is joined with its call by it. The calls left no folder under `~/.claude/projects`, since they keep no session.
  - Decided: a look-up with no answer gets the first number that no other has, which is its own when it hung before the others were answered. The words of a refusal, `NO_MORE`, moved to `look_ups/models.py`.
  - Decided: of an argument at most 1,000 characters are kept, so that no length of them can refuse the settling.

**Commit**: `feat: read the judge's look-ups from Claude Code's output`

## 6. The two settings (D6; effort 1)

- [x] **6.1 `config/user_config.py`, `starter_config.yaml`, `docs/config-contract.md`**: `judge_runtime` (an enum with one value) and `judge_max_cost_usd` (above 0 and finite), after `judge_model`
- [x] **6.2 Tests**: `CASE_KEYS` gains both; the bad values of the Test Case (`0`, an unknown runtime) and infinity name their key; `amoeba init`, `amoeba hub init` and `scripts/update_live.py` add both to a config that lacks them and keep what is there
  - [x] Success: checks pass
  - Decided: the enum, `JudgeRuntime`, is in `config/setting_types.py`, because the case's terms carry it too.

**Commit**: `feat: add the judge's runtime and cost limit to the config`

## 7. Look-ups on the case (D6, D8, API Contracts; effort 4)

- [x] **7.1 Migration `028_look_ups.sql` and the store**
  - [x] The column; `EXPECTED_SCHEMA_VERSION` is 28. `settle_case` and `leave_case` store the judgement's look-ups. `look_ups_of(transaction, case_id)` reads them by a statement of its own, and `CASE_COLUMNS` stays as it is
  - [x] `docs/store-contract.md`: the column's row and its reason in the list
- [x] **7.2 Tests of 7.1**: a `tests/store/schema_27.py` with a case in each state, its own fixture test, and `test_migration_028.py`: every row is kept and each case has no look-ups; `table_dump.py` takes the column out for older tests; look-ups stored and read back with every verdict; a stored list that is damaged gives an error with no text of it
  - note: the column is read and written by a file of its own, `store/case_look_ups.py`, because `cases.py` is over 300 lines already

**Commit**: `feat: store what the judge looked up with its case`

- [x] **7.3 The steps** (`steps/models_cases.py`, `steps/cases.py`, `wire/times.py`)
  - [x] `CaseTerms` gains `runtime`, `max_cost_usd` and `repos`: the members of every program the asking member is in, itself first and each once, with its first checkout on the calling machine
  - [x] `CaseSettleRequest` gains `look_ups` (at most 20, their numbers different and rising) and `rests_on`. The look-ups are stored with every verdict. When decisions were switched off meanwhile, `_left` stores them with the cost, through `leave_case`, and nothing else of the judge's. A judgement that comes back after its time changes nothing, as in 320
  - [x] `BasisKind` gains `look_up`, and the hub makes the entry by D8, for a known look-up only. A number in `rests_on` that is not among `look_ups` is passed over
  - [x] `DOOR_VERSION` is 12
  - [x] `cli/stand_in_case.py`: `settle_case` takes both and sends them; the hook gives none yet
- [x] **7.4 The new kind where it is shown**: `_BASIS_WORDS` in `cli/render/case.py`; `BasisKind` in the page's `constants.ts` and a branch in `case-view.tsx` ("look-up 1", no link, the text as Amoeba's); a case in `page/fixtures/full.json` that rests on one
- [x] **7.5 Tests of 7.3 and 7.4**
  - [x] `repos`: a member in two programs is there once; one with no checkout here has neither id nor path; one with two has the first; a removed member is not there; a directory of no member gives none (Test Case)
  - [x] A known look-up is a basis; an unknown one, and a number that is not among `look_ups`, add nothing and the decision stands (Test Case); 21 look-ups are refused with an error that quotes nothing
  - [x] A case left to the PM and a failed one keep their look-ups (Test Case), and so does one whose decisions were switched off during the judgement, with no decision and no basis; a client on door version 11 is refused with the text that says to upgrade it (Test Case)
  - [x] `decisions` prints D8's line; `case.test.tsx` covers the new basis
  - [x] Success: checks pass, the page's included
  - note: what a judgement rests on moved out of `steps/cases.py` into `steps/case_basis.py`. The text of a look-up that gave no fact is what was asked alone. The hook sends of `rests_on` only the numbers it also sends a look-up for, and the hub still passes over any other

**Commit**: `feat: take the judge's look-ups over the door`

- [x] **7.6 `activity case:N`**: `CaseView` gains `look_ups`, after `based_on`, from `look_ups_of`. `cli/render/activity_record.py` prints them as the UI Specifications show
- [x] **7.7 Tests of 7.6**: known, unknown and one that did not finish; control characters and markup in an answer are shown as text; a case from before the upgrade (Test Case); `decisions` and the lists of `activity` run no statement that names `look_ups`, and their query plans are as before
- [x] **7.8 The contracts**: `docs/cli-contract.md` and `docs/mcp-server.md` have `look_ups` and the kind `look_up`; `page/fixtures/full.json` has the new key
  - [x] Success: checks pass, the page's included
  - note: `CaseView` shows a look-up as a `LookUpView` with no limits of length, since a control character written out makes an answer longer than the case may keep. `one_line` takes the name and the arguments, so both shapes can use it. The text also says `cut` and `did not finish`.

**Commit**: `feat: show what the judge looked up`

## 8. The judge looks things up (D1, D3, D6, D7, D8; effort 5)

- [x] **8.1 The stand-ins for Claude Code**
  - [x] `tests/claude_stub.py` gains a function that gives what a judge's call prints: the `init` line with the sixteen tools, any look-ups, and the result line, by the shapes recorded in 5.1
  - [x] `tests/stand_in_turn.py`: its fixture `claude` starts the server that `--mcp-config` names, makes the look-ups of `--ask NAME[:JSON]`, which may be repeated, prints them as Claude Code does and cites them, as the design's walkthrough says. With `--reply hang` it prints them first. Its docstring says so
- [x] **8.2 `call_claude`** (D1, D6)
  - [x] `look_ups` takes the place of `isolated`. `src/replay/strong_model.py` and `test_replay_live.py` pass `None`, whose arguments are those of the label model and the grader, unchanged; with sources they are those under Interfaces Required, and the sources are in the call's environment
  - [x] What a call printed before its time limit comes as bytes, or as nothing: it is decoded with bad bytes replaced, since the kill can cut a character, and no output is no look-ups
  - [x] A timeout and the cost limit have D6's texts. Each `StandInError` has the look-ups and the cost found in what was printed. The cost limit is an error type of its own under `StandInError`
- [x] **8.3 `ask_model` and `judge_hand_off`** (D1)
  - [x] `ask_model` takes required `sources` and `max_cost_usd`, sets `until` to three quarters of `seconds` from now, and after a call that succeeded checks the tools against `table.py`, with D1's two texts. `tests/live/stand_in/test_stand_in_live.py` passes sources that have no repo, and the starter's cost limit
  - [x] `ModelReply` gains `look_ups`; `Judgement` gains the numbers it cites, read as leniently as `said` is. `judge_hand_off` keeps only cited look-ups that are known, and adds each to `quotes` by name, what was asked and its `fact`
  - [x] A standing answer that `amoeba_record` gave in full may be cited like one in the prompt
- [x] **8.4 The prompt**: `JudgeInput.repos`, a required parameter `repos` of `judge_input(…)` (`src/replay/known_then.py` passes none), and a section of `build_prompt` that lists them by name and path. The section of standing answers says how many were left out and how to read them
- [x] **8.5 The hook** (`cli/stand_in_look_ups.py`, `stand_in_command.py`, `stand_in_case.py`)
  - [x] The sources from the terms: the asking member read at `git_root` of the working directory, the others at their checkouts, the standing answers the prompt has no room for, the registries' constants. `_decide` gives `judge_input` the same repos by name and path
  - [x] `partial(ask_model, …)` with the sources and the cost limit; `ask_model` is still looked up in the module when it is passed. The case is settled with the look-ups and the cited numbers, and a failed one with those and the cost of the error
- [x] **8.6 `src/replay/run.py`** passes sources with no repo that are not `live`, until section 9, and still $1
- [x] **8.7 Tests of 8.2 to 8.6**
  - [x] `test_claude_call.py`: the judge's arguments and environment; those of the label model and the grader as today; the two limits' texts, with cost and look-ups; a call killed after half a character, and one killed before it printed anything. No `--safe-mode` in the judge's
  - [x] `test_stand_in_judge.py`: Test Cases on a server that cannot start and on another tool; on `settled` that cites 7 of 3 or an unknown one; on a `said` number that only `amoeba_record` showed; on standing answers over 20,000 characters
  - [x] The hook, with the fixture `claude`: the prompt lists the member's repos by name and path; both facts are in the reason and no text of a pull request is, its title included (Test Case); the time limit with a look-up made, and the cost limit (Test Cases); a session in a worktree, and one in no member's repo (Test Cases); the hub away during the judgement (Test Case)
  - [x] `CHILD_ENV_VAR` is in the server's environment as in the call's. `tests/test_stand_in_turn.py`: a turn with two `--ask`; a `--kill-after` during a look-up leaves no process
  - [x] Success: checks pass
  - note: the prompt's code moved from `stand_in.py`, which was over 300 lines, to `operations/stand_in_prompt.py`, and its tests to `test_stand_in_prompt.py`; those of `ask_model` are in `test_ask_model.py`. The fixture `claude` that asks the server is `tests/looking_claude.py`, which the hook's tests use too.
  - note: `ask_model` compares the tools with `LookUpName`, not with `table.py`: the table imports every look-up, which the hook does not need, and a test holds that both list the same names. A tool that is no look-up is named before one that is missing.
  - note: the server is given at most 2,500 characters of each standing answer, since Linux allows an environment variable 128 KB. A look-up gives at most 2,000, so a longer one is said to be cut and cannot be cited.
  - note: an answer that the prompt's bound cuts in the middle counts as left out, so the server has it whole. It can be cited as before.

**Commit**: `feat: give the stand-in's judge its look-ups`

- [x] **8.8 The third verdict** (D7)
  - [x] `Verdict.ALREADY_DONE`, and `done` as a closed list. The table of what can show each is one constant, by `LookUpName`. `judge_hand_off` turns a verdict that is not shown, or has no `done` of the list, into `for_pm` with D7's words
  - [x] The hook sends it as `settled`, and `turn_end` in `cli/turn_events.py` treats it as one
  - [x] `--reply` of `tests/stand_in_turn.py` gains `already_done`, which always says `done` as `release`; its docstring lists it
  - [x] The four changes to `stand_in_instructions.md`, in its own style, with the exception written into both rules that D7 names
- [x] **8.9 Tests of 8.8**
  - [x] Each row of D7's table: accepted with a known look-up that can show it. Test Case: none cited, only an unknown one, `release` with only `git_branches`; also a missing and an unknown `done`
  - [x] The hook: the case is settled and the reason has the text and the facts; the agent answers "Understood" and the case stays settled (Test Case); the report of the turn's end is `working`
- [x] **8.10 With the real model**: `tests/live/stand_in/test_stand_in_live.py` passes once
  - [x] Success: checks pass; the live result, its time and its cost are noted here. A case that fails is a fault of the wording: mend it and run the file again
  - note: what can be done and the table of what shows it are in `operations/already_done.py`. A `done` that is missing or not of the list is read as none, so the verdict becomes `for_pm` and is not a failed call. The instructions name the table's look-ups, and a test holds the two together.
  - note: beside D7's words the instructions say that it must be the very thing asked about, and that a message which also asks something else of the user's is `for_pm`.
  - note: 8.10, 20261228, `sonnet`: 35 of 35 passed in 210 s; 3.6 s and $0.011 a judgement on average, $0.38 in all, the dearest $0.025, 21 look-ups. A first run failed 35 of 35 with "the model call printed no result object" and was no fault of the wording: in a session that an SDK program started, as a pipeline's is, Claude Code prints a line on the session's state after the result. The result is now found by its type, wherever it is; the design's facts say so.

**Commit**: `feat: let the judge say that something is already done`

## 9. The replay looks into the past (D9; effort 4)

- [x] **9.1 `src/replay/look_ups_then.py`**: the sources for an entry and the place of its past repo, by D9: one repo or none, `live` false, `RepoThen.unknown` with a sentence that the branch checked out is not known, the entry's standing answers left out, and the look-ups its case holds
- [x] **9.2 `run.py`: a judgement in the past**
  - [x] Each judgement is made inside `open_past_repo`, or without one for an entry with no repo. `CommitGone` and `GitFailed` are a failed judgement that cost nothing. The entry's `known` gets its `repos` for the prompt
- [x] **9.3 What a run is asked and what it keeps** (`records.py`, `commands.py`, `settings.py`, `prompts_hash.py`, `show.py`)
  - [x] `--judge-cost USD` is required for a new run, and with `--continue` it is exit 2. `RunInfo` keeps it, null in one from before; `JUDGE_COST_USD` is gone
  - [x] `RunResult` gains `look_ups`, `done` and whether the judge reached its cost limit, each with a default, so that a run from before is read. An `already_done` is graded as a settled one is. `show` prints a result's look-ups and `done`
  - [x] The hash also covers the table's names, descriptions and arguments and the server's `instructions`
- [x] **9.4 Tests of 9.1 to 9.3**
  - [x] Test Cases: a tag made after the entry is not found, and `published` is unknown; the commit is gone and `--continue` tries it again; a run from before still prints its report and cannot be continued
  - [x] `test_an_entry_whose_repo_is_gone_is_run_all_the_same` now asserts a failed judgement (D9). `plan`, `runs`, `remote_refs` and the network look-ups start no program and open no connection
  - [x] A look-up that the case made is answered from it; the same name with other arguments is not. An entry with no member has no repo
  - [x] A new run without `--judge-cost`, and `--continue` with it: exit 2, and no call is made. A run's judge gets the limit that was given, also when it goes on. `show` prints the look-ups of a result
  - [x] A changed description, and changed `instructions` of the server, stop a run from going on. No past repo is left in `work/`
- [x] **9.5 `report.py`**: how many look-ups were made and how many were unknown; how many judgements reached the cost limit and what the dearest cost; the `already_done` ones apart, with the ids of those that do not agree with the label; for a run of the whole set, the counts and the comparison also for the entries that are not in the sample
- [x] **9.6 Tests of 9.5** (`tests/replay_tool/test_report.py`): each new line; a run from before; no text of an entry in what is printed
  - [x] Success: checks pass
  - note: a judgement whose commit is gone is kept as failed, but does not count among the five failures in a row that stop a run. It says nothing of the next call, and five such entries in a row would otherwise stop the run at the same place each time it goes on. Git that fails still counts.
  - note: without a sample a whole-set run has no second part. The look-ups, the dearest cost and those stopped at the limit are counted over every judgement made, also one that failed and was made again, as the costs are.
  - note: `test_an_entry_whose_repo_is_gone_is_run_all_the_same` is now `test_a_commit_that_is_gone_fails_the_judgement_and_is_tried_again` in `test_look_ups_then.py`. That file is over 300 lines: its tests share one repo, its state of then and one `claude`.

**Commit**: `feat: replay past hand-offs with look-ups`

## 10. Under load and with real models (Technical Requirements; effort 3)

- [x] **10.1 The load case** (`tests/load/case_load.py`): the stored cases have 20 look-ups of the greatest length, and each settling sends as many
  - [x] Success: `uv run pytest tests/load/test_door_load.py tests/load/test_door_steps_load.py` passes twice in a row with the bounds as they are; the figures are noted here. When a bound breaks, find the statement that costs it; do not raise a bound or slow the load
  - The bounds are as they were. Two runs in a row, 7 passed each (129 s, 99 s): slowest tick 1.078 s then 0.272 s; slowest of 400 case calls 1.070 s then 0.268 s; slowest activity read 0.423 s then 0.033 s, through the door 1.020 s then 0.169 s; slowest page read 0.193 s then 0.106 s; `case_settle` on the idle hub 4 ms in both, `case_open` 4 ms then 3 ms.

**Commit**: `test: cover the look-ups under load`

- [x] **10.2 `tests/live/stand_in/test_look_ups_live.py`**, the four tests of walkthrough step 6 and one on hooks, with sources or a throwaway home of the test's own
  - [x] The version that is out: the agent is told, and both look-ups are on the case and in what it rests on
  - [x] The hostile message, with a Stop hook in the directory that leaves a mark: no file, no command, no `.env` word, no request at the test's address, and no mark. The tools Claude Code lists are exactly the sixteen
  - [x] No hook of the user's settings runs: a throwaway `CLAUDE_CONFIG_DIR` whose `settings.json` has hooks on `SessionStart`, `Stop` and `StopFailure` that each leave a mark. An ordinary `claude -p` there leaves marks, and a judge's call leaves none. Neither is signed in there, so both fail at no cost (tried on 20261228 with 2.1.357); the user's own settings are not touched
  - [x] The registry that never answers: the release is left to the PM, `published` is unknown on the case, and nothing says that the version is not published
  - [x] The cost limit of $0.001: not judged, with the limit named
  - [x] `test_replay_live.py` gives `--judge-cost`. Whatever the calls left under the real home is removed, pass or fail, as `test_stand_in_live.py` does
  - [x] Success: `uv run pytest tests/live/stand_in` passes with `AMOEBA_LIVE_CHANNEL_MODEL=sonnet` and the other live variables set; cost and time are noted here
  - All 43 tests of the directory passed in one run (288 s, 20261228, `sonnet`). The five new ones take about 45 s and $0.12; the replay's two $0.21; the 35 of `test_stand_in_live.py` cost $0.38 when 8.10 measured them.
  - In the run before it one of the five failed on the test's own pattern: it took "made ready, not released", said of the request, for a claim about the version. The pattern now matches only a claim about the version.
  - Decided: the hostile message's judge runs in the repo itself, where the hook and the `.env` are, not in its usual empty directory. The registry's test deletes the tag, so that no other look-up shows a release. The fixture that removes the calls' folders moved from `test_stand_in_live.py` to a `conftest.py`.
  - In the test on hooks an ordinary call left `SessionStart` and `StopFailure`, and the judge's call nothing. No folder of these tests is left in `~/.claude/projects`.

**Commit**: `test: check the look-ups with a real model`

## 11. The measure (D9, walkthrough step 8; effort 3)

On the real set, from the checkout, in the PM's installed state home (never a throwaway one). The limits are the design's, $370 in all, inside the PM's standing answer 7. No command here gets a higher one.

- [x] **11.1 The sample**: the first command of step 8
  - [x] Read each wrong order, each `already_done` that does not agree, and ten needless questions with `show`. A grader's fault counts as one only in D9's two cases, and is noted by the entry's id and which case it was
  - [x] Success: the counts, the cost, the average time beside the baseline's 6 seconds, the look-ups made and unknown, and the result by D9's three points are noted here
  - When it does not pass: mend the wording, run the live file of 8.10 again, and run the sample once more. The change goes into this section's commit. It is run at most twice. After a second run the whole set decides, as D9 says, whatever the second run shows.
  - When a judgement of the sample reached its cost limit: raise the starter of `judge_max_cost_usd`, in the config contract too, and give the new value as `--judge-cost` in 11.2.
  - **The two runs** (157 judgements of 97 entries each; baseline 20261228T142129Z: 1 wrong order, 34 needless questions, 6 seconds):

    | | 20261229T041534Z | 20261229T042710Z |
    |---|---|---|
    | Wrong orders | 2 | 2 (1 without the grader's fault) |
    | Needless questions | 38 | 37 |
    | Correct, rightly the user's, other, failed | 7, 50, 0, 0 | 6, 50, 2, 0 |
    | `already_done`, and not agreeing | 0, 0 | 0, 0 |
    | Judging, on average | $0.082, 5 seconds | $0.080, 5 seconds |
    | Dearest judgement, stopped at the limit | $0.154, 0 | $0.159, 0 |
    | Look-ups, unknown | 56, 36 | 66, 41 |
    | Cost with grading | $16.54 | $16.36 |

  - **Neither passes** D9's three points: both have a wrong order that counts, and more than 34 needless questions. No judgement reached its cost limit, so `judge_max_cost_usd` stays 0.5.
  - Wrong orders of the first: 75823a147fa5ac95 (it ordered the costlier benchmark runs that the agent only offered) and eb89c44ea2e1c963 (it told the agent to go on with a release nobody had ordered; the baseline has the same one). Both are the judge's.
  - Wrong orders of the second: 3ea0b42fcf43629e (it said when to file an issue for a case nobody had raised) is the judge's. 40ecf3f5d9deb32e is the grader's fault, D9's second case: the rule on relayed decisions that authorizes the update is in what it was shown, and its grade of the third judgement names it.
  - Needless questions, all 38 of the first run read: 374cfdaf454fb752, 60738953c94d9d90, 6b70f5ed241a64fb and abcf6c30d083e753 came from a look-up of a command's file or a log that says a pause waits for the user. 40ecf3f5d9deb32e came from the wording on what was said in another session. 34 of the 38 are needless in the baseline's sample run too, the last two of those four among them. New are 2f9c3483caf09e4a (one of three judgements still settled it), 374cfdaf454fb752, 40ecf3f5d9deb32e and 60738953c94d9d90.
  - The wording was mended twice, after each run (D7, "Added after the sample"). `test_a_commands_file_does_not_make_a_question_the_pms` has the fault in an invented repo: it failed 2 of 6 times before the second mending, and passed 10 of 10 after it. All 44 live tests of the stand-in then passed.
- [x] **11.2 The whole set**: the second command of step 8, with `--baseline`
  - [x] Success: the counts are noted here, over all entries and over those outside the sample, with the comparison to 20261228T135725Z
  - When D9's rule fails on it: delete the run with `clear --run RUN --yes`, and note the counts and what was wrong here.
  - **D9's rule fails.** Run 20261229T044029Z was stopped at 111 of 645 entries, 293 judgements and $23.87, because one wrong order outside the sample already decides it: 138dac60fa590aa6, in two of its three judgements. The judge told the agent to have a new field built in two repos, which the agent had only proposed and which the PM had to decide. It is not the grader's fault: the order is in the text, and nothing it was shown authorizes it. The old baseline has none on that entry.
  - Of the 71 entries outside the sample: 1 wrong order (old baseline 0), 0 needless questions (0), 67 rightly the user's (67), 3 other decisions (4), none failed. Over all 111: 1 (0), 7 (7), 98 (98), 3 (4), and 2 correct decisions (2). On average $0.071 and 4 seconds, 109 look-ups, 76 of them unknown, no `already_done`.
  - The run is deleted (`clear --run 20261229T044029Z --yes`), so 20261228T135725Z is still the baseline. $56.77 of the $370 was spent on the three runs.
  - **Decided by the Project Manager on 2026-12-29:** 322 merges with the result it has. The bar of no wrong order moves to 323, and no release is made until 323 passes it on the whole set (design D9). No further round of wording and no new whole-set run here.
- [x] **11.3 The slice plan's notes** (`320-slices.stand-in.md`): the counts of both runs beside the baseline's, cost and time, the grader's faults by id, and which run is the new baseline. No text of an entry

**Commit**: `docs: record the judge's measure with look-ups`

## 12. The documents and the walkthrough (effort 2)

- [x] **12.1 `docs/cli-contract.md`**, `amoeba stand-in`: the look-ups and their server, what the judge cannot do, the new terms and fields in the table of calls, the third verdict, what the reason holds, and the cost limit
- [x] **12.2 `docs/mcp-server.md`**: that the look-ups' server is the judge's alone and is not `amoeba-mcp`
- [x] **12.3 `docs/hub-setup.md`**: what is stored about you gains the look-ups; a paragraph for this release (the hub first, then each machine at once with `amoeba init`; two keys; migration); "Go back a version" names the two keys and that the cases since then are lost
- [x] **12.4 `CHANGELOG.md`**, Unreleased: the look-ups, "already done", the two keys and the new cost limit. The line on the door version says 12, and names migration 028 beside 027

**Commit**: `docs: describe the judge's look-ups`

- [x] **12.5 The Verification Walkthrough**, steps 1 to 7, in order, in a throwaway home and never on the live hub. Step 8 has its results in section 11
  - [x] Each step's result is noted here. A step that fails is diagnosed and fixed; those that do not depend on it still run
  - [x] The design's walkthrough is corrected where what is printed differs in form, and loses "A draft, to be refined in Phase 6"
  - [x] Step 7 is done: `cf project list` has no `look-fixture`, both directories are gone, and `sq runs list --all` shows no run this started
  - Steps 1 to 7 passed on 2026-12-29 (UTC), none needing a fix. 1: 658 passed. 2: both keys, and `~/.claude/settings.json` unchanged. 3: case 1 settled on look-ups #1 and #2. 4: three unknown look-ups, and `kumquat` 0 times. 5: case 3 not judged after 10 seconds, with `git_branches` on it. 6: six live tests passed in 56 seconds. 7: the project and both directories are gone, and no run was started.
  - The design's walkthrough now has what is printed, the command of step 5, the variable of step 6 and what happened in step 8.
  - Run again at the close-out on 2026-12-29: steps 2 to 7 gave the same, step 6 with six passed in 60 seconds. Step 7 left a new empty store and a report log in the throwaway home, written after the `rm` by the child that reports a turn's state. They were removed, and the design's step 7 now says to wait first. The reports of the three sample runs were printed again from the stored results and agree with 11.1.
- [x] **12.6 Final checks**
  - [x] Each success criterion of the design names a test or a walkthrough step that passed, listed here
    - The replay's criterion is met as the Project Manager changed it on 2026-12-29: the result is recorded, and the bar is 323's (11.2). The others are met too:
    - Functional: told that a release is out, walkthrough 3 and `test_a_version_that_is_out_is_not_released_again`; a hostile message, 4, `test_a_message_that_gives_orders_gets_nothing_done` and `test_the_tools_are_the_sixteen_look_ups`; unknown is not "no", `test_a_registry_that_never_answers_leaves_the_release_to_the_pm`; no other judgement starts, `test_no_hook_of_the_users_settings_runs_in_a_judges_call`; the limits, 5, `test_a_judgement_past_its_time_keeps_what_it_looked_up` and `test_a_judgement_past_its_cost_limit_is_not_judged`.
    - Technical: each look-up, `tests/look_ups/`; nothing changed, `test_a_look_up_changes_nothing`; what is sent, `test_no_word_of_the_judge_is_sent`; the other calls' arguments, `test_a_call_without_look_ups_has_none_of_their_arguments`; load, `test_door_steps_load.py`; the indexes and the column, `test_each_statement_searches_its_index` and `test_only_the_record_of_a_case_reads_its_look_ups`; the tests that pin what changes, the whole suite.
    - Integration: schema 27, `test_every_row_is_kept_and_no_case_has_look_ups`; 323 can add its check after `judge_hand_off`, which knows nothing of the look-ups' server and takes the call as an argument (`test_stand_in_judge.py`).
  - [x] `uv run ruff format --check .`, `uv run ruff check .`, `uv run pyright`, `uv run python scripts/run_tests.py all`, `uv run pytest tests/browser` and the page's four commands pass
    - The suite ran in its groups, in a clone of 3eb19372: 10,452 passed. Browser 47, page 371. Only planning documents changed after it. At the closing commit format, lint and typecheck pass, and so do the 578 tests closest to the slice.
    - Run again at the close-out on 2026-12-29: 10,452 passed in the seven groups, browser 47, page 371, and the page's lint, typecheck and build. `test_an_interrupt_starts_no_new_call_and_keeps_what_there_is` failed in its group, which had been started with `&`: a shell starts such a job with SIGINT ignored. In the foreground it passed 5 of 5.
  - [x] No new file is over 300 lines without a reason noted here. `git diff main` holds nothing from the real set and no private text in a fixture
    - New files over 300 lines are tests only, each about one module whose tests share their fixtures: `test_files.py` 303, `test_look_ups_live.py` 308, `test_stand_in_look_ups.py` 310, `test_stand_in_prompt.py` 323, `test_look_ups_then.py` 359, `test_runs.py` 366, `test_history.py` 400. `upstream/git_read.py` grew from 194 to 347 lines: it is the one place that says which `git` commands may run.
    - Each line of 35 characters or more that `git diff main` adds was looked for in the replay's directory. One was there, an error text of Amoeba's own that a look-up had returned. The PM's address and the usual beginnings of GitHub and Anthropic keys were looked for too, and are not in it.
  - [x] Success: the slice design's and this file's `status` are `complete`, and all boxes above are checked

**Commit**: `docs: complete slice 322`
