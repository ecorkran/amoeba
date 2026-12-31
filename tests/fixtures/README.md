---
docType: reference
purpose: Provenance of the real upstream fixtures the readers are tested against
dateCreated: 20260921
dateUpdated: 20261228
---

# Upstream fixtures

Every file here is **byte-real upstream output**, copied unmodified from a live
system. None is a hand-written approximation. A parser tested only against
invented data provides false confidence, so the Squadron and Context Forge
readers are tested against these.

Each entry records **the date the fixture was captured**. No upstream version
number is recorded or pinned, deliberately: Squadron and Context Forge both move
without semver, this slice depends on *shapes* rather than versions, and no code
compares an upstream version number. A fixture whose shape stops matching
reality is a reason to recapture it and revisit the reader — a version bump on
its own is not.

**No secrets are present.** The files were scanned before being committed. Nothing was
redacted, so every file has the exact shape the reader meets in production. The
exceptions are `claude/`, `gh/` and `registries/`, whose sections say what was taken
out.

## `claude/` — Claude Code's reply to the judge

Captured **20261227** from Claude Code 2.1.357 (a dated observation, not a pin) with the
options `ask_model` gives and a prompt that asked for one verdict:
`claude -p --model sonnet --tools "" --strict-mcp-config --no-session-persistence
--output-format json`. In `print_result.json` the session id and the message id are
replaced with zeros, and `credential_expires_at` is removed. It held no path.

The `.jsonl` files were captured **20261228** from the same version, with the look-ups'
server (`python -m amoeba.look_ups`) on a repo made for it, and the options of a
judgement: `--tools "" --restricted --setting-sources "" --disable-slash-commands
--strict-mcp-config --mcp-config … --allowedTools "mcp__look_ups__*"
--no-session-persistence --output-format stream-json --verbose --max-budget-usd …`.

| File | The call | Exit |
| --- | --- | --- |
| `look_ups.jsonl` | two look-ups asked together, and a reply | 0 |
| `killed.jsonl` | killed with one look-up answered; the other asked a port that never answers | killed |
| `cost_limit.jsonl` | `--max-budget-usd 0.0001` | 1 |
| `no_server.jsonl` | the server was given no `until`, so it did not start | 0 |

Ids are replaced with zeros, but for a last figure that tells one tool call from
another. The temporary directory is replaced with `/tmp/demo`. `rate_limit_info` and the
signature of a thought are emptied, and `credential_expires_at` is removed.

## `gh/` — GitHub's command-line program

Captured **20261228** from `gh` 2.102.0 (a dated observation, not a pin) against the
public repo `cli/cli`, with the arguments of `upstream/github_cli.py`. A `.json` file is
stdout with exit 0, and a `.err` file is stderr with empty stdout. The text (`body`) of
`issue_is_a_pr.json` was taken out; nothing else was edited.

| File | Command | Exit |
| --- | --- | --- |
| `pr_merged.json`, `pr_list.json` | `pr view 15431`, `pr list --state=all --limit=10` | 0 |
| `issue_closed.json`, `issue_is_a_pr.json` | `issue view 15390`, `issue view 15431` (a pull request's number) | 0 |
| `runs.json`, `runs_branch_none.json` | `run list --limit=10`, the same with a branch that is not there | 0 |
| `releases.json` | `release list --limit=100` | 0 |
| `pr_gone.err`, `issue_gone.err` | a number that is not there | 1 |
| `repo_gone.err`, `issue_repo_gone.err` | a repo that is not there | 1 |
| `refused.err` | any, with a `GH_TOKEN` that GitHub refuses | 1 |
| `not_signed_in.err` | any, with no sign-in | 4 |

## `registries/` — PyPI and npm

Captured **20261228** with the requests of `upstream/registry_read.py`. The two
`*_no_such_package.json` are the replies with status 404, unedited.

| File | Request | Taken out |
| --- | --- | --- |
| `pypi_requests.json` | `https://pypi.org/pypi/requests/json` | the description, two e-mail addresses, and all versions but four, of which 2.32.0 is yanked |
| `npm_left_pad.json` | `https://registry.npmjs.org/left-pad`, npm's short form | all versions but two |

## `cf/` — Context Forge plan reads and config

Captured **20261023** from `cf` 0.19.17 (a dated observation, not a pin) against
this repository's CF project, unedited. Each is the output of one command with
`-p <this repository's CF project id>`:

| File | Command | Stream |
| --- | --- | --- |
| `list_initiatives_a.json` | `cf list initiatives --json -a` | stdout, exit 0 |
| `list_slices_120.json` | `cf list slices 120 --json` | stdout, exit 0 |
| `list_slices_100.json` | `cf list slices 100 --json` | stdout, exit 0 |
| `list_slices_error.json` | `cf list slices 140 --json` | **stderr**, exit 1; stdout is empty |

Captured **20261228** from `cf` 0.19.37, the same way and unedited: `list_slices_320.json`
(`cf list slices 320 --json`) and `list_tasks_320.json` (`cf list tasks 320 --json`),
both stdout with exit 0. A slice with no task file, 323 on, is not in the second. For an
initiative with no slice plan `cf list tasks` prints the same error document.

The error document for an initiative with no slice plan is written to **stderr**,
not stdout. The slice 123 design says only "exits 1 with `{"error": true, …}`".
`list_slices_error.json` holds that stderr text. Initiative 120 reports
`status: complete` with `isChecked: false` in `list_initiatives_a.json`.


`config/` holds the captured `cf config get <key> --json` documents the target read and the gate stub use.

`gate/` (slice 325) was captured **20261231** from `cf` 0.19.39 in an invented project
with its own data directory (`CONTEXT_FORGE_DATA_DIR`) and `workflow.review_enabled`
on. Edited: the paths and the names of the decisions are invented, and the context in
`open.stdout.json` is cut to 200 characters.

| File | Command | Stream |
| --- | --- | --- |
| `open.stdout.json`, `open.stderr.txt` | `cf build --phase 5 --instruction 5 --slice 102-slice.clears --json` | both, exit 0 |
| `refused.stderr.txt` | the same of a slice whose review says FAIL | **stderr**, exit 1; stdout is empty |
| `other_error.stderr.txt` | the same with `--slice 101`, a bare number | **stderr**, exit 1; stdout is empty |
| `validate_two_open.json` | `cf validate design FILE --json` of a design with two `pending-pm` decisions | stdout, exit 1 |
| `validate_none_open.json` | the same of one with none | stdout, exit 0 |

## `sq_outcomes/` — `sq runs wait --json` documents

Captured **2026-10-24** with `sq runs wait --timeout 0 --json <run id>` (read-only)
on local runs, each file byte-for-byte as printed (stdout only). Squadron 0.23.7, a
dated observation, not a pin. The run ids were chosen by inspecting the documents,
not by name. Nothing was edited; the documents hold repository-relative paths and
run text, no credentials. The exit code is the outcome's (`completed` 0, `failed` 1,
`paused` 3).

| File | Run | What it shows |
| --- | --- | --- |
| `failed_artifact_missing.json` | `run-20261017-p4-256e7396` | A failed run with `failure` (`artifact_missing`, step `design-0`, a long `message`) |
| `paused_awaits_human.json` | `run-20261016-p56-6f6dfbbb` | A paused run with `checkpoint` (`awaits_human`, step `branch-10`, null `round` and `review_file`) |

### Composed `sq_outcomes/` fixtures (not captures)

The three `composed_*` files are **not** byte-real. They carry the shapes added in
Squadron 0.24.9 (`checkpoint.question`, `checkpoint.resets_at`, `failure.agent_text`),
and no run that produced them could be captured without a paid run. Composed
**2026-10-29** from the producer, `src/squadron/pipeline/run_outcome.py`
(`_checkpoint`, `_agent_question`, `_usage_limit_resets_at`, `_failure`), on top of
the real `paused_awaits_human.json` and `failed_artifact_missing.json`. Recapture
them from a real run when one pauses or fails this way.

| File | What it shows |
| --- | --- |
| `composed_paused_agent_question.json` | `checkpoint.kind` `agent_question` with a `question` |
| `composed_paused_usage_limit.json` | `checkpoint.kind` `usage_limit` with a UTC-offset `resets_at` |
| `composed_failed_agent_text.json` | `failure` `artifact_missing` with `agent_text` |
