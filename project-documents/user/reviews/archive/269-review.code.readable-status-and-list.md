---
docType: review
layer: project
reviewType: code
slice: readable-status-and-list
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/269-slice.readable-status-and-list.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261130
dateUpdated: 20261130
reviewedSha: 6fec093618e4ee373b01149a2e8fbb2b68fac2c8
reviewedBlob: 7f33b14a30b55751dfb13655a5342eae629056a2
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "src/amoeba/operations/status_machines.py"
  - "src/amoeba/operations/status_models.py"
  - "src/amoeba/operations/status.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/wiring_gather.py"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/cli/render/commands.py"
  - "src/amoeba/cli/render/text.py"
  - "src/amoeba/operations/run_gather.py"
  - "src/amoeba/operations/served_runners.py"
  - "src/amoeba/store/store.py"
  - "src/amoeba/client/call.py"
  - "tests/test_read_side_defined_once.py"
  - "src/amoeba/cli/render/waiting.py"
searches:
  - "grep CALLER_GATHER|NOTHING_GATHERED in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def (members_view|here_entry|resolve_scope|parse_door_version|is_ahead_of_hub|cut|one_line|rules_text)\\b|class ScopeRejected|^(COLUMNS|INDENT|ELLIPSIS)\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep DOOR_VERSION in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep class (RejectedCall|UnplacedReason|RequestEntry|SessionEntry|MachineEntry|StatusOutcome|MemberRow|RunEntry|UnplacedRunEntry)\\b|detail:|subject:|withdraw_reason|machine_entry|behind: in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep hub_door_version in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep AMOEBA_HOME|XDG_STATE_HOME|XDG_CONFIG_HOME in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep def example_config_text|def open_local_store|busy_timeout_seconds|def open\\( in /Users/manta/source/repos/manta/amoeba/tests /Users/manta/source/repos/manta/amoeba/src"
  - "grep busy_timeout_seconds|def open\\b|def path|class Store\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "grep nargs\\s*=|add_parser\\(|add_subparsers\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep rules_paths|CONFIG_DEFAULT|withdraw_reason|withdrawn_at in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_registry.py"
  - "grep __enter__|__exit__|def close in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "grep def open_local_store|Store.open in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/waiting.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/messages.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/registry.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/run_gather.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/table.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/machines.py"
  - "grep marked|def _version_sections|return \\[sessions, elsewhere\\]|def _closed_now|def _others|if expand in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/waiting.py"
  - "grep _title|scope_text\\(|Tone.HEADING|def title in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep getattr\\(arguments|no withdraw reason|withdraw_reason IS NOT NULL|withdraw_reason TEXT|withdraw_reason\\s+TEXT in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep assert |RefusalCode\\.DOOR_VERSION in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep ListResult|pruned_list|run_gather import.*RUNS_GATHER_SECONDS|_Lookups|behind_the_hub_section|FIELD_GAP|from amoeba\\.cli\\.render\\.waking import TIME_FORMAT|NO_CHECKOUT|NAMED_BY_ID|HERE_TEXT|ENDED_TEXT|command_line\\(list_command|list_command\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep render_members\\(|render_waiting\\(|render_result\\(|render_standing_view\\(|render_dependencies\\(|render_programs\\(|sessions_section\\(|waking_section\\(|message_sections\\(|runs_on_other_machines_section\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep (?<![A-Za-z_\\-\\.])[\"'](list|runs)[\"'] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep [\"'](list|runs)[\"'] in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _is_unhandled|_run_line|_settled_entry|_standing_block|_other_runs|_unplaced\\(|_here_line|_rejected_call_lines|_request_lines|_member_block|_checkout_lines in /Users/manta/source/repos/manta/amoeba/src"
  - "grep PROGRAM_NAME|\\\"amoeba\\\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep strftime\\(|%Y-%m-%d in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "list_files tests/fixtures/before_269/*.json in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/load/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep run_gather|RUNS_GATHER|ListResult|list_view|OperationName\\.LIST|\"list\"|gather_machine_runs|pruned_list|\\bstatus\\b.*gather in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep max-args|PLR|select\\s*=|extend-select in /Users/manta/source/repos/manta/amoeba"
  - "grep shown in plain text by|wake_command: str \\| None|class MemberRow|def _standing_row|def render_standing_view|STATUS_BOUND_SECONDS: Final|five delays|PROG: Final|def _argument_term|ARGUMENT_TERMS: Final|def _commands_of|def _title|title = paint\\(f\"\\{SETTLED_TITLE\\}|def title\\(self|def _rules|def _memb\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep five delays|STATUS_BOUND_SECONDS|assert time.monotonic|def test_step_7 in /Users/manta/source/repos/manta/amoeba/tests/cli/test_readable_walkthrough.py"
  - "grep if VersionMark.BEHIND in sessions|elif VersionMark.BEHIND in machines|return ARGUMENT_TERMS|_RUNS_VIEW_SECONDS = \\(|max\\(CF_GET_TIMEOUT_SECONDS, RUN_POLL_TIMEOUT_SECONDS\\)|def upgrade_lines|def _behind_line in /Users/manta/source/repos/manta/amoeba"
turns: 57
promptTokens: 9643042
cachedTokens: 9120236
cacheWriteTokens: 522738
completionTokens: 121324
durationSeconds: 542.3
costUsd: 1.46328
runId: run-20261130-p6-b18b2c65
squadronVersion: 0.24.45
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "The withdrawn-without-reason invariant check was removed and nothing replaces it"
    location: "src/amoeba/cli/render/registry.py:181-190"
  - id: F002
    severity: concern
    category: consistency-rot
    summary: "The \"Title: scope\" text is built in three places with two painting conventions"
    location: "src/amoeba/cli/render/registry.py:194-195"
  - id: F003
    severity: concern
    category: consistency-rot
    summary: "The program name is defined twice"
    location: "src/amoeba/cli/help_format.py:17"
  - id: F004
    severity: concern
    category: correctness
    summary: "`_version_sections` attaches upgrade lines to a list that is never returned"
    location: "src/amoeba/cli/render/waiting.py#_version_sections"
  - id: F005
    severity: concern
    category: correctness
    summary: "`version_mark` ignores the `ahead` case when `door_version` is None"
    location: "src/amoeba/cli/render/machines.py#version_mark"
  - id: F006
    severity: concern
    category: error-handling-observability
    summary: "`_behind_line` uses `assert` for a runtime invariant"
    location: "src/amoeba/cli/render/machines.py#_behind_line"
  - id: F007
    severity: concern
    category: consistency-rot
    summary: "Command-shaped text in `list_command` and `status_command` is built from word fragments without quoting"
    location: "src/amoeba/cli/render/commands.py#name_member_command"
  - id: F008
    severity: concern
    category: correctness
    summary: "`pruned_status` is no longer applied to `list`, and `after_operation` no longer receives `document`"
    location: "src/amoeba/wiring.py#invoke"
  - id: F009
    severity: pass
    category: correctness
    summary: "Concurrent gather keeps state on the right threads"
    location: "src/amoeba/operations/run_gather.py:100-130"
  - id: F010
    severity: note
    category: correctness
    summary: "When a session and a remote machine are both behind, the machine gets no upgrade instruction"
    location: "src/amoeba/cli/render/machines.py:85-88"
  - id: F011
    severity: note
    category: consistency-rot
    summary: "The table placement in `_version_sections` is implicit"
    location: "src/amoeba/cli/render/waiting.py:177-183"
  - id: F012
    severity: note
    category: type-contract-debt
    summary: "A production `assert` guards an invariant the type does not express"
    location: "src/amoeba/cli/render/machines.py:96"
  - id: F013
    severity: note
    category: correctness
    summary: "`--help` raises KeyError for any positional `nargs` outside three values"
    location: "src/amoeba/cli/help_format.py:49"
  - id: F014
    severity: note
    category: performance-resource
    summary: "The worst-case timing bound leaves out the hub's `open_runs` round trip"
    location: "tests/test_message_timing.py:55-60"
  - id: F015
    severity: note
    category: other
    summary: "The thread hand-off is not documented"
    location: "src/amoeba/operations/run_gather.py:86-99"
  - id: F016
    severity: note
    category: type-contract-debt
    summary: "The help layer reaches into argparse privates and types its inputs as `Any`"
    location: "src/amoeba/cli/help_format.py:33-38"
  - id: F017
    severity: note
    category: test-debt
    summary: "Test uses a hard-coded terminal width and a monkeypatched environment variable"
    location: "tests/cli/test_help_format.py#_terminal_width"
---

# Review: code — slice 269

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $1.1872 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.2761 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | tests/cli/test_readable_walkthrough.py:36-37,199-206 | Wall-clock step-7 check is flaky, and its comment miscounts |
| haiku-xhigh | test-debt | CONCERN | tests/load | No load test for the new concurrent gather |
| haiku-xhigh | documentation-drift | CONCERN | src/amoeba/cli/registration_arguments.py:51 | The wake-command warning names the wrong JSON surfaces |
| haiku | architectural-decay | CONCERN | src/amoeba/cli/render/runs.py\#is_unhandled | Duplicate `_is_unhandled` predicate |

## Findings

### [CONCERN] The withdrawn-without-reason invariant check was removed and nothing replaces it

The old `_standing_row` raised `ValueError` for a withdrawn row without a reason, and the test that pinned it was deleted. The text no longer prints reasons, so nothing on the read path checks the invariant. The schema allows NULL (`src/amoeba/store/schema/010_standing_answers.sql:18`), and `StandingRow.withdraw_reason` is `str | None` (`list_registry.py:113`). Keep the check in the function that reads the field, or validate in `list_registry`.

Reviewer: haiku-xhigh

### [CONCERN] The "Title: scope" text is built in three places with two painting conventions

The same heading is built in `registry.py:194-195` (`_title`, painted at build time), `listing.py:69` (an inline painted copy), and `scope.py:38-40` (`StatusScope.title`, unpainted, painted later by `render_waiting`). Put one helper in `text.py` and use one painting convention.

Reviewer: haiku-xhigh

### [CONCERN] The program name is defined twice

`PROG = "amoeba"` duplicates `PROGRAM_NAME` in `src/amoeba/operations/names.py:17`, which `render/commands.py:16` already imports. The project rule is that a value is defined once. Import `PROGRAM_NAME` instead.

Reviewer: haiku-xhigh

### [CONCERN] `_version_sections` attaches upgrade lines to a list that is never returned

`marked` is set to either `elsewhere` or `sessions`, then `marked.extend(upgrade_lines(result))` mutates that list. The function then returns `[sessions, elsewhere]`. The mutation only reaches the returned value because `marked` is one of those two list objects, which is an aliasing side effect rather than an explicit choice. If `sessions_section` or `runs_on_other_machines_section` returns an empty list (the common case when no session or other machine exists), `upgrade_lines` text is appended to that empty list, and the empty-section check in `_others` then sees a non-empty section with no heading. Concretely, a behind-hub note could be emitted under a non-existent heading, or the section filter could keep a headless block. The same helper also always chooses `sessions` when `elsewhere` has no behind machine, so the note can land under a section that is empty. The logic should be expressed without relying on aliasing and should be checked against the case where both sections are empty.

Reviewer: haiku

### [CONCERN] `version_mark` ignores the `ahead` case when `door_version` is None

`version_mark` returns `None` when `differs` is falsy, and otherwise calls `is_ahead_of_hub(door_version, hub_door_version)`. When `door_version` is `None` (a session or machine that sent no version), `differs` may still be true from `behind`, and `is_ahead_of_hub` with a `None` argument may return false, so the row is marked `BEHIND` and the "Upgrade, then restart" advice is given for a session whose version is unknown. The advice then tells the PM to upgrade a machine whose real state is unknown. This should be checked in `is_ahead_of_hub` and the unknown case should get its own mark or no mark.

Reviewer: haiku

### [CONCERN] `_behind_line` uses `assert` for a runtime invariant

`assert hub_door_version is not None` is the only guard before formatting the hub version into user-facing text. Asserts are stripped under `python -O`, and a `None` would then print `Behind the hub's door None.` silently. The project rules say to fail explicitly, so this should raise a deliberate error or handle the case where no hub version is known.

Reviewer: haiku

### [CONCERN] Command-shaped text in `list_command` and `status_command` is built from word fragments without quoting

`name_member_command` passes `"--name NAME"` as a single word to `_command`, which the other helpers pass as separate words. Its output is then `amoeba add --project <id> --name NAME` as one shell-quoted-style token inserted with a space. This works only because `_command` joins words with spaces, but it is inconsistent with the rest of the module, where each flag is its own argument. If `_command` ever quotes words, `"--name NAME"` would be quoted as one argument and break the printed command. It should be `"--name", "NAME"`.

Reviewer: haiku

### [CONCERN] `pruned_status` is no longer applied to `list`, and `after_operation` no longer receives `document`

The `after_operation` call drops `document`. The diff removes the `pruned_list` path and changes `after_operation` so that `status` alone skips pruning. A `list` with `--all` or `members` no longer skips pruning as before, and the new test `test_a_bare_list_asks_open_runs_only_for_a_prune_that_is_due` covers only bare `list`. The behavior for `list` subjects with `after_call(prunes=True)` is changed without a test in the diff, so the interaction needs confirmation.

Reviewer: haiku

### [PASS] Concurrent gather keeps state on the right threads

The caller's `cf get` and the `sq` listing run on the pool. `open_runs()` (the store-backed step) runs on the calling thread. `look_up` (`src/amoeba/operations/run_lookups.py#look_up`) reads `known` and writes `found` only on the calling thread, collecting pool results with `Future.result()`. The `_gather_pool` context (`run_gather.py:158-166`) waits for running calls when the calling thread raises. I found no remaining references to `ListResult`, `pruned_list`, `RUNS_GATHER_SECONDS` (imported from `run_gather`), or the removed render helpers, and the load-test directory does not reference the moved names.

Reviewer: haiku-xhigh

### [NOTE] When a session and a remote machine are both behind, the machine gets no upgrade instruction

`upgrade_lines` uses `elif`, so a behind session suppresses the "Upgrade the machines marked" line. The single "Upgrade, then restart the sessions marked" line does not name the remote machine. `test_a_behind_session_takes_the_session_line_even_beside_a_behind_machine` pins this, so it may be intended. Confirm it is.

Reviewer: haiku-xhigh

### [NOTE] The table placement in `_version_sections` is implicit

`marked` is an alias of either `sessions` or `elsewhere`, and `extend` mutates whichever it is, so the returned list changes as a side effect. The rule that picks the table (`any(machine.behind)`) and the rule that writes the lines (`upgrade_lines`) are separate. Compute the placement and the lines from the same marks, and return them explicitly.

Reviewer: haiku-xhigh

### [NOTE] A production `assert` guards an invariant the type does not express

`_behind_line` asserts `hub_door_version is not None`. It holds because `status.py:259` always sets it on a listed result. `StatusResult.hub_door_version` is `int | None` (`status_models.py:314`), and `assert` is stripped under `python -O`. Pass a non-optional value from the caller instead.

Reviewer: haiku-xhigh

### [NOTE] `--help` raises KeyError for any positional `nargs` outside three values

`ARGUMENT_TERMS` covers only `None`, `"?"` and `"*"`, and it has no fallback. A future positional with `nargs="+"`, an integer, or `REMAINDER` would crash that parser's help and usage output. No current parser does this, and `test_every_parser_prints_the_layout` would catch it, so this is latent.

Reviewer: haiku-xhigh

### [NOTE] The worst-case timing bound leaves out the hub's `open_runs` round trip

The bound is `max(CF_GET, RUN_POLL) + RUNS_GATHER + CF_GET + AFTER_STEP`. The `open_runs` round trip runs on the calling thread between the caller lookup and the lookups (`run_gather.py:105`), and it is not counted. The old bound omitted it too, so this is not new, but the diff rewrote the bound and calls it a worst case.

Reviewer: haiku-xhigh

### [NOTE] The thread hand-off is not documented

Results come back from pool threads through `Future.result()`. The docstring names the thread boundary but not this publication mechanism, which the project's Python concurrency rule asks for.

Reviewer: haiku-xhigh

### [NOTE] The help layer reaches into argparse privates and types its inputs as `Any`

`_commands_of` reads `argparse._SubParsersAction` and `_get_subactions()` behind pyright ignores. `add_command` and `add_commands` take and return `Any`, so the helper gives no type checking on what the `register_*` functions pass. The tests pin the behaviour, so this is acceptable, but the typing is weaker than the rest of the diff.

Reviewer: haiku-xhigh

### [NOTE] Test uses a hard-coded terminal width and a monkeypatched environment variable

The autouse fixture sets `COLUMNS` to 80 for every help test. This is reasonable, but the `TOP_HELP` constant encodes an exact layout that will break on any argparse upgrade. That is intended as a regression guard, so it is informational only.

Reviewer: haiku

### Run Digest

- Response length: 9659 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 57
- Tokens — prompt / cached / cache write / completion / reasoning: 9643042 / 9120236 / 522738 / 121324 / not computed
- Duration: 542.3 s
- Cost: $1.46
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
