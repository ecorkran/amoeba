---
docType: review
layer: project
reviewType: code
slice: members-in-several-programs
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/267-slice.members-in-several-programs.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: cd332b7bbb539f21567f2515420b5981dd86e389
reviewedBlob: 7c31f5b409d749ada4536f3e415f96c65a4868a3
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 27165
    sha256: 965f3cf5607f0ae53fa41d3ab0d7963c16151c634d4de22c3e72e9e336ec3883
    whole: true
filesRead:
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/answering/passages.py"
  - "src/amoeba/operations/release_notes.py"
  - "src/amoeba/operations/add.py"
  - "src/amoeba/operations/set_up.py"
  - "src/amoeba/operations/status.py"
  - "src/amoeba/operations/set_up_checks.py"
  - "tests/test_json_unchanged_269.py"
  - "tests/readable_baseline.py"
  - "tests/fixtures/README.md"
  - "src/amoeba/operations/program_sources.py"
  - "src/amoeba/operations/rm_request.py"
  - "src/amoeba/cli/render/registration.py"
  - "src/amoeba/cli/render/waiting.py"
  - "project-documents/user/tasks/267-tasks.members-in-several-programs.md"
searches:
  - "grep \\.program_id\\b|\\.program\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep owner_id in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep upsert_member\\(|get_pair\\(|remove_pair\\(|standing_reaching\\(|read_program_sources\\(|read_every_program\\(|ProgramRead\\(|upsert_pair\\(|apply_removal\\(|check_removal\\(|resolve_removal\\(|single_member_request\\(|member_from_row\\(|closed_now_entries\\(|build_request\\(|program_required\\(|call_program\\(|leav\u2026 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^import shlex|^SEPARATOR|^from amoeba.cli.render.text import|SEPARATOR,|\\bCheckout\\b|\\bDependencyPair\\b|\\bget_program\\b|\\bfind_member_for_removal\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/commands.py"
  - "grep SEPARATOR in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/text.py"
  - "grep \\bCheckout\\b|DependencyPair\\b|checkout_listing|first_checkout_on|wake_command_of|pairs_of\\b|pairs_consumed_by|Member\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_registry.py"
  - "grep sender in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/send_note.py"
  - "list_files tests/fixtures/**/*269* in /Users/manta/source/repos/manta/amoeba"
  - "grep BASELINE_DIR|before_269 in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/fixtures/* in /Users/manta/source/repos/manta/amoeba"
  - "grep fixtures in /Users/manta/source/repos/manta/amoeba/.gitignore"
  - "list_files .gitignore in /Users/manta/source/repos/manta/amoeba"
  - "grep RECORD_TABLES|EMPTIED_TABLES|DELETE FROM|foreign_keys in /Users/manta/source/repos/manta/amoeba/src"
  - "grep program_id=|def plan_member|program: str|is_new= in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/add_member.py"
  - "grep closed_now|ClosedNowEntry|\\.programs\\b|block_member|member_headers in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep StatusScope\\(|HereEntry\\(|WorkingDirectoryMember\\(|SettledEntry\\(|DecisionsRecord\\(|ClosedNowEntry\\(|DependencyState\\(|DependencyRef\\(|MemberRow\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep ^\\s+program= in /Users/manta/source/repos/manta/amoeba/tests/cli/render"
  - "grep ^def (build_concept_repo|delivery_rows|seed_members|notified|release_deps|message_deps|open_message_store|rejection_rows|message_ids|send|report_release|changes|list_view|status|status_deps|waiting_then_pm|seed_programs|waiting_question|claimed_question|send_request|rm|run_set_up|project_entry|hub_h\u2026 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep TODO|FIXME|XXX|for now|later slice|not yet|except Exception|except:|BaseException in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep clear_concept_command\\(|here_line\\(|_waiting_entry\\(|_paused_entry\\( in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/fixtures/before_269/*.json in /Users/manta/source/repos/manta/amoeba"
  - "grep . in /Users/manta/source/repos/manta/amoeba/tests/fixtures/before_269"
  - "grep \"programs?\"|door_version in /Users/manta/source/repos/manta/amoeba/tests/fixtures/before_269"
turns: 43
promptTokens: 6035125
cachedTokens: 5593635
cacheWriteTokens: 441440
completionTokens: 132254
durationSeconds: 579.2
costUsd: 1.191606
runId: run-20261214-p6-4d548e1b
squadronVersion: 0.25.12
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Refusing to leave a program tells the user to remove the member"
    location: "src/amoeba/cli/render/registration.py:176"
  - id: F002
    severity: concern
    category: consistency-rot
    summary: "`rm` reports an unknown program with a different code than `set_up`"
    location: "src/amoeba/operations/rm_request.py:57"
  - id: F003
    severity: concern
    category: type-contract-debt
    summary: "`ProgramRead.concept_checkout` defaults to `None`, which the field defines as a problem"
    location: "src/amoeba/operations/program_sources.py:123"
  - id: F004
    severity: concern
    category: correctness
    summary: "`clear_concept_command` now calls `shlex.quote`, and the import is not visible in the diff"
    location: "src/amoeba/cli/render/commands.py:70"
  - id: F005
    severity: concern
    category: correctness
    summary: "`SetUpProblemCode.MEMBER_OF_OTHER_PROGRAM` was removed; remaining references are unverified"
    location: "src/amoeba/operations/set_up_models.py"
  - id: F006
    severity: pass
    category: correctness
    summary: "Migration 017's table rebuilds run with foreign keys off"
    location: "src/amoeba/store/migrations.py:138"
  - id: F007
    severity: pass
    category: correctness
    summary: "Changed signatures have no stale callers"
    location: "src/amoeba/store/programs.py#upsert_member"
  - id: F008
    severity: pass
    category: test-debt
    summary: "The 269 baseline fixtures were recaptured for the new keys"
    location: "tests/fixtures/before_269/list-members.json"
  - id: F009
    severity: note
    category: performance-resource
    summary: "Two list reads query programs once per row"
    location: "src/amoeba/store/decisions.py#_decision"
  - id: F010
    severity: note
    category: consistency-rot
    summary: "Migration 017 creates the memberships owner trigger before its copy"
    location: "src/amoeba/store/schema/017_memberships.sql:23-30"
  - id: F011
    severity: note
    category: correctness
    summary: "`ProgramEntry(Protocol)` needs `Protocol` in scope"
    location: "src/amoeba/operations/program_sources.py"
  - id: F012
    severity: note
    category: other
    summary: "Verification scope"
    location: "unverified"
---

# Review: code — slice 267

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.8652 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.3259 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 5 findings | $0.0005 |

## Findings

### [CONCERN] Refusing to leave a program tells the user to remove the member

`_rejection` shows `_concept_help` for every `CONCEPT_MEMBER_NOT_MEMBER` refusal from `rm` (lines 169–170). `_concept_help` always says "clear the concept first, then remove the member:" (line 180). The same code also fires when the member is only leaving one program (`remove.memberships`, from `set_up_remove.py`'s `_concept_problems`), where the user means `rm NAME --program P`. Following the text runs `amoeba rm --concept --program P` and then `amoeba rm NAME`, which removes the member from every program, which is broader than asked. The only render test for this, `test_removing_a_concept_member_says_to_clear_the_concept_first` in `tests/cli/render/test_registration.py`, covers whole removal, so nothing catches it. Fix: choose the closing line by whether the refusal is a whole removal or a leave, and add a render test for the leave case.

Reviewer: haiku-xhigh

### [CONCERN] `rm` reports an unknown program with a different code than `set_up`

For `rm --concept --program TYPO` with no member or pair named, `build_request` returns `MALFORMED` (lines 57–62). The same missing program gets `UNKNOWN_PROGRAM` when members or pairs are named (`set_up_checks.check_request`, lines 137–143), and `UNKNOWN_PROGRAM` is the code this slice defines for that condition. A caller that branches on the code gets two answers for one condition. Fix: use `unknown_program_problem` and `UNKNOWN_PROGRAM` here, as `set_up_checks` does. Don't just delete the pre-check: a concept-only call would then fall through to `EMPTY_PROGRAM`. Add a test for the concept-only case.

Reviewer: haiku-xhigh

### [CONCERN] `ProgramRead.concept_checkout` defaults to `None`, which the field defines as a problem

The field's comment says `None` means "no checkout here" and produces a `missing` problem. It defaults to `None`, and `pause_context.py` builds `ProgramRead` without it (lines 225–231), because `read_every_program` sets it per entry (line 158). Nothing reads the default today, since `read_program_sources` is only called from `read_every_program` in `src/`. But the default is a silent placeholder: a future caller that omits it gets "has no checkout on this machine" instead of an error, which breaks the rule against silent fallback values. The checkout belongs to each program entry, not to the read. Fix: remove the field from `ProgramRead` and pass it to `read_program_sources` as a required argument.

Reviewer: haiku-xhigh

### [CONCERN] `clear_concept_command` now calls `shlex.quote`, and the import is not visible in the diff

The new body `_command(OperationName.RM, "--concept", "--program", shlex.quote(program))` needs `shlex` imported in this module. The hunk does not show the import block. If `shlex` is not already imported there, every call raises `NameError`, which breaks the rejection text for a concept refusal. The signature also changed from no arguments to `program: str`. The diff shows one caller, `_concept_help`, but other callers were not visible, and any that still call `clear_concept_command()` would raise `TypeError`.

Reviewer: haiku

### [CONCERN] `SetUpProblemCode.MEMBER_OF_OTHER_PROGRAM` was removed; remaining references are unverified

The enum member is deleted in this diff, and the tests that asserted it were changed. Any source file outside the diff that still refers to `MEMBER_OF_OTHER_PROGRAM` (a renderer, a wrapped-codes set, or the MCP layer) would fail at import or at runtime. I could not search for references.

Reviewer: haiku

### [PASS] Migration 017's table rebuilds run with foreign keys off

`migrate` turns `foreign_keys` off before its immediate transaction (line 138), runs `foreign_key_check` before commit (line 143), and turns them back on in `finally`. So the `DROP TABLE members` and `DROP TABLE dependency_pairs` in 017 do not fail on child rows. The new foreign keys from `dependency_pairs` to `memberships` resolve against the unique index `memberships_by_program (program_id, member_id)`.

Reviewer: haiku-xhigh

### [PASS] Changed signatures have no stale callers

I grepped `src/` for every signature this diff changes: `upsert_member`, `get_pair`, `remove_pair`, `standing_reaching`, `read_program_sources`, `ProgramRead`, `apply_removal`, `check_removal`, `resolve_removal`, `build_request`, `closed_now_entries`, `clear_concept_command` and `here_line`. Every call uses the new arity. No reads of the removed `Member.program_id`, `HereEntry.program`, `DecisionsRecord.program` or `SettledEntry.program` remain. The `plan` variable in `add.py` is bound on both branches (line 185).

Reviewer: haiku-xhigh

### [PASS] The 269 baseline fixtures were recaptured for the new keys

The fixtures carry this slice's changes. Members have `programs` arrays (lines 8, 38, 65), dependency rows have `program` (`list-dependencies.json:9`), and the door version is 6 (`status.json:32`, `164`). `CAPTURED_DOOR_VERSION` in `tests/test_json_unchanged_269.py:26` matches. I did not run the test.

Reviewer: haiku-xhigh

### [NOTE] Two list reads query programs once per row

`answers_since` calls `programs_of` for each row, and `settled_since` does the same through `_settled` in `src/amoeba/store/settled.py`. That is one extra query per answer or settled question. SQLite is in-process and result sets are small, so this is not a blocker. One query over the member ids in the result would remove it.

Reviewer: haiku-xhigh

### [NOTE] Migration 017 creates the memberships owner trigger before its copy

The `memberships_owner_required` trigger is created before `INSERT INTO memberships ... SELECT ... FROM members`. The other rebuilds in this file create their triggers after the copy, which is the file's own pattern. If any member had a null `owner_id`, the copy would abort the migration and leave the store at schema 16. That is unlikely, because migration 011 backfilled `owner_id` for every existing member (`011_hub_and_door.sql:61–68`). Moving the trigger below the copy would make the file consistent.

Reviewer: haiku-xhigh

### [NOTE] `ProgramEntry(Protocol)` needs `Protocol` in scope

The new class `ProgramEntry(Protocol)` depends on `from typing import Protocol`. That import is outside the shown hunks, so I could not confirm it is present.

Reviewer: haiku

### [NOTE] Verification scope

No tools were available. I did not read the surrounding files, the callers outside the diff, or the test fixtures they depend on. A PASS would need those checks.

Reviewer: haiku

### Run Digest

- Response length: 6977 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 43
- Tokens — prompt / cached / cache write / completion / reasoning: 6035125 / 5593635 / 441440 / 132254 / not computed
- Duration: 579.2 s
- Cost: $1.19
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
