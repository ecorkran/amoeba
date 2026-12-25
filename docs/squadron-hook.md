---
docType: reference
layer: project
project: amoeba
audience: [human, ai]
description: How Squadron's pause command is wired to amoeba handle-pause, and what the hook needs.
dateCreated: 20261110
dateUpdated: 20261225
status: complete
---

# Squadron hook

When a run stops on an agent's question, Squadron can start a command. `amoeba
handle-pause <run_id>` is that command: it answers the question from the member's
committed rules, plan and PM precedent and resumes the run, or records the question as
waiting on the PM. This file says what the wiring must satisfy. The CLI is in
`cli-contract.md`.

## What to configure

- **The command.** Configure `amoeba handle-pause <run_id>`, run in the run's own
  directory. Squadron supplies both the run id (as the command's last argument) and the
  directory (Squadron #302, `pipeline.on_pause_command`). The configuration line:

  ```bash
  sq config set pipeline.on_pause_command "amoeba handle-pause"
  ```

  Squadron splits the value like a shell line and runs it without a shell, so `amoeba`
  must be on the `PATH` the pausing `sq run` has.
- **User-level or per-project.** The line above writes the user-level config
  (`~/.config/squadron/config.toml`), configured once. The first pause in a
  Context Forge project that is in no program registers it, exactly as a bare
  `amoeba add` in its checkout would (a one-member program named after the project,
  the default rules), and is then handled. A pause outside every Context Forge project
  skips as `not_a_project`. To hook only some repos,
  run `sq config set --project pipeline.on_pause_command "amoeba handle-pause"` from
  each one instead; that writes the repo's `.squadron.toml`.
- **Which repos.** Every Context Forge project the hook fires in becomes a member at
  its first pause. To keep a repo out, give it no hook: set the hook per project
  instead of at user level. `not_in_program` now appears only when that registration is
  rejected, and its detail says why.
- **The opt-out.** A run started with `sq run --no-pause-hook` does not start the
  command. A PM who watches a run and will answer it personally passes this flag. Amoeba's
  own answering runs always pass it (`PAUSE_COMMAND_OPT_OUT_FLAG` in
  `operations/answering_run.py`); a pause that does reach `handle-pause` from an
  answering run is skipped as `answering_run`.
- **A hand call.** Run by hand, `amoeba handle-pause <run_id>` must run in the run's own
  checkout. For a run started on `sq` 0.24.24 or later the run file records where the
  run started, and a call from any other directory is skipped as `wrong_checkout`
  (the detail names both directories) and writes nothing. For a run started on an older
  `sq` nothing confirms the directory, so a call from another directory resumes the run
  there; the result's `checkout` field says where the question was claimed.
- **The environment.** The hook's environment must reach `sq`, `cf`, `git` and the
  model credentials the answering pipeline uses: `handle-pause` starts the answering
  run and the resume as children that inherit it.

## What a missed hook looks like

A pause for which the hook never ran leaves no row. The machine finds it by itself: it
reads its Squadron runs and reports them every `machine_report_seconds` (180 to start
with; `config-contract.md`), and nobody has to run `amoeba status` for that. The page and
`amoeba needs-you`, on any joined machine, then list the pause with the command to run in
the run's checkout: `amoeba handle-pause <run_id>` handles one late. `amoeba status` on
the run's machine reads the runs at once.

The report is made by a session's tick, by any `amoeba` command, or by `amoeba view` on a
machine with no hub. A joined machine with no session open where no command runs reports
nothing until one does; the list shows how old each machine's last report is.

A hook that ran and did nothing, or failed, leaves a line: every `handle-pause` call is
appended to `<state home>/logs/calls/<UTC date>.jsonl`, an error exit and a `ConfigError`
included (format in `cli-contract.md`). `status` shows the newest line for each
`unhandled` or `claim_stale` run as `last_call`, which says why the hook missed.

A held question (slice 242: the question's last line names a request this repo sent,
and that request is still open) needs no further hook call. The hook's one call holds
it, and Amoeba starts `handle-pause` for it itself once the request ends. `status`
shows it as `waiting_on_request`, with the newest calls-log line for it as `last_call`.

## On a joined machine (slices 260, 262)

On a machine joined to a hub (`amoeba join`; a `client.yaml` is in the config home),
`amoeba handle-pause` runs here as it does on its own: it polls the run, gathers with
`cf`, reads the run file and runs the answering run on this machine. Each store
transaction it makes is one door call to the hub, and the hub's settings (answering
models, limits, waits) come back with the first one, so no local `config.yaml` is read.
The calls log, the scratch and every log stay on this machine.

When the hub does not answer, `handle-pause` stops at the first step that gets no reply,
after one call bound (43 seconds), with exit 3 and the error as its calls-log line, and
starts nothing more. What it leaves is handled by this machine's next call once the hub
is back: no row yet shows the run under **Needs you** with the command to run; a
`claimed` row goes stale and is started again; an answered row's resume claim runs out
and is handed out again; a held row is started when its request ends. `amoeba wake-run`
and `amoeba resume-run` run the same way.
