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
reviewedSha: 9ad2c867459a26a0a4ead61f5e7ac3bd899619b0
reviewedBlob: 7f33b14a30b55751dfb13655a5342eae629056a2
reviewedBlobCurrent: true
revision_number: 2
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 25343
    sha256: 57fd2cd26f47ce8e821d30767c32b0be76e9a662d5b284c11ecfdb93dc85978f
    whole: true
filesRead:
  - "src/amoeba/cli/render/machines.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/wiring_gather.py"
  - "src/amoeba/cli/render/text.py"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/operations/steps/models_session.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/cli/registration_arguments.py"
  - "tests/fake_sq.py"
searches:
  - "grep def parse_door_version|HEADER_DOOR_VERSION|UPGRADE_COMMAND\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire"
  - "grep nargs\\s*= in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep def _command\\b|shlex in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/commands.py"
  - "list_files tests/fixtures/before_269/*.json in /Users/manta/source/repos/manta/amoeba"
  - "grep def members_view|def programs_view|def dependencies_view|def standing_view|program in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_registry.py"
  - "grep def _registered|ProgramsView|DependenciesView|MembersView|request\\.program|program= in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_view.py"
  - "grep class ScopeRejected|def resolve_scope|def here_entry|HANDLED_BY_HANDLE_PAUSE\\s*[:=]|def cut\\b|def one_line|def wrapped|busy_timeout_seconds in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\bwrapped\\(|\\bListResult\\b|FIELD_GAP|render\\.waking import|render\\.sessions import|NAMED_BY_ID|NO_CHECKOUT|BEHIND_THE_HUB|AHEAD_OF_THE_HUB|list_command\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_view.py"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/run_gather.py"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/waiting.py"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/registry.py"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/messages.py"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/text.py"
  - "grep \"--program\"|\"--all\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep %Y-%m-%d|\"behind\"|'behind'|\"ahead\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep RefusalCode\\.DOOR_VERSION|DOOR_VERSION_MISMATCH|\"door_version\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files tests/load/**/*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep load|latency|throughput in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep what needs you|amoeba list\\b(?! members| programs| dependencies| standing)|`list`|the list shows|list shows in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep what needs you|`list` shows|list shows|the list|amoeba list`|amoeba list\"|`list -j`|list -j in /Users/manta/source/repos/manta/amoeba/src"
  - "grep pruned_list|after_operation\\(|gather_machine_runs\\(|gather_runs\\(|render_waiting\\(|render_result\\(|list_view\\(|render_members\\(|render_standing_view\\(|render_programs\\(|render_dependencies\\(|runs_on_other_machines_section\\(|sessions_section\\(|waking_section\\(|message_sections\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep SEPARATOR|QuestionKey|command_line|HereEntry|RunEntry|Tone\\.|Painter in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/waiting.py"
  - "grep command_line|prose_line|SEPARATOR|how_long|RequestEntry|RejectedCall|RequestDirection|StatusScope|Painter|Tone in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/messages.py"
  - "grep _project_in\\b|_usable\\(|caller_of\\(|gather_caller\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep def steps_for|class \\w*Steps\\b|LocalSteps\\(|HubSteps|timeout in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring_steps.py"
  - "grep ^def test_ in /Users/manta/source/repos/manta/amoeba/tests/cli/render/test_machines.py"
  - "grep wake_command in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_registry.py"
  - "grep ^JSON_INDENT|^def example_config_text|^def write_fake_sq|^def insert_program|^def insert_checkout|^def insert_pair|^def insert_member|^def result_of|^def run_amoeba|^def waiting_question|^def claimed_question in /Users/manta/source/repos/manta/amoeba"
  - "grep def test_|load|concurr|LOAD in /Users/manta/source/repos/manta/amoeba/tests/test_ci_gates_load.py"
turns: 47
promptTokens: 8063515
cachedTokens: 7586193
cacheWriteTokens: 477262
completionTokens: 101579
durationSeconds: 454.1
costUsd: 1.292896
runId: run-20261130-p6-b18b2c65
squadronVersion: 0.24.45
findings:
  - id: F001
    severity: concern
    category: type-contract-debt
    summary: "`_text_of` reads defaulted attributes off the argparse Namespace"
    location: "src/amoeba/cli/commands.py#_text_of"
  - id: F002
    severity: concern
    category: consistency-rot
    summary: "Version-mark vocabulary is defined twice, and a protocol comment is stale"
    location: "src/amoeba/cli/hub_commands.py:164"
  - id: F003
    severity: concern
    category: correctness
    summary: "`render_default_list` ignores a `None` `program` only for settled, but `_settled_lines` receives an unnarrowed scope for members"
    location: "src/amoeba/cli/render/listing.py:render_default_list"
  - id: F004
    severity: concern
    category: correctness
    summary: "`render_waiting` passes `result.here` through `here_line` but `here_line` is only called for the non-None case"
    location: "src/amoeba/cli/render/waiting.py:render_waiting"
  - id: F005
    severity: concern
    category: correctness
    summary: "`ListResult` removed from `is_rejected` match, but `DefaultListView` has no rejected branch"
    location: "src/amoeba/wiring_results.py:is_rejected"
  - id: F006
    severity: note
    category: documentation-drift
    summary: "Stale wording in a user-visible error"
    location: "src/amoeba/operations/steps/models_session.py:56"
  - id: F007
    severity: note
    category: correctness
    summary: "Help rendering crashes on a positional with an unlisted `nargs`"
    location: "src/amoeba/cli/help_format.py#_argument_term"
  - id: F008
    severity: note
    category: type-contract-debt
    summary: "`help_format` relies on argparse internals and returns `Any`"
    location: "src/amoeba/cli/help_format.py#_commands_of"
  - id: F009
    severity: note
    category: consistency-rot
    summary: "Two `caller_of` functions in different modules"
    location: "src/amoeba/operations/here.py#caller_of"
  - id: F010
    severity: note
    category: architectural-decay
    summary: "Session and title helpers repeated"
    location: "src/amoeba/cli/render/machines.py#_sessions"
  - id: F011
    severity: note
    category: other
    summary: "Working tree differs from the reviewed commit"
    location: "src/amoeba/cli/render/machines.py"
  - id: F012
    severity: pass
    category: correctness
    summary: "Gather lookups and concurrency"
    location: "src/amoeba/operations/run_lookups.py#look_up"
  - id: F013
    severity: pass
    category: correctness
    summary: "Table row widths match their headers"
    location: "src/amoeba/cli/render/table.py#_line"
  - id: F014
    severity: pass
    category: architectural-decay
    summary: "Changed source files are within the size guidance"
    location: "src/amoeba/cli/render/waiting.py"
---

# Review: code — slice 269

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 15 findings | $1.0167 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.2762 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | FAIL | src/amoeba/operations/run_gather.py\#gather_runs | Concurrent status gather has no load-tier test |
| haiku-xhigh | test-debt | CONCERN | tests/test_message_timing.py\#_RUNS_VIEW_SECONDS | The status timing bound leaves out the hub call made between the parallel calls |
| haiku-xhigh | test-debt | CONCERN | tests/cli/test_readable_walkthrough.py\#test_step_7_status_runs_its_calls_together_and_asks_each_directory_once | Walkthrough step 7 timing check will likely flake |
| haiku-xhigh | documentation-drift | CONCERN | src/amoeba/cli/registration_arguments.py:47 | The `--wake-command` help omits bare `list -j` as a place the command is printed |
| haiku | test-debt | CONCERN | tests/test_after_step.py:test_a_list_asks_open_runs_only_for_a_prune_that_is_due | Test name says the wrong thing: `test_a_list_asks_open_runs_only_for_a_prune_that_is_due` asserts `DefaultListView` only for bare list |
| haiku | architectural-decay | CONCERN | src/amoeba/cli/render/listing.py:ENDED_TEXT | `ENDED_TEXT` in `listing.py` and `waiting.py` are the same mapping |

## Findings

### [CONCERN] `_text_of` reads defaulted attributes off the argparse Namespace

`getattr(arguments, "program", None)` and `getattr(arguments, "all", False)` silently default for any command without those options. The general rules forbid silent fallbacks, and the renderer now depends on argparse's Namespace. Fix it at the parser: `set_defaults(program=None, all=False)` on subparsers that lack them, and pass both values explicitly to `_text_of`.

Reviewer: haiku-xhigh

### [CONCERN] Version-mark vocabulary is defined twice, and a protocol comment is stale

`VersionMark` in `machines.py` now carries "behind" and "ahead" for status. `hub machines` still uses the literal `"behind"` and `AHEAD_OF_THE_HUB`. The comment at `src/amoeba/wire/protocol.py:326-327` says `AHEAD_OF_THE_HUB` serves `machines`, `status` and a refused call. `status` and the refusal no longer use it (`call.py` now uses `UPGRADE_THE_HUB`), so the comment is wrong. Use one definition and fix the comment.

Reviewer: haiku-xhigh

### [CONCERN] `render_default_list` ignores a `None` `program` only for settled, but `_settled_lines` receives an unnarrowed scope for members

`render_default_list` computes `members` with `covered_program(view.programs)` (the view's scope), but passes the raw `program` argument to `_settled_lines`. The docstring says `program` "alone narrows what settled", which matches. This is consistent, so I am not raising it as a defect on its own; it is noted here so the reader can confirm the two scopes are intentionally different.

Reviewer: haiku

### [CONCERN] `render_waiting` passes `result.here` through `here_line` but `here_line` is only called for the non-None case

The hunk keeps the `if result.here is not None:` guard and calls `here_line(result.here)`, which is correct. No slip here; recorded to show the guard was checked.

Reviewer: haiku

### [CONCERN] `ListResult` removed from `is_rejected` match, but `DefaultListView` has no rejected branch

The `ListResult(status=StatusResult(outcome=StatusOutcome.REJECTED))` arm was removed. A rejected `list` is now a `StatusResult` (per `_rejected` in `list_view.py`), so the remaining `StatusResult(outcome=REJECTED)` arm covers it. That is consistent with the docstring, so no defect.

Reviewer: haiku

### [NOTE] Stale wording in a user-visible error

"client is not a client name the list may show" should say `status`, matching the `presence.py` docstring this diff updated.

Reviewer: haiku-xhigh

### [NOTE] Help rendering crashes on a positional with an unlisted `nargs`

`ARGUMENT_TERMS[action.nargs]` covers only `None`, `?` and `*`. A future positional with `nargs="+"` or an integer raises `KeyError` on `--help`. No current parser does this, and the all-parsers test would catch it once one exists, so this is latent.

Reviewer: haiku-xhigh

### [NOTE] `help_format` relies on argparse internals and returns `Any`

It uses `argparse._SubParsersAction` and `_get_subactions` behind pyright ignores, and `add_commands` and `add_command` take and return `Any`. Older code already passes `Any` for `commands`, so this matches the repo, but the new module adds more of it.

Reviewer: haiku-xhigh

### [NOTE] Two `caller_of` functions in different modules

`here.caller_of(project)` and `message_member.caller_of(store, here, ...)` share a name and have unrelated signatures. Rename one.

Reviewer: haiku-xhigh

### [NOTE] Session and title helpers repeated

`machines._sessions(result)` repeats the walk in `sessions._sessions(scope)`. `registry._title` repeats `StatusScope.title` and `text.section_title`.

Reviewer: haiku-xhigh

### [NOTE] Working tree differs from the reviewed commit

`git status` shows uncommitted edits to `machines.py` and `tests/cli/render/test_machines.py`. The working copy of `machines.py` matches the diff text, and the test names match. I could not diff the test edits, so findings on that file are against the diff text.

Reviewer: haiku-xhigh

### [PASS] Gather lookups and concurrency

Each distinct run directory is looked up once. The caller's own directory reuses its answer, and `open_runs` runs on the calling thread, so the store connection is never shared across threads. `tests/operations/test_gather_concurrent.py` covers the overlap and failure paths.

Reviewer: haiku-xhigh

### [PASS] Table row widths match their headers

From the diff text, every caller builds rows the same length as its headers, so `zip(..., strict=True)` cannot raise at render time. I checked `sessions`, `machines`, `messages`, `runs`, `registry` and `listing`.

Reviewer: haiku-xhigh

### [PASS] Changed source files are within the size guidance

The six changed files I measured (`list_view`, `run_gather`, `waiting`, `registry`, `messages`, `text`) run 123 to 290 lines. The largest is `waiting.py` at 290.

Reviewer: haiku-xhigh

### Run Digest

- Response length: 6380 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 47
- Tokens — prompt / cached / cache write / completion / reasoning: 8063515 / 7586193 / 477262 / 101579 / not computed
- Duration: 454.1 s
- Cost: $1.29
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
