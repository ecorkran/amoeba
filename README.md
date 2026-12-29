# Amoeba: a tool that answers a paused run's first-level questions and keeps the record

Amoeba is a tool that agents and pipelines call. When a Squadron run pauses on a question, Amoeba answers it from the project's own rules, plan and the PM's earlier answers when those settle it, and records every answer and every decline, across a program of repos (a group of related repos). Questions those sources do not settle wait for the PM. It has no process of its own, and Squadron never needs it.

## For agents

If you are an agent session, use the `amoeba-mcp` server (`docs/mcp-server.md`) or the `amoeba` command with `-j`. You want it when the PM asks what is waiting, wants to answer a waiting question, wants to know what was decided while away, or wants a repo registered. Start with `needs_you` (what needs the PM), then `answer` with a decision the PM actually gave, never one you composed. The server's own instructions carry the same map of tools.

## What exists now

The `amoeba` command, backed by one SQLite store. Its commands (`docs/cli-contract.md`) are `add`, `rm`, `list`, `handle-pause`, `answer`, `dismiss`, `retract`, `needs-you`, `status`, `decisions`, `mark-read`, `activity`, `report-release` and `changes`. Each prints text for a person and, with `-j`, the JSON result an agent reads. `amoeba add` registers a repo with no other flag; `amoeba needs-you` shows what waits on you everywhere, `amoeba status` one scope with its runs, `amoeba activity` what happened everywhere, and `amoeba list` the members in scope and what is registered. A member reads rules files with no setup (`docs/rules.md`). There is no resident process: each command is a short run, and Squadron never needs Amoeba.

- `amoeba.answering`: the answering pipeline (`answering.yaml`), the passages it reads and their citation check, the six-check decision on whether an answer stands, and the answer screen.
- `amoeba.committed_files`: the rules, plan and program files of a checkout, read at a commit and cut into passages.
- `amoeba.upstream`: bounded readers of what other tools say (`cf`, `git`, `sq`), and the argv for starting and resuming an `sq` run.
- `amoeba.store`, `amoeba.operations`, `amoeba.cli`: the store and its migrations, the operations, and the command line.
- `amoeba.mcp`: `amoeba-mcp`, the same operations as MCP tools for an agent session (`docs/mcp-server.md`: install, register, timeouts).

## Where things live

- **Config home**, `~/.config/amoeba/`: `config.yaml`, the one file you edit (`docs/config-contract.md`).
- **State home**, `~/.local/state/amoeba/`: everything Amoeba writes. The store `amoeba.sqlite3`, `answering/` scratch, and `logs/` (answering, resume, `calls/<date>.jsonl`). Old scratch and logs are pruned after `prune_after_days`; the store's rows are kept.
- `$AMOEBA_HOME`, when set, is both homes. `XDG_CONFIG_HOME` and `XDG_STATE_HOME` are ignored.
- An install from before slice 228 kept its state in the config home. This release does not move it: every command stops with an error that names the release that does.

## Installing

```
uv tool install amoeba-ai
```

Then set the machine up, once:

```
amoeba init
```

It writes the starter config, creates the store and adds Amoeba's Claude Code hooks to `~/.claude/settings.json`: the stand-in, `record-said` and `report-turn`. It is safe to run again. `amoeba init --remove-hooks` takes the hooks out.

With the `record-said` hooks, what you type in a Claude Code session, and what you choose in its question dialogs, is stored with the question the agent had asked. It is kept in Amoeba's store (`~/.local/state/amoeba/`, or the hub's store on a joined machine) for `said_keep_days` days, 30 in the starter config.

The package is `amoeba-ai` on PyPI; it installs the `amoeba` and `amoeba-mcp` commands. Amoeba calls `sq` (Squadron) and `cf` (Context Forge), which are installed separately.

## Updating the installed amoeba

The release skill runs this as its last step. To run it by hand, from the main checkout:

```
uv run python scripts/update_live.py update
```

It backs up the store and config, appends any config key the new code needs (from the config contract's example), installs the released version from PyPI (never a build of the checkout), migrates the store, then checks the schema version, integrity, foreign keys, member count and the `amoeba-mcp` tool list. If any check fails it restores the backup and the previous install itself, and exits 1. It lists the running `amoeba-mcp` servers at the end: they run the old code until their client sessions restart.

```
uv run python scripts/update_live.py restore
```

puts the newest backup back later. Only the latest backup set is kept, in `~/.local/state/amoeba/backups/`.

The first run needs `--previous <commit>`, because nothing has recorded which commit the installed amoeba was built from. Every later run reads it from its own record.

## Hosting the hub

To share one store across machines, run the hub on a Linux host with Docker and join the other machines to it. No checkout is needed:

```
uv tool install amoeba-ai
amoeba hub init --address <host:port> --backup-dir <dir>
cd ~/amoeba-hub && docker compose up -d --build
```

### Updating the hub

On the hub host, then `uv tool install --upgrade amoeba-ai` on each joined machine:

```
uv tool install --upgrade amoeba-ai
amoeba hub init
cd ~/amoeba-hub && docker compose up -d --build
```

Joining machines, backups, going back a version, moving the hub and what to check when it won't start are in [docs/hub-setup.md](docs/hub-setup.md).

## What each session is doing

`amoeba status`, `amoeba list sessions` and the browser page show each live session's state, with one line and its age: `working`, `waiting on you`, `idle`, `silent` (it said `working` longer than `session_silent_seconds` ago, an hour in the starter config) or `no report`. In Claude Code the hooks report it at each turn's start and end, around a question dialog and at a permission prompt. An agent on any client reports with the MCP tool `report_state`, when it starts a piece of work and before it ends a turn that needs you. `amoeba session ID` shows one session: its reports, what you typed in it, and its checkout's questions and runs.

## The browser page

`amoeba view` signs a browser in to a page of your machines and their live sessions. On a joined machine it prints a one-time link and the hub's certificate fingerprint (compare it when the browser warns), and opens the page the hub serves at `/view/`. On a machine with no hub it serves the same page on `127.0.0.1` until Ctrl-C. `amoeba view --sign-out-all` ends every sign-in. The page is built from `page/` (`pnpm --dir page install && pnpm --dir page build`) before a wheel is built; opening it, a lost laptop and going back a version are in [docs/hub-setup.md](docs/hub-setup.md).

## Where the design lives

- Concept: `project-documents/user/project-guides/000-concept.amoeba.md`
- Architecture: `project-documents/user/architecture/220-arch.program-tool.md`
- Slice plan: `project-documents/user/architecture/220-slices.program-tool.md`
- The code audit that decided what stayed: `project-documents/user/analysis/220-analysis.code-audit.md`

## Checks

```
uv run ruff format --check .
uv run ruff check .
uv run pyright
uv run python scripts/run_tests.py all
```

The last runs the whole suite in groups side by side, in about a third of the time of a bare `uv run pytest`, which runs the same tests. CI gives each group its own machine.

The live tier runs the real shipped pipeline through `sq` with real models, so it spends money and is never part of a bare `uv run pytest`. It needs `sq` and `cf` on `PATH`, a provider key in the shell, and these variables, which have no defaults:

- `AMOEBA_LIVE_ANSWER_MODEL`: the Squadron model alias for the answer step
- `AMOEBA_LIVE_CHECK_MODEL`: the alias for the check step
- `AMOEBA_LIVE_MAX_COST_USD`: the cost cap of one run, above zero

```
uv run pytest tests/live/answering
```

### Measuring the stand-in

For the development of this repo only, and not in the package: `uv run python -m replay` puts past hand-offs before the turn-end stand-in's judge again and counts its wrong orders and needless questions.

```
uv run python -m replay build
uv run python -m replay label --max-cost 10
uv run python -m replay run --sample --model sonnet --seconds 90 --judge-cost 0.5 --max-cost 60
```

`build` collects the hand-offs from the old day logs, the cases and the transcripts. `label` has a stronger model work out the right answers. Both `label` and `run` ask real models, so they spend money, up to `--max-cost`; `--judge-cost` is the most that one judgement may cost. In `run` the judge looks things up in the repo as it stood then, and everything else is unknown to it. The set is in `~/.local/state/amoeba/replay/`. It holds private text and never enters a repo. `clear --yes` deletes it.
