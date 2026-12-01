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
reviewedSha: bbfed98b34cb03721c0542fb710025c007f8c964
reviewedBlob: 7f33b14a30b55751dfb13655a5342eae629056a2
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "src/amoeba/operations/run_gather.py"
  - "src/amoeba/operations/run_lookups.py"
  - "src/amoeba/operations/here.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/cli/render/registry.py"
  - "src/amoeba/cli/render/text.py"
  - "src/amoeba/operations/status.py"
  - "src/amoeba/cli/registration_arguments.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/cli/help_format.py"
  - "src/amoeba/wiring_gather.py"
  - "src/amoeba/cli/render/commands.py"
  - "src/amoeba/cli/render/sessions.py"
  - "src/amoeba/operations/served.py"
  - "tests/load/test_no_cf_under_write_lock.py"
searches:
  - "grep nargs|_project_in|CALLER_GATHER|parse_door_version|HEADER_DOOR_VERSION|JSON_INDENT|PROGRAM_NAME =|resolve_scope|ScopeRejected|def here_entry|def members_view in /Users/manta/source/repos/manta/amoeba/src"
  - "grep rules_paths|CONFIG_DEFAULT|rules_from in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_registry.py"
  - "grep ALL_NOT_ACCEPTED|def _programs|all\\b.*programs|ProgramsView\\(|def programs_view|request\\.all|\\.all\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep status and list|list and status|`list` and `status`|``list``|amoeba list\\b|list shows|list --all|(?i)what needs (you|the PM) in /Users/manta/source/repos/manta/amoeba/src"
  - "grep RefusalCode\\.DOOR_VERSION|DOOR_VERSION\\b.*refus|door_version.*refus in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^from |^import |^    [A-Za-z_]+,$ in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/waiting.py"
  - "grep command_line|prose_line|SEPARATOR|how_long|was_cut|wrapped\\(|TIME_FORMAT|indented|Path\\b|AnsweredBy|ClosedReason|UnplacedReason|PauseClass|HereKind|HereEntry|here_line|runs_on_other|upgrade_lines|other_machines|is_unhandled|RunEntry|WaitingEntry|WaitingRunState|CallEntry|QUESTION_PREFIX|NOTHING_NEED\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/waiting.py"
  - "grep ^from |^import |^    [A-Za-z_]+,$|^\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_view.py"
  - "grep \\b(QuestionKey|SEPARATOR|command_line|prose_line|was_cut|TIME_FORMAT|Path|Tone|PauseClass|WaitingRunState|RunEntry|CallEntry|WaitingEntry|answer_command|dismiss_command|handle_pause_command|status_command|StatusScope|status_scope|Painter|how_long|indented)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/waiting.py"
  - "grep \\b(Mapping|Any|Callable|ClosedReason|AnsweredBy|HereCaller|HereNotAProject|MemberRow|RejectCode|validation_problems|unknown_program_problem|get_member_any|SettledQuestion|StoreRowError|Transaction|DependenciesView|Literal|field_validator|FrozenModel|ScopeRejected|resolve_scope|here_entry|HereEntry)\\\u2026 in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_view.py"
  - "grep \\b(HereKind|OpenRunsReply|StatusResult|StatusOutcome|gather_caller|Gather|NOTHING_GATHERED|CALLER_GATHER|HereCaller|HereNotAProject|pruned_status|list_view_module|HereEntry|ClientValues)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_gather.py"
  - "grep OTHER_START_WORST_CASE_SECONDS|MCP_CALL_DEADLINE_SECONDS|CALL_BOUND_SECONDS|def test_.*worst|assert .*<=  in /Users/manta/source/repos/manta/amoeba/tests/test_message_timing.py"
  - "grep CALL_BOUND_SECONDS|CONNECT_SECONDS|REPLY_SECONDS|ATTEMPT in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/times.py"
  - "grep add_parser\\(|add_subparsers\\(|ArgumentParser\\(|formatter_class in /Users/manta/source/repos/manta/amoeba/src"
  - "grep standing_row|withdraw_reason|def _standing_row|raise ValueError in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/registry.py"
  - "grep withdraw reason|no withdraw|withdraw_reason in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_registry.py"
  - "grep def withdraw_standing|reason: str|withdraw_reason|def withdraw\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ListResult|pruned_list|from_document\\(|_Lookups|RUNS_GATHER_SECONDS|open_run_ids=|list_view\\(.*runs=|door_version=DOOR|NO_CHECKOUT|NAMED_BY_ID|behind_the_hub_section|_is_unhandled|_other_runs|render_members\\(|render_programs\\(|render_dependencies\\(|render_standing_view\\(|render_result\\(|render_waiti\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep result_from_document\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep _round_trips\\(|OperationName\\.LIST|\"list\" in /Users/manta/source/repos/manta/amoeba/tests/test_wiring_results.py"
  - "grep def run_amoeba|cwd|listing:|routing:|cf_fixture|projects: in /Users/manta/source/repos/manta/amoeba/tests/cli/cli_support.py"
  - "list_files tests/fixtures/before_269/*.json in /Users/manta/source/repos/manta/amoeba"
  - "grep STATUS_BOUND_SECONDS|STUB_DELAY_SECONDS|def test_step_7|five delays in /Users/manta/source/repos/manta/amoeba/tests/cli/test_readable_walkthrough.py"
  - "grep def open\\(|busy_timeout_seconds|def act_as\\b|def act_as\\(|^OPEN_RUNS|^class StepModel|^class Step\\b|class LocalSteps|def put_machine_runs|def act_as_local|^JSON_INDENT in /Users/manta/source/repos/manta/amoeba"
  - "grep def _document_for|def _document_from|\"all\"|'all'|status_request|STATUS in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/commands.py"
  - "grep hub_door_version in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def _sessions|_RUNS_VIEW_SECONDS = |def test_the_runs_view_is_bounded|def _standing_row|PROGRAM_NAME =|show_empty=request.all|CALLER_GATHER: Final|getattr\\(arguments in /Users/manta/source/repos/manta/amoeba"
  - "grep status|gather|run_lookups|GATHER_WORKERS|place_served|list_view|ThreadPool in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "list_files tests/load/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep OperationName\\.STATUS|\"status\"|place_served|gather_values|status_placed|operations\\.status_placed in /Users/manta/source/repos/manta/amoeba/tests/load"
turns: 51
promptTokens: 8383477
cachedTokens: 7855315
cacheWriteTokens: 528104
completionTokens: 113651
durationSeconds: 508.6
costUsd: 1.387284
runId: run-20261130-p6-b18b2c65
squadronVersion: 0.24.45
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`status` text uses `(name, dest)` table row for a `_command_row` built from `command.dest`, not the command name"
    location: "src/amoeba/cli/help_format.py#_command_row"
  - id: F002
    severity: concern
    category: correctness
    summary: "`_usage` joins positionals and then `add_usage` ignores the `prefix` argument when `usage` is supplied"
    location: "src/amoeba/cli/help_format.py#CommandHelp.add_usage"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "`_behind_line` raises `ValueError` instead of degrading when the hub door version is absent"
    location: "src/amoeba/cli/render/machines.py#_behind_line"
  - id: F004
    severity: concern
    category: correctness
    summary: "`version_mark` can mark a row BEHIND with no hub version to compare against"
    location: "src/amoeba/cli/render/machines.py#version_mark"
  - id: F005
    severity: concern
    category: correctness
    summary: "Rejected `list` document is matched against `StatusOutcome.REJECTED` by comparing a string to an enum"
    location: "src/amoeba/operations/served.py#_list_result"
  - id: F006
    severity: concern
    category: correctness
    summary: "`_settled` in list_view uses the `--program` filter for the settled list but the scope for members uses `request.program` without the caller's scope"
    location: "src/amoeba/operations/list_view.py#_default_view"
  - id: F007
    severity: note
    category: performance-resource
    summary: "A failed `open_runs` or caller lookup now waits for the listing before raising"
    location: "src/amoeba/operations/run_gather.py:158-166"
  - id: F008
    severity: note
    category: correctness
    summary: "Usage line raises `KeyError` for any positional whose `nargs` is not mapped"
    location: "src/amoeba/cli/help_format.py:47-50"
  - id: F009
    severity: note
    category: type-contract-debt
    summary: "New helper signatures take and return `Any`"
    location: "src/amoeba/cli/help_format.py:102-104"
  - id: F010
    severity: note
    category: type-contract-debt
    summary: "`result_from_document` defaults `request` to `None`"
    location: "src/amoeba/operations/served.py:232-233"
  - id: F011
    severity: note
    category: architectural-decay
    summary: "The session walk is duplicated in two renderers"
    location: "src/amoeba/cli/render/machines.py:103"
  - id: F012
    severity: note
    category: type-contract-debt
    summary: "`getattr` defaults would hide a renamed option"
    location: "src/amoeba/cli/commands.py:232-233"
  - id: F013
    severity: note
    category: documentation-drift
    summary: "Help text for `--all` on `list` no longer matches what the flag does"
    location: "src/amoeba/cli/registration_arguments.py#register_list"
  - id: F014
    severity: note
    category: documentation-drift
    summary: "Dead-looking `_is_help` sort relies on argparse insertion order"
    location: "src/amoeba/cli/help_format.py#CommandHelp.add_arguments"
---

# Review: code — slice 269

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $1.1088 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 8 findings | $0.2785 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | src/amoeba/operations/run_gather.py:100-121 | No load-tier test covers the status gather's new thread pool |
| haiku-xhigh | test-debt | CONCERN | tests/cli/test_readable_walkthrough.py:199-206 | Walkthrough step 7 asserts a wall-clock bound with about one second of headroom |
| haiku-xhigh | test-debt | CONCERN | tests/test_message_timing.py:55-60 | The status timing figure leaves out the hub's `open_runs` call |
| haiku-xhigh | documentation-drift | CONCERN | src/amoeba/cli/registration_arguments.py:236-238 | The shared `--all` help misdescribes bare `list` |

## Findings

### [CONCERN] `status` text uses `(name, dest)` table row for a `_command_row` built from `command.dest`, not the command name

`_command_row` builds the row with `argparse.Action([], command.dest, metavar=command.dest, help=command.help)`. For subparser choice actions, `dest` is the name the subparser was registered under (argparse sets `dest=name` for `add_parser`), so this looks right, but the `help` attribute is read from the choice action, which argparse stores with that `help` only when the caller passed `help=`. `add_command` passes `help` only when `listed` is true, so an unlisted command still gets a row with `help=None` if it were ever iterated. Verify that `_commands_of` filters unlisted commands; the visible hunk does not show it. If it does not, unlisted internal commands would appear in `Commands:`, contradicting the test `test_amoeba_help_lists_every_command_but_the_internal_ones`.

Reviewer: haiku

### [CONCERN] `_usage` joins positionals and then `add_usage` ignores the `prefix` argument when `usage` is supplied

`add_usage` passes `_usage(actions) if usage is None else usage` and the prefix as `USAGE_PREFIX if prefix is None else prefix`. argparse calls `add_usage` with `usage=None` by default, so this is fine for the default path. However, `_usage` calls `_argument_term` for every positional, which dereferences `ARGUMENT_TERMS[action.nargs]` directly. Any positional whose `nargs` is not `None`, `OPTIONAL` or `ZERO_OR_MORE` (for example `nargs="+"` or an integer) raises `KeyError` at help time. Check whether any parser in `parser.py` or the register functions uses `nargs="+"` or `nargs=N`; if so, `--help` crashes.

Reviewer: haiku

### [CONCERN] `_behind_line` raises `ValueError` instead of degrading when the hub door version is absent

`_behind_line` raises `ValueError` when `hub_door_version is None`. The rendering path for `status` reaches it through `upgrade_lines`. The comment asserts the invariant holds, but an unhandled `ValueError` on a status read turns a display problem into a command failure. The invariant rests on `version_mark` returning a mark only when a hub version exists, which `version_mark` does not enforce itself (it marks `BEHIND` whenever `differs` is true, regardless of `hub_door_version`). That is a real gap: `version_mark` can return `BEHIND` with a `None` hub version, and the raise then fires at render time.

Reviewer: haiku

### [CONCERN] `version_mark` can mark a row BEHIND with no hub version to compare against

`version_mark(door_version, differs, hub_door_version)` returns `AHEAD` only if `is_ahead_of_hub(door_version, hub_door_version)`, otherwise `BEHIND` whenever `differs` is truthy. When `hub_door_version` is `None` and `differs` is true, the function returns `BEHIND`, which later trips the `ValueError` in `_behind_line`. The mark and the advice disagree about the same input.

Reviewer: haiku

### [CONCERN] Rejected `list` document is matched against `StatusOutcome.REJECTED` by comparing a string to an enum

`_list_result` tests `document.get("outcome") == StatusOutcome.REJECTED`. `document` comes from JSON, so `outcome` is a plain string. This compares correctly only if `StatusOutcome` is a `StrEnum`. Verify that `StatusOutcome` inherits from `StrEnum`; if it is a plain `Enum`, a rejected list falls through to `DefaultListView` validation and fails.

Reviewer: haiku

### [CONCERN] `_settled` in list_view uses the `--program` filter for the settled list but the scope for members uses `request.program` without the caller's scope

`_default_view` calls `_settled(store, config, request.program, clock())`, while the members come from `members_view(store, config, program=None)` filtered by `programs` from `resolve_scope`. The docstring of `_settled` says a member checkout "still sees every program's" settled questions when `--program` is absent. That matches the code, but `members` is filtered by `programs` (scope) and `settled` is not. The inconsistency is intentional per the docstring, but the `list` document then reports settled questions from programs outside the listed `programs`. Confirm this is the intended contract, since the test `test_settled_in_a_member_checkout_holds_every_programs_questions` depends on it.

Reviewer: haiku

### [NOTE] A failed `open_runs` or caller lookup now waits for the listing before raising

Before this change, a hub refusal raised before `sq` ran. Now the `with` block's exit calls `pool.shutdown(wait=True)`, so the error arrives up to `RUN_POLL_TIMEOUT_SECONDS` late. `_gather_pool` documents this and `test_a_refused_open_runs_raises_once_the_listing_ends` pins it, so it is a deliberate trade-off. Worth a line in the design's failure notes if it is not already there.

Reviewer: haiku-xhigh

### [NOTE] Usage line raises `KeyError` for any positional whose `nargs` is not mapped

`_argument_term` indexes `ARGUMENT_TERMS[action.nargs]`. Every positional in `src` today is `None`, `?` or `*` (registration_arguments.py:191 and :228, join_command.py:37), so nothing fails now. A positional added with `nargs="+"` or an integer would make `--help` and usage errors crash. Map unknown values explicitly, or fail at parser build time with a clear message.

Reviewer: haiku-xhigh

### [NOTE] New helper signatures take and return `Any`

`add_commands` returns `Any`, and `add_command` takes `commands: Any` (line 117). This new module is the one place to type them. `argparse._SubParsersAction[argparse.ArgumentParser]`, with the same private-use pragma `_commands_of` already carries, would let strict pyright check the callers.

Reviewer: haiku-xhigh

### [NOTE] `result_from_document` defaults `request` to `None`

`request: object = None` only works for subjects other than `list`. A call like `result_from_document("list", document)` fails inside `ListRequest.model_validate(None)` with a pydantic error that does not name the cause. No test calls it that way today. Make `request` required, or raise an explicit error for the `list` case.

Reviewer: haiku-xhigh

### [NOTE] The session walk is duplicated in two renderers

`machines._sessions` and `sessions._sessions` (sessions.py:66) each walk programs, members and sessions. The `StatusScope` added in this slice already does that walk for the sessions section. Have `upgrade_lines` use the scope and delete `_sessions` from `machines.py`.

Reviewer: haiku-xhigh

### [NOTE] `getattr` defaults would hide a renamed option

`show_all=getattr(arguments, "all", False)` and `program=getattr(arguments, "program", None)` read the namespace with defaults. The defaults are right for commands that lack the flag, and `main.py` uses the same idiom for `cli_only`. But if the `--all` dest is renamed, `status --all` and `list --all` silently drop the flag in text output. The status and list tests would probably catch that. Setting `all` and `program` with `set_defaults` on the parsers that define them would make the contract explicit.

Reviewer: haiku-xhigh

### [NOTE] Help text for `--all` on `list` no longer matches what the flag does

The new help reads "settled questions, programs with no members and withdrawn standing answers". With `--all`, the default view also keeps programs with no members in `programs`, which is consistent. The subject-specific behaviour (`standing --all`) is accurate. No action needed beyond confirming the wording matches `docs/cli-contract.md`.

Reviewer: haiku

### [NOTE] Dead-looking `_is_help` sort relies on argparse insertion order

The comment says argparse adds `-h` first and the sort moves it last. That is true for the default parser, and the sort is stable, so the intent holds. Keep the comment in sync if argparse's ordering changes.

Reviewer: haiku

### Run Digest

- Response length: 8783 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 51
- Tokens — prompt / cached / cache write / completion / reasoning: 8383477 / 7855315 / 528104 / 113651 / not computed
- Duration: 508.6 s
- Cost: $1.39
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
