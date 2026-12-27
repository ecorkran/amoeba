---
docType: slice-design
slice: what-amoeba-knows
project: amoeba
parent: user/architecture/380-slices.hub-view.md
dependencies:
- 380
- 382
- 383
- 384
interfaces: []
dateCreated: 20261217
dateUpdated: 20261226
status: complete
turns: 36
promptTokens: 2010291
cachedTokens: 1768432
cacheWriteTokens: 241835
completionTokens: 29433
durationSeconds: 273.8
costUsd: 5.400897
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 5.4008968
    completionTokens: 29433
---

# Slice Design: what-amoeba-knows

## Overview

One part of the page shows how Amoeba is set up: programs and their members, where each member is checked out, what it depends on, the standing answers, the machines, and for each checkout the rules files Amoeba reads there.

Everything but the rules files is already in the store and already has an operation. The rules files are on each machine's disk, so each machine now reports which ones it reads, with their size and when they last changed. Their text stays on the machine.

## Value

User value. The PM can check what Amoeba is working from and spot what is set up wrong: a repo he expected and does not find in the list, a member with no checkout, a rules file that is named but not there, a machine that is behind. Today a missing rules file shows only when Amoeba declines a question because of it.

## Technical Scope

Included:

- The `list` subject `rules`: `amoeba list rules`, the MCP `list` tool and the page.
- Two steps, `rules_to_read` and `machine_rules`, run by 383's `amoeba report-machine`.
- The table `machine_rules`, and when a machine's rules are due (migration `024`, D3).
- `list members` for a caller that is the owner.
- The page's part "What Amoeba knows".
- A failed `git` call's detail quotes only stderr (D4).
- The contracts: `docs/cli-contract.md`, `docs/mcp-server.md`, `docs/store-contract.md`.

Excluded:

- **Any change to the setup from the page.** The page names the command.
- **The text of a rules file**, or a link to it.
- **Plan files and the program's concept file.** They are read for answers too, but are not rules. A program's concept is shown as `list programs` gives it: its member and path.
- **Any change to `status` or to the door version.**
- **A wake command in the browser** (D6).

## Dependencies

### Prerequisites

- 380: the page, the sign-in, `PAGE_CALLS`, reads as the owner.
- 382: the list of page addresses, the header and the Machines section, which this part uses.
- 383: the machine report, its claim, and the detached `amoeba report-machine`.
- 384: `list programs` as a page call, and migration `023`.
- It is built after 384, in the plan's order. So its migration is `024`, and the door version is 383's 9.
- No new package, in Python or in the page.

### Interfaces Required

- `answering.source_reads.read_committed_sources` and `target_read.read_target`: what an answering run reads its rules with.
- `operations.member_answering.rules_choice`: a member's own rules entries, or the config's default.
- `list_registry`: the views behind `list programs`, `members`, `standing` and `machines`.

## Architecture

### Component Structure

| Part | Where | What it does |
|---|---|---|
| Schema | `store/schema/024_machine_rules.sql`, `store/migrations.py` | The table and the claim column; `EXPECTED_SCHEMA_VERSION` 24 |
| Store | `store/machine_rules.py`, `store/sql_machine_rules.py`, `store/sql_machines.py` | Put and read a machine's report; delete it with the machine |
| Table lists | `store/adoption.py` | `STORE_TABLES` and `COPY_RUNTIME_TABLES` (D5) |
| Document | `operations/rules_document.py` | The report's shape, its size limit and its parsing. Plain data, so the hub can import it |
| Gather | `operations/rules_gather.py` | Reads each checkout's rules files on the machine (D2) |
| Steps | `operations/steps/models_rules.py`, `operations/steps/rules.py` | `rules_to_read` and `machine_rules` |
| Due and claim | `operations/steps/work.py`, `store/machine_runs.py` | The report is due for the rules too; a claim covers both (D3) |
| Step lists | `operations/steps/models.py`, `operations/steps/dispatch.py`, `wire/protocol.py` | As for every step |
| Report command | `cli/report_machine_command.py` | Beside the runs: ask, read, send (D3) |
| Read | `operations/list_rules.py`, `operations/list_view.py`, `operations/served.py`, `operations/served_types.py`, `wiring_results.py` | The subject `rules` and its result, `RulesView`, in `ListOutcome`, `_LIST_VIEWS`, `ServedResult` and `OperationResult` (D1) |
| Owner | `operations/list_registry.py`, `store/wakes.py` | `members_view` with no calling machine (D6) |
| Page calls | `operations/page_calls.py` | `list` for `members`, `standing` and `rules`, and `all` for `programs`, which 384 serves without it. `machines` is there from 380 |
| Text | `cli/render/rules.py`, `cli/render/dispatch.py` | The table of `list rules` |
| Failure text | `upstream/git_read.py` | `stderr_head` holds stderr only (D4) |
| Page | `page/src/known/` | The part |

### Data Flow

**The report.** While `amoeba report-machine` reads and sends the runs, a second thread does the rules, through its own `steps_for` (D3):

1. It runs `rules_to_read`. The hub replies with each of this machine's checkouts, the rules entries of its member, and the hub's `passages_max_chars`.
2. For each checkout it reads the target branch and the rules files at that branch's newest commit, imports included.
3. It sends the paths, sizes and dates in `machine_rules`. The hub replaces the machine's row, if this claim is still the newest.

**The page.** It posts `list` for `programs`, `members`, `standing`, `machines` and `rules`, and puts them under each member by its id. The checkouts and their files are the rows of `list rules`, which are whole, so nothing is matched by checkout. It asks again every five seconds while this part is on screen, as the other parts do.

### State Management

One row for each machine, replaced by each report. How each thing shown ends:

| State | How it ends |
|---|---|
| A checkout not reported yet | Its machine's next report |
| A checkout whose rules could not be read | The next report after the cause is fixed |
| A report growing old | The machine's next report. Until then the age is shown |
| A claim on the rules | The rules arrive, or an interval passes and the next claim replaces it |
| A machine's report | The next one replaces it. `amoeba hub rm` and `amoeba hub empty` delete it |
| A checkout that was removed | Its part of the stored report is no longer shown, and the next report leaves it out |

## Technical Decisions

### D1 — The rules files are a subject of `list`
Status: decided

`list rules` gives one row for each checkout of each active member, on every machine, and one for a member that has no checkout. Each row has a `state`, worked out in the operation, so the CLI and the page say the same about what is missing. It takes `program`, as `members` does, and not `all`.

The rest of the part is `list` as it is today. The page makes five small reads instead of one, as the board already makes two. The architecture now says a part may take a few calls.

Rejected: one new operation that returns everything. It would be a second way to ask for what `list` already gives, with its own command and tool.

### D2 — The files are found by the code that reads them for an answer
Status: decided

The gather calls `read_target` and then `read_committed_sources`, with no slice, so no plan file is read. These are the calls an answering run makes, so the list cannot differ from what Amoeba reads: the same branch, the same entries and wildcards, the same imports.

Three things follow, and the page says the first:

- **The files are the committed ones**, on the branch work merges into. An edit that is not committed, or is on another branch, is not shown, because Amoeba does not read it either. Each row with files names the branch and commit.
- **"Last changed" is the date of the last commit that changed the file.**
- **When the read fails, there is no file list, only the reason**, for example `rules entry 'RULES.md' matches no file`. An answering run there declines for that same reason.

A file's size, `chars`, is the length of its whole text as read (`len(SourceFile.text)`), in characters. The list gives no total: an answering run counts a section repeated in a second file once, and adds the plan and concept files, so a sum here would not be what it compares with `passages_max_chars`.

Checkouts are read one after another. All of them share 60 seconds, one named constant. Both functions run every `cf` and `git` call through the `run` they are given, so the gather gives them one that lowers each call's timeout to what is left of the 60 seconds, and times out at once when nothing is. Neither signature changes. The checkout being read then is reported with that and the call that timed out as its reason, and those after it as not read.

### D3 — The rules go in a step of their own, beside the runs
Status: decided

The plan has the machine report itself gain the rules files. Here they go in a second step from the same command, because reading them needs an answer from the hub first: a joined machine does not load its own config, and the default entries and size limit are in the hub's. It also keeps a slow or failing `git` from holding back the runs, which close questions and fill "Needs you". Neither part waits for the other or stops it.

Each thread opens its own `steps_for`. On a joined machine that is the door. With no hub it is the local store, opened in that thread, so the two steps run in the command's own process. Two writes at once there wait for each other as any two commands' do. If a wait runs out, that part fails into the output file and the next report does it again.

**The time a report may take does not change.** The two parts run side by side. The rules take at most 146 seconds: 43 for each of the two calls, the door's limit, and 60 for the reading. That is under the 176 that 383 allows for the runs, and so under the lowest `machine_report_seconds`. 383's test of that figure works out both.

**When it is due.** `amoeba status` stores runs and not rules, so the rules need a time of their own. A machine's report is now also due when the newer of `machine_rules.reported_at` and `machines.report_claimed_at` is `machine_report_seconds` old. It is the same work item, so one command still does both, and the door version does not change.

**A late command replaces nothing newer.** The claim also sets `machines.rules_claim_id`, which only storing the rules clears. `machine_rules` takes the claim id and stores the rules only while that is still the machine's, and otherwise answers `superseded`. So the runs being stored, by this command or by `status`, does not turn the rules away.

### D4 — No rules text leaves the machine
Status: decided

The report has fields for paths, sizes, dates, a branch, a commit and a reason, and none for text. A reason could carry text in one case: a failed `git` call quotes the start of its output, which for `git show` is the file. So `GitReadResult.stderr_head` now takes stderr only, as its name says. `git` writes its errors there.

A reason can name an import that was not found, as the file writes it: one word that starts with `@` and ends in `.md`. Amoeba reads such a word as a path, and it is the only part of a file that a report can hold.

### D5 — One row for each machine, apart from its runs
Status: decided

The report is stored as the document it arrived as, as `machine_runs` stores its own. It is checked when it arrives and again when it is read. One that is too long or not of its shape is refused as `malformed_call`: nothing is stored, and the command writes the refusal to its output file. It has a table of its own because `amoeba hub empty` must drop the rules with the checkouts they describe and keep the machine's runs, and because the rules can arrive first, when there is no row of runs to add to.

Inside, each checkout is named by its id, which is never used twice. `list rules` starts from the checkouts registered now and looks each one up in its own machine's report. So nothing has to be cleaned up when a checkout is removed, and a machine cannot report on another's.

The document is limited to 512 KiB. Checkouts are added in order, and one that does not fit is sent with no files and that as its reason.

In `STORE_TABLES` it is `HUB_EMPTIED`, because it describes checkouts and they are emptied. It is also in `COPY_RUNTIME_TABLES`, beside `machine_runs`, so an adoption does not carry it over.

Rejected: two more columns on `machine_runs`. They would need the runs to be optional there, and `hub empty`, which deletes rows of whole tables, to clear part of a row.

Rejected: a table with a row for each file. Nothing asks for one file, and each report would delete and insert them all.

### D6 — `list members` for the owner has no "here"
Status: decided

Three fields of a member's row are about the calling machine: `path`, `in_context_forge` and `wake_command`. The owner calls from no machine, so for an `ActingOwner` `_member_row` gives null, false and null. With no caller set it still raises. The page does not use them: it takes the checkouts from `list rules`, which has every machine's.

`checkouts` also holds each checkout's wake command. A browser sign-in does not reach wake commands (the architecture), so for an `ActingOwner` every `checkouts[].wake_command` is null too. The page says nothing about wakes.

### D7 — The door version stays 9
Status: decided

Both steps and the subject are new calls, and no existing result changes its shape. An older hub refuses them. On a machine upgraded before its hub, the command still sends the runs, and `rules_to_read` is refused, with the refusal in the command's own output file, as any failure of it is kept (383, D6).

## Implementation Details

### API Contracts

**The steps**, with a machine's token:

| Step | Request | Reply | Writes | Config |
|---|---|---|---|---|
| `rules_to_read` | none | `passages_max_chars`, and `checkouts`: each `checkout_id`, `path`, `cf_project_id`, `entries`, `optional` | no | yes |
| `machine_rules` | `claim_id`, and `checkouts`, as below | `stored` or `superseded` | yes, no kept result | no |

Each checkout in `machine_rules` has `checkout_id`, `target`, `commit`, `files` and `problem`. `target` is null when it could not be read, and `commit` is null whenever there is a `problem`. A file has `path`, `chars` and `changed_at`. `changed_at` is `git`'s time and not the hub's, so it travels as text. An existing test keeps fields of a date or time type out of every step's request. A text that is not a time with an offset is not of the document's shape (D5). `machine_rules` is not in `WRITING_STEPS`, because a repeat is `superseded`, which is harmless.

**`amoeba list rules [--program ID] [-j]`.** The alias is `rule`. Rows are in the order of `list members`, then by when the checkout was added.

| Key | Value |
|---|---|
| `state` | Below |
| `checkout_id`, `machine`, `path` | The checkout; null for a member with none |
| `member_id`, `member_name` | Its member |
| `reported_at` | When the hub stored the report this is from; null for `no_checkout` and `not_reported` |
| `target`, `commit` | The branch and commit read; null when not known |
| `files` | Each `path`, `chars` and `changed_at`, in the order they are read |
| `problem` | Why there is no list; null otherwise |

The first row that fits gives the state:

| `state` | When | In the text, in place of the files |
|---|---|---|
| `no_checkout` | The member has no checkout | `no checkout on any machine` |
| `no_rules` | The member is set to read no rules | `reads no rules` |
| `not_reported` | The checkout is in no report, or its report has neither files nor a reason: its member read no rules then and does now | `not reported yet` |
| `unreadable` | `problem` is set | The reason |
| `listed` | There are files | — |

The text is one line for each file, with the member and machine on the first. A line under the table says that these are the committed files, and how old each machine's report is.

### Database / Storage Schema

Migration `024_machine_rules.sql` adds the column `machines.rules_claim_id`, text or null, and the table `machine_rules`: `machine_id` (primary key, references `machines`), `owner_id` with the trigger every table has, `reported_at` on the hub's clock, and `document`. The hub takes its usual backup first.

### UI Specifications

```
┌───────────────────────────────────────────────────────────────┐
│ Agents   Needs you 2   Activity   What Amoeba knows   3s ago ●│
├───────────────────────────────────────────────────────────────┤
│ trading          concept: trading-engine, docs/concept.md     │
│  trading-engine                                               │
│    depends on  trading-data (from_source)                     │
│    desktop     ~/repos/engine                                 │
│      main at 4f0c21e, as reported 2m ago                      │
│      CLAUDE.md          23,378 characters   changed 12 Dec    │
│      rules/python.md     6,120 characters   changed 2 Nov     │
│    laptop ▲ behind   ~/repos/engine                           │
│      ▲ Not reported yet                                       │
│  trading-data                                                 │
│    ▲ No checkout on any machine                               │
├───────────────────────────────────────────────────────────────┤
│ Standing answers                                              │
│  3  everything   12 Dec   When another session tells you ...  │
│ Machines ...                                                  │
└───────────────────────────────────────────────────────────────┘
```

This shows what is on the page, not how it looks.

- The address `/view/#/known` is added to 382's list, and the header links to it.
- A member in two programs is shown under both. Under each are only its dependencies in that program, because a dependency belongs to one.
- Programs with no members are shown too: the page asks with `all`.
- Standing answers are the active ones, whole. The Machines section is the board's, used again.
- Files fold under their checkout, with their number on the closed line. A reason is never folded away.
- The marks come from `state` in `list rules`, and from `behind` in `list machines`. The page only words them.
- Every mark is a word beside a sign, not a color alone. All text from the store is shown as text. On a phone's width a row stacks.

Beside `no_checkout`, and when nothing is registered at all, the page names `amoeba add`. Beside `not_reported` it says that a machine reports while a session or an `amoeba` command runs on it. Beside `unreadable` it says that Amoeba declines questions there until that is fixed.

The fixture set `full` gains a row of every `state` and a machine that is behind.

## Integration Points

### Provides to Other Slices

- Nothing a planned slice needs.

### Consumes from Other Slices

- 383's `amoeba report-machine` and its claim. `claim_report`, which `claim_work` calls, also sets `rules_claim_id` where it sets `report_claim_id` and `report_claimed_at`, and `work_waiting` finds the report due for one more reason (D3). If the command never runs on a machine, the checkouts there stay "Not reported yet".
- 380's owner as a caller. `list members` is one more read that asks who is calling.

## Success Criteria

### Functional Requirements

- Two programs that share a member, with checkouts on two machines, show correctly on the page: the shared member under both, each checkout under its machine, and each dependency under its own program.
- A standing answer given or withdrawn in the CLI shows at the next read.
- A checkout's files are exactly the rules files an answering run reads there, imports and wildcards included, with the machine, branch, commit and age shown. A test compares the two on one fixture repo, with the run's plan and concept files left out.
- A member with no checkout, a checkout whose named rules file is missing, and a machine that is behind are each marked with a word.
- `amoeba list rules -j` gives the document the page gets, and its text has a line for every `state`.
- With `amoeba status` run more often than `machine_report_seconds`, a machine's rules are still read again once an interval.

### Technical Requirements

- No rules text leaves the machine. A test puts a marker string in a rules file, in an imported one and in one whose read fails after printing part of it. It finds the marker in no step request, in no row of the store and in no file the command wrote. A line that names a missing import leaves only the import's own word.
- The page's reads write nothing: they run on 380's read-only connection.
- Migrating a store at schema 23 changes no row.
- 383's load case, with two more pages open on this part, each making its five reads as often as a page does (a page reads only the part on screen; more overran CI's machines, #59) and two machines' rules reports stored at the 512 KiB limit, keeps every tick under 2.0 seconds and every gap under 4.0 (`MAX_TICK_SECONDS` and `MAX_GAP_SECONDS`).
- `DOOR_VERSION` stays 9, and the documents of `list`'s other subjects do not change for a machine.
- The tests that pin what this slice adds to are updated with it:
  - `tests/wire/test_protocol.py`: the number of steps.
  - `tests/store/test_store_tables.py`, `tests/test_contract_docs.py`, `tests/store/test_schema.py`, `tests/store/test_schema_holds_no_mirrored_state.py` and `tests/store/seed_all.py`: the table and the column. In `COLUMN_REASONS` and the store contract, the columns of `machine_rules` are `presence`, as `machine_runs`' are, and `machines.rules_claim_id` is `ownership`.
  - `tests/laptop_home.py`, `tests/hub/test_adopt.py` and `tests/hub/test_adoption_load.py`: the tables an adoption leaves behind.
  - `tests/operations/test_list_view.py`: the subject and its alias.
  - 380's walk of everything a sign-in is refused: `list` for `members`, `standing` and `rules`, and for `programs` with `all`, is now reached.
  - `tests/load/test_door_steps_load.py`: it requires a timing for every step, so it times both new ones.
  - `tests/operations/work_support.py` and `tests/hub/test_session_calls.py`: 383's rigs store a fresh report so that none is due, and now store fresh rules too.
  - 383's tests of `amoeba report-machine`: the two calls beside the runs, and the time they may take.
- Format, lint, typecheck and tests pass for Python and for the page.

### Verification Walkthrough

Run on 2026-12-26 on macOS with the build of this branch. It uses a throwaway home on one computer, never the live hub, and makes no model call. A short Playwright script read the page in Chromium, with `amoeba view --no-open` in place of `amo view`; a person can use the browser that `amo view` opens. Commits, ages and dates differ on each run.

1. **Every case, on fixtures.**

   ```bash
   cd page && pnpm install && pnpm dev:fixtures
   ```

   Open the address it prints (`http://localhost:5173/view/`) and press "What Amoeba knows". Observed, in this order:

   - `archive`: "no concept", "No members."
   - `manta`: `amoeba` on `desktop` with "3 rules files", and on `laptop`, marked "behind", with "1 rules file"; `atlas`, "No checkout on any machine"; `squadron`, "depends on atlas (from_source)", "Reads no rules".
   - `trading`: `core` on `desktop`, "Cannot be read" and `rules entry 'RULES.md' matches no file`, and on `laptop`, "Not reported yet"; `squadron` again, here "depends on core (from_source)".
   - Three standing answers, whole, and the machines `desktop`, `laptop` ("behind") and `tablet` ("no calls yet").

   Press "3 rules files": `CLAUDE.md`, `rules/python.md` and `rules/testing.md`, each with its size and date. At 390 pixels wide nothing scrolls sideways. Stop the server with Ctrl-C.

2. **Two repos.** From the repo root, with the development server stopped:

   ```bash
   (cd page && pnpm build)
   export REPO=$PWD AMOEBA_HOME=$(mktemp -d) FIXTURE=$(mktemp -d)
   amo() { "$REPO/.venv/bin/amoeba" "$@"; }
   amo init
   for name in known-lib known-app; do
     mkdir "$FIXTURE/$name" && cd "$FIXTURE/$name" && git init -q -b main
     cf init --lite --name $name
   done
   cd "$FIXTURE/known-lib" && mkdir rules
   printf '# Rules\n\nKeep it small.\n\n@rules/style.md\n' > CLAUDE.md
   printf '# Style\n\nShort names.\n' > rules/style.md
   git add -A && git commit -qm "chore: start"
   cd "$FIXTURE/known-app" && git add -A && git commit -q --allow-empty -m "chore: start"
   amo add --program two --rules RULES.md
   (cd "$FIXTURE/known-lib" && amo add --program one)
   amo add --program one --depends-on known-lib
   amo standing --text "Prefer the smaller change" --member known-app
   amo view
   ```

   With `AMOEBA_HOME` set, `amo init` writes its hooks to `$AMOEBA_HOME/claude-settings.json`; `~/.claude/settings.json` was the same before and after.

   Press "What Amoeba knows". `known-app` is under both programs, and "depends on known-lib (from_source)" is under `one` only. The first `amo add` claimed the first report, so at the first look `known-app` was already read and `known-lib`, registered after it, said "Not reported yet". 186 seconds later, with nothing pressed, `known-lib` had been reported:

   - `known-lib`: `main at 23950d0`, "2 rules files": `CLAUDE.md` (41 characters) and `rules/style.md` (22 characters).
   - `known-app`: "Cannot be read", `rules entry 'RULES.md' matches no file`.

   The order of two members follows their ids, so either may be first.

3. **Fix what is wrong.** In a second terminal with the same variables and function:

   ```bash
   cd "$FIXTURE/known-app" && echo "# Rules" > RULES.md
   ```

   The page does not change, because the file is not committed (observed for 11 seconds, two reads). Then:

   ```bash
   git add -A && git commit -qm "docs: add rules"
   ```

   At the next report, 174 seconds later, `known-app` showed `main at ead5791`, "1 rules file", `RULES.md` (8 characters), under both programs.

4. **The same from the terminal.**

   ```bash
   amo list rules
   ```

   ```text
   Rules files: every program
     Member     Machine  Branch  Commit   Characters  Changed           File
     ─────────  ───────  ──────  ───────  ──────────  ────────────────  ──────────────
     known-app  local    main    ead5791  8           2026-12-27 06:07  RULES.md
     known-lib  local    main    23950d0  41          2026-12-27 06:03  CLAUDE.md
                                          22          2026-12-27 06:03  rules/style.md
     These are the committed files on the branch work merges into.
     local: reported <1m ago
     The path of each checkout: amoeba list rules -j
   ```

   The times are UTC, as in every other list. `amo list rules --program two` has the title `Rules files: program two` and `known-app`'s line only.

   ```bash
   amo withdraw 1 --reason "test"     # withdrawn: standing answer #1
   ```

   The standing answer left the page 4 seconds later.

5. **No text is stored.**

   ```bash
   grep -rl "Keep it small" "$AMOEBA_HOME"   # prints nothing, exit 1
   ```

   The files in `$AMOEBA_HOME/logs/report-machine/` were empty: no report failed.

6. **Two machines.**

   ```bash
   cd "$REPO" && uv run pytest tests/browser -k known
   ```

   `6 passed, 33 deselected`: five of them are `test_known_page.py`. On the two-machine fixture they check the shared member, a checkout on each machine, a member with none, a machine that is behind, a standing answer that shows and leaves, and a phone's width in Chromium and WebKit.

7. **Clean up.** Press Ctrl-C in the first terminal, then there:

   ```bash
   cf project rm known-lib --yes && cf project rm known-app --yes
   cd "$REPO" && rm -r "$AMOEBA_HOME" "$FIXTURE"
   ```

   `Project 'known-lib' removed.` and `Project 'known-app' removed.` After it `cf project list` has neither, and `ps` shows no process of the walkthrough.

### Test Cases

- A rules file that imports a second, which imports a third: all three are listed, in the order they are read.
- An edit that is not committed, or is on another branch: the file's size and date do not change.
- A file that an entry names and another file imports: listed once.
- An entry with a wildcard: each file it matches is listed.
- A rules file the member names imports a file that is not there: the reason names the import and the file it is in.
- The rules are longer than the hub's `passages_max_chars`: the reason an answering run gives, with the limit.
- Neither default file is in the repo: the reason names the entries tried.
- A member set to read no rules: `no_rules`, before its first report too. Given rules later: `not_reported` until the next report.
- A checkout whose directory is gone: its reason, and the other checkouts are listed.
- A repo with no commit, or without its target branch: its reason.
- A checkout whose integration branch is `dev/erik`: the files at that branch, and its name.
- `cf` or `git` hangs: the reading ends at 60 seconds, the one being read names the call that timed out, those after it say they were not read, and the report is still sent.
- A member's rules are changed in the CLI: `list members` has the new entries at once, and the files follow with the next report.
- `default_rules_paths` is changed on the hub: the next report of each machine follows it.
- The report's runs are `superseded`, or `sq` fails: the rules are still sent.
- A command whose claim was replaced sends its rules last: `superseded`, and the newer rules stay.
- `status` stores the runs while the command reads the rules: the rules are stored.
- The hub does not answer while the rules are sent: the last report stays, the failure is in the output file, and a report is due again one interval after the claim.
- A rules document over 512 KiB, or with a `changed_at` that has no offset: `malformed_call`, the last report stays, and the refusal is in the output file.
- A hub that does not know `rules_to_read`: the runs are stored, and the refusal is in the command's output file.
- `AGENTS.md` repeats `CLAUDE.md`: both are listed, each with the `chars` of its whole text.
- A checkout is added after the report: "Not reported yet". One is removed: its row goes at once.
- A machine reports an id that is not its own checkout: that row never shows it.
- A stored report that cannot be read: each checkout on that machine has that as its reason, and the other machines' show.
- A removed member: none of its checkouts are listed, and they are not in `rules_to_read`.
- `list rules` with `all`: `malformed`, and `--all` a usage error, exit 2. An unknown program: `unknown_program`.
- `list members` from the page, for a member with a wake command on two machines: `wake_command` is null on the member and in every entry of `checkouts`, and the reply holds neither command. From a machine: as before.
- A machine with no checkouts: an empty report is stored.
- `amoeba hub rm` on a machine: its checkouts and its report are gone.
- A path or a standing answer that holds markup: shown as text.

## Implementation Notes

### Development Approach

Suggested order, each step leaving everything working:

1. `stderr_head`, migration `024`, the store functions and the table lists.
2. The document and the gather, tested against `read_committed_sources` on one fixture repo.
3. The two steps, then the due time, the claim and the command sending the rules beside the runs, with the test that no text leaves.
4. `list rules` and its text, then `list members` for the owner.
5. The page on fixture data, then the page calls.
6. The browser test, the load case and the documents.

Step 5's page needs only the shapes in this document, so it can be built beside 1 to 4.

### Operator walkthrough

Stepped through as the PM.

| Moment | What happens | Way on |
|---|---|---|
| Upgrade | Hub first; its start adds the table. No config key and no hook changes | A machine upgraded first reports its runs but no rules, until the hub is upgraded |
| First open | Checkouts say "Not reported yet" until each machine's next report | Nothing to do: a session or any `amoeba` command there brings it |
| A repo is missing | It is not listed anywhere: a member is always in a program, and Amoeba does not know of any other repo | `amoeba add` in it |
| A member has no checkout | It is marked | `amoeba add` in the repo on that machine, or `amoeba rm` if the member is not wanted |
| A rules file is not found | The reason names the entry | Commit the file, or change the entry with `amoeba add --rules`; the next report clears it |
| He edited a rules file and the page shows the old date | The page names the branch and commit it read | Commit and merge the edit |
| He wants to take back a standing answer | It is listed with its number | `amoeba withdraw <number> --reason <why>` |
| Checkouts say they were not read in time | The one before them names the call that timed out, at every report until it is fixed | Fix that checkout, or take it out with `amoeba rm --checkout <path>` there |
| A machine is off | Its checkouts stay as last reported, with a growing age | `amoeba hub rm` if it is gone for good |
| The rules of one machine stop being reported | Their age grows | The command's output is in `<logs>/report-machine/` there |
| Going back a version | The older release refuses the migrated store | `docs/hub-setup.md`, "Go back a version", or `scripts/update_live.py restore` with no hub |

No dead end found.
