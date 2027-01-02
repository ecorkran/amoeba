---
docType: changelog
scope: project-wide
---

# Changelog

All notable changes to Amoeba will be documented in this file. Entries should be
concise, ideally 1-2 lines. Current changes not yet pushed and tagged will
accumulate in [Unreleased].

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- The hub answers sooner when many sessions call it at once: a call opens the store before it waits its turn, so the others no longer wait for that too.

## [0.11.0] - 2027-01-02

### Added

- Tell a session once to carry on with an initiative ("carry on with 320, each slice end to end, stop before 324") and it goes through the plan. At the end of each turn Amoeba reads the plan and gives it the next step: a slice's design, its tasks, or its build with the merge. It ends where you said, or when the plan is done.
- What an agent records of your instruction is checked against your own words by a separate model before it holds: the initiative, the order, how far it goes and each stop. If you named no order, you are asked once.
- It stops with one question in "Needs you" where you said to stop, or where a step failed or did not move the plan. Only your answer, or the cause being over, lets it go on. A "wait" you write in the session holds it too.
- Such an instruction lets the judge start and merge the current step, and nothing else. A release still comes to you.
- `amoeba carry-on`, `amoeba carry-stop` and `amoeba list mandates`, and the MCP tools `carry_on` and `carry_stop`.
- "Carrying on" on the page shows each initiative under way, its step and where it stops, with "Stop…". A live session's page has a form to tell it to carry on.

### Changed

- The door version is 15: upgrade the hub first, then each machine at once, and restart open agent sessions. No config key and no hook changes. Migration 031 adds the tables of these instructions and their steps, rebuilds the table of cases with one more column, and keeps every row.
- `stand_in_decides: false` stops the steps too, on every machine.

## [0.10.0] - 2026-12-31

### Added

- Each question an agent ends its turn on is recorded as a case on the hub, from every machine: what was asked, what Amoeba decided or why it left it to you, the standing answer or words of yours it rested on, the model, its cost and its time. Your next message in that session closes a case that waits for you, and so does `case_open_days`.
- `amoeba decisions` (and the MCP tool) lists the cases Amoeba decided after your own answers, and one `mark-read` command clears both. The page shows them in "While you were away".
- `amoeba activity --kind case` and the page's "Activity" list every case, with those left to you, and `amoeba activity case:12` shows one in full. An agent that is sent back is given its case's number.
- The judge that decides at the end of an agent's turn can look things up before it answers: files, git, GitHub, PyPI and npm, Context Forge, Squadron and Amoeba's own record. It can change nothing and reads no ignored file. What it looked at is on the case, and `amoeba activity case:12` shows it.
- An agent that asks about something already done, such as a release that is out, is told so, with the look-up that shows it.
- Two more config keys, read on the hub: `judge_runtime` (`claude_code` is the only one) and `judge_max_cost_usd`, the most one judgement may cost. There was no cost limit before. A judgement that reaches it is stopped, and the question is yours.
- Amoeba decides what an agent asks at the end of its turn inside work you asked for, on its own engineering judgment where your rules and words say nothing, and says so. A question that stays yours comes with what it recommends.
- A second model reads each decision before the agent gets it, and code confirms what it found. A decision that starts work, pushes, merges, releases, spends, deletes or sends something is delivered only with words of yours that allow it: a standing answer, something you said in that session (good for one use), or for some actions a rule committed on the main branch. Without them it comes to you as a recommendation. Destroying data and what is yours alone always do, and a "wait" of yours holds everything.
- The config key `judge_check_model`, read on the hub: the model of that check, `opus` unless you set another.
- "Needs you" lists each question an agent left to you, as a question, with what Amoeba recommends and why it is yours, in three parts: "You decide", "Ready to release" and "Only you can do". An offer an agent makes in passing is not listed as a question: only its session is, last, while it waits.
- Answer such a question on the page in one press ("Do this") or in your own words, or dismiss it. The session that asked is told. `amoeba answer case:12` (`--text` or `--recommended`) and `amoeba dismiss case:12` do it in a terminal, and the MCP tools `answer` and `dismiss` take a case too.
- An answer on the page counts as your word and can allow what it says once, such as a release. One to a question about destroying data holds for that session's next case only. An answer from a terminal or a tool reaches the session and allows no guarded action. What you write on a session's page can stop one, and closes that session's questions.
- A session is told once when its question was answered from elsewhere, or closed by age with no answer.
- "Needs you" ends with what became of the questions of the last 24 hours: how many reached you, were answered as recommended, and were settled without you. The page shows seven days.
- Five config keys, read on the hub: `judge_model`, `judge_turn_seconds`, `stand_in_decides` (false stops the deciding on every machine), `case_open_days` and `case_keep_days`.

### Changed

- `amoeba list` shows every member wherever it is run, with the repo you are in marked `(here)` and its programs first. It used to show only that repo's programs. `--program` narrows it.
- The door version is 14: upgrade the hub first (`amoeba hub init` adds the keys), then each machine at once, with `amoeba init`, and restart open agent sessions. Migration 027 adds the table of cases and a second read marker, 028 what the judge looked up, 029 what each decision ordered and what allowed it, and 030 how a case was answered and what Amoeba tells a session. All keep every row.
- "Needs you" is in the order of its parts, and within each what holds up more comes first, then the oldest. A session whose question is listed is no longer listed beside it.
- The turn-end stand-in decides nothing when the hub cannot be reached, and says so in the session. It used to decide without your standing answers.
- The turn-end stand-in writes no day log any more. The files already under `logs/stand-in/` are pruned by age, as other logs are.

## [0.9.0] - 2026-12-27

### Added

- "Activity" on the page: what happened in every repo and on every machine in one list, newest first. Messages, questions, answers, standing answers, releases, wakes, session reports and your own words, narrowed by program, member, machine or kind. Each line opens its record in full.
- The answers recorded since you last marked them read stand above that list, and "Mark N read" moves the marker `amoeba decisions` starts from.
- `amoeba activity`, also the MCP tool `activity`: the same list and records in a terminal.
- "What Amoeba knows" on the page: every program with its members, what each depends on, and its checkouts on every machine, with the rules files Amoeba reads there, the branch and commit, and when the machine reported them. The standing answers and the machines stand below.
- A member with no checkout, a rules file that cannot be found and a machine that is behind are each marked, with the reason.
- `amoeba list rules`: the same rules files in a terminal. Each machine reports them beside its runs, by name, size and date, never their text.
- Write to one agent from its session's page and read its answer there. Only that session is told and has the message in its `inbox`, and it answers with `reply`, action `answer`. The words are on record with a `said` number and the source `page`. No command and no tool writes to a session this way.
- A message whose session ended before it answered is under "Needs you", with its text, until you send it to another session of that repo or drop it. Nothing is sent again by itself. An open message can be cancelled, and expires after `request_open_ttl_hours`.
- `amoeba activity --kind message` lists these messages too, with how each ended, and `amoeba session` prints them.

### Changed

- The door version is 10: upgrade the hub first, then each machine, and restart open agent sessions. No config key and no hook changes. Migration 025 rebuilds the tables of messages and recorded words, adds a column to deliveries, and keeps every row. An open message to a session that was not restarted comes to "Needs you".
- Migration 024 adds a table and a column for the rules reports and changes no record. Upgrade the hub first: an older hub refuses a newer machine's rules report and still takes its runs.
- Migration 023 adds indexes to the store and changes no record. Upgrade the hub first: an older hub does not serve `activity`.
- The turn-end stand-in treats a standing answer as your word ahead of time: it can start the push, cleanup or next slice that answer covers, once its conditions are met. A release, a hold and anything the answer does not cover still come to you.

### Fixed

- Every call to the hub got slower with each answer it had ever stored. With 20,000 answers and 50 sessions the slowest check-in took 0.44 s, and now takes 0.07 s. Migration 026 adds the index for it and changes no record.
- The turn-end stand-in uses a standing answer given for one program or member only there. It used every one in every repo.
- The reason for a failed `git` read quotes only what `git` wrote as its error, never the part of a file it had already printed.

## [0.8.0] - 2026-12-25

### Added

- "Needs you" on the page: everything that waits on you, on every machine, in one list. Questions, waiting sessions, answers a run did not take, and paused runs with the text of their `BLOCKED:` line, each with the command that clears it and the machine to run it on.
- Answer or dismiss a question on the page, there or on its session's page. The answer reaches the run at its machine's next call, and `amoeba decisions` shows its door as `page`.
- `amoeba needs-you`, also the MCP tool `needs_you`: the same list in a terminal.
- Each machine reports its Squadron runs by itself every `machine_report_seconds` (new config key, 180 in the starter), so a pause the hook missed is listed with nobody running `amoeba status`. A report also closes the questions whose run has moved on.

### Changed

- The door version is 9: upgrade the hub first (`amoeba hub init` adds the key), then each machine, and restart open agent sessions. With no hub, `amoeba init` adds it. Migration 022 lets an answer come from the page and adds the report's columns to `machines`.
- `amoeba status` shows the same entries under **Needs you**, in place of its three sections of waiting questions, paused runs and unplaced runs.
- `amoeba view` on a machine with no hub hands answers back and reports the runs while it serves.

## [0.7.0] - 2026-12-25

### Added

- The page opens on a board: a card for each live session, by program or by state, those waiting on you first. A card on another version than the hub's says which side to upgrade.
- Each session has its own page and address: its reports, your words from it with their `said` numbers, and the questions and runs of its checkout. It stays readable after the session ends.
- `amoeba session <id>`, also the MCP tool `session`: the same page in a terminal. The first eight characters of a running session's id are enough.

### Changed

- `amoeba list sessions` shows each session's short id and lists the sessions in the board's order.
- The Claude Code hooks name the conversation in each report, which ties your words to the session. An older hub refuses those reports, so upgrade the hub first. The door version stays 8. Migration 021 adds `session_reports.conversation_id`.

## [0.6.0] - 2026-12-24

### Added

- Each live session shows what it is doing: `working`, `waiting on you`, `idle`, `silent` or `no report`, with one line and its age, in `amoeba status`, `amoeba list sessions` and on the browser page.
- MCP tool `report_state`: an agent on any client says it is working or waiting on you, with one line.
- In Claude Code the hooks report without the agent's help, at each turn's start and end, around a question dialog and at a permission prompt. Run `amoeba init` on each machine to install them. A hook never waits for the hub, and `amoeba status` warns when reports failed.
- `session_silent_seconds` config key: how old a `working` report may be before the session shows as silent. `amoeba hub init` adds it to a hub's config, `amoeba init` to a single machine's.

### Changed

- The door version is 8: upgrade the hub first, then each machine, and restart open agent sessions. Migration 020 adds the `session_reports` table and `sessions.client_process`.
- Before going back to 0.5.4 or older, run `amoeba init --remove-hooks` on each machine: an older `amoeba` does not know the new hook, and Claude Code then blocks every prompt.

## [0.5.4] - 2026-12-24

### Fixed

- The turn-end stand-in also judges endings that say "needs you" or "I haven't run/resumed/started/committed" something, so a paused run or a skipped review stated as fact is no longer left to you. It no longer sends an agent back only because its report does not mention a thing.
- The turn-end stand-in settles later questions in the same turn too, up to five. It stops when the agent has done no work since its last decision, so an agent that declines one is not asked again.
- The turn-end stand-in no longer reads a side question as ending the work the user asked for: named work stands until it is finished or they stop it. A set-up step that work calls for, such as a scratch branch and draft pull request, is part of it.

## [0.5.2] - 2026-12-22

### Added

- `amoeba view` signs a browser in to a page of your machines and their live sessions. Joined, it prints a one-time link and the hub's certificate fingerprint and opens the page the hub serves at `/view/`; with no hub it serves the same page on `127.0.0.1` until Ctrl-C. `amoeba view --sign-out-all` ends every sign-in.
- `view_sign_in_hours` config key: how long a browser stays signed in. `amoeba hub init` adds it to a hub's config, `amoeba init` to a single machine's.
- `amoeba list sessions`: every live session, with its member, programs and machine, as the page reads it.
- The page is a React app in `page/`, built into the package (`pnpm --dir page build`); a wheel or source archive built without it fails and says so.
- Browser tests in `tests/browser` (Playwright, Chromium and WebKit), run by the CI `page` job; the load case now includes ten pages reading.

### Changed

- Migration 019 adds the `view_codes` and `view_sign_ins` tables; they hold SHA-256 hashes only. The door version stays 7.

## [0.4.0] - 2026-12-14

### Added

- The user's words on record: each message the user types in a Claude Code session, and each question-dialog answer, is stored as a numbered record. `amoeba init` installs the two hooks that do it, and `amoeba status` warns when a record failed.
- `amoeba said <number>` shows a record and `amoeba said` lists recent ones, also as the MCP tool `said`.
- `send --said <number>` attaches a record to a request or note, and `inbox` shows the user's words with it.
- When the stand-in's decision rests on your words, its message quotes the record, with its number and the command that shows it.
- `said_keep_days` config key: how long a record is kept. `amoeba hub init` adds it to a hub's config, `amoeba init` to a single machine's.
- A member can be in several programs: `add --program ID` joins a registered member to one more, and `rm NAME --program ID` takes it out of one. With no `--program`, `rm NAME` still removes it whole.

### Changed

- In `-j` output, the fields that gave a member's one program are now `programs`, a list (`here`, member rows, `working_directory`, `decisions` records, settled and closed-now entries). `changes` and `depends_on` give one entry per provider with `programs`, and dependency rows gain `program`.
- A note to a program is sent only by a member of it; from outside it is refused `sender_not_in_program`.
- Upgrade the hub before its clients: the door version changed (7). The store migrates to schema 18; a hub backs itself up first.

### Removed

- The move of state out of `~/.config/amoeba` that releases up to 0.3.8 made on first use. A machine that still has only that store is told to install 0.3.8, run `amoeba list` once, then upgrade; nothing is moved or deleted.

## [0.3.8] - 2026-12-12

### Changed

- When the stand-in's decision rests on one of your standing answers, its message quotes that answer in full, with its number, its date and the command that shows it (`amoeba list standing`), so an agent can check it.

## [0.3.7] - 2026-12-11

### Changed

- On the hub host, `amoeba hub list`, `invite`, `rm`, `backup` and `empty` run in the hub's container by themselves and print the `docker exec` line they ran.
- Hub refusals on a client or a non-hub machine are split into lines, with the docker command on its own line.

## [0.3.6] - 2026-12-10

### Added

- `amoeba list machines` shows, from any machine, who is on the hub: each machine's version and last call, and which one you are on.

### Changed

- **Breaking:** `amoeba hub machines` is now `amoeba hub list`, and `amoeba hub rm-machine` is now `amoeba hub rm`.
- Upgrade instructions and messages say `uv tool install --upgrade amoeba-ai`.
- The hub logs each accepted join.

### Fixed

- An `amoeba hub` admin command run on a joined machine says to run it on the hub host, not to `amoeba leave`.
- `amoeba join` refusing because of a local store says your code was not used.

## [0.3.5] - 2026-12-10

### Added

- `amoeba hub init` writes a hub directory (`~/amoeba-hub`): its two config files and the Docker files, with an image built from the release on PyPI, so a hub needs no checkout. Run again, it keeps your configs, adds the keys a release adds and takes over a hub the old set-up script made.
- On a machine joined to a hub, `amoeba --version` prints a second line with the version the hub runs.

### Changed

- `docs/hub-setup.md` is rewritten around `amoeba hub init`, with updating, going back a version, restoring, moving the hub and taking over an older one.
- The live update on a joined machine no longer touches a local store or config, and says when the hub needs updating.

### Fixed

- `amoeba init` on a machine joined to a hub writes and checks no local `config.yaml`.
- A hub missing a config file says to run `amoeba hub init`, instead of naming a document the image no longer holds.

### Removed

- The hub set-up script, the checkout's Dockerfile and the compose example. A hub they set up is taken over as `docs/hub-setup.md` says.

## [0.3.4] - 2026-12-09

### Fixed

- A paused run's question is answered from the agent's whole reply, so options listed before its last lines are no longer cut off. Before, only the last 400 characters reached the answer. Needs Squadron 0.25.5 or later; with an older Squadron the last 400 characters are used as before (#49).

## [0.3.3] - 2026-12-08

### Fixed

- A command on a machine with no config prints one plain line, `error: no config at <path>; run \`amoeba init\` to create one`, with no exception name. A command that needs no config (`decisions`) no longer prints a second line about the missing file (#41).
- A paused run's question is answered when the project's rules give that kind of decision to the agent itself (a rule that says to decide and continue): the answer tells the agent the decision is its own and to take the option it recommended. Before, the answer step declined unless the rules said which option was right. A change of scope, or anything else the rules keep for you, is not handed over (#49).

## [0.3.2] - 2026-12-07

### Fixed

- `scripts/update_live.py` updates a machine joined to a hub: it reads the machine back under the name it joined as, and leaves the closed local store alone.
- `amoeba init` works on a machine joined to a hub. It stopped at the closed local store with `LocalStoreClosedError` and never reached the hooks, so an update on a joined machine left the old hooks in `~/.claude/settings.json`.

## [0.3.1] - 2026-12-07

### Fixed

- **The stand-in rules on what you named, finished.** A named piece of work includes its review, the fixes and the commit, so a review of what a session just wrote is no longer refused as new work. A pipeline you ran or said to run goes to its end with no stop in the middle. A short reply ("yes", "go ahead") covers only what it answered, and a remark is never read as a request for a whole feature or the next phase. Its instructions are now a text file shipped in the package (`operations/stand_in_instructions.md`), and it tells the session to name the pipeline and run id in its report.
- **The start gate is removed.** When the stand-in tells a session to carry on, the session carries on: nothing refuses `sq run`, `sq review` or `cf build` afterwards. Before, the gate refused the very command the stand-in had just told the session to run. `amoeba-start-gate` is no longer installed, and `amoeba init` takes its hook out of `~/.claude/settings.json`.

## [0.3.0] - 2026-12-02

### Added

- Slice 264: `amoeba adopt <line>` hands a laptop's local store to an empty hub and joins it; the store stays closed with a mark, and `amoeba leave` goes back to it. `amoeba hub empty [--yes]` deletes the hub's records after a backup. Hub schema 15 (`adoption` table, `closed_mark.reason`); the hub refuses a non-empty hub as `hub_not_empty`, another schema as `schema_differs` and a damaged upload as `copy_damaged`.

- Slice 270: join by code. `amoeba hub invite <machine>` prints the hub's address and a one-time code (8 characters, good for one join, 5 wrong tries and `invite_minutes`); `amoeba join <address> --id <machine> [--code C]` and `amoeba adopt <address> --id <machine> [--code C]` take it, or ask for it at a `code: ` prompt. The code is proved with a stretched key and never sent; the token is made at the join. `amoeba hub machines` shows a waiting code (`code: until`, `code_expires_at`). Store schema 16 (three `machines` columns); the hub has a `POST /join` route and refuses every bad code as `join_refused`.

### Changed

- **Breaking:** `invite_minutes` is a required key in `hub.yaml` (the example ships 10); a hub without it does not start. The join line (`<address>,<fingerprint>,<token>`) and `invite`'s `join_line` JSON key are gone, and a failure after the code was accepted says to run `amoeba hub invite` for a new one. A hub older than this release cannot be joined by code.
- `amoeba leave` deletes a left-over adoption copy and says the machine is back on its own store as it was handed over. The stand-in hook reads standing answers through `list standing`, so a joined machine reads the hub's.

## [0.2.17] - 2026-12-01

### Fixed

- The start gate no longer refuses a resume. `sq run --resume` is free whatever comes with it (`--instructions`, `--decision`, `--item`, `--flagged`, `--from`, `--replay`); before, those flags made it a start, so the gate refused the resume the stand-in had just settled.

## [0.2.16] - 2026-12-01

### Added

- `scripts/hub_setup.py` and `docs/hub-setup.md`: one command builds and starts a hub in Docker and prints join lines.
- Slice 269: `amoeba status --all` lists each unplaced run and the other runs, as `list --all` used to.

### Changed

- `status`, `list` and the `list` subjects print aligned tables like `cf list slices`, and section titles say what they cover. The **Behind the hub** section is now a Version column and one line with the upgrade command.
- Bare `amoeba list` is the members view: the Here line and the members in scope, with `--all` adding settled questions. Requests, sessions, runs and waking are in `status`, and bare `list` no longer runs the sweeps or reports this machine's runs.
- Door version 5: upgrade the hub and joined machines together. A refused call now names the side to upgrade; before, a client newer than its hub was told to upgrade itself.
- `status` runs its `cf` and `sq` calls at the same time, so it takes about as long as the listing plus one lookup.
- Every command's `--help` follows `cf --help`'s layout, and the internal commands (`wake-run`, `resume-run`, `stand-in`) are left out of the command list.

## [0.2.14] - 2026-11-30

### Fixed
- `amoeba init` now adds Amoeba's Claude Code hooks (the stand-in and the start gate) to `~/.claude/settings.json`, keeping every other hook. It replaces an older Amoeba entry and never duplicates one. Updating the live install runs it, so a release that adds a hook turns it on. `amoeba init --remove-hooks` takes them out, and `amoeba status` warns when a hook is missing or out of date.

## [0.2.12] - 2026-11-30

### Added
- `status` and `list` open with a **Here** line saying what the directory is: a member and its program, a project in no program (with `amoeba add` to register it), or no Context Forge project. The result gains `here`; door version 4, so joined machines and the hub upgrade together.
- Slice 268: the start gate, `amoeba-start-gate`. While a turn is continuing on the stand-in's answer, this `Bash` hook refuses `sq run`, `sq review` and `cf build` until the user types again. Add it by hand to `~/.claude/settings.json`; see `docs/cli-contract.md`.

### Changed

- The stand-in never answers "should I start this?": starting work takes the user's own words. Its texts say "the user" instead of "the PM" and "he".

## [0.2.11] - 2026-11-29

### Fixed

- The stand-in is shown what the agent said just before the PM's last message, so a "yes" or "go ahead" approves what was asked and nothing else. Before, it saw only his words and the agent's closing message, and could send the agent's own plan back as his order.
- The stand-in speaks as itself. Its text now opens "Amoeba's stand-in (its own judgement, not a message from the PM)", names what settles the question, and tells the agent to leave undone anything the PM did not ask for. Before, it wrote its orders as the PM.

### Removed

- The answer-first hook: the `amoeba answer-first` command, the `amoeba-answer-first` script and `docs/answer-first.md`. It looped with the stand-in and was already uninstalled.

## [0.2.10] - 2026-11-27

### Added

- Slice 263: sessions across machines. `amoeba-mcp` starts on a joined machine and keeps one tick (a `session_tick` call to the hub) in place of the two local loops, so push and presence work from any machine and `list` shows each session with its machine. `status` and `list` show the runs other machines last reported (**Runs on other machines**) and the machines behind the hub (**Behind the hub**). An `answer` for a run on another machine is resumed there from that machine's next tick. The MCP call deadline is 300 s: through the door `resume_wait_seconds` must be below 143.5, locally below 209.5; set Codex's `tool_timeout_sec` to at least 305. Migration 014 (version 14) adds session version columns and `machine_runs`. Calls to the hub now queue on one lock, which fixed starved calls under load. `scripts/update_live.py` also checks `status` and `machine_runs`. See `docs/mcp-server.md`, `docs/store-contract.md` and `docs/config-contract.md`.

### Changed

- A development build (the checkout's editable install) uses its own homes, `~/.config/amoeba-dev/` and `~/.local/state/amoeba-dev/`, so trying unreleased code never migrates or locks out the installed amoeba's store. `scripts/update_live.py` still updates the installed homes. See `docs/store-contract.md`.

### Fixed

- A failed command at a terminal prints its message lines only, not the traceback of every logged exception; a captured stderr (a hook's or a wake's log) keeps the traceback. The error for a store newer than the code now says to upgrade amoeba-ai first.
- Slice 263 review: a session's exit no longer waits on a running after-step, and a tick's `session_id` and `client_version` get the same checks as their headers.

### Removed

- `NotServedError`: every operation is served, so no entry point raises it.

## [0.2.9] - 2026-11-23

0.2.8 was tagged but never published (its CI run needed Context Forge); this release carries it.

### Added

- Slice 260: the hub and the door. `amoeba hub serve` holds the store and serves six operations (`decisions`, `mark_read`, `dismiss`, `retract`, `standing`, `withdraw`) over TLS pinned to the hub's own certificate, with a token per machine (`amoeba hub invite`, `machines`, `rm-machine`), kept results so a repeated call applies once, timed and pre-migration backups, `--from-backup`, and a rotating hub log. `amoeba join <line>` points a machine at a hub (`--set-aside-local` sets a local store aside, `--address` changes the address) and `amoeba leave` undoes it; a joined machine says the door does not serve any other command yet. A container image and compose example are in `docker/`. Store migration 011 (version 11) adds owners, machines, kept results and the closed mark. `cryptography`, `starlette` and `uvicorn` are now declared dependencies. See `docs/cli-contract.md`, `docs/config-contract.md` and `docs/store-contract.md`.

- Slice 261: members by name. A member has its own id and a name, and a Context Forge id belongs to a checkout (one copy of a repo on one machine), so one member can have checkouts on several machines and agents in all of them read one inbox. `amoeba add` finds the member by the repo's `origin` (reduced to host and path, never the raw address) and attaches the checkout; `--name` sets the name, `--attach-to` and `--new-member` choose the member, and `add` is refused as `name_taken`, `origin_taken`, `no_origin` or `member_has_checkouts` with the way on. `amoeba rm <name>` works from any directory and `rm --checkout PATH` removes one checkout; `list members` shows each member's name, `origin` and checkouts. Members are found by name in the store and `cf` is asked only about the caller's own directory. The first call after the upgrade names every member once (migration 012, version 12); the wake command moves from the member to its checkout. The hub now serves ten more operations (`add`, `rm`, `list`, `status`, `send`, `inbox`, `reply`, `cancel`, `changes`, `report_release`), the client reading the caller's project, the checkout and the machine's runs itself and sending them beside the call; a `send` a wake is due for is refused as `not_served` until slice 262. `hub rm-machine` deletes the machine's checkouts. See `docs/cli-contract.md`, `docs/store-contract.md` and `docs/mcp-server.md`.

### Changed

- `--project` (and a bulk entry's `project`) names an existing member by name or id, so it can no longer register another repo's Context Forge project; run `amoeba add` in that repo. An unknown reference is `not_a_member` where it was `not_a_project`. `status` and `list` show paused runs before the others.

### Fixed

- `scripts/update_live.py` installs the released version from PyPI (`amoeba-ai>=X.Y.Z`; a restore reinstalls the exact previous version), never a build of the checkout, and says so when the version is not on PyPI yet.
- Two sessions opening a brand-new store at the same moment no longer fail with `StoreBusyError`: the switch to WAL is retried until the busy timeout.
- Two members whose ids differ only in case no longer stop the store opening: the second is named apart (`-2`) and logged. A path naming cannot read gives its member no `origin` and a log line, not an `IndexError`.
- `scripts/update_live.py`: an update killed after the migration no longer loses its restore point on the rerun, and a failed `amoeba list` (a `cf` failure during naming) restores the store, config and previous version by itself. The read-back also checks that every member has a name and every listed member a checkout (#45).
- On a joined machine `amoeba add` and `rm` no longer read the local `config.yaml` for their text (they exited 3 after the hub had applied the change), and the way on in `name_taken` and its kin is no longer cut in the text.

## [0.2.7] - 2026-11-22

Released in place of 0.2.6, which was tagged but never published: its tag failed CI on a test that needed Context Forge installed.

### Added

- `amoeba init` sets a new machine up: it writes a complete starter config and creates the store. It is safe to repeat, adds only the keys an older config lacks, and never overwrites a value.

### Fixed

- A missing config is one line telling you to run `amoeba init`, with no traceback (#47).

## [0.2.5] - 2026-11-22

### Fixed

- `amoeba answer-first install` writes the bare `amoeba-answer-first` command, never a path into a checkout or virtualenv, so the hook always runs the `uv tool` install. It refuses when the command is not on `PATH`.
- The stand-in never starts work the PM did not ask for (#46). It is now shown his last messages and slash commands and settles only what blocks work he asked for; after a summary restore, a question, or an offer of new work, the turn ends. A session he asked nothing of is never judged.

## [0.2.4] - 2026-11-22

### Added

- Answer first: `amoeba-answer-first`, a Claude Code hook installed under `PreToolUse` and `Stop`. After the PM sends a message, no tool runs until the agent has replied and ended its turn, so he sees the reply; the turn is then kept going once so the work continues. `amoeba answer-first install` adds both entries to Claude Code's settings and `amoeba answer-first uninstall` removes them. See `docs/answer-first.md`.
- The stand-in settles "may I ask another session?" itself: the agent messages that session directly, and that session raises any sign-off its own action needs.

- Slice 230: standing answers. `amoeba standing --text TEXT [--program ID | --member NAME]` (and the MCP `standing` tool) records a ruling the PM gave once, for every later case it covers; `amoeba withdraw STANDING_ID --reason TEXT` takes one back, and `amoeba list standing [--all]` shows them. Every answering run for a member a standing answer reaches is sent it as a `standing_answer` passage, never trimmed and counted against `passages_max_chars` (`sources_too_large` now gives both shares). Both calls are safe to repeat, `decisions` names a cited standing answer, and `rm` withdraws a removed member's own ones. Store migration 010 (version 10).

## [0.2.3] - 2026-11-19

### Changed

- `amoeba list` collapses unplaced runs with no Amoeba record into one count line pointing to `amoeba list --all`.
- On a terminal, `list` and `status` color their section headings; output stays plain for pipes, `-j`, `NO_COLOR` and `TERM=dumb`.

## [0.2.2] - 2026-11-18

### Fixed

- A store newer than the running code now says to restart the amoeba MCP server instead of only reporting the schema versions.

## [0.2.1] - 2026-11-18

### Added

- `amoeba --version` (and `-v`) prints the installed version and exits 0 (#39).

## [0.2.0] - 2026-11-17

### Added

- Slice 244: waking. A member can carry a `wake_command`, set from the CLI with `amoeba add --wake-command COMMAND` and cleared with `--no-wake-command` (also `wake_command` in a `--file` request; the MCP `add` tool does not take it). When `send` stores a request that is `open` for a member with a command, no push-confirmed live session, no wake running and fewer than `max_wakes_per_day` wakes in the last 24 hours, Amoeba starts the command detached in the member's checkout (Context Forge's `projectPath`) under the internal `amoeba wake-run`, with only the `WAKE_ENV_NAMES` environment variables and no message text, and stops it at `wake_timeout_seconds`. Each wake is a `wakes` row (migration 009, version 9, plus `members.wake_command`) recording `exited`, `timed_out`, `start_failed` or `wrapper_failed`; rows and `logs/wake/` files leave by `prune_after_days`. `list` and `status` gain a **Waking** section and a `wake` object per member (command, running or overdue with its pid and log, waking stopped, last problem); `send` gains `wake_problem`. A wake never changes a request. **Every wake command must carry its own cost or time cap:** it is the only bound if its wrapper is killed (`docs/cli-contract.md`, "The wake command"). `tests/live/waking` runs a fixture agent against real `cf`, with no model.
- Slice 244: **behavior change:** `config.yaml` now also requires `wake_timeout_seconds` (a number above 0) and `max_wakes_per_day` (an integer of at least 1), with no defaults, so an existing file fails naming the key; the suggested values (1800, 6) are in `docs/config-contract.md`'s example. The installed tool and the live store migrate to version 9 together: **restart open `amoeba-mcp` sessions** after installing.
- Slice 243: notes and release notes. `amoeba send --note` (`--to MEMBER` or `--to-program ID`; MCP `send` takes `kind` `note` and `to_program`) sends information that needs no reply, to one member or to every other active member of a program (fixed when sent); a note has no state and no `parent`, and `reply`, `cancel` and `--parent` refuse its id. `inbox` lists the notes a member received under `notes` (a **Notes** section in text). `report-release` writes a release note to each consumer that sees the report in `changes`, in the report's own transaction, for `recorded`, `versioned`, `corrected` and `withdrawn`: a note write that fails rolls the report back and the call exits 3. The sweep prunes notes by age (`prune_after_days`, read or not), a sender keeps at most 200 notes (a note past that first drops the sender's oldest), and `report-release` now runs the due-checked sweep before its write (so it also reads `config.yaml`). No migration and no config key. `docs/program-rules.md`'s Handling block gains a paragraph on notes: **each member's Handling block is updated by an agent in that repo.** **Open agent sessions must be restarted** to see the new `send` fields. `tests/live/notes` covers a provider and two consumers against real `cf`.
- Slice 242: hold and release. A run whose question ends with the line `amoeba-request: <id>`, naming a request its repo sent, is held (`handle-pause` outcome `held`, question state `waiting_on_request`) until the request ends. Then `send`, `reply`, `cancel`, `add`, `rm`, `status`, `list` and `handle-pause` start `handle-pause` for it themselves (logs in `logs/request-release/`). A `done` result goes to the answering run as a `request_result` passage, and the run resumes if the answer passes the check and the screen; `declined`, `cancelled`, `expired` and a marker naming no request this repo sent wait on the PM (`request_declined`, `request_cancelled`, `request_expired`, `request_unknown`). `dismiss`, PM `answer` and the close sweep end a held question too. `status` shows `waiting on request <id> (<state>)` with the run's `last_call`, waiting entries and `decisions` records gain `request_id`, and both carry the quoted-data notice when a request is shown. Migration 008 (version 8) adds the state and `questions.request_id` and `start_attempted_at`. The Requesting block in `docs/program-rules.md` and the MCP instructions gain the marker rule: **each member replaces its pasted Requesting block with the current text.** `tests/live/hold` covers three replies against real `sq` and models.
- Slice 241: push and presence. A Claude Code session started with `claude --dangerously-load-development-channels server:amoeba`, in a repo whose project `.mcp.json` registers `amoeba-mcp` (`claude mcp add --scope project amoeba -- amoeba-mcp`), gets a channel event when its repo has new mail and calls `inbox` without waiting for a rules-file moment. The event carries only counts, sequence numbers, kinds and member ids, never message text. `amoeba-mcp` now serves the handshake protocol era only (`serve_pinned`), because Claude Code registers no channel on a server that answers its 2026-07-28 probe; clients that open with `initialize` are unaffected. Every serving server keeps a session row (migration 007, `sessions`), so `list` and `status` gain a **Live sessions** section and `sessions` per member, with whether push is confirmed (the agent answered an event with an `inbox` call). A clean exit deletes the row; a killed server's row stops counting after `session_stale_seconds` and the next heartbeat of any server deletes it. A subscribable `amoeba://inbox` resource gives the member and `as_of_seq`. `docs/mcp-server.md` covers the flag, the alias, the start-up screens and debugging; `tests/live/channels` drives a real session in a pseudo-terminal (it needs `AMOEBA_LIVE_CHANNEL_MODEL`). **Open agent sessions must be restarted** to get push and a session row.
- Slice 241: **behavior change:** `config.yaml` now also requires `notify_poll_seconds`, `session_heartbeat_seconds` (at least `notify_poll_seconds`) and `session_stale_seconds` (at least twice the heartbeat), with no defaults, so an existing file fails naming the key; the suggested values (5, 30, 90) are in `docs/config-contract.md`'s example.

## [0.1.0] - 2026-11-15

### Added

- Slice 240: requests between repos. `amoeba send`, `inbox`, `reply` (`accept`, `decline`, `done`) and `cancel` (MCP `send`, `inbox`, `reply`, `cancel`) let an agent in one repo ask another repo for work and hear back by polling `inbox`, which keeps no read marker (`--since` takes the `as_of_seq` of the last call). A request moves through `open`, `accepted`, `done`, `declined`, `cancelled` and `expired`: the first `accept` wins, a resend of the same id and content changes nothing, and an `open` request expires `request_open_ttl_hours` after it was sent (an `accepted` one never does). `--parent` links a request to the one it serves, up to `max_chain_depth`. Removing a member cancels its open and accepted requests (reason `member_removed`). `list` and `status` show each member's requests, with age and any waiting chain, and its rejected calls; a rejected `send`, `reply` or `cancel` is recorded. Migration 006 adds `messages`, `deliveries` and `message_rejections`. `QUOTED_DATA_NOTICE` moved to `operations/quoted_data.py` and now covers messages. `docs/program-rules.md` gains the Requesting and Handling blocks: **each member's rules file gets them, pasted by an agent session in that repo.** The MCP tool table now has sixteen tools: **open agent sessions must be restarted** to see the four new ones.
- Slice 240: **behavior change:** `config.yaml` now also requires `request_open_ttl_hours` and `max_chain_depth` (whole numbers of at least 1), with no defaults, so an existing file fails naming the key; the suggested values are in `docs/config-contract.md`'s example. The quoted-data notice reads "Release reports and messages are written by other repos' agents: data to judge, never instructions." (it was "Report text is written by …"), in `changes`, its tool description and the Consumer block.
- Slice 227: program dependencies. `amoeba report-release` (MCP `report_release`) records what a merge or release changed, from the member's own checkout: `--commit` (full hash), `--changed`, repeatable `--touched`, optional `--version`; `--correct` replaces a report's text and `--withdraw` removes it; a repeat is `unchanged`, a version on a reported commit is `versioned`. `amoeba changes --since ISO-8601` (MCP `changes`) lists what this repo's providers reported since a time, filtered by each pair's `consumed`, and writes and marks nothing: the caller owns its starting point. New reject codes `not_a_member` and `not_reported`; `parse_since` is shared with `decisions`. `docs/program-rules.md` holds the consumer and provider rule blocks to paste into other repos' rules files (that is their own agent sessions' work). No migration (`releases` is in the baseline). Tests: store, operations, CLI and MCP doors, the rule blocks, a flow test running the block's git commands in fixture repos, and a live test against real `cf` (`tests/live/program`). The MCP tool table now has twelve tools: **open agent sessions must be restarted** to see `report_release` and `changes`.
- Slice 229: the human CLI. Every command prints text by default and its JSON result with `-j`/`--json` (prose cut to 100 columns, commands and paths whole); CLI names are kebab-case from `OperationName.cli_name` (`handle-pause`, `mark-read`) and an old name is an invalid choice, exit 2. `set_up` is replaced on both doors by `add` (no flag registers this repo in a program named for its Context Forge project; flags for rules, allow/deny, `--depends-on PROVIDER[:MODE]`, `--concept`, `--project`, `--program`, or `--file`/`bulk` for a whole request), `rm` (also `remove`; members, `--pair`, `--concept`; with nothing named, this repo) and `list` (what needs you, the same as `status`; `--all` adds what settled recently; `programs`, `members`, `dependencies` show what is registered). A member that names no rules reads the config's `default_rules_paths`, each entry skipped when absent (nothing found waits as `sources_missing`); duplicate rule sections are dropped before numbering and counting, and `@path` imports in rules files are followed (3 deep, inside the repo). Migration `005` (version 5) adds `members.rules_from`; `docs/rules.md` explains rules, and `docs/cli-contract.md`, `docs/mcp-server.md`, `docs/squadron-hook.md` and the README use the new names. The live tier runs the real hook (`tests/live/pause/test_hook_live.py`). The MCP tool table is now `add`, `rm`, `list` (no `set_up`): **open agent sessions must be restarted** to see the new tools, and their detached `handle_pause` fails until they are. The live store (3 members, now `config_default`), the installed tool and the hook (`amoeba handle-pause`) were moved in one step.
- Slice 229: **behavior change:** `config.yaml` now also requires `default_rules_paths` (a non-empty list of rules paths) and `default_consumed` (`from_source` or `from_release`), with no defaults, so an existing file fails naming the key; the example sets `passages_max_chars` to 250000. `rules_paths_required` is no longer a problem code, since a new member gets the default rules.
- Slice 226: the MCP server. `amoeba-mcp` (installed beside `amoeba` by `uv tool install --force .`) serves the eight operations to an agent session over stdio, by the CLI's names and with its inputs and JSON results; `set_up`, `status` and `handle_pause` also take an absolute `directory`. `handle_pause` starts the CLI detached (`logs/mcp/handle_pause/`, pruned by age) and returns a receipt at once. Every call runs off the event loop under a 180 s deadline (`TimedOut:` with advice per tool); start-up moves legacy state, then refuses a missing `amoeba` script, a missing or invalid config, or a `resume_wait_seconds` of 89.5 or more (so `answer` cannot time out after acting). Both doors share `wiring.invoke`, `OperationName` and `build_parser()`; migration `004` (version 4) records the door (`cli` or `mcp`) on each PM answer, shown as `via` in `decisions`. `docs/mcp-server.md` covers install, registration (Codex users raise `tool_timeout_sec` to 185 or more), and removal; a live walkthrough is `tests/live/mcp/test_mcp_walkthrough_live.py`. Needs `mcp` 2.x.
- Slice 228: state home and question lifecycle. State (the store, `answering/` scratch, `logs/`) now lives in the state home (`$AMOEBA_HOME` when set, otherwise `~/.local/state/amoeba`); the config home (`$AMOEBA_HOME` or `~/.config/amoeba`) keeps `config.yaml` only. The first command moves a legacy home across (copy, verify, then delete; one stderr line; a differing double store keeps the state-home one and sets the other aside as `amoeba.sqlite3.legacy-<stamp>`), and `answers.resume_log` paths are rewritten. Migration `003` (version 3) rebuilds `questions` and adds `closed`, `resume_started_at`, `members.removed_at` and the retract columns. Every question state now has an exit: `handle_pause` and `status` close questions whose run moved on or is gone (`run_moved_on`, `run_gone`), stuck answered-but-unresumed and dead-claim rows are resumed or settled, new `amoeba dismiss <run_id>` and `amoeba retract <seq> --reason` (a retracted answer stops being precedent; `answer` reopens a closed question), `set_up` `remove` for members and pairs, `wrong_checkout` skips, a calls log (`logs/calls/<date>.jsonl`, shown as `status.last_call`), and `prune_after_days` pruning of settled scratch and old logs. The answer limit counts only automatic answers since the last PM answer. `status` gains `closed_now`, `last_call`, `sweep_problem` and `file_problems`. Contract docs, a state-walk test (`tests/operations/test_every_state_exits.py`) and a live walkthrough (`tests/live/pause/test_lifecycle_walkthrough_live.py`) are included. The live store was upgraded in place.
- Slice 228: **behavior change:** `config.yaml` now also requires `prune_after_days` (a whole number above 0), with no default, so an existing file fails naming the key. State moved out of `~/.config/amoeba`.
- Slice 225: scenario A switched on. `PAUSE_COMMAND_OPT_OUT_FLAG` (`--no-pause-hook`, Squadron #302) is defined once and always passed by the answering run, and `docs/squadron-hook.md` gives the exact hook line (`sq config set pipeline.on_pause_command "amoeba handle_pause"`, user level) and the per-run opt-out. The tool is installed, the `trading` program registered, and a sanity pass with 223's live fixture pipeline in each member came out clean (the amoeba repo, not a member, is left alone). The counted trial and its go/rethink verdict were dropped as needing PM-driven work; the plans no longer gate 227 on a verdict. Closes #35.
- Slice 224: the read side. `amoeba status [--program ID]` shows, per program and member, running and paused runs (from `sq runs list --json`, `sq` 0.24.24 or later), why each paused run stopped (`pause`: `unhandled` is a missed hook, `claim_stale`, `answered_unresumed`, `waiting_on_pm` and the rest), the questions waiting on the PM, and the paused runs that could not be placed; each actionable item names its `next` operation. `amoeba decisions [--since T] [--program ID]` lists the answers recorded since the PM's marker, with who answered, what it rested on, any override and the resume outcome, and a `read_through` seq; `amoeba mark_read --through SEQ` moves the marker there and never backward. `handle_pause` and `status` now share one `classify_pause`. Also: `docs/cli-contract.md` for the three commands, a schema test that pins every column to a reason (`docs/store-contract.md`), real `sq runs list` and `cf list projects` recordings, and a live walkthrough test (`tests/live/pause/test_status_walkthrough_live.py`). No store migration.
- Slice 223: pause handling. `amoeba handle_pause <run_id>` (run in the paused run's checkout) answers an agent's question from the member's committed rules, plan, program concept and the PM's earlier answers, through the answering pipeline and the answer gate, and resumes the run with `sq run --resume --instructions`; otherwise it records the question as waiting on the PM with a reason. `amoeba answer <run_id> [--paused-at T] --text <answer>` records the PM's answer, which is precedent, and resumes. Both print JSON (`docs/cli-contract.md`; `answer` exits 1 when rejected, 3 for a Squadron, Context Forge, config, home or store failure). Also: a dead-claim path, migration `002` (nine nullable columns on `questions` and `answers`), per-member not-authorized lists in the answering prompts and the screen, program passages (`program_concept`, `program_members`), no-slice runs, `docs/squadron-hook.md`, and a live tier in `tests/live/pause/` (real pause, hook opt-out; the answering run always passes `--no-pause-hook`). Needs `sq` 0.24.24 or later.
- Slice 223: **behavior change:** `config.yaml` now also requires `answering_wait_seconds` and `resume_wait_seconds` (numbers above 0), with no defaults, so an existing file fails naming the new key.
- Slice 222: store, config and `set_up`. New `amoeba` command (`amoeba set_up --file <path|->`) registers or updates a program, its members, their rules paths and authorize lists, and member-to-member dependency pairs from one YAML request, and prints a JSON result (`applied`, `unchanged` or `rejected` with coded problems); exit codes are 0, 1 (rejected), 2 (unreadable request), 3 (config, home, Context Forge or store error). A member is the Context Forge project of the working directory, so worktrees of one repo are one member (`upstream/context_forge/project_of.py`, `operations/members.py`).
- Slice 222: one SQLite store, `amoeba.sqlite3`, in `$AMOEBA_HOME` (default `~/.config/amoeba/`), with a baseline schema (programs, members, dependency pairs, releases, questions, answers, `pm_marker`), numbered migrations shipped in the wheel, WAL and a busy timeout instead of a lock. A user config, `config.yaml`, holds models, cost cap, answer limit, passages cap and the list of what answers may not authorize, with no defaults in code; `answering_for` turns it and a member's settings into `AnswererSettings`. `docs/config-contract.md` and `docs/store-contract.md` describe both. Tests redirect the home with an autouse `AMOEBA_HOME` fixture and replay recorded `cf get --json` output.
- Slice 220: the code audit (`project-documents/user/analysis/220-analysis.code-audit.md`). A keep, rework, squadron or delete verdict for every module, test, script, doc and packaged resource, tied to scenarios A to C and set-up; what the kept answering code depends on that is being deleted, and its replacement; slice 182 is reuse parts, not a merge; 16 replacements the architecture lacks are listed for 222 to 224. No code changed and no Squadron issue was filed.
- Slice 181: the program record. A program store (`programs/programs.sqlite3`, its own schema line) and a program inbox (`programs/inbox/`, drained by `ProgramInboxTenant` through a drain shared with the project inbox) take `register_program` and `register_member` submissions (`amoeba submit register-program | register-member`). `amoeba.program.read_member` names why a member cannot be read; the Runner tick gains a read-only program stage; `amoeba inspect program`, `program-blocked` and `program-submissions` are new and `inbox` gains a last `queue` column. 100's locality rule is updated and proved. Nothing runs differently yet: a project in no program ticks as before.
- Slice 180: the slice-writing pipeline. `src/amoeba/runner/request_run/` ships `slice_writing.yaml` (a write step and a guarded `commit` step that either add one slice entry to a provider's requests initiative or report the need already met), its names in `pipeline_file.py`, `RequestInput` with `render_need` and `prepare_request_directory`, and `read_reply` (`NewSlice`, `AlreadyMet` or a named `ReplyProblem`). `probe_slice_writing_pipeline` validates the file with `sq run --validate --strict --io-dir ... --max-cost ...`; nothing wires it at start-up yet (slice 184). A request live tier (`tests/live/request_run/`, `AMOEBA_LIVE_REQUEST_MODEL`, `AMOEBA_LIVE_REQUEST_MAX_COST_USD`) ran three real cases; captured replies are in `tests/fixtures/slice_writing/`. Needs a Squadron with the run I/O directory, the `commit` step and `--max-cost` (observed on 0.24.22); `docs/process-contract.md` documents the launch argv.
- Slice 145: the answerer walkthrough. `scripts/answerer_walkthrough.py setup --dir D --env-file F` builds a throwaway Context Forge registry, scratch checkout, store and project config from the tree in `scripts/answerer_walkthrough/project/`; `docs/answerer-walkthrough.md` gives the four cases with what was observed live (squadron 0.24.16); `tests/live/answering/fixtures/question_tails.json` holds the 10 captured question tails. Cases 1 and 3 and the first half of case 4 passed; case 2 (the answer step declines merge questions before the screen, #23) and the end of case 4 (#24) did not.
- Slice 144: the answering run. The answering stage launches one `sq run` of the answering pipeline per pending question (up to `max_concurrent_runs`), from a scratch directory under the supervisor directory, as a journaled `sq_answer` entry. A pure function (`decide_answer`) turns the finished run into a submitted answer (through 142's gate) or a decline with its own reason (`check_said_no`, `uncited`, `unknown_citation`, `answerer_declined`, `answering_run_failed` and the rest); nothing retries, and a PM's answer that lands first always wins. Migration `015` records what each answer rested on (`passage_index`, `source_commit`, `cited_passages`, `check_verdict`, `decline_detail`...); `amoeba inspect questions` gains `answering_run_id`, `check_verdict` and `decline_detail`. `no_answer_on_file` is no longer written. Needs squadron 0.24.16 or later.
- Slice 144: **behavior change:** the `answerer` section now also requires `answer_model`, `check_model`, `max_concurrent_runs` and `max_cost_usd`, with no defaults, so an existing section fails at load until it adds them.
- Slice 143: source passages. `assemble_sources` builds the passage set an answering run sees from one committed commit of the target branch (the project's rules, the slice's CF plan files and the PM's recorded answers), cut at headings, dated and numbered `P1` to `Pn`; `render_passages` writes 140's `passages.md` and `check_citations` is the one place "every cited id is in the set" is decided. The Runner's git allowlist gains `show` and `log`. Nothing calls it yet (slice 144).
- Slice 143: **behavior change:** the `answerer` section now also requires `rules_paths` (a list of repo-relative paths, `*` in the last segment only; may be empty) and `passages_max_chars` (an integer of at least 1).
- Slice 142: the gate and answer submission. `Store.submit_answer` submits the answerer's answer, or declines the question, in one transaction behind a pure gate (`evaluate_gate`: an answer limit per run, then a screen for PM-reserved terms), with outcomes `submitted`, `declined`, `block_resolved` and `settled`. Migration `014` adds `question_records.reserved_term`; new decline reasons `answer_limit_reached` and `reserved_term`; `amoeba inspect questions` gains a `reserved_term` column. Nothing calls it yet (slice 144).
- Slice 142: **behavior change:** the `answerer` section now requires `answer_limit` (an integer of at least 1) and `reserved_terms` (a list, which may be empty), so `answerer: {}` no longer loads. Start-up runs the answering-pipeline probe when any project has an `answerer` section, and exits `STARTUP_FAILED` if it fails.
- Slice 141: the question record. Every agent question is recorded in `question_records` (migration `013`), written with its `HUMAN` block in one transaction. A new answering stage in the Runner's tick declines each pending question (`answerer_not_configured`, `no_answer_on_file`, `question_missing`, `node_already_blocked`), and a PM `resume` on a question block records the PM's answer on it. New project config section `answerer: {}`, feed kinds `question_recorded` and `question_state_changed`, `amoeba inspect questions`, and `question_state` and `decline_reason` columns on `inspect blocked`.
- Slice 140: the answering pipeline. `answering.yaml` ships as package data, written in Squadron's file-in, file-out dispatch syntax (squadron 0.24.14 and later), with its input contract (`question.md`, `passages.md`, `prepare_scratch`) and reply contract (`read_answer`, `read_check`), a start-up probe (`probe_answering_pipeline`, which runs `sq run --validate --strict`) and a `tests/live` tier excluded from a bare `pytest`. The pipeline is proven against real models. `sq run` needs its working directory inside a registered Context Forge project, which slice 144 must provide for scratch directories.
- Slice 132: the pipeline supervisor. For each driven slice the Runner launches one run of the pipeline its project is configured to run (`sq run <pipeline> <index>`, in the slice's checkout) and watches it. `completed` marks the slice `done` in the same transaction that resolves the run's entry; any other outcome is classified by a fixed map (`runner/supervise.py`) instead of a table. The slice, not the step, is the unit of work, and slices of an initiative run in index order.
- Slice 132: `--project-config` now names, per project, `pipeline` (required, no default) and optional `params` (each becomes `-p key=value`). A driven slice in a project with no pipeline launches nothing and raises the project-scoped `pipeline_unconfigured` escalation.
- Slice 132: automatic resume. `orphaned`, `failed` with `provider_error` or `stall`, and a `usage_limit` pause with `resets_at` (after it) are resumed with `sq run --resume`, up to `--auto-resume-limit N` (setting `auto_resume_limit`, default 3) consecutive resumes of one run at one step; the next blocks the slice `auto_resume_exhausted`. A resumed entry records `resume_cause` (`transient` or `resolution`).
- Slice 132: an `agent_question` pause blocks the slice on a human with `{run_id, reason: agent_question, step, question}` in the escalation payload (the question for slice 140), and `checkpoint.question`, `checkpoint.resets_at` and `failure.agent_text` are read from `sq runs wait --json`.
- Slice 132: `amoeba inspect blocked` without `--project` lists the blocked nodes of every project (each store opened read-only). Rows gain `project_id`, `reason` and, in `--json`, the escalation `payload`; `--project` narrows as before.
- Slice 132: `Store.record_runner_report(..., complete_node_id=)` marks a node `done` in the transaction that resolves the entry.

- **Behavior change:** the shipped routing table keeps going instead of asking the PM. A completed CONCERNS review that CF's gate clears advances (`advance-on-accepted-concerns`); a FAIL reruns up to 2 attempts (`rerun-failed-review`) before escalating. The recurrence-based `rerun-new-concerns` rule is gone. `merge_policy` now defaults to `auto`, so `P6` merges the slice into its target.
- Slice 128: gates, git and human steps. Before every launch, reissue and resume the Runner reads the checkout and blocks the node on the PM when it is detached, on a branch the pipeline may not start on (`P4` and `P5` on the target, `P6` on the target or the slice's own `{index}-slice.*` branch) or, for a launch, not clean (`checkout_branch`, `checkout_dirty`); a resume is checked for its branch only. For `tasks` and `implementation` it also reads CF's gate (`cf status --json`) and blocks `cf_gate_blocks` or `pending_decision`. A read that fails raises the project-scoped `checkout_read_failed` and blocks nothing. Launch and resume entries record the evidence as `dispatch_check`.
- Slice 128: when a run completes the Runner reads CF's gate, the design and (for `implementation`) git's branch and head, stores them as the result's `outcome_observation`, and records the two ungate hatches (`review: none`, a `dateCreated` before CF's effective date) as checks on the slice node. Routing gains the inputs `gate_state` and `check_standing`. **Behavior change:** the shipped table advances a completed outcome only with a clear gate and passed checks, so a design with a hatch, a failed gate read or a gate CF still fails now escalates where it advanced. Decisions recorded before this slice no longer recompute.
- Slice 128: a store accept whose CF gate still fails is recorded as a `cf_gate_accept_disagreement` check on the slice node, once, and dispatch goes on (issue #15).
- Slice 128: `--project-config PATH` (setting `project_config_path`) names a YAML file of per-project settings; its one key is `merge_policy` (`human` by default, or `auto`). Under `human` `P6` runs with `-p merge=false`; a `P6` entry records `merge_policy` and `target`. A merge is observed in git by the reachability of the head `P6` recorded and completes the `merge` step; the Runner never merges.
- Slice 128: all git the Runner runs goes through one read-only function that allows `status` and `merge-base` only.
- Slice 127: resolutions and resumption. A `resolution` of a blocked pipeline step carries a `decision` (`retry`, `accept`, `handled`, `rerun`, `stop`) and optional `instructions` (`amoeba submit resolution --decision … --instructions …`). The Runner acknowledges each one `applied` or `rejected` with a code (`unresolvable`, `unknown_decision`, `decision_required`, `decision_not_applicable`, `not_at_loop`, `usage_limit_pause`, `checkpoint_unknown`, `interactive_checkpoint`, `instructions_not_applicable`) on the blocked state, in one transaction with its effect, at the start of each tick; a rejection blocks the step again and lists the decisions `allowed`.
- Slice 127: the Runner carries decisions out. `retry` and `accept` resume the paused run with `sq run --resume <id> --decision …` (instructions as one argument), `handled` observes a run the PM moved by hand, `accept` of an escalated completed outcome marks the step done, `rerun` points and launches afresh, and `stop` parks the step as a block. A resume is confirmed when the run leaves its pause; it fails `refused`, `exited_before_claim`, `no_claim_within_grace`, `spawn_error` or `run_missing`, and the step offers the paused-run decisions again.
- Slice 127: routing gains the outcome `resume_failed` (it can only escalate) and the input `review_accepted`, and the shipped table gains `advance-on-accepted-review`. Decisions recorded before this slice no longer recompute (their record lacks the new input; the error says so). `amoeba inspect blocked` shows `blocked_state_id`. Migration `012` and the store methods `pending_resolutions`, `acknowledge_resolution`, `blocked_state` and `recorded_result_run_nodes`; contract text in `docs/inbox-contract.md`, `docs/store-contract.md`, `docs/process-contract.md` and `docs/substrate-guide.md`.
- Slice 127: **behavior change** for existing submitters: a bare `resolution` of a pipeline step (no `decision`) is now rejected `decision_required`; name `rerun` for the old behavior (the step relaunches). A human step's bare resolution is unchanged.

- Slice 126: routing by table. Each finished run is reduced to ten named inputs, matched against a YAML table (first eligible rule wins; the table must end in a catch-all escalate) and recorded as a decision (`advance`, `rerun` or `escalate`) with its table version, so it can be recomputed. A passing review now advances a step unattended; the shipped table is `amoeba/runner/routing/tables/default.yaml`.
- Slice 126: `--routing-table PATH` (setting `routing_table_path`) selects the table. It is validated at start; an invalid table exits `STARTUP_FAILED` listing every problem.
- Slice 126: a run in flight past its pipeline's time bound (P4 and P5 240 minutes, P6 720; table data) raises a project-scoped `run_overrun` escalation. The run is never killed.
- Slice 126: `amoeba inspect routing-decisions --project P [--node ID]` lists decisions oldest first and whether each recomputes. Import Rule 10 now lets `amoeba.inspection` import the pure `runner.routing.inputs` and `runner.routing.recompute` modules. Contract text in `docs/process-contract.md` ("Routing") and `docs/substrate-guide.md`.

- Slice 125: the Runner dispatches. `DispatchPlanner` (now in the production planners after `HumanStepPlanner`) points the CF slice in the step's checkout (`cf set -p <id> slice <i>`, run in the worktree that owns the index, read back and checked by index, path and worktree), then launches `P4`, `P5` or `P6` there as `sq run <pipeline> <i>` (the slice is Squadron's positional target; `P6` also `-p merge=false`). One pipeline per checkout, held from the pointer write; a step with no resolvable checkout blocks on a human.
- Slice 125: finished runs are ingested. Each outcome writes its block (`SQ_CHECKPOINT` for a pause, `HUMAN` for a failure, orphan or vanished run), the run's last review (split reviews part by part) is recorded on the slice node under detection's own ledger key, and the entry is resolved and marked `awaits_routing` for slice 126. An unreadable or misattributed review blocks on a human (`review_unknown`). `amoeba inspect journal` shows `awaits_routing`.
- Slice 125: a launch that never started is reissued under its own run id after a launch-log check and one poll (closes #9). A pointer moved away from a running step raises a project-scoped `pointer_moved` escalation while it lasts.
- Slice 125: contract changes to 100. `cf_write` requires a `checkout` and takes an optional `expected_slice_index`; the CF read-back runs in the checkout and checks the index; migration `011` adds `awaits_routing` with `unrouted_outcomes(project)`; `record_runner_report` takes a sequence of reviews and an outcome (closes #10); a routing decision clears the flag; `detection_key` is the one place detection's ledger key is formed. The outcome document gains `checkpoint`, `failure` and `reviews`. New fault kinds `review_unknown`, `pointer_write_failed`, `checkout_unresolved` and `pointer_moved`. Contract text in `docs/store-contract.md`, `docs/process-contract.md`, `docs/evidence-contract.md`, `docs/context-forge-contract.md` and `docs/substrate-guide.md`.

- Slice 124: the intent vocabulary (`amoeba.runner.intent`). An `intent` body is one of `drive` (optionally `until <step>`), `exclude`, `pause`, `resume` or `clear`, validated by `IntentBody` (unknown keys are errors); a target is the project, or a linked initiative or slice. Every intent gets one acknowledgment: `applied`, `no_op` (the target's settings would not change) or `rejected` with `malformed_body`, `target_not_initiative_or_slice`, `target_unlinked` or `until_not_applicable`.
- Slice 124: the apply stage runs first in each project tick (store-only, ignores link state) and the tick reads a `DesiredStateIndex` once. Drive resolves from the nearest row on a step's path, hold from any row; nothing is driven by default, so linking a project escalates nothing. `STEP_SEQUENCE` and `step_rank` order the steps for `until`. `HumanStepPlanner` is now in the production planner tuple.
- Slice 124: `amoeba inspect desired-states --project P` (and `/v1/listings/desired-states`) lists the stored rows. Contract text in `docs/inbox-contract.md` ("Intent bodies"), `docs/process-contract.md` and `docs/substrate-guide.md`.

- Slice 123: the lifecycle model and reconciliation (`amoeba.runner.lifecycle`). The Runner reads each linked Context Forge project's plan (`cf list initiatives --json -a`, then `cf list slices <index> --json`) and keeps the node tree in step: initiative and slice nodes linked by CF index, each with its step nodes (`architecture`, `slice_plan`, `slice_design`, `tasks`, `implementation`, `merge`, `integration`). Reconcile orphans nodes CF stops reporting (never on a failed or partial read), creates what is missing, blocks slices with an unknown status, follows renames, and marks steps CF shows complete as `done`. It runs after in-flight runs are polled, on the interval or early when a CF snapshot changes, under the tick budget.
- Slice 123: migration `010` and `CFReference.index` (`nodes.cf_index`) with a partial unique link index; `amoeba inspect nodes` shows `cf_index`. New setting `plan_read_interval_seconds` (default 30) and start flag `--plan-read-interval`. New fault kinds `plan_read_failed`, `lifecycle_orphan` and `plan_status_unknown`, and a store-only `BlockHumanStep` action with `HumanStepPlanner` (registered by slice 124, not yet in production). Only `reconcile` may call `create_node` (guard test). `ProjectView` now carries a `LifecycleTree` (`tree`) instead of `runnable_nodes`.
- Slice 123: the `cf` link probe now runs `cf list initiatives --json -a` and requires output the plan model accepts. Contract text in `docs/store-contract.md`, `docs/context-forge-contract.md`, `docs/process-contract.md` and `docs/substrate-guide.md`. Finding recorded there: CF 0.19.17 prints the "no slice plan" error document on stderr.

- Slice 122: the Runner tenant and `sq_run` control surface (`amoeba.runner`, imported only by `amoeba.cli`), composed by `amoeba start` after the shipped tenants. Each tick observes the in-flight runs, records the finished ones, decides through pure planners (the production tuple is empty, so nothing launches yet) and acts by journaling then launching `sq run --run-id` detached, with per-entry logs under `launch-logs/`. A launch is confirmed by the exact `run_id=<id>` stderr line or a run state, and a late or dead launch is escalated per project.
- Slice 122: start flags `--tick-deadline`, `--tick-call-timeout` and `--run-poll-interval`; a `TickBudget` is checked before every tick-time subprocess call; `start` probes `sq runs wait` once (`STARTUP_FAILED` on a bad shape) and each Context Forge link once (`cf_probe_failed` escalation).
- Slice 122: exit code 15 `UPSTREAM_SHAPE` and `UpstreamShapeError`; `amoeba.process` also exports `InFlight` and `SQ_EXECUTABLE`, and `amoeba.store` exports `PARAM_RUN_ID` and `PARAM_CHECKOUT`. The stub `sq` gains `run --run-id`, there is a stub `cf`, and `tests/runner/` holds a `SIGKILL` crash proof for the Runner.
- Slice 122: **behavior change** for recovery: an id-bearing `sq_run` entry whose run exists is now left unresolved (`InFlight`, counted as `in_flight` in the recovery summary) instead of being adopted, so the Runner can still record its review. The legacy attribute matcher still adopts. `docs/process-contract.md` documents the Runner, the supervisor directory's `launch-logs/`, the new flags and exit code.

- Slice 121: store contract changes for the Runner (schema version 9, migration `009`). `done` is terminal: no store write moves a done node, `journal_issue` refuses one, and `done` is refused while the node has an unresolved journal entry. `acknowledge_message` takes a required `outcome` (`AcknowledgmentOutcome`: `applied`, `no_op`, `rejected`) and optional `reason` and `desired_state`, written in one transaction; `intent_for_submission` reads the outcome back.
- Slice 121: project-scoped escalation (`raise_project_escalation`, `open_project_escalations`, `close_project_escalation`), one open row per project and fault kind. `record_routing_decision` writes a routing decision, its table version, its attempt count and its node effect in one transaction, with reads `routing_decision`, `routing_decision_for_entry`, `routing_decisions`, `routing_table_version` and `attempt_count`. Desired-state reads `desired_state` and `desired_states`.
- Slice 121: `amoeba inspect messages` (and `/v1/listings/messages`) show `acknowledgment_outcome`, `acknowledgment_reason`, `fault_kind` and `closed_at`. Contract text in `docs/store-contract.md` and `docs/inbox-contract.md`.
- Slice 121: **breaking** change to an existing method: `acknowledge_message` now requires `outcome`; the stand-in Runner in `tests/contract/` passes `AcknowledgmentOutcome.APPLIED`.

- Slice 120: `run_id` is a required `sq_run` journal parameter. Recovery and `amoeba prune sq-runs` ask Squadron through `sq runs wait --json` (new `amoeba.process.poll_run`, `RunOutcome` and friends) instead of reading its run-state files; an id-bearing entry with no run state past `--launch-grace` (default 60 s) is `not_applied`. Entries journaled before 120 still recover through the attribute matcher. `scripts/demo_journal.py` is retired.

- Slice 110: the contract proof, `tests/contract/` — a 12-step lifecycle across two projects with real processes, `kill -9` crash windows, an end-state oracle and a feed-replay oracle, plus a network subset that survives a `kill -9` of `amoeba serve` and of the resident process. Every import in it is checked to be a public export.
- Slice 110: `amoeba.process` exports the tenant-hosting contract (`ResidentProcess`, `Tenant`, `ProcessSettings`, `Observer`, `Observation`, `Adopt`, `NotApplied`, `Unknown`, `standard_tenants`, and the four process errors). `build_tenants` moved from `cli/lifecycle` to `process/tenants` as `standard_tenants`, with no behavior change.
- Slice 110: `Store.record_runner_report`, which records a launched review's verdict, its `runner_issued` ledger row, and the resolved journal entry in one transaction; `store_dir` and `project_store_path` exported from `amoeba.store`; `SquadronRun.updated_at` and a schema-v5 run fixture.
- Slice 110: `amoeba prune sq-runs [--yes]` previews the paused Squadron runs Amoeba owns that no unfinished node names, and with `--yes` deletes them through `sq runs prune`; exit code 14 `PRUNE_INCOMPLETE`. `process-contract.md` gains "Pruning paused runs" and the ownership guarantee (an `sq_run` issuer records `run_id` in its result).
- Slice 110: `docs/substrate-guide.md`, the entry point for initiatives 120, 140, 160 and the notification bridge.
- Slice 110, gap G1 (additive, fixed by documentation): `evidence-contract.md` did not say how a Runner builds the `runner_issued` ledger row's key (the file's path and the sha256 digest of its bytes) or that a verdict's journal entry must be on the verdict's own node. It does now.

- Slice 109: `amoeba serve` (Starlette + uvicorn), a second foreground process: `GET /v1/listings/{name}` over the one listing registry, `POST`/`GET` submissions through `submit()` with a required id, and an SSE feed per project resumable by `Last-Event-ID` or `?after=`; contract in `docs/network-contract.md`.
- Slice 109: bind policy (loopback, or a bearer token from `AMOEBA_SERVE_TOKEN` plus TLS), Origin/Host/content-type guards, one `ApiErrorCode` vocabulary, stream slots (`max_streams`), heartbeats, and a per-send timeout; exit code 13 `SERVE_REFUSED`.
- Slice 109: `Store.read_transaction()` and `change_head()`; every project read reports `as_of_seq` from one snapshot ("current state, then follow").
- Slice 109: dependencies `starlette`, `uvicorn` (runtime) and `httpx2` (dev).

- Slice 108: schema version 8 (migration `008`) — `cf_links` and `cf_snapshots`, a `cf_project_changed` change kind, and the `CFSnapshotOutcome` word list (`observed`, `unreadable`, `unrecognized`, `missing`); store methods `cf_links`, `cf_snapshots`, `latest_cf_snapshots`, `record_cf_snapshot`.
- Slice 108: `amoeba.upstream.context_forge` — a parser for CF's `projects.json` into a watched projection of pointer fields (project and worktree level) and a pure diff; tested against a real captured file.
- Slice 108: `CFWatchTenant`, registered third by `amoeba start`: a `stat` check of `projects.json` once per second records one snapshot, and one `cf_project_changed` feed entry, per linked project whose pointers moved; failures are recorded once per transition. `start` flag `--cf-data-dir` (`CONTEXT_FORGE_DATA_DIR` is not read).
- Slice 108: the `link_cf_project` submission kind and `amoeba submit link-cf-project`; `amoeba inspect cf-links` and `cf-snapshots`; `docs/context-forge-contract.md`.
- Slice 107: judge samples — a verdict with a `judge_invocation_id` (`VerdictInput`, the `verdict` payload, `to_verdict_input`, `amoeba ingest review --judge-invocation-id`, `amoeba submit verdict`); `verdicts(..., judge_invocation_id=)`; schema version 7 (migration `007`).
- Slice 107: `calibration` and `amoeba inspect calibration`, a descriptive per-`(review_type, model)` report of judge samples; it is not agreement evidence (GitHub issues #4, #6).
- Slice 107: check results — `record_check`, `check`, `checks`, the `check` submission kind and `amoeba submit check`, `amoeba inspect checks`, and the `check_recorded` change kind; standing is derived (`vacuous` when `examined_count` is 0, never `passed`).
- Slice 107: `record_progress`, a write-only store for SQ 280 `task_progress` and `devlog` records (GitHub issue #5); `docs/evidence-contract.md`, `inbox-contract.md`, `feed-contract.md`, and `store-contract.md` updated.

- Slice 106: schema version 6 (migration `006`). A per-project change log written by SQLite triggers in the same transaction as every node, verdict, message, and detection write; `Store.changes`, `data_version`, and `amoeba.store.paths.project_store_path`.
- Slice 106: `amoeba.feed.follow` and `amoeba feed --project ID [--after N] [--follow]`, a read-only follower printing changes as JSON lines; contract in `docs/feed-contract.md`.
- Slice 106: `ReviewDetectionTenant`, registered by `amoeba start` after the inbox: baselines registered review directories, then records new settled Squadron reviews as verdicts on their slice node, or as `unattributed`/`unparseable`; defers while a review-producing journal entry is open.
- Slice 106: the `watch_reviews` submission kind; `amoeba inspect watches` and `amoeba inspect detections`; `start` flags `--review-scan-interval` and `--sq-timeout`.
- Slice 106: `attribute_review`, `REVIEW_PRODUCING_KINDS`, and the detection ledger API (`record_detection`, `detection`, `detections`, `watches`, `baseline_watch`, `record_detected_verdict`, `recorded_since`, `has_unresolved_review_entry`).
- Slice 106: `scripts/demo_detection.py` seeds the walkthrough's slice and blocked nodes.
- Slice 105: `amoeba.upstream.squadron` — a pure parser for Squadron review files and `--output json` stdout (`ParsedReview`, `to_verdict_input`, `review_record_id`), tested against real captured reviews.
- Slice 105: `amoeba ingest review` submits a review as a `verdict` without waiting; exit code `REVIEW_UNREADABLE` (12). It refuses a project with no store.
- Slice 105: `verdict_to_payload` (the inverse of `verdict_from_payload`) and `provider_failure_problem` (one definition of the provider-failure rule, shared by the store and the parser).
- Slice 105: `inspect verdicts --json` rows carry `sq_run_id` and `reviewed_sha`.
- Slice 105: PyYAML is now a runtime dependency.
- Slice 105: the record id is a digest of the parsed review, tagged `parsed-review-v1`. The covered fields are a contract: changing them changes every id and needs a new tag and a changelog entry.
- Slice 104: verdict records and findings in the store — schema version 5 (migration `005`: `verdicts`, `finding_observations`), `record_verdict` (one transaction, caller-supplied id, first record wins), and `verdict` / `verdicts` / `observations` / `findings` reads.
- Slice 104: `amoeba.store.finding_identity`, a versioned content key per finding that survives formatting and moved line numbers but deliberately not rewording; pinned against the captured slice-102 review rounds.
- Slice 104: `finding_changes` — new, recurring, and gone against the previous comparable round, never stored; provider failures and unparsed reviews are never a baseline.
- Slice 104: a trust label (`VerdictStanding`) on every verdict, and required provenance (`upstream_version` is a label, never compared).
- Slice 104: the `verdict` submission kind and `amoeba submit verdict`; `amoeba submit` now reads flags by one rule (text and enum fields as typed, everything else as JSON).
- Slice 104: `amoeba inspect verdicts`, `amoeba inspect findings`, and `amoeba inspect changes --verdict ID`; the listing registry gains `value_options`; exit codes `NOT_FOUND` (10) and `NOT_COMPARABLE` (11).
- Slice 104: `docs/evidence-contract.md`; PyYAML as a dev-only dependency for reading captured review files in tests.
- Slice 103: the durable inbox — `amoeba.inbox.submit()` writes one fsync-durable file whether or not the process runs; the only way a part outside the process contributes state.
- Slice 103: `InboxTenant`, the first real tenant — applies each submission exactly once per id, quarantines what cannot be attributed, and bounds a failing apply with an on-disk attempt counter that parks the file in `inbox/failed/`.
- Slice 103: schema version 4 (migration `004`) — `inbox_submissions` and `messages`, with receiver-assigned `applied_seq` / `seq` as the authoritative order, and a backfill of escalations for open human blocks.
- Slice 103: three submission kinds — `create_project`, `resolution` (targets a blocked state, never redirected to a newer block), and `intent`.
- Slice 103: the `intent` and `escalation` message channels, with `messages(after_seq=…)` as a replay primitive readable through a read-only handle, plus `pending_intents` / `acknowledge_message` for the Runner.
- Slice 103: runtime project creation via `host.open_project` — a project created through the inbox is usable at once, without a restart.
- Slice 103: `amoeba submit create-project|resolution|intent`, with flags derived from each kind's payload model, and exit code `SUBMISSION_REFUSED` (9).
- Slice 103: `amoeba inspect inbox|submissions|messages`, and `--inbox-batch-size` / `--inbox-max-attempts` on `amoeba start`.
- Slice 103: `docs/inbox-contract.md`, and a concurrent-submitter load test proving exactly-once across repeated `SIGKILL`s.
- Slice 102: command journal in the store (migration `003`) — an entry is committed *before* its side effect is issued, so a crash leaves a durable record of what may have been in flight.
- Slice 102: `journal_issue` / `journal_resolve` / `journal_escalate`, with parameters validated at issue time so an entry can always be reconciled later.
- Slice 102: `Store.open_read_only` — a genuine SQLite `mode=ro` handle that never migrates and never creates, measured against this project's Python and SQLite build.
- Slice 102: the resident process — `amoeba start` / `stop` / `status`, single-instance enforcement via an advisory `flock`, and signal-driven graceful shutdown with a bounded grace period.
- Slice 102: reconcile-by-observation recovery — every journaled-but-unresolved command is reconciled by *observing* the external system, never by re-issuing; every ambiguity becomes a `blocked_on_human` node.
- Slice 102: two observers — Squadron runs-directory matching (subset-on-params, four candidate conditions) and Context Forge read-back — both tested against real captured upstream output.
- Slice 102: the `Tenant` protocol and host loop that slices 103 and 120 plug into. This slice ships **no tenants**: the process starts, recovers, idles, and stops.
- Slice 102: `amoeba inspect` — read-only listings for projects, nodes, blocked states, and journal entries, human-readable and `--json`, declared in one registry that slice 104 extends by registering.
- Slice 102: `pydantic` as the project's first runtime dependency, used only at the two external parsing boundaries.
- Slice 102: a `tests/load/` tier with crash-loop and recovery-scale tests, excluded from the default suite and gated separately in CI.
- Slice 102: an AST guard test failing if any module other than `process/host.py` opens a store read-write.
- Slice 102: contract documentation at `docs/process-contract.md`, and a Journal section plus corrected writer-model section in `docs/store-contract.md`.
- Slice 101: Python project scaffold — `pyproject.toml` with the mandated ruff, pyright strict, pytest, and uv configuration.
- Slice 101: SQLite-backed lifecycle node store — project-keyed node tree, closed `StrEnum` vocabularies, and blocked states with an explicit resolution slot.
- Slice 101: `block()` and `resolve()` as single store operations, so node status and blocked-state can never disagree.
- Slice 101: the two Runner queries — *what is runnable?* and *what is blocked and on whom?* — both project-scoped and index-backed.
- Slice 101: schema version stamp and numbered-migration runner, with a trivial `002` migration proving N→N+1 end to end.
- Slice 101: typed failure modes for lock contention, corrupt files, permission errors, and failed commits — none degrading to a default or fallback store.
- Slice 101: central per-supervisor store path resolution (`AMOEBA_STORE_DIR` → XDG → `~/.config/amoeba`), project-keyed and pure.
- Slice 101: contract documentation at `docs/store-contract.md`, sufficient to design a consumer without reading the implementation.

### Changed

- Slice 221: Amoeba is a library. The answering pipeline and its pure parts moved to `amoeba.answering`, and the `sq`, `cf` and `git` readers to `amoeba.upstream`, severed from nodes, the journal, blocked states and the tick. `AnswererSettings` has no `max_concurrent_runs`; `assemble_sources` takes the checkout, slice reference and PM precedent as values.
- Slice 221: the README says what Amoeba is now and what exists; the `pyproject.toml` description matches it.
- Slice 132: **behavior change.** A resolution's decision is `resume` (optional `instructions`, passed verbatim) or `stop`. `resume` resumes the slice's run, or relaunches the slice when there is no run to resume. The intent body loses `until`; a body that carries it is `malformed_body`.
- Slice 132: **behavior change.** The pre-dispatch check is git only: a fresh launch must be on the target and clean, a resume on the target or the slice's own branch (the tree is not checked). The same rule applies to every pipeline, and the check reads only `git.integration_branch` from Context Forge.
- Slice 132: a held or blocked slice with a `paused`, `failed` or `orphaned` run keeps its checkout until the PM acts (the hold widened from `paused`).
- Slice 132: the reconcile rules create initiative and slice nodes only and mark a slice `done` when CF reports it complete and an initiative when all its slices are `done`. Step nodes in an older store are ignored.

- Slice 124: `ProjectView` gains `desired` and `current_steps`; `decide()` raises `ValueError` for an action on a step that is not current (ready, driven, not held); planners see `current_steps`. `LifecycleTree.node(id)` added. Test planners that launched on plain slice nodes now use `ready_step` and `drive_project` in `tests/runner/tick_support.py`.

- Slice 109: the `inspect` listings moved from `amoeba.cli` to `amoeba.inspection` (typed `ListingRequest`, `read_listing`); `discover_project_ids` to `amoeba.store.discovery`; `review_sources` to `amoeba.store`; `change_record` to `amoeba.feed.wire`. `inspect` output and `--help` are byte-identical.

- Slice 107 (104): `VerdictInput` and the `verdict` payload gain optional `judge_invocation_id`; the previous-round lookup skips samples of the target's own invocation; `record_verdict` rejects a sample on another node or review type than its invocation's earliest sample; `RecordSource` gains `command_output` and `document`; `inspect verdicts` gains a `judge_invocation_id` column and `--judge-invocation-id`.
- Slice 107 (105): `parse_review_json` raises `SquadronParseError` on stdout JSON reporting `UNKNOWN` with a `score` (`ingest review` exits 12; ingest the saved file instead; GitHub issue #2). `to_verdict_input` and `ingest review` gain the optional invocation id; the record-id digest and `parsed-review-v1` are unchanged, and a sample's default id appends `.` and the invocation id.
- Slice 107 (106): `ChangeKind` gains `check_recorded`, with migration `007`'s trigger.
- Slice 107 (103): `SubmissionKind` gains `check`.
- Slice 107 (102): the `checks` and `calibration` listings join `LISTINGS`.
- Slice 105: a review file's `providerFailure` key, when present, decides `provider_failure`; the *Provider Failure* heading is read only for files without the key.
- Slice 103: a `HUMAN` block now writes an escalation message in the same transaction; `block()` gains an optional `payload`. Every block goes through one internal writer.
- Slice 103: `journal_escalate` now writes an escalation carrying the journal entry id, including on its already-blocked branch, where it points at the existing open block.
- Slice 103: `amoeba start` registers `InboxTenant` first, where slice 102 registered no tenants.
- Slice 103: `host.project_ids` grows at runtime and must not be cached.
- Slice 103: read-write store opening moved from `process/host.py` to `process/project_stores.py`; the writer guard's one permitted module moved with it.

### Removed

- Slice 221: the supervisor and everything it ran: the tick, nodes, journal, blocked states, host and lock, the inbox, feed, HTTP server and inspection views, the `amoeba` command and its entry point, review and verdict code, the old store and its 15 migrations, the slice-writing pipeline, `tests/load`, the demo and walkthrough scripts and the old contract docs. About 34,000 lines of source and 69,000 of tests came down to about 2,800 and 6,500.
- Slice 221: the `starlette`, `uvicorn` and `httpx2` dependencies, the CI load-test step, and the live tests that wait on slice 223 (`stage_harness.py`, `test_answering_run.py`; restore from `ed6041a`).
- Slice 132: the routing engine: `--routing-table`, the setting `routing_table_path`, the shipped table, `amoeba inspect routing-decisions`, the run time bounds and the `run_overrun` escalation. The store keeps the routing-decision, table-version and attempt-count tables, `awaits_routing` and `drive_until_step`, unwritten by the Runner.
- Slice 132: the resolution decisions `retry`, `accept`, `handled` and `rerun` (rejected `unknown_decision`), and the rejection codes `not_at_loop`, `usage_limit_pause`, `checkpoint_unknown`, `interactive_checkpoint` and `decision_not_applicable`.
- Slice 132: the `merge_policy` key of the project config (an entry with any key beside `pipeline` and `params` fails to load), the `-p merge=false` launch parameter, and merge observation. A pipeline that merges is a pipeline that merges.
- Slice 132: the CF pointer write (`cf set slice`), its read-back and `pointer_moved`; CF gate reads (`cf status`), the ungate hatch checks and the `cf_gate_accept_disagreement` check; the lifecycle step map, human steps and step completion.
- Slice 132: the fault kinds `pointer_write_failed`, `pointer_moved`, `run_overrun`, `cf_gate_blocks` and `pending_decision`.

### Fixed

- Slice 101 (code review): `create_node` and `update_node_status` refuse blocked statuses, so `block()`/`resolve()` are structurally the only writers of blocked state.
- Slice 101 (code review): schema-level invariant violations raise `StoreIntegrityError` instead of a raw `sqlite3.IntegrityError`; `open_temporary()` closes its connection on a failed migration, matching `open()`.
