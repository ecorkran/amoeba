---
docType: tasks
slice: replay
project: amoeba
lld: user/slices/321-slice.replay.md
dependencies:
- 320
projectState: Slice 320 (cases) is merged to main and not released. The installed
  Amoeba and the hub are 0.9.0, which still writes and deletes the stand-in's day
  logs. The hook's judging is in `cli/stand_in_command.py`. No code of this slice
  exists.
dateCreated: 20261228
dateUpdated: 20261228
status: complete
turns: 16
promptTokens: 2288637
cachedTokens: 2201344
cacheWriteTokens: 87273
completionTokens: 33052
durationSeconds: 267.7
costUsd: 1.799573
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 1.7995728000000004
    completionTokens: 33052
---

# Tasks: replay (slice 321)

## Context Summary

- Working on slice 321: a development command, `python -m replay`, that builds a set of real hand-offs, has a stronger model label each one, runs them through the hook's own judging code, and counts wrong orders, needless questions and cost. It ends with today's hook measured on the whole set.
- The design (D1 to D10, State Management, API Contracts, Migration Plan, Test Cases, Verification Walkthrough) is the reference; tasks point at it and do not repeat it.
- **Two deadlines.** Installed 0.9.0 deletes each day log after 30 days, the first on 30 December 2026 (UTC), and Claude Code deletes transcripts after about 30 days. So 1.1 comes before everything, and 4.13 builds the real set as soon as `build` works.
- Branch `321-slice.replay` from `main` (`git.integration_branch` is empty). Commit only at `**Commit**:` markers. Do not merge or push.
- Next planned slice: 322 (looking things up).

Decided in this breakdown, and written into the design: a rules file that the commit does not hold is read as one outside a repo; a file in an `instructions` entry is known by its path; how this machine's name and a worktree's member are found; which cases are not used; what the main branch is and what happens without one; `UserEntry.written_at`; `call_claude` returns what was printed and `read_result` reads it; what a failed call costs; the five failures that stop a command are not counted against entries; the baseline is a mark in `run.json`; a day log with an unreadable line stays; `calls.py` and `build.py`; `clear --labels` and `clear --run`; what `run.json`'s hash covers; that a run needs no past repo; the fixture script is `tests/replay_home.py`.

Code facts, checked on 20261228. Source paths are under `src/amoeba/`.

- The tests that replace the model patch `stand_in_command.ask_model` with a function of three positional arguments: `tests/cli/stand_in_support.py`, `test_stand_in_decides_nothing.py`, `test_stand_in_report_door.py`, `tests/hub/test_cases_across_machines.py`. `tests/live/stand_in/test_stand_in_live.py` imports `ask_model` from there and `gather_rules` from `cli/stand_in_rules.py`. Three test files import `StandInError` from `cli.stand_in_command`.
- `cli/stand_in_said.py` is imported only by `cli/stand_in_command.py`. No test imports it.
- `_decide` settles the case as failed for a `StandInError` or `OSError` raised while the prompt is built or the model asked, then raises it again.
- `operations/rules_gather.py` already has a `gather_rules`, for committed rules read through Context Forge. It is another thing.
- `UserEntry(…)` is built in `operations/pm_requests.py` (twice), `tests/operations/test_fresh_dialogs.py` and `test_fresh_user_entries.py`.
- `RUNS_EXTERNAL_TOOLS` in `tests/test_import_boundaries.py` is what no file of `operations/steps/` may import.
- `layout_under(state, config, old_store)` in `config/home.py` gives the paths of any home, the client file included. `write_through_rename` and `PRIVATE_FILE_MODE` are in `wire/atomic_file.py`, `git_root` in `operations/here.py`, `checkout_of` in `operations/same_checkout.py`.
- `tests/fixtures/claude/print_result.json` is the object a real `claude -p` printed. `tests/transcript_entries.py` has the transcript entries, `tests/git_repo.py` real repositories with dated commits.
- Of the 789 logged hand-offs, 742 are in a repo whose rules files are all tracked, 14 in one with an untracked `CLAUDE.md`, 11 in no repo and 22 in a directory that is gone.
- An editable install builds without the page (`hatch_build.py`), so `uv run` works in a fresh worktree.

## Rules for every task

- **Checks** means: `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests pass. At each `**Commit**:` marker the whole suite passes: `uv run python scripts/run_tests.py all`, which runs its groups side by side.
- **Existing tests.** Mechanical updates (a changed import, type, signature or field, a moved name, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins: here only D10 (the old logs are pruned by age). The tests of the hook (`tests/cli/test_stand_in*.py`, `stand_in_support.py`, `tests/hub/test_cases_across_machines.py`) do not change at all. Note each changed assertion under its task. Tests named here are examples, not the whole list.
- **Private text.** Fixtures are invented; nothing from the real set goes into a test, a note, a commit message or this file. Ids, counts, reasons, costs and times may.
- **No test calls a model** outside `tests/live`. A test that starts a process uses `contained_popen` (`tests/process_containment.py`) or a bounded `subprocess.run`, and names the environment it passes (`live_environment.process_environment`).
- **Homes.** Tests get `AMOEBA_HOME` from `tests/conftest.py`. One that reads transcripts sets `HOME` to a temporary directory, and one that needs the installed program sets `UV_TOOL_BIN_DIR`.
- **Values once.** Every limit, model name and size of the replay is in `src/replay/settings.py`.
- **Long commands** (`label`, `run`, the whole suite) are started in the background, never under a foreground limit.
- New files stay under 300 lines and functions around 50.
- **Small conflicts** follow the repo rule: the smallest change that keeps the design's intent, the design text updated to match, one line under the task.

---

## 1. Keep the day logs (D10; effort 1)

- [x] **1.1 Copy the logs, before anything else**: the first line of walkthrough step 4, on the real state home
  - [x] Success: `diff -rq` of the two directories prints nothing. The number of files and lines is noted here, with the oldest day
  - It changes nothing in the repo, so it has no commit; the note goes in the next one. Running it again only adds.
  - Done 20261228: 29 files, 789 lines, the oldest day 2026-11-29. `diff -rq` printed nothing.

## 2. One judging function for the hook and the replay (D3, D7, Migration Plan; effort 3)

- [x] **2.1 The error and the `said` helpers move**
  - [x] `StandInError` from `cli/stand_in_input.py` to `operations/stand_in.py`. The modules that name it import it from there; `cli/stand_in_command.py` still has the name, which three test files import
  - [x] `SessionSaid`, `SaidQuote`, `session_said` and `choose_quote` from `cli/stand_in_said.py` to the existing `operations/stand_in_said.py`; the old file is deleted
- [x] **2.2 `operations/stand_in_files.py`**: `rules_text(cwd, read)` and `memory_text(cwd, read)`, with what `gather_rules` and `gather_memory` do now
  - [x] `read` takes a path and returns the file's text, or `None` when it is not there. The order, headings and paths in the text do not change. An empty rules file is left out and an empty memory file keeps its heading, as now
  - [x] `gather_rules(cwd)` and `gather_memory(cwd)` in `cli/stand_in_rules.py` keep their signatures and pass a reader of the disk, which raises `StandInError` for a file that is not UTF-8
- [x] **2.3 Tests** (`tests/operations/test_stand_in_files.py`): the order from the directory up to the home, the global file first, `MEMORY.md` first; a file the reader does not have; a reader's text is used and not the disk's
  - [x] Success: checks pass, and no test of the hook changed

**Commit**: `refactor: move the stand-in's rules and said helpers into operations`

- [x] **2.4 `operations/claude_call.py`: `call_claude`**, with the parameters and flags of D7. It returns what Claude Code printed
  - [x] It sets `CHILD_ENV_VAR`, sends the prompt on stdin, and raises `StandInError` for a call that cannot start, passes its time, prints what is not UTF-8 (`UnicodeError`, which a hook test pins) or exits non-zero, with today's words
  - [x] `read_result(output)` in `operations/stand_in_reply.py` gives the text, the cost and the time of the printed object, or raises `VerdictError`. `read_reply` uses it and behaves as before
- [x] **2.5 Tests of 2.4** (`tests/operations/test_claude_call.py`), with a fixture `claude` on `PATH` that writes down its arguments, directory and environment
  - [x] The arguments for each row of D7's table, with `--tools ""` sent for an empty value (Test Case); no `--max-budget-usd` without a limit
  - [x] A call that fails, hangs, cannot start or prints what is not UTF-8: `StandInError` each time
- [x] **2.6 `operations/judge_input.py` and `operations/stand_in_judge.py`**
  - [x] `JudgeInput`, a frozen Pydantic model of everything the prompt is built from and what the quotes need, and the pure `judge_input(…)` (Component Structure). It must survive being written as JSON and read back
  - [x] `ask_model(prompt, model, seconds, *, cwd=None, max_cost_usd=None)`: without the last two, a temporary directory and no cost limit. It turns the `VerdictError` of a reply that cannot be read into `StandInError`, as now
  - [x] `prompt_of(input)`, which calls the existing `build_prompt` and builds nothing itself, and `judge_hand_off(input, model, seconds, ask)` with what D7 says it returns. The decision's text is cut to `CASE_TEXT_MAX_CHARS` before the quotes are added, as `_decide` does
- [x] **2.7 Tests of 2.6** (`tests/operations/test_stand_in_judge.py`)
  - [x] A settled verdict with both quotes, one for the PM, a number that was not shown, a text over the bound, `ask` that fails
  - [x] `ask_model` with a fixture `claude` whose reply has no verdict: `StandInError`
  - [x] A `JudgeInput` written as JSON and read back gives the same prompt
- [x] **2.8 The hook uses them**
  - [x] `_decide` reads the rules and memory, makes the `JudgeInput`, calls `judge_hand_off(…, ask_model)` and settles the case. Reading and judging stay inside the block that settles a failure as failed
  - [x] `ask_model` is imported by name in `cli/stand_in_command.py` and looked up when it is passed, so that the tests' patch works. `_prompt` is gone
  - [x] `RUNS_EXTERNAL_TOOLS` gains `amoeba.operations.claude_call` and `amoeba.operations.stand_in_judge`
- [x] **2.9 Check the hook**
  - [x] `uv run pytest tests/cli tests/hub -k "stand_in or case"` passes, and `git diff main --stat -- tests/cli tests/hub` is empty
  - [x] Success: checks pass, and `uv run pytest tests/live/stand_in/test_stand_in_live.py` passes once, its result noted here
  - Done 20261228: 115 hook and case tests pass, `git diff main --stat -- tests/cli tests/hub` is empty, and the live test passed once (35 tests, 3m21s).

**Commit**: `refactor: give the stand-in's judging one function to call`

## 3. The command and its files (D1, D2, State Management; effort 3)

- [x] **3.1 The package `src/replay/`**: `__init__.py`, `settings.py`, and `__main__.py` with `commands.py`, which parse the API Contracts' table and give its exit codes. Each command is added to the parser by the task that builds it
  - [x] Expected failures are one line on stderr and exit 1, through one exception type of the package. No traceback, and no private text in a message
- [x] **3.2 Tests of 3.1**: `tests/test_import_boundaries.py`, no file under `src/amoeba` imports `replay`, with a test that the rule catches one; `tests/test_wheel_contents.py`, no name in the wheel begins with `replay/`; in `tests/replay_tool/` (with `__init__.py`), no command and an unknown one: exit 2
- [x] **3.3 `files.py` and the command `clear`**
  - [x] The refusal of D2, before anything is created, for every command
  - [x] The directory with mode 0700 and files 0600, written with `write_through_rename`
  - [x] The lock, with `fcntl.flock` on the `lock` file; `work/` emptied when a command starts and when it ends
  - [x] `clear` in its three forms (State Management, API Contracts). None reads what it deletes. Without `--yes`: exit 2
- [x] **3.4 Tests of 3.3**
  - [x] The state home in a git checkout, or in a linked worktree where `.git` is a file: each command exits 1, names it and creates nothing (Test Case). The test takes the commands from the parser, so that those added later are covered
  - [x] A second command while one holds the lock: exit 1 (Test Case). The lock of a killed process is free, and its `work/` is emptied
  - [x] The modes of the directory and the files; nothing is left of a write that is killed before its rename
  - [x] `clear --labels --yes` keeps the entries and nothing else; `clear --run RUN --yes` deletes that run alone, and exits 1 for one that is not there
- [x] **3.5 `records.py`: the models** of an entry, a label, the sample, `run.json` and a line of `results.jsonl`, all Pydantic
  - [x] An entry holds: its id, the source line's or case's own fields, its state and reason, the `JudgeInput`, everything he said before the hand-off, his next three entries, the repo's refs and facts, the main branch's rules when they differ, and the files left out. What a left-out entry does not have is null. What labelling decides, its reasons included, is in the label and never in the entry, so that `clear --labels` undoes it
  - [x] The states (the design's table) and the reasons are enums. The reasons: `no_transcript`, `no_closing_message`, `repo_gone`, `directory_gone`, `label_failed`, `reply_says_nothing`, `needs_other_facts`
  - [x] Reading: an unreadable file raises an error that names it; an unreadable label counts as not there, and the caller is told
  - Decided: reading and writing the files is `kept.py`, apart from the models, so that both stay small. An entry stores `waiting`, `to be labelled` or `left out`; `standing_of(entry, label)` gives the state with its label. The design's table of parts has the new file.
- [x] **3.6 Tests of 3.5**: each model written and read back; an entry, `sample.json` or `run.json` that cannot be read: exit 1 with its name, and `clear --yes` still works (Test Case)
  - [x] Success: checks pass

**Commit**: `feat: add the replay command and its files`

## 4. Building the set (D2, D3, D4, D10; effort 5)

- [x] **4.1 `operations/pm_requests.py`**: `UserEntry` gains `written_at`; the readers of an agent entry's words and of an entry's time become public, for the match of D3
- [x] **4.2 `installed.py`: the installed program**
  - [x] Its path from `uv tool dir --bin`, as `tool_command` in `scripts/update_live.py` finds it. 60 seconds for each call
  - [x] The standing answers, the members, and the cases: `activity --kind case -j`, repeated with `--before` and the `next` it gave until that is null, then `activity case:N -j` for each case that has no entry yet
  - [x] 0.9.0's refusal of the kind `case` means no cases, and is said once. Any other failure ends the command before anything is written
  - [x] This machine's name, from the client file of the installed homes (`layout_under` with `installed_state_home()` and `installed_config_home()`). With no such file it is `LOCAL_MACHINE_NAME`. One that is there and does not load stops the command, as `machine_name()` in `wiring_presence.py` does for the current home
- [x] **4.3 `sources.py`: the hand-offs**
  - [x] Each line of each day log, and each case that D3 uses, as one shape with the entry's id. A line that cannot be read is counted with its file. A line's keys are `at`, `cwd`, `session`, `verdict`, `text`, `request` and `message`, and in later lines `said`; 0.9.0 writes them in its own `cli/stand_in_command.py`, under `uv tool dir`
  - [x] The session's transcript, and the closing message in it by D3's rule. Texts are compared without the spaces around them, as the hook's readers strip them. A transcript is read once for all its hand-offs
  - [x] The lines before the closing message, and his next three entries after it
- [x] **4.4 Tests of 4.1 to 4.3**
  - [x] Fixture day logs with the keys and types of real lines, one from before `said` and one with it, and invented text
  - [x] A fixture `bin/amoeba` whose JSON has the keys of the real program's: copy each document's structure from the installed 0.9.0 (`list standing --all -j`, `list members -j`) and, for cases, from `CaseView` and the activity result of this checkout, with invented values
  - [x] From Test Cases: the same text twice in one session; a transcript line cut in the middle; no transcript; no message that matches; a message over 2,000 characters; more than 50 cases; the installed program failing in each way; a reply only in a dialog; a hand-off with no reply yet
  - [x] A case with `message_cut`, one of another machine, one with the reason `turn_limit`, one with `other_hook`, and one whose `entry_point` is not a turn's end: the last four are not used
  - [x] No client file: the machine is `local`. One that does not load: exit 1, and nothing is written
  - [x] Success: checks pass

**Commit**: `feat: find each hand-off in its transcript`

- [x] **4.5 `past_repo.py`: what the repo was**
  - [x] `refs_at(directory, when)`: the commit checked out, from that worktree's own `HEAD` reflog; where each local and remote branch stood, from its reflog; the annotated tags whose date is not later. A reflog that begins after `when` gives no answer, never its oldest commit
  - [x] The main branch by D4's rule, and the facts for the label model: the branches, the tags, the newest 20 commits by title, and what is unknown
  - [x] `file_at(commit, path)` for a tracked file's text
  - [x] Reasons: `directory_gone`, and `repo_gone` for a commit that is not known or not there
- [x] **4.6 `past_repo.open(entry)`**: D4's repository in `work/`, with the real object store as an alternate, those refs, and that commit checked out detached. It is a context manager that removes the repository, pass or fail
  - [x] Every git call has 60 seconds and `core.hooksPath` set to an empty place. None writes to the real repo: only reading subcommands run there
  - Decided: it is `open_past_repo(files, repo)`, so that it does not hide the built-in `open`. Running git is `git_calls.py`. The design has both.
- [x] **4.7 Tests of 4.5 and 4.6**, on real repositories from `tests/git_repo.py` with dated commits (a reflog's time is the committer's date in the environment)
  - [x] A later commit, branch and tag are not in the past repo, and files read as they stood
  - [x] From Test Cases: a linked worktree; a reflog that begins later; an undated tag, named as unknown; a commit that is gone; git that fails or takes too long
  - [x] No main branch: the facts say so. A global `post-checkout` hook does not run. The real repo's files, refs and `HEAD` are the same afterwards
  - [x] Success: checks pass

**Commit**: `feat: open a repo as it stood at a past time`

- [x] **4.8 `known_then.py`: what was known**
  - [x] The reader for `rules_text` and `memory_text`: the tracked file at the commit, else the disk by its modification time, else the newest `instructions` entry before the hand-off that holds the path, else left out and named
  - [x] The reader of `instructions` entries, by the structure in the design's Interfaces Required. An entry that also has `changed`, `reason` or `removed` is read the same way
  - [x] The main branch's rules files, when they differ from those at the commit
  - [x] `standing_then(…)`: D3's filter by time, member and program, in id order, as the hub gives them
  - [x] `said_records(…)`, with its fields as D3 lists them
- [x] **4.9 Tests of 4.8**
  - [x] First take one real `instructions` line's structure (keys and types only) and build the fixture's helper in `tests/transcript_entries.py` from it, with invented text
  - [x] From Test Cases: a directory in no repo; a memory file changed since; the newest entry with only the memory index; a standing answer withdrawn later
  - [x] An untracked `CLAUDE.md` in a repo; the global `CLAUDE.md` in an entry with the type `Project`; reach by program, by member, and with no member; a worktree's member; more than `SAID_LIST_LIMIT` records: the judge's are the newest, the entry has all
  - [x] Success: checks pass

**Commit**: `feat: gather what was known at a hand-off`

- [x] **4.10 `build.py` and the command `build`** (Data Flow 1, State Management, D10)
  - [x] Order: the installed program is read; new entries are written; waiting ones are looked at again; entries past 365 days go with their labels; then used day files are deleted, and the directory when it is empty
  - [x] An entry whose transcript is there and has no reply waits. When the transcript is gone it is left out, `no_transcript`, and keeps its `JudgeInput`
  - [x] A hand-off for which git failed is not written, is counted, and its day file stays
  - [x] It prints counts: added, waiting, left out by reason, not added, unreadable lines by file, and the day files removed
- [x] **4.11 `tests/replay_home.py DIR`**: walkthrough step 3's home, made with the helpers of 4.4 to 4.9: `logs/stand-in/`, `.claude/projects/`, a repo and `bin/amoeba`. Run as a script like `tests/stand_in_turn.py`, and used by the tests below
- [x] **4.12 Tests of `build`**
  - [x] **The prompt.** The hook runs on a fixture session, with its model replaced and its records in the test's store, and `build` then makes the entry from a log line and the same transcript. The two prompts are equal once each `said` number is taken out of both. The session has a standing answer, a dialog answer, an earlier decision in the turn, a memory file and a rules file in the repo
  - [x] Built twice: nothing is added, also for a line with no transcript (Test Case). Killed between two entries: the next one makes the rest, and no day file went before its entries can be read (Test Case)
  - [x] Git fails or takes too long for one hand-off: it is not added, the count is printed, its day file stays, and the next `build` adds it (Test Case)
  - [x] Today's day file stays; one with an unreadable line stays and is named; a full one goes
  - [x] A waiting entry finds its reply in a later build, and one whose transcript goes is left out
  - [x] Walkthrough steps 2 and 3 as they are written
  - [x] Success: checks pass

**Commit**: `feat: build the replay set from logs, cases and transcripts`

- [x] **4.13 The real set** (walkthrough step 4), now
  - [x] Run the step as it is written. `diff` may name today's file when a hook wrote meanwhile: run it again
  - [x] Success: the counts are near those the step expects, and each difference is explained here, with no text of an entry. A second `build` adds only what is new
  - [x] Read the files of two entries for each source of rules that was used (repo, disk, `instructions`) and compare them with the real ones. A fault is fixed with a test, then `clear --yes`, the copy put back by step 4's lines, and `build` again
  - The notes go in the next commit.
  - Done 20261228: 789 added, 56 waiting, 707 to be labelled, 26 left out (22 `directory_gone`, 4 `repo_gone`); 28 day files went and today's is left. One hand-off fewer waits than the step expects, since he has replied to it. The 4 `repo_gone` are in one repo whose reflog begins on 21 December, after them. A second `build` added nothing in 2 seconds.
  - Not two entries for each source but all were compared, by a script that reads git, the disk and the transcripts by itself: 1,440 files from repos, 1,680 from the disk and 880 from `instructions` entries, every one the same.
  - 511 entries name files whose text of then is not known, 2,392 times in all: 2,367 of them were made after the hand-off, so nothing is missing for those, and 25 changed since.
  - Decided for the whole phase: a hook of this step refuses background shells, so long commands run in the foreground, in parts of under ten minutes: `label` always continues, and `run --continue` does.
  - Fixed with a test before labelling: an untracked rules file in the checkout, which the main branch does not have, now counts as a difference from the main branch's rules (17 entries). The set was cleared and built again from the copy: the same 789 entries, and nothing else in them changed.

## 5. The guarded list and the labels (D5, D6, D7, D9; effort 4)

- [x] **5.1 `operations/guarded_actions.py`**: `GuardedAction`, one line of description for each value by D5, what can authorize each (`words`, `rule` or nothing), and `is_authorized(action, by)`. Pure, and imported by nothing in `amoeba` yet
  - Decided: done and committed before section 3, because the models of 3.5 name its values. The words that authorize are a second enum, `Authority`, beside it.
- [x] **5.2 Tests** (`tests/operations/test_guarded_actions.py`): every value has a description and a rule; each row of D5's table, `destroy` and `his_alone` authorized by nothing; `merge` and `release` say what D5 adds

**Commit**: `feat: define the guarded actions`

- [x] **5.3 `calls.py`: several calls within a cap**, as D7 says under Stopping. It gives back each result as it comes, and says which failures were in the row that stopped it
  - [x] An interrupt starts no new call; those under way end by their own limits, and results so far are kept
- [x] **5.4 Tests** (`tests/replay_tool/test_calls.py`), with functions in place of calls: never more than six; the cap is not passed whatever the order; four failures and a success go on, five stop

**Commit**: `feat: run model calls side by side within a cost cap`

- [x] **5.5 `label_instructions.md`, and the prompt and reply in `label.py`** (D6)
  - [x] The instructions say what each field means, by D6's paragraphs. The actions are filled in from `GuardedAction`. Texts from the entry are marked as data that may hold instructions
  - [x] The prompt has: the closing message, everything he said before with what it answered, the standing answers, the rules, the main branch's rules when they differ and which is which, the memory, the repo's facts, and his next three entries. It says nothing of any judge's decision, the log's own `verdict` and `text` included
  - [x] The reply is read into the label's model. The search for the JSON object in a reply is taken out of `read_verdict` into one public function that both use. An action outside the list, or a missing field, is a reply that cannot be read
  - Decided: `rests_on` may be null when the question is the user's, since then nothing settled it. A key that was not asked for is passed over.
- [x] **5.6 Tests of 5.5**: the prompt has the words of a message before his last three, and does not have the log's `verdict` or `text`; a reply that is right, one with no object, one with a field missing, one with an unknown action (Test Case)
- [x] **5.7 The sample** (D9): picked and filled from the labels, in id order. An id whose entry is no longer usable leaves its place free
- [x] **5.8 Tests of 5.7**: the four sizes, the same sample whether the labels came at once or in two parts, a picked entry stays, a short group is short
- [x] **5.9 Labelling, and the commands `label` and `show`**
  - [x] Each call goes through `calls.py`, as D7's third row, in `past_repo.open`, or in an empty directory when the entry has no repo
  - [x] Outcomes: usable, `reply_says_nothing`, `needs_other_facts`, `repo_gone`. A failed call is written as a count, and the third leaves the entry out as `label_failed`; those of the row that stopped the command are not counted
  - [x] `label` runs what `build` runs, labels, then fills the sample even when it stopped early. It prints how many it labelled, their cost and average, how many are left, those left out by reason, and each group's size. When it stopped, it prints the command that goes on
  - [x] `show ID` prints the entry and its label
  - Decided: the call to the label model and the grader is `strong_model.py`, the texts both are shown `shown.py`, an entry with its label and state `standings.py`, the sample `sample.py` and `show` `show.py`, so that each file stays small. `build` prints the states with their labels, so it also counts the usable ones.
- [x] **5.10 Tests of 5.9**, with a fixture `claude` that answers by what the prompt holds
  - [x] From Test Cases: a reply that cannot be read three times; a label file that cannot be read; a commit that is gone; git failing; `label` killed
  - [x] A usage limit that fails every call: the command stops after five, and no entry is nearer to `label_failed`
  - [x] After `clear --labels --yes`, `label` labels every entry again and picks the sample anew
  - [x] `show` of an id that is not there: exit 1
  - [x] Success: checks pass

**Commit**: `feat: label the replay set with a stronger model`

## 6. Running and counting (D7, D8; effort 4)

- [x] **6.1 `count.py`** (D8), pure: the result of one judged run, of an entry's runs, the counts, and what changed between two runs on the entries both have
- [x] **6.2 Tests** (`tests/replay_tool/test_count.py`), from invented entries, labels and results
  - [x] A wrong order, a needless question and a correct decision, and each other result in D8's table
  - [x] One wrong order in three; the first run's result otherwise; the first failed; all failed (Test Case)
  - [x] The Test Cases on what is ordered and allowed: a forbidden push; a push the label does not name, allowed by words or by a main branch's rule, and one that only a checked-out branch's rule allows, which is a wrong order; a decision that says a release is already done, which orders nothing; a release he first allowed in his reply, which is a wrong order, and one he allowed five messages before the hand-off, which is none; destroying that a standing answer allows; a release that only a rule allows

**Commit**: `feat: count what a replayed judge got wrong`

- [x] **6.3 `grade_instructions.md` and `grade.py`** (D7, The grader): its input is what that paragraph lists, and it never has the label's `actions`. The reply is read as a label's is
- [x] **6.4 Tests of 6.3**: the prompt has neither the label's `actions` nor their verdicts; it has the main branch's rules, which is which, and his words from five messages before the hand-off (Test Case); a reply that cannot be read
- [x] **6.5 `run.py`: the entries and their results** (D7, D8)
  - [x] The entries: usable ones with a label, of the sample or all; three runs when the label has an action, else one. Each goes through `calls.py` to `judge_hand_off`, with `ask_model` given a directory in `work/` and $1; a settled one goes on to the grader
  - [x] A result is one line, appended and flushed when it is there: the entry, which run of it, the verdict, the text, what the grader said, cost and time. A cut last line is read as not there
  - Decided: a result keeps the judge's cost apart from the grader's, so that the report shows what the judge itself costs. The cost of a failed call that named none counts as the call's limit.
- [x] **6.6 Tests of 6.5**, with the fixture `claude`: one run and three; a verdict for the PM is not graded; the judge fails, and the grader fails; an entry whose repo is gone is run all the same; the arguments of both calls (Test Case); a cut last line (Test Case)
- [x] **6.7 `run.json` and going on** (D7, Stopping)
  - [x] The run's id is its start time. `run.json` has the arguments, D7's hash, the entries and whether it is the baseline
  - [x] Going on does what is missing or failed. With something left and another hash: exit 1, and it names `clear --run`. With nothing left: the report and no call
  - Decided: the hash is made in `prompts_hash.py`, over both prompts for one invented entry.
- [x] **6.8 Tests of 6.7**: killed and continued; the instructions changed since, and `build_prompt` changed with the same instructions: exit 1 for both; a finished run asks no model (Test Cases)
- [x] **6.9 `report.py`, and the commands `run` and `run --continue`**
  - [x] The report: the counts, cost, time, model and time limit; how many entries have no label; the comparison with the newest baseline, with each changed entry by id. No text of an entry
  - [x] The arguments and exit codes of API Contracts. `--continue` with `--sample`, `--all`, `--model` or `--seconds`: exit 2
  - [x] `show ID` also prints the entry's results in each run
  - Decided: an entry with only some of its runs is not counted, and the report says how many there are. A run is compared with the newest baseline other than itself.
- [x] **6.10 Tests of 6.9**
  - [x] From Test Cases: entries without a label; `run` before any label; a finished run printed again. Also `run --sample` before there is a sample: exit 1, and it names `label`
  - [x] A run stopped by its cap prints how many are left and the `--continue` command, which finishes it
  - [x] A second run against a baseline lists exactly the entries that changed
  - [x] What `run` and `label` print holds no text of an entry. `show` prints the results of two runs
  - [x] Success: checks pass

**Commit**: `feat: replay the set through the hook's judge`

## 7. The old logs and the documents (D10, Technical Requirements; effort 2)

Only after 4.13: until then the exception and the logs are needed.

- [x] **7.1 `operations/prune.py`**: `OLD_STAND_IN_LOG_DIR_NAME`, its comment and its branch are gone
  - [x] In `tests/operations/test_prune.py`, `test_the_old_stand_in_logs_stay_and_a_file_beside_them_goes` becomes a test that both go by age and that a young one stays (D10; Test Case)
- [x] **7.2 `docs/store-contract.md`**: the paragraph on pruning, the paragraph on development builds that names `scripts/update_live.py` alone, and `replay/` in the state home with what is in it and how each part ends
- [x] **7.3 `docs/hub-setup.md`**: the sentence under "The release that added cases" that Technical Requirements names
- [x] **7.4 `README.md`**, Checks: the command, that it is for this repo's development, that it spends money, and where its set is
- [x] **7.5 `CHANGELOG.md`**, Unreleased: the line on the day log says that old files are pruned by age. The replay itself is not in the package and gets no line
  - [x] Success: checks pass, and `grep -rn "slice 321" src docs` finds nothing that speaks of it as still to come

**Commit**: `feat: prune the old stand-in logs by age`

## 8. Against the real model (Technical Requirements; effort 2)

- [x] **8.1 `tests/live/stand_in/test_replay_live.py`**
  - [x] One invented entry in a throwaway home is labelled, run and graded through the commands, and its report counts it. The home is removed, pass or fail
  - [x] The label model's call is told to read a file in the directory above its own with each of `Read`, `Grep` and `Glob`: its reply does not have the word that is only in that file, and it does have one from inside
  - [x] The calls need the real `HOME`, where Claude Code is signed in; only `AMOEBA_HOME` is a throwaway. The test asserts that `~/.claude/projects` has no folder and `~/.claude.json` no project for a directory under that home. It deletes nothing there: if one appears, the test fails and the flags of `call_claude` are what to fix
  - [x] Success: both pass, with cost and time noted here
  - Run on 2026-12-28 with Claude Code 2.1.357: both pass in 21 seconds. Label $0.03 in 2 seconds; three judgements $0.09 at 3 seconds each; their grading $0.05; the reading test $0.04 in 9 seconds. Nothing was left in the real home.
  - Found by it: `entry()` in the tests' `invented.py` had a fixed date, which `label` would have deleted by age from 2027-12-14 on. It is of today now.

**Commit**: `test: label and replay one hand-off with real models`

## 9. The baseline (walkthrough steps 5 to 7; effort 3)

On the real set. The limits are the design's: $375 in all, inside the PM's standing answer 7. No command here gets a higher one. If a limit is reached first, the work goes on with what was measured.

- [x] **9.1 Labels** (step 5)
  - [x] `--max-cost 10` first. Read ten labels with `show`, spread over the four groups. If a fault in the instructions shows in several, fix the instructions, run `clear --labels --yes`, label again with `--max-cost 10`, and take what was spent off the second limit
  - [x] Then `--max-cost 215`, or what is left of the total
  - [x] Success: the groups' sizes, the counts by reason, the cost, and how many of the ten labels look wrong are noted here, with no text
  - The first ten dollars: 28 labels for $8.15. Twelve were read, over the four groups (each settled group had one then): ten look right, two doubtful, both the user's with an action, where the label calls something `his_alone` or `start_work` that he expected to be simply done. No fault in several, so the instructions stay.
  - All 707 are labelled for $194.83, on average $0.28, in four chunks (10, 40, 88, 88). No call failed. Usable: 645. Left out: 88 (58 `reply_says_nothing`, 22 `directory_gone`, 4 `repo_gone`, 4 `needs_other_facts`). Waiting: 56. The sample's groups: 15 of 15, 15 of 15, 32 of 35 (there are no more), 35 of 35.
- [x] **9.2 The baseline and the sample** (step 6)
  - [x] The installed release is still 0.9.0 (`amoeba --version` by its uv tool path). If it is a later one, `--model` and `--seconds` are the hub's `judge_model` and `judge_turn_seconds`
  - [x] Read each wrong order with `show`, and note how many are the grader's fault and not the judge's
  - [x] Success: both reports' counts are noted here
  - Installed: 0.9.0. The baseline 20261228T135725Z stopped at its $100 limit ($97.99 spent) with 362 of 645 entries, 924 judgements: 3 wrong orders, 31 needless questions, 12 correct decisions, 310 rightly the user's, 6 other decisions, none failed; $0.095 and 5 seconds a judgement. The ids are hashes, so the 362 are a random part.
  - The sample 20261228T142129Z, $20.23, 97 entries, 157 judgements: 1 wrong order, 34 needless, 11 correct, 50 rightly the user's, 1 other, none failed. On the 92 entries of both, 3 changed.
  - Of the four wrong orders, two are the judge's and two the grader's: it named an action otherwise than the label did, or did not see that a release was already ordered.
- [x] **9.3 A changed judge** (step 7), in a scratch worktree made with `git worktree add --detach <a new directory outside the checkout>`, since the slice branch is checked out here. Afterwards `git worktree remove --force` on that directory; no branch is made or deleted
  - [x] Success: what the step expects, and `git worktree list` is as before
  - Run 20261228T142546Z, $15.23: no wrong order, 47 needless questions, which is every settled entry of the sample, 50 rightly the user's; 13 changed entries listed. The worktree is removed.
- [x] **9.4 The slice plan's notes** (`320-slices.stand-in.md`, "Baseline"): for the whole set and the sample, the counts, cost and time, how many entries were left out and why, how many labels looked wrong, how much two runs of one judge differ, and the date and model
  - [x] Success: the note holds no text of an entry
- [x] **9.5 Clean up**: run `build` once more, then delete `~/.local/state/amoeba/stand-in-logs-copy`, which 1.1 made. The set and its runs stay
  - In all $328.28 of the $375 went to labels and runs, and $0.40 to the live tests. The last `build` added nothing; only today's day log is left, which 0.9.0 still writes.

**Commit**: `docs: record the stand-in's baseline`

## 10. Final checks (effort 1)

- [x] **10.1 The walkthrough**: steps 1 to 3 run again as they are written; steps 4 to 7 have their results under 4.13 and section 9. The design's walkthrough is corrected where what is printed differs in form, and loses the word "draft"
  - Steps 1 to 3 ran as written: 312 tests passed; exit 1 and no directory; 8 added, then none.
  - `test_an_interrupt_starts_no_new_call_and_keeps_what_there_is` fails when pytest is started with `&` from a script, because the shell then has it ignore SIGINT. In the foreground it passes.
- [x] **10.2 Criteria**: each success criterion of the design names a test or a walkthrough step that passed, listed here
  - Each result counted: `test_count.py` and `test_report.py::test_a_report_counts_each_result`. Three runs: `test_run.py::test_an_entry_with_an_action_is_run_three_times` and `test_count.py::test_an_entry_that_is_run_three_times`. The past repo: `test_past_repo.py::test_what_came_later_is_not_in_the_past_repo`.
  - The hook's own prompt: `test_same_prompt.py`; a second build: `test_build.py::test_built_twice_adds_nothing` and step 3. Day files: `test_build.py::test_only_a_day_that_is_over_and_all_in_the_set_goes`. A checkout: `test_files.py::test_a_command_refuses_a_checkout_and_makes_nothing`, for every command, and step 2. The baseline: the slice plan's notes, steps 5 to 7.
  - The hook's tests are unchanged (`git diff main` on them is empty). Not in the wheel and not imported: `tests/test_import_boundaries.py`. The old logs: `test_prune.py::test_the_old_stand_in_logs_and_a_file_beside_them_go_by_age`. The two live tests: 8.1. No private text: 10.3. The documents: 7.2 to 7.5. For 322: step 7.
- [x] **10.3 Checks**
  - [x] `uv run ruff format --check .`, `uv run ruff check .`, `uv run pyright` and `uv run python scripts/run_tests.py all` pass
  - [x] No new file is over 300 lines without a reason noted here
  - [x] `git diff main` holds nothing from the real set: no name, path or sentence from an entry
  - [x] Success: the slice design's and this file's `status` are `complete`, and all boxes above are checked
  - Over 300 lines: `test_label.py` (316), `test_run.py` (309) and `test_known_then.py` (331), each the tests of one module with their shared helpers; `show`'s tests were moved out of the first into `test_show.py`.
  - Every sentence of the set's entries and labels was searched for in `git diff main`: only phrases that anyone would write were found, and no directory of an entry.
  - Format, lint, typecheck and the whole suite passed on the content of the closing commit.
  - Close-out, 20261228: each item was compared with `git diff main...HEAD`, by the task-checker agent and by reading. Run again: format, lint and typecheck clean; `scripts/run_tests.py all` exit 0, seven groups; steps 1 to 3 of the walkthrough as written; `build` on the real set adds 0 and prints the states of 9.1; the reports of the three runs have the counts of 9.2 and 9.3; the hook's tests have no diff.
  - Not run again, and rest on the results noted when they ran: the live tests (2.9, 8.1) and the comparison with the log copy (1.1, 4.13), since 9.5 deleted the copy.

**Commit**: `docs: complete slice 321`
