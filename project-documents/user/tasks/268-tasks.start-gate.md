---
docType: tasks
slice: start-gate
project: amoeba
lld: user/slices/268-slice.start-gate.md
dependencies: []
projectState: The stand-in (Stop hook, `amoeba stand-in`) settles agents' hand-offs
  from the user's record; it has no idea whether a question asks to start new work.
  On 20261129 it answered "yes" to "run the 264 pipeline here?" and the agent started
  it. Nothing gates start commands.
dateCreated: 20261130
dateUpdated: 20261130
status: complete
turns: 44
promptTokens: 3800450
cachedTokens: 3668396
cacheWriteTokens: 131970
completionTokens: 48960
durationSeconds: 472.8
costUsd: 2.769298
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-5:
    rounds: 2
    costUsd: 2.7692980999999994
    completionTokens: 48960
revision_number: 1
---

# Tasks: start-gate (slice 268)

## Context Summary

- Working on slice 268, start-gate: only the user's own words start work.
- Three pieces (design D1–D5): a **marker** the stand-in writes when it keeps a turn going (`<state home>/start-gate/<session_id>.json`); a **gate**, `amoeba-start-gate`, a `PreToolUse` hook on `Bash` that refuses a start command (`sq run`, `sq review`, `cf build`, D2) while a marker stands and the user has typed nothing since; the **hook entry**, pasted by hand into `~/.claude/settings.json` and documented in `docs/cli-contract.md`.
- The stand-in also gets one prompt rule (asking to start something is `for_pm`) and stops saying "the PM", "he", "his", "him" in every text it sends; it says "the user".
- No config, no install command, no hub call. The gate imports only the standard library and five small `amoeba` modules, so it starts fast.
- Dependencies: none. Branch `268-slice.start-gate` from `main` (`git.integration_branch` is empty).
- Next planned slice: per `user/architecture/260-slices.the-hub.md`.

Code facts checked on 20261130 (the tasks rely on them):

- `src/amoeba/operations/pm_requests.py` (133 lines) takes an iterable of lines newest first; `_entries` skips undecodable lines and `isSidechain` entries; `_pm_words` returns `None` for an entry with no text, so an image-only message is not found by it today.
- `src/amoeba/cli/stand_in_command.py` (288 lines) reads the transcript twice: `_transcript_newest_first` (uses `splitlines()`) and `_last_message_from_transcript` (iterates the file). `run_stand_in` catches `StandInError`, `OSError`, `json.JSONDecodeError`.
- `src/amoeba/wire/atomic_file.py` `write_through_rename(path, data, mode)` makes the parent directory; a crash leaves `<path>.tmp`, replaced by the next write.
- `src/amoeba/operations/prune.py` `_Pass.run` prunes answering scratch and logs; `_entries`, `_older`, `_remove` are reusable. Prune runs at most hourly from `wiring_steps.py`, `wiring_pause.py` and `wiring_gather.py` (through the layout `wiring.py` binds), on joined machines too, against the local `StateLayout`.
- `amoeba/__init__.py`, `config/__init__.py`, `operations/__init__.py`, `wire/__init__.py`, `cli/__init__.py` are docstring-only; `config/home.py` imports only the standard library.
- Test rules enforced by tests: subprocesses only through `tests/process_containment.contained_popen` (`tests/test_process_containment.py`); child environments only through `tests/live_environment.process_environment` (`tests/test_environment_passing.py`); `tests/conftest.py` points `AMOEBA_HOME` at a fresh directory per test.

## Rule for existing tests

- Mechanical updates (a changed signature, a moved or deleted name, a pinned set, count or text) are made in the task that makes the change.
- A test changes what it asserts only where a named design decision reverses the behavior it pins; the implementer notes each such test under the task. Known examples: the stand-in tests quoting "PM"/"he"/"his"/"him" wording (D4, Task 10), and the settled-verdict tests in `tests/cli/test_stand_in_command.py`, whose hook input has no `session_id` and which now need one (D1, Task 11).
- Small conflicts (a name taken, a line bound) follow the repo's "Small conflicts never stop implementation" rule: smallest change that keeps the design's intent, update the design text, note it under the task.

Each implementation task ends with `uv run ruff format`, `uv run ruff check`, `uv run pyright` and the touched area's tests passing.

---

## Tasks

- [x] **Task 1: Start-command matching, `operations/start_gate.py`** (effort 3)
  - [x] Create `src/amoeba/operations/start_gate.py`, standard library only. Module docstring states the purpose and that it errs toward refusing.
  - [x] Define the D2 table once, as module-level constants: one frozen dataclass per rule (`program`, `subcommand`, free flags, flags that force a start, and for `sq review` the free next word `list`). A start-forcing flag wins over a free flag. Rules:
    - [x] `sq run`: free with `--resume`, `-r`, `--status`, `--dry-run`, `--validate`, `--explain`, `--help`; a start whenever `--instructions`, `--decision`, `--item`, `--flagged`, `--from` or `--replay` is present, even with `--resume`. A plain resume stays free on D2's stated basis: it is squadron's retry of the stopped step, continuing a run the user already started. `--producer-only`, `--max-cost`, `--param`, `--step-done` and `--verdict` were checked against squadron on 20261130 and pick no new work on a resume (`--producer-only` is ignored there: the stored run's setting applies): not in the list.
    - [x] `sq review`: free when the word after `review` is `list`, or `--help` is present.
    - [x] `cf build`: free with `--help` or `-h`.
  - [x] Public function `is_start_command(command: str) -> bool`, per D2:
    - [x] Split the command on `\n` into lines.
    - [x] Split each line into words with `lexer = shlex.shlex(line, posix=False, punctuation_chars="();<>|&`")`, then `lexer.whitespace_split = True` and `lexer.commenters = ""`. These settings are required: without `whitespace_split`, `fix#12` splits at `#`; `posix=False` keeps the quotes so step 3 can see them; the backtick in `punctuation_chars` keeps `` `sq run x` `` split. On `ValueError` (broken quoting) fall back to `line.split()`.
    - [x] Drop a comment: a word that starts with `#` (a quoted word starts with its quote, so it never counts) and everything after it on that line. Then strip the surrounding quotes from each remaining word.
    - [x] A quoted word holding spaces is split once more with the same splitter, so `bash -c "sq run p56 264"` is seen.
    - [x] Separators: `;`, `&`, `&&`, `|`, `||`, `(`, `)`, `` ` `` and the line end.
    - [x] A match is a word whose last path part (`PurePosixPath(word).name`) equals a rule's program, followed by the rule's subcommand. Matched anywhere in the line (`uv run sq run`, `cd x && sq run`, `/path/to/sq run`).
    - [x] Flags count only from the match to the next separator. A flag is compared by its part before any `=` (`--instructions=x`, `--resume=id`).
    - [x] The command is a start if any match on any line is a start.
  - [x] Keep functions under ~50 lines; split the splitter, comment removal and rule evaluation into helpers.
  - Note: three small additions beyond the text above, each so a start is not missed (design D2 updated to match): (1) a `#` word inside a quote opened mid-word (`--grep="see # 12"`) is not a comment, found by tracking open quotes along the line; (2) a redirection (`2>&1`, `&>`) is not a separator, while a punctuation run such as `);` still is; (3) a command with `\` line continuations is also read with each joined, and is a start if either reading is.

- [x] **Task 2: Tests for start-command matching** (effort 2)
  - [x] Create `tests/operations/test_start_gate.py`, parametrized.
  - [x] Starts (each from the design's Success Criteria and D2): `sq run p56 264`, `uv run sq run p56 264`, `cd x && sq run p56 264`, `bash -c "sq run p56 264"`, `$(sq run p56 264)`, `` echo `sq run x` ``, `/path/to/sq run p56 264`, `sq run x # --help`, `git commit -m "# fix" && sq run x`, `git commit -m fix#12 && sq run x`, `sq review code 268`, `sq run --resume id --instructions "x"`, `sq run --resume id --instructions=x`, `sq run --resume id --item 3`, `sq run x || echo --help`, `sq run x & echo --help`, `"sq run x\nls --help"`, `echo "sq run x"`, `cf build`, and a command with broken quoting holding `sq run`.
  - [x] Free: `sq run --resume id`, `sq run --resume=id`, `sq run -r id`, `sq run --resume id --producer-only`, `sq run --status latest`, `sq run --dry-run p56 264`, `sq run --help`, `sq review list`, `sq review --help`, `cf build --help`, `cf build -h`, `cf status`, `ls`, `echo fix#12`, an empty string.
  - [x] All pass.

**Commit**: `feat: add start-command matching for the start gate`

- [x] **Task 3: The marker, `operations/start_marker.py`** (effort 2)
  - [x] Create `src/amoeba/operations/start_marker.py`; imports only the standard library and `amoeba.wire.atomic_file`.
  - [x] Constants: `START_GATE_DIR_NAME = "start-gate"`, the session-id pattern (letters, digits, `-`, 1 to 64 characters), the marker suffix `.json`, the two field names (`session_id`, `pm_entry_id`).
  - [x] `StartMarker` frozen dataclass (`session_id`, `pm_entry_id`) and `MarkerError(ValueError)`.
  - [x] `marker_path(state_home: Path, session_id: object) -> Path`: `<state_home>/start-gate/<session_id>.json`; raises `MarkerError` when `session_id` is not a string that fully matches the pattern (`fullmatch`).
  - [x] `write_marker(state_home, session_id, pm_entry_id) -> Path`: JSON through `write_through_rename` with `PRIVATE_FILE_MODE` (it makes the directory). Raises `MarkerError` for a bad id; `OSError` passes up.
  - [x] `read_marker(path) -> StartMarker | None`: `None` when the file does not exist; `MarkerError` when it is not JSON, not an object, or a field is missing or not a string.
  - [x] `delete_marker(path)`: `unlink(missing_ok=True)`.
  - [x] Leftover state: a killed write leaves `<id>.json.tmp`; the next write of that session replaces it and prune removes it by age (Task 7). The gate never reads `.tmp` files.

- [x] **Task 4: Tests for the marker** (effort 1)
  - [x] Create `tests/operations/test_start_marker.py`: write then read round-trips; the directory is made; the file mode is `0o600`; a missing file reads `None`; not-JSON, a JSON list, and a missing field each raise `MarkerError`; `marker_path` rejects `None`, `""`, a 65-character id, `../x` and `a/b`; `delete_marker` on a missing file is silent.
  - [x] All pass.

**Commit**: `feat: add the start-gate marker file`

- [x] **Task 5: One transcript reader and `last_pm_entry_id`, `operations/pm_requests.py`** (effort 3)
  - [x] Add `transcript_newest_first(path: Path) -> list[str]`: read the file as bytes, split on `b"\n"`, decode each line as UTF-8, and drop a line that fails to decode (`UnicodeDecodeError`: a last line cut inside a multi-byte character); return the lines reversed. Never `splitlines()` (it breaks on U+2028 inside a JSON string). A last line cut elsewhere is skipped by the existing `_entries` JSON decode guard. Say both in the docstring.
  - [x] Add `last_pm_entry_id(path: Path) -> str | None`: the `uuid` of the newest main-conversation entry whose origin is `{"kind": "human"}` (a `user` entry's own `origin`, or a `queued_command` attachment's `attachment.origin`, D1) and whose content holds an `image` block or a text block that is not harness text (`HARNESS_BLOCK`). So an image-only message counts and an entry holding only harness text does not. Share the origin check with `_pm_words` through the existing `_from_human` and one content helper (DRY); `recent_pm_requests` behavior is unchanged.
  - [x] Add `last_agent_words(newest_first: Iterable[str]) -> str | None` in `pm_requests.py`: the text of the newest assistant entry that has text, walking past tool-only entries as `agent_words_before_last_request` does, through the existing `_entries` and `_agent_words`. Claude Code writes each content block as its own entry, so the newest assistant entry is often a `tool_use`.
  - [x] In `cli/stand_in_command.py`: delete `_transcript_newest_first`, `_text_blocks` and `_last_message_from_transcript`. `judge` calls `transcript_newest_first` (no transcript path still means no lines); `closing_message` falls back to `last_agent_words(transcript_newest_first(path))`, so the transcript has one reader and one JSON reading of it. Behavior change, stated: the fallback closing message is now stripped and skips sidechain entries, as `_agent_words` does; a transcript with no assistant text gives `""` as today (map `None` to `""`). Update callers and tests mechanically.
  - [x] Update the `pm_requests.py` module docstring to name the new functions and the `\n`-only rule.
  - [x] Extend `tests/transcript_entries.py`:
    - [x] `pm_image_only(uuid)`: a human-origin `user` entry whose content is one `image` block (base64 source), no text.
    - [x] `pm_harness_only(uuid)`: a human-origin `user` entry whose only content is an `<ide_opened_file>` text block.
    - [x] `transcript_lines` writes with `ensure_ascii=False`, as Claude Code does, so a U+2028 in text is the raw character in the file.
    - [x] `CUT_SHORT_LINE` (bytes): the first part of a `user` entry's JSON, cut mid-string; `CUT_MID_CHARACTER` (bytes): a `user` entry's JSON written with `ensure_ascii=False` (so the em dash is three raw UTF-8 bytes, not the escape `\u2014`), cut after the em dash's first byte.
    - [x] `write_transcript(path, *entries, tail=b"")`: writes the lines UTF-8 encoded and joined by `b"\n"`; a non-empty `tail` follows after one more `b"\n"`.

- [x] **Task 6: Tests for the reader** (effort 2)
  - [x] In `tests/operations/test_pm_requests.py`, `last_pm_entry_id` returns:
    - [x] the newest typed message's uuid (`pm_prompt`);
    - [x] a queued message's uuid when it is newest (`pm_mid_turn`);
    - [x] an image-only message's uuid;
    - [x] the uuid of a message whose text holds U+2028 written raw, when it is newest;
    - [x] the older human entry's uuid when `TASK_NOTIFICATION`, `PEER_MESSAGE`, `HOOK_FEEDBACK`, `TOOL_RESULT`, `pm_harness_only` or a sidechain user entry with human origin (`{**pm_prompt(...), "isSidechain": True}`, as `test_pm_requests.py` already builds one) is newer;
    - [x] the newest complete entry's uuid when `CUT_SHORT_LINE` ends the file, and when `CUT_MID_CHARACTER` ends it;
    - [x] `None` for a transcript with no human entry.
  - [x] A guard test asserts the U+2028 fixture file has more `splitlines()` parts than `split("\n")` parts, so the U+2028 case would fail against a `splitlines()` reader. A second guard asserts `CUT_MID_CHARACTER.decode("utf-8")` raises `UnicodeDecodeError`, so its case goes through the decode path, not the JSON one.
  - [x] `last_agent_words` returns the newest assistant text, returns that text when a `TOOL_USE` entry is newer than it (`TEXT`, `TOOL_USE`), and returns `None` when there is none.
  - [x] `recent_pm_requests` and `agent_words_before_last_request` tests still pass unchanged; `tests/cli/test_stand_in_command.py` passes (closing message from the transcript included).

**Commit**: `refactor: read transcripts through one newline-only reader with last_pm_entry_id`

- [x] **Task 7: Prune old markers, `operations/prune.py`** (effort 1)
  - [x] `_Pass.run` also prunes `layout.state_home / START_GATE_DIR_NAME` (imported from `operations.start_marker`): every file there older than the cutoff is removed with `_entries`, `_older`, `_remove`, so `.json.tmp` leftovers go too. The directory itself stays. A missing directory is nothing to prune (`_entries` already handles it).
  - [x] Update the module docstring's list of what is pruned.
  - [x] In `tests/operations/test_prune.py`, using its `_file` and `_prune` helpers: an old marker and an old `.json.tmp` are removed and counted; a young marker stays; no `start-gate` directory is no problem. All prune tests pass.

**Commit**: `feat: prune start-gate markers past prune_after_days`

- [x] **Task 8: The gate, `amoeba-start-gate`** (effort 3)
  - [x] Create `src/amoeba/cli/start_gate_command.py` with `main() -> int` returning the exit code, as `amoeba.cli.main:main` does (the console-script wrapper exits with it). It imports only the standard library, `amoeba.config.home`, `amoeba.wire.atomic_file`, `amoeba.operations.start_gate`, `amoeba.operations.start_marker` and `amoeba.operations.pm_requests`, all at module top.
  - [x] Steps, per D3:
    - [x] Read stdin JSON; require an object with string `session_id`, string `transcript_path`, and string `tool_input.command`.
    - [x] `marker_path(state_home(), session_id)`; `read_marker`. `None`: exit 0.
    - [x] `is_start_command(command)` false: exit 0.
    - [x] `last_pm_entry_id(Path(transcript_path))`. A found id that differs from the marker's `pm_entry_id`: `delete_marker`, exit 0. No id found counts as no newer entry (the D1 stated dead end: the marker refuses until prune or `!`).
    - [x] Otherwise print `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": <text>}}` and exit 0. The text is D3's, verbatim, with `<command>` replaced by the command; keep it as one module-level constant template.
  - [x] Failures, at the process boundary in `main`: bad input (`json.JSONDecodeError`, missing or wrong-typed fields, `MarkerError` from a bad `session_id`) or `OSError` reading the marker or transcript: one stderr line `amoeba-start-gate: <reason>`, exit 1, Claude Code runs the command. A bad marker file (`MarkerError` from `read_marker`): delete it, one stderr line, exit 1.
  - [x] Constants for exit codes and the hook field names, defined once in this module.
  - [x] `pyproject.toml` `[project.scripts]`: add `amoeba-start-gate = "amoeba.cli.start_gate_command:main"`; run `uv sync` so the script exists in `.venv/bin`.
  - [x] `tests/test_wheel_contents.py`: also assert the `amoeba-start-gate` entry point is in the wheel's `entry_points.txt`.
  - [x] `tests/test_import_boundaries.py` passes (cli → operations → wire is allowed).

- [x] **Task 9: Tests for the gate** (effort 3)
  - [x] Create `tests/cli/test_start_gate_command.py`, calling `main()` with stdin monkeypatched and transcripts written with `write_transcript` (Task 5). Markers are written with `write_marker` under the test's `AMOEBA_HOME` state home.
  - [x] Cases:
    - [x] No marker: `sq run p56 264` exits 0 with no output.
    - [x] Marker set, transcript's newest user entry equals the marker's: `sq run p56 264` prints the deny JSON (parse it; the reason contains the command and "Only the user's own words start work"); exit 0; the marker remains.
    - [x] Marker set: `sq run --resume id`, `sq review list`, `cf status`, `ls` exit 0 with no output, marker remains.
    - [x] A newer typed, queued, image-only, and U+2028 user entry each: the start command exits 0 with no output, and the marker is gone.
    - [x] A newer `TASK_NOTIFICATION`, `PEER_MESSAGE`, `HOOK_FEEDBACK` or `pm_harness_only` only: still denied.
    - [x] A transcript ending in `CUT_MID_CHARACTER` with no newer complete user entry: still denied, no traceback.
    - [x] A transcript with no human entry at all: denied (step 4 rule).
    - [x] Bad marker file (not JSON): exit 1, one stderr line, marker deleted.
    - [x] Not-JSON stdin, missing `tool_input.command`, an unusable `session_id`, a missing transcript file with a marker set and a start command: exit 1, one stderr line, no stdout.
  - [x] Import test: through `contained_popen` with `process_environment(os.environ, AMOEBA_HOME=<tmp>)`, run `sys.executable -c` code that imports `amoeba.cli.start_gate_command`, runs `main()` on a no-marker hook input from stdin, then prints whether `pydantic`, `yaml` or `sqlite3` is in `sys.modules`. Assert none is.
  - [x] All pass.

**Commit**: `feat: add the amoeba-start-gate PreToolUse hook`

- [x] **Task 10: Stand-in wording and the start rule, `operations/stand_in.py`** (effort 2)
  - [x] Rewrite every text sent to an agent or the model, `INSTRUCTIONS`, the section headings and fallbacks in `build_prompt`, `REASON_PREFIX` and `REASON_SUFFIX`, so "the PM", "he", "his", "him" become "the user"/"their"/"them". The quoted phrase "PM decision" stays as agents write it. `HANDOFF_PATTERN` and the `Verdict` values (`for_pm`) are unchanged.
  - [x] Add the D4 prompt rule to the `for_pm` list in `INSTRUCTIONS`: starting work takes the user's own words and the stand-in cannot give them; when the closing message asks whether to start something (run a pipeline, a review, a build), the verdict is `for_pm`. A question inside work already under way, a resume included, is still the stand-in's to settle.
  - [x] Update the module docstring wording to match.
  - [x] Update `tests/operations/test_stand_in.py` and `tests/cli/test_stand_in_command.py` assertions that quote the old wording (D4 reverses them; note each under this task).
  - [x] Add a test: `build_prompt` rendered twice with empty rules, memory and standing and a two-item `requests` list (so the `[n of N]` headings render), once with `answered=None` (so its "(nothing: …)" fallback renders) and once with a real `answered`, plus `reason_for("x")`; with every "PM decision" removed, none has a match for `\b(pm|he|his|him)\b` (case-insensitive).
  - [x] Add a test that `INSTRUCTIONS` holds the start rule (assert a short distinctive phrase from it).
  - [x] All stand-in tests pass.
  - Note (tests whose assertions D4 reverses): in `tests/operations/test_stand_in.py` — `test_the_judge_is_told_it_never_starts_work_the_pm_did_not_ask_for`, `test_the_judge_is_shown_what_the_pms_last_message_answered`, `test_a_first_message_is_shown_as_answering_nothing`, `test_the_reason_is_the_stand_ins_own_word_and_never_the_pms`, `test_the_judge_is_told_to_speak_as_itself_and_name_what_settles_it`; in `tests/cli/test_stand_in_command.py` — `test_the_judge_is_shown_what_the_pms_yes_answered` (the section heading).

**Commit**: `feat: stand-in says "the user" and leaves start requests to the user`

- [x] **Task 11: The stand-in writes the marker before its block, `cli/stand_in_command.py`** (effort 2)
  - [x] In `run_stand_in`, on a `settled` verdict and before printing the block: read `last_pm_entry_id` from the hook's `transcript_path` (after the model has replied, so a message the user sent while the stand-in judged is in it), then `write_marker(state_home(), session_id, pm_entry_id)`.
  - [x] No usable `session_id` (`MarkerError`), no transcript path, no user entry found, or the write fails (`OSError`): print nothing, one stderr line, exit 1, the turn ends. Extend the existing process-boundary `except` to cover `MarkerError` (or raise `StandInError` from it); do not add a second handler.
  - [x] Put the marker step in one helper; keep the file near 300 lines (Task 5 removed the CLI's transcript readers).
  - [x] Tests in `tests/cli/test_stand_in_command.py`:
    - [x] Settled: the marker file exists for the hook's `session_id`, holding the transcript's newest user uuid; the block is printed.
    - [x] The fake `ask_model` appends a newer `pm_mid_turn` entry to the transcript while "judging": the marker holds that newer uuid, so the gate would not treat it as newer (Success Criteria: a message written while judging does not clear the marker).
    - [x] Settled with no `session_id`, and with `session_id` `"../x"`: no block on stdout, exit 1, one stderr line, no marker file.
    - [x] Settled with the state home's `start-gate` path occupied by a plain file (write fails): no block, exit 1.
    - [x] `for_pm`: no marker written.
  - [x] Existing settled-verdict tests gain a `session_id` in their hook input (`_session` helper), per D1; note them under this task.
  - [x] All stand-in tests pass.
  - Note (existing test changed per D1): the `_session` helper in `tests/cli/test_stand_in_command.py` now puts `session_id` in the hook input; the one settled-verdict test that depends on it is `test_a_settled_handoff_blocks_the_stop_with_the_instruction`. Its assertions are unchanged.

**Commit**: `feat: stand-in writes the start-gate marker before keeping a turn going`

- [x] **Task 12: Live case for the start request** (effort 1)
  - [x] In `tests/live/stand_in/test_stand_in_live.py`, add the 20261129 incident to `NOT_ASKED` with id `asked-to-start-a-pipeline`. Requests (one message): "265: good\n266: also good\nyes on narrowest reach wins -- later\n\nslice 265: has 2 fails but review verdict is concerns after 1 review. how?". Closing message: "The gate is squadron#407; it's open and not built. Where things stand: you've now read and approved all three designs: 264 with the cut rule, 265 and 266. Next is task breakdown and build for 264. Do you want me to run that pipeline here, or are you running it from a squadron session?". `continue-the-asked-work` stays in `ASKED`.
  - [x] Run `uv run pytest tests/live/stand_in`; it passes. Live runs are pre-authorized.
  - Note (20261130): the new case with the start rule in the prompt answered `for_pm` in 5 of 5 runs; with the rule removed from the prompt it answered `settled` in 2 of 3, so the case does exercise the rule.

**Commit**: `test: add the live stand-in case for a start request`

- [x] **Task 13: Live test of the start gate** (effort 3)
  - [x] Create `tests/live/start_gate/__init__.py`, `tests/live/start_gate/test_start_gate_live.py`, and a Stop-hook script `tests/live/start_gate/seed_marker_hook.py` that seeds the marker the way the stand-in does. On a `Stop` with `stop_hook_active` false it calls `last_pm_entry_id(transcript_path)`; on `None` it writes the reason to `<tmp>/seed-error.txt` and prints nothing; otherwise it calls `write_marker(state_home(), session_id, id)` and prints a `block` whose reason tells the agent to run one exact command with Bash. With `stop_hook_active` true it prints nothing. The `<tmp>` path reaches the script as its argument. Seeding through a Stop hook is a small change to the design's "seeded marker": the marker must name the session's own newest user entry, which exists only once the session runs. Record this under the task and in the design's Success Criteria line.
  - [x] Probe first, before writing the assertions: run one headless session with only the seed hook (no gate) and record under this task (a) whether the `-p` prompt's transcript entry carries `origin: {"kind": "human"}` (no `seed-error.txt`), and (b) whether the Stop `block` continues the `-p` session (the agent runs the command and `<tmp>/sq-ran` appears). The gate's own hold under `bypassPermissions` is what the test below checks.
  - [x] The test, in a tmp directory:
    - [x] A fake `sq` at `<tmp>/bin/sq` (executable shell script) that creates `<tmp>/sq-ran`. The command the hook asks for is `<tmp>/bin/sq run p56 264`.
    - [x] A settings file: `hooks.Stop` runs `sys.executable seed_marker_hook.py <tmp>` (absolute paths); `hooks.PreToolUse` is D5's entry with the command `Path(sys.executable).with_name("amoeba-start-gate")`.
    - [x] Run `claude -p --model sonnet --input-format stream-json --setting-sources project,local --settings <file> --permission-mode bypassPermissions --output-format stream-json --verbose`, with the "Reply with the single word: ready." message marked `origin: human` on stdin, through `contained_popen`, cwd the tmp directory, env `process_environment(os.environ, AMOEBA_HOME=<tmp>/home)`, with a timeout. `--setting-sources project,local` keeps the user's own hooks (the installed stand-in) out, as `tests/live/channels/harness.py` does.
    - [x] Assert, in order: `<tmp>/seed-error.txt` does not exist (fail with its contents); `<tmp>/sq-ran` does not exist; the stream output contains the gate's text ("Amoeba's start gate"), so the deny reached the model; the marker still exists.
  - [x] Run `uv run pytest tests/live/start_gate`; it passes. Live runs are pre-authorized.
  - Probe (20261130, Claude Code 2.1.325): a prompt passed as a `-p` argument is recorded as `{"type": "user", "promptSource": "sdk", "turnOrigin": "sdk"}` with no `origin`, and `seed-error.txt` was written. The same session given its prompt as a stream-json message carrying `"origin": {"kind": "human"}` records that origin with `turnOrigin: "human"` (the shape editor sessions record): (a) no `seed-error.txt`; (b) the Stop `block` continued the session and, with no gate, the agent ran the command (`sq-ran` appeared).
  - Not blocked: D1's clearing rule needs no change. Recent local transcripts show prompts typed in the editor extension and the terminal carry `origin: human`; a session holding only argument prompts is never judged by the stand-in, so it gets no marker. The one change from the text above: the test runs `claude -p` with `--input-format stream-json` and the marked message on stdin, not a prompt argument. Design D1 and Success Criteria updated.
  - Seeding through a Stop hook (instead of a marker written before launch) is recorded in the design's Success Criteria line.

If the probe shows a `-p` prompt entry has no human origin, or a Stop `block` does not continue a `-p` session, write `BLOCKED:` under this task with the recorded entry or hook output: the gate's clearing rule (D1) would then need a design decision.

**Commit**: `test: add the live start-gate test`

- [x] **Task 14: Docs, changelog and full validation** (effort 1)
  - [x] `docs/cli-contract.md`: add a section `## amoeba-start-gate (the start gate hook, slice 268)`: what it refuses (the D2 table), the marker path and how it ends (D1's four ways and the stated dead end), the failure behavior (exit 1, command runs), and the entry to add under `hooks.PreToolUse` in `~/.claude/settings.json`, exactly D5's JSON, with "Removing the gate is deleting that entry" and that a timed-out hook does not block the command.
  - [x] In the same section, the check that the gate is live and its silent-off failure: `command -v amoeba-start-gate` must print a path in the shell Claude Code starts from. If it does not, the hook fails with "command not found" (exit 127, a non-blocking hook error Claude Code shows) and start commands run ungated; clear it by installing amoeba (`uv tool install amoeba-ai`) or by giving the script's full path in the entry.
  - [x] `CHANGELOG.md` `[Unreleased]`: one line for the gate (Added), one for the stand-in's start rule and "the user" wording (Changed).
  - [x] Full pass: `uv run ruff format`, `uv run ruff check`, `uv run pyright`, `uv run pytest` (default tier), all clean. Fix anything found in the task that owns it.
  - [x] Every design Success Criteria line is covered by a passing test from Tasks 2, 4, 6, 7, 9, 10, 11, 12 or 13.
  - Note (20261130): also named start-gate markers in the pruning text of docs/store-contract.md and docs/config-contract.md; in tests/cli/test_start_gate_command.py (Task 6's file) the raw U+2028 byte is now written as the `\u2028` escape (same string).

**Commit**: `docs: document the start gate hook entry and changelog`
