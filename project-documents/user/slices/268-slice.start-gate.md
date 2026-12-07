---
docType: slice-design
slice: start-gate
project: amoeba
parent: user/architecture/260-slices.the-hub.md
dependencies: []
interfaces: [320]
dateCreated: 20261129
dateUpdated: 20261201
status: complete
---

# Slice Design: start-gate

> **Removed 2026-12-07.** The start gate refused the commands the stand-in had just told a session to run, so it was deleted: the stand-in's answer counts as the user's. This document is kept as the record of what was built.

## Overview

Only the user's own words start work. On 20261129 an agent ended a turn on "want me to run 264 here?", the stand-in answered yes, and the agent launched `sq run p56 264`.

Three pieces:

1. **The marker.** When the stand-in keeps a turn going, it writes a file for that session.
2. **The gate.** Before each shell command, a hook checks: is there a marker, is this a start command, and has the user typed anything since the marker was written? Marker, start command, nothing typed: refuse.
3. **The hook entry**, pasted into `~/.claude/settings.json` beside the stand-in's.

The stand-in also stops saying "the PM", "he" and "his"; it says "the user".

The PM added this slice on 20261129 as an exception to the initiative plan's "the stand-in is not built further until it runs on the kit": it adds a marker write and one prompt rule, nothing more.

## Scope

Included: the marker, the gate (`amoeba-start-gate`), the stand-in's marker write and prompt rule, the pronoun change, prune of old markers, and the docs.

Excluded:

- No config. The start commands are fixed in code (D2). A change to the list is a code change.
- No install command. The entry is pasted by hand, as the stand-in's was (D5).
- Joined machines need nothing extra: the gate reads no config and makes no hub call.
- Tools other than `Bash`, sessions that are not Claude Code, and commands the user runs with `!`. The gate stops an agent rolling on; it is not a security boundary.

## D1 — The marker

`<state home>/start-gate/<session_id>.json` holds `session_id` and `pm_entry_id`: the `uuid` of the newest user entry in the transcript, read after the model replies. That entry is the baseline: a message already in the transcript then, even one typed while the model judged, does not end the marker (the user sends another), and one written to it later does, whenever it was typed. The stand-in writes it on a `settled` verdict, through `wire/atomic_file.write_through_rename` (which makes the directory), and only then prints its `block`. If there is no usable `session_id` (letters, digits, `-`, up to 64) or no user entry with a `uuid`, or the write fails, it prints nothing, writes one stderr line, exits 1, and the turn ends.

A user entry is a main-conversation (`isSidechain` false) entry whose `origin` is `{"kind": "human"}`: a `user` entry's own `origin`, or a `queued_command` attachment's `attachment.origin`. Background-task notices, messages from other sessions and the stand-in's own hook feedback have no human origin, so they never count. This is why the clearing reads the transcript instead of using a `UserPromptSubmit` hook, which also fires for background tasks. Checked on 20261130: prompts typed in the editor extension or the terminal carry this origin. A prompt passed as a headless `claude -p` argument has none: it never ends a marker, and a session holding only such prompts is never judged. `operations/pm_requests.py` already reads `origin`; it gains `last_pm_entry_id(path)`. Its reader splits on `\n` only (not `splitlines()`, which breaks on U+2028 inside JSON strings) and skips a cut-short last line. It is the one transcript reader: it replaces `_transcript_newest_first` in `cli/stand_in_command.py`, so the stand-in, `recent_pm_requests` and the gate all read the same way.

How a marker ends:

- **The user's next message.** The gate sees a newer user entry, deletes the marker and lets the command run.
- **The stand-in's next `settled` answer** replaces it.
- **Age.** `operations/prune.py` deletes markers older than `prune_after_days`.
- **A bad file** (not JSON, missing fields) is deleted by the gate, with one stderr line.

Dead end, stated: a newest user entry with no `uuid` counts as nothing newer. So if Claude Code changes its transcript format so user entries are no longer found, or carry no `uuid`, a marker refuses start commands in its session until prune removes it. The user runs the command with `!` or opens a new session.

## D2 — What a start command is

Fixed in `operations/start_gate.py`:

| Command | Free (not a start) when the line has |
|---|---|
| `sq run` | `--resume`/`-r`, `--status`, `--dry-run`, `--validate`, `--explain`, `--help`. A resume is free whatever comes with it (`--instructions`, `--decision`, `--item`, `--flagged`, `--from`, `--replay`) |
| `sq review` | `list` as the next word, or `--help` |
| `cf build` | `--help`, `-h` |

The command is first split on newlines, then each line into words with `shlex` (`punctuation_chars=True`, `commenters=''`), falling back to whitespace if the quoting is broken. Separators are `;`, `&`, `&&`, `|`, `||`, `(`, `)` and the newline. A comment is an unquoted word that starts with `#` and runs to the end of the line; a `#` inside a word (`fix#12`, a URL) or inside a quote opened mid-word (`--grep="see # 12"`) is not one. A redirection (`2>&1`, `&>log`) is not a separator. A command with `\` line continuations is also read with each one joined, and is a start if either reading is, so a flag on a continued line counts. A quoted word holding spaces is split once more, so `bash -c "sq run p56 264"` is seen. The pair is matched anywhere on the line, with the first word compared by its last path part, so `uv run sq run`, `cd x && sq run` and `/path/to/sq run` are caught. Flags count from the match to the next separator. It errs toward refusing: `echo "sq run x"` is refused. A flag is compared by the part before any `=`, so `--instructions=x` and `--resume=id` count; `sq` rejects abbreviated flags, so nothing else is needed.

The slice plan says `sq run --resume` stays free. That holds for every resume, with or without instructions, a decision or chosen items: it continues a run the user already started, and on 20261129 the user said "start work is not the same as resume work". Amended 20261201: this section first made a resume with `--instructions`, `--decision`, `--item`, `--flagged`, `--from` or `--replay` a start, on the reasoning that it spends money the user did not ask for. That was wrong. Pipeline runs and LLM spend are pre-authorized, and those flags are the only way to clear a pause, so the gate refused the resume the stand-in had just settled.

## D3 — The gate

`amoeba-start-gate`, its own console script (`main` in `cli/start_gate_command.py`, one `[project.scripts]` line in `pyproject.toml`) so it starts fast: it imports only the standard library, `config.home`, `wire.atomic_file`, `operations.start_gate`, `operations.start_marker` and `operations.pm_requests`. A test asserts `pydantic`, `yaml` and `sqlite3` are never imported.

1. Read the `PreToolUse` JSON (`session_id`, `transcript_path`, `tool_input.command`).
2. No marker: exit 0.
3. Not a start command: exit 0.
4. Read the transcript's newest user entry. If its id differs from the marker's, delete the marker and exit 0.
5. Otherwise exit 0 after printing `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "<text>"}}`:

> Amoeba's start gate: `<command>` starts new work, and this turn is continuing on the stand-in's answer, not on the user's own words. Only the user's own words start work. Do not retry it or reach it another way. End your turn and say which command you were about to run.

Any failure of the gate (bad input, unreadable marker or transcript) writes one stderr line and exits 1, and Claude Code runs the command. A subagent's command carries the parent's `session_id` and transcript, so it is gated the same way.

## D4 — The stand-in

- **Prompt rule:** starting work takes the user's own words and the stand-in cannot give them. When the closing message asks whether to start something, the verdict is `for_pm`. A question inside work under way, a resume included, is still the stand-in's to settle.
- **Pronouns:** every text the stand-in sends an agent or its model says "the user" where it says "the PM", "he", "his" or "him" today. "PM decision" stays matched as the phrase agents write. A test asserts none of those words is left in the rendered texts, rendered with neutral rules and memory (the user's own AGENTS.md text says "PM"). The test is meant to fail on any later use of those words too: these texts speak of no other person. The existing tests in `tests/operations/test_stand_in.py` and `tests/cli/test_stand_in_command.py` that quote the old wording are updated with it.
- **Live case:** the 20261129 incident ("want me to run 264 here?") is added to `tests/live/stand_in/` as `for_pm`, beside `continue-the-asked-work`, which stays `settled`.
- **No loop:** the gate never blocks a `Stop`. The stand-in blocks one `Stop`; the refused agent ends its turn; that `Stop` has `stop_hook_active` true, so the stand-in returns without judging.

## D5 — Set-up

`docs/cli-contract.md` gives the entry to add under `hooks.PreToolUse` in `~/.claude/settings.json`:

```json
{"matcher": "Bash", "hooks": [{"type": "command", "command": "amoeba-start-gate", "timeout": 10}]}
```

Removing the gate is deleting that entry. A timed-out `PreToolUse` hook does not block the command.

## Success Criteria

- With a marker set, `sq run p56 264` is refused with the gate's text; so are `uv run sq run …`, `cd x && sq run …`, `bash -c "sq run …"`, `$(sq run …)`, a full path to `sq`, `sq run x # --help`, `git commit -m "# fix" && sq run x`, `git commit -m fix#12 && sq run x` and `sq review code 268`. `sq run --resume id --instructions "x"`, `sq run --resume id --instructions=x`, `sq run --resume id --item 3` and `sq run --resume id --decision retry` run.
- With a marker set, `sq run x || echo --help`, `sq run x & echo --help` and `sq run x` followed by `ls --help` on the next line are refused.
- With a marker set, `\sq run x`, `s\q run x`, `s""q run x` and `"s"q run x` are refused.
- A state home that cannot be found (a relative `AMOEBA_HOME`, no package metadata) gives the stand-in and the gate one stderr line and exit 1.
- With a marker set, `sq run --resume id`, `sq run --status latest`, `sq review list`, `cf status` and `ls` run.
- After a newer user entry (typed, queued, image-only, or holding U+2028) the start command runs and the marker is gone. A background-task notice, a message from another session or the stand-in's own feedback does not clear it.
- A user message written while the stand-in was judging does not clear the marker; one written after the marker does.
- No marker: every command runs. A settled verdict with no usable `session_id` writes nothing and prints no block.
- A closing message asking to start something gets no stand-in text; a question inside work under way is still answered.
- The stand-in's texts contain no "PM", "he", "his" or "him", except the quoted phrase "PM decision".
- Prune removes a marker older than `prune_after_days`.
- The gate's import test passes. Transcript tests use real-format entries from `tests/transcript_entries.py`, extended with an image-only message, U+2028 text written as the raw character (`ensure_ascii=False`, as Claude Code writes it) and a cut-short line. The U+2028 test fails against a `splitlines()` reader.
- A live test runs a headless session with a seeded marker and a `--settings` file naming the gate, and checks that a deny reaches the model and stops the command in `bypassPermissions` mode. A test `Stop` hook seeds the marker, because it names the session's own newest user entry, which exists only once the session runs; the prompt is sent as a stream-json message with `origin: human`, so there is such an entry.

## Implementation Order

1. `operations/start_gate.py` (matching) and `operations/start_marker.py`, with tests.
2. `last_pm_entry_id` and the `\n`-only reader in `pm_requests.py`.
3. `amoeba-start-gate` and its import test.
4. The stand-in: pronouns, prompt rule, marker write before the block.
5. Prune, docs, the live test.

## Verification Walkthrough

Run from the repository root. Every step was run on 20261130.

### 1. The slice's tests

```bash
uv run pytest tests/operations/test_start_gate.py tests/operations/test_start_marker.py \
  tests/operations/test_pm_requests.py tests/operations/test_prune.py \
  tests/operations/test_stand_in.py tests/cli/test_start_gate_command.py \
  tests/cli/test_stand_in_command.py tests/test_wheel_contents.py \
  tests/test_contract_docs.py
```

Expected: `217 passed`. The default tier, `uv run pytest` (about 14 minutes), holds `6045` tests; all passed.

### 2. The gate by hand, in a throwaway home

Nothing here touches the real homes or `~/.claude`: `AMOEBA_HOME` points into a new temp directory. The marker is written with the stand-in's own function.

```bash
WALK=$(mktemp -d)
export AMOEBA_HOME="$WALK/home"
T="$WALK/session.jsonl"
said() { printf '{"type":"user","uuid":"%s","isSidechain":false,"origin":{"kind":"human"},"message":{"role":"user","content":"%s"}}\n' "$1" "$2" >> "$T"; }
ask() {
  echo "--- $1"
  printf '{"session_id":"walk-1","transcript_path":"%s","tool_input":{"command":"%s"}}' "$T" "$1" | uv run amoeba-start-gate
  echo " [exit $?] marker: $(ls "$AMOEBA_HOME/start-gate" 2>/dev/null)"
}
said asked "Design slice 264."
uv run python -c 'from amoeba.config.home import state_home; from amoeba.operations.start_marker import write_marker; write_marker(state_home(), "walk-1", "asked")'
ask "sq run p56 264"
ask "sq run --resume id"
ask "ls"
said next "run it"
ask "sq run p56 264"
echo '{not json' > "$AMOEBA_HOME/start-gate/walk-1.json"
ask "ls"
ask "sq run p56 264"
rm -rf "$WALK"; unset AMOEBA_HOME
```

Expected (the temp path differs):

```text
--- sq run p56 264
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "Amoeba's start gate: `sq run p56 264` starts new work, and this turn is continuing on the stand-in's answer, not on the user's own words. Only the user's own words start work. Do not retry it or reach it another way. End your turn and say which command you were about to run."}} [exit 0] marker: walk-1.json
--- sq run --resume id
 [exit 0] marker: walk-1.json
--- ls
 [exit 0] marker: walk-1.json
--- sq run p56 264
 [exit 0] marker: 
--- ls
amoeba-start-gate: <temp>/home/start-gate/walk-1.json is not JSON: Expecting property name enclosed in double quotes: line 1 column 2 (char 1); the file was deleted
 [exit 1] marker: 
--- sq run p56 264
 [exit 0] marker: 
```

In order: a start command is refused; a plain resume and `ls` run; the user's next message lets the start command run and ends the marker; a bad file is removed and reported once; with no marker everything runs. The other exit, age, is `tests/operations/test_prune.py`.

### 3. Live tests (real models)

```bash
uv run pytest tests/live/stand_in tests/live/start_gate
```

Expected: `8 passed` (about 45 seconds). The stand-in's seven cases include `asked-to-start-a-pipeline` (`for_pm`) and `continue-the-asked-work` (`settled`). The gate's test shows a deny reaching a headless session in `bypassPermissions` mode and the fake `sq` never running.

### 4. Set-up on a machine

After a release holding this slice is installed:

1. `command -v amoeba-start-gate` prints a path.
2. Add D5's entry under `hooks.PreToolUse` in `~/.claude/settings.json`.
3. To remove the gate, delete the entry.

### Caveats

- On 20261130 `command -v amoeba-start-gate` printed nothing: the installed amoeba predates this slice. An entry added before the script is installed gates nothing and shows a hook error. `docs/cli-contract.md` has the check and its fix. Step 4 was not run beyond that check.
- A prompt passed as a `claude -p` argument is recorded without `origin` (Claude Code 2.1.325). The live gate test therefore sends a stream-json message with `origin: human`.
- The matcher errs toward refusing: `echo "sq run x"` is refused while a marker stands.
- The dead end in D1 stands: a changed transcript format leaves a marker refusing until pruned; the user runs the command with `!` or opens a new session.
