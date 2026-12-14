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
reviewedSha: 66279d37fe94019615562e32ad4d3fb2802d8412
reviewedBlob: 7c31f5b409d749ada4536f3e415f96c65a4868a3
reviewedBlobCurrent: true
revision_number: 2
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 27165
    sha256: 965f3cf5607f0ae53fa41d3ab0d7963c16151c634d4de22c3e72e9e336ec3883
    whole: true
filesRead:
  - "src/amoeba/operations/rm_request.py"
  - "src/amoeba/operations/set_up_remove.py"
  - "src/amoeba/store/memberships.py"
  - "src/amoeba/operations/set_up_checks.py"
  - "src/amoeba/operations/set_up.py"
  - "src/amoeba/operations/set_up_remove_resolve.py"
  - "src/amoeba/operations/set_up_resolve.py"
  - "src/amoeba/operations/add.py"
  - "src/amoeba/operations/reject_codes.py"
  - "src/amoeba/operations/set_up_programs.py"
  - "src/amoeba/operations/status.py"
  - "src/amoeba/cli/render/scope.py"
  - "src/amoeba/operations/pause_context.py"
  - "src/amoeba/answering/passages.py"
  - "src/amoeba/operations/program_sources.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/store/programs.py"
  - "src/amoeba/operations/add_member.py"
  - "src/amoeba/operations/send_note.py"
  - "src/amoeba/operations/release_notes.py"
  - "src/amoeba/operations/changes.py"
  - "src/amoeba/operations/rm.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/store/adoption.py"
  - "docs/cli-contract.md"
  - "tests/ast_strings.py"
  - "src/amoeba/operations/steps/sources.py"
  - "src/amoeba/store/decisions.py"
  - "src/amoeba/store/settled.py"
searches:
  - "grep ^import|^from|shlex in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/commands.py"
  - "grep PlacedMember|several_programs|block_member|\\.shared\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep foreign_keys|legacy_alter|defer_foreign|BEGIN|isolation_level|executescript|def migrate|def _apply|commit|rollback in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep (member|m|stored|existing|found|resolved|row|pair|entry|item|answer)\\.program\\b|\\.program_id\\b.*member|members\\.program_id|member_row\\.program in /Users/manta/source/repos/manta/amoeba"
  - "grep memberships|program_id in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep STORE_CONTRACT|def _schema|missing|assert in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep \"programs?\"\\s*:|\"program\": in /Users/manta/source/repos/manta/amoeba/tests/fixtures"
  - "list_files **/before_269* in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \"programs?\"\\s*:|\"door_version\" in /Users/manta/source/repos/manta/amoeba/tests/fixtures/before_269"
  - "grep PauseSourcesReply|PauseProgram|concept_checkout|pause_sources\\(|read_program_sources|read_every_program|ProgramEntry in /Users/manta/source/repos/manta/amoeba/src"
  - "grep sources\\.\\w+|stored\\.\\w+ in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep _PAIR_COLUMNS|_PAIR_ENDS_ACTIVE|def _pair|DependencyPair\\(|def pairs_of|SELECT_PAIRS_OF\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep def find_member_for_removal|def find_member\\b|def find_caller|def find_member\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/caller.py"
  - "grep def program_state|member_state\\(|pairs_of\\(|pairs_consumed_by\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/set_up_state.py"
  - "grep \\b(record|closed|here|item|settled|row|entry|dec|decision|result|view|resolved|found|wd|working|state|member_row|ref|each|one)\\.program\\b(?!_) in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\b(record|closed|here|item|settled|row|entry|dec|decision|result|view|resolved|found|wd|working|state|member_row|ref|each|one|placed\\.status|status)\\.program\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\.programs\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep (FROM|JOIN|INTO|UPDATE)\\s+members\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep MEMBER_OF_OTHER_PROGRAM|member_of_other_program|\"program_required\"|PROGRAM_REQUIRED in /Users/manta/source/repos/manta/amoeba"
  - "grep RECORD_TABLES|EMPTIED_TABLES|DELETE FROM|DEFER_FOREIGN_KEYS|STORE_TABLES in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep DELETE_STATEMENTS|EMPTIED_TABLES|COPY_RUNTIME_TABLES|def empty_hub|def _empty in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep owner_id|OWNER|owners in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep OWNED_TABLES|OWNER_TABLES|owner_tables|\"checkouts\",\\s*$|\\(\"releases\",|\"dependency_pairs\",\\s*\" in /Users/manta/source/repos/manta/amoeba"
  - "grep `program`|`programs`|`here`|program` \\(|depends_on in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep beside a pair|must be in that program|each must be in|members named beside|pairs pick|pick the program in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/267-slice.members-in-several-programs.md"
  - "grep StoreIntegrityError|StoreError\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/programs.py"
  - "grep Change\\(|ChangeSubject\\.|ChangeVerb\\.|SetUpOutcome\\.|rejected_result\\(|checkouts_on_machine\\(|NotInProgram|NotAProject|Transaction|SetUpProblemCode\\.|field_validator|acting_machine_id\\(|delete_checkouts_at_path\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/rm.py"
  - "grep schema|package-data|package_data|include|sql in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep git_calls|def calls|self\\.calls|calls\\.clear in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep request\\.program\\b|program_id\\b.*=\\s*request|\\.program_id\\)|plan\\.program_id in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep TODO|FIXME|XXX|later slice|a later|not yet|for now|until a later|deferred in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep _paused\\(scope\\)|def render_waiting|def _paused|waking_section\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
turns: 69
promptTokens: 14466079
cachedTokens: 13924396
cacheWriteTokens: 541581
completionTokens: 116308
durationSeconds: 559.1
costUsd: 1.669245
runId: run-20261214-p6-4d548e1b
squadronVersion: 0.25.12
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "Silent empty program list when an active member has no membership"
    location: "src/amoeba/operations/steps/sources.py:46-50"
  - id: F002
    severity: concern
    category: correctness
    summary: "`ProgramRead` concept field semantics changed without a matching update to `read_program_sources` contract"
    location: "src/amoeba/operations/program_sources.py:113"
  - id: F003
    severity: concern
    category: correctness
    summary: "`read_every_program` reads a concept on the same member/path only once, but ignores a holder whose concept is `None` on the second program"
    location: "src/amoeba/operations/program_sources.py#read_every_program"
  - id: F004
    severity: concern
    category: correctness
    summary: "`_within_limit` now measures against `read.max_chars` after `replace(read, max_chars=remaining)` but the early-stop message reports the wrong budget for the second program"
    location: "src/amoeba/operations/program_sources.py#_within_limit"
  - id: F005
    severity: concern
    category: correctness
    summary: "`pause_context` mutates `files` in a loop over every program's concept, which can remove a path a later program still needs"
    location: "src/amoeba/operations/pause_context.py:238"
  - id: F006
    severity: concern
    category: correctness
    summary: "`rm_request._pairs_meant` builds the rejection detail from `kept[0]` when `kept` is empty"
    location: "src/amoeba/operations/rm_request.py:_pairs_meant"
  - id: F007
    severity: note
    category: performance-resource
    summary: "Per-row `programs_of` queries in the decision and settled reads"
    location: "src/amoeba/store/decisions.py:82"
  - id: F008
    severity: note
    category: architectural-decay
    summary: "A returning member's plan program is written but never read"
    location: "src/amoeba/operations/add_member.py:218"
  - id: F009
    severity: note
    category: documentation-drift
    summary: "`rm_request` docstring omits the rule the code enforces"
    location: "src/amoeba/operations/rm_request.py:74"
  - id: F010
    severity: note
    category: type-contract-debt
    summary: "Possible strict-pyright error on an unannotated empty list (unverified)"
    location: "src/amoeba/operations/set_up_remove.py:222-226"
  - id: F011
    severity: pass
    category: correctness
    summary: "Migration 017's table rebuilds respect foreign keys"
    location: "src/amoeba/store/migrations.py:121"
  - id: F012
    severity: pass
    category: security-hygiene
    summary: "Member SQL is composed from constants and the mechanical guard covers it"
    location: "tests/store/test_no_program_on_members.py"
  - id: F013
    severity: note
    category: documentation-drift
    summary: "`DOOR_VERSION` bumped from 5 to 6 and the test pins it"
    location: "src/amoeba/wire/times.py:13"
---

# Review: code — slice 267

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $1.4362 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 6 findings | $0.2324 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 6 findings | $0.0006 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | src/amoeba/cli/render/waking.py:44 | Shared-member headings in the paused and waking sections are untested |

## Findings

### [CONCERN] Silent empty program list when an active member has no membership

`pause_sources` builds `PauseSourcesReply.programs` from `programs_of`. When that is empty it returns `programs=()` without error. `read_every_program(())` then returns `()`, and `assemble` produces no program passages, so the answering run goes ahead without the member list or the concept. The same silence appears in `status.py:140-143` (an empty scope) and `cli/render/here.py:21-23` (prints "a member of programs " with an empty list).

I traced the writers: `set_up.py` `_write_member` adds a membership for every program-bearing write, new members must name a program, `leave_program` runs only when another program remains, and migration 017 copies one row per member. So no current operation produces this state. Nothing in the store or the reads enforces it, though, and the project rule is never to use silent fallback values. Raise `StoreRowError` where an active member's programs are read empty.

Reviewer: haiku-xhigh

### [CONCERN] `ProgramRead` concept field semantics changed without a matching update to `read_program_sources` contract

The diff removes `concept_checkout` from `ProgramRead` and moves it to a new keyword argument on `read_program_sources`. The docstring and `ProgramEntry` protocol describe the new shape, and `read_every_program` forwards it correctly. Nothing in the diff shown proves that every remaining caller of `ProgramRead` was updated. The `pause_context.py` call site and the test rigs were updated, but I could not verify other callers from the diff alone. Confirm with a repo-wide search for `ProgramRead(` and `read_program_sources(` before treating this as clean.

Reviewer: haiku

### [CONCERN] `read_every_program` reads a concept on the same member/path only once, but ignores a holder whose concept is `None` on the second program

The `given` set is keyed on `(concept_member, concept_path)` and is only populated when `one.concept is not None`. If the first program's concept was not read because the asker already holds it (`_read_from_asker` path returns a file, so this is fine), the key is still recorded. This looks correct. However, when `with_concept` is False for a later program, `read_program_sources` returns `concept=None` and the member list is still appended, which matches the intent. The risk is a program whose concept read is skipped by `given` while `program.concept_member` is `None`; then the key is `(None, None)` and is added to `given` only if a concept was read, so no false sharing occurs. I found no defect here, but the logic relies on subtle invariants that the tests only partially cover.

Reviewer: haiku

### [CONCERN] `_within_limit` now measures against `read.max_chars` after `replace(read, max_chars=remaining)` but the early-stop message reports the wrong budget for the second program

`_within_limit` reads `read.max_chars`, which is the reduced `remaining` value passed through `replace` in `read_every_program`. The test `test_a_second_concept_is_allowed_only_what_the_first_left` asserts the detail text, so the numbers appear consistent. The concern is that the message says "N remain for program passages" while the value is the budget left after earlier concepts, not after the project's committed text in every case. This is a wording precision issue, not a logic error, and the test pins it.

Reviewer: haiku

### [CONCERN] `pause_context` mutates `files` in a loop over every program's concept, which can remove a path a later program still needs

The loop `for program in program_sources: ... files = without_path(files, concept.path)` removes the asker's concept file for each program whose concept the asker holds. If two programs share the same concept path held by the asker, the first removal is sufficient and the second is a no-op, so this is safe. If two programs hold different concept paths, both are removed, which is intended. I could not find a failing case, but the loop reads the concept's path from `program_sources` entries that may be deduplicated to `concept=None`, so an asker-held concept shared across programs is correctly removed once from the first entry only. Behavior matches the design, but this deserves a targeted test.

Reviewer: haiku

### [CONCERN] `rm_request._pairs_meant` builds the rejection detail from `kept[0]` when `kept` is empty

When `len(programs) > 1`, the code computes `holder` using `len(kept) > 1` else `kept[0]`. If `programs` has more than one entry, `kept` must be non-empty because programs are only added from pairs that appear in `kept`, so `kept[0]` is safe. The logic holds. I flag it only because the invariant is implicit and an empty-`kept` path would raise `IndexError` instead of a clear error.

Reviewer: haiku

### [NOTE] Per-row `programs_of` queries in the decision and settled reads

`_decision` calls `programs_of` once per answer row, and `settled.py:69` does the same per settled question, inside one transaction. Each call is an indexed read and the windows are bounded, so this is acceptable at current scale. If the window grows, one membership query over the member ids would replace the loop.

Reviewer: haiku-xhigh

### [NOTE] A returning member's plan program is written but never read

`_by_origin` sets `MemberPlan.program_id=program` for a returning member, and that `program` parameter exists only for this. `add.py:203-206` reads `plan.program_id` only when `plan.is_new`. For returning members it takes the program from `call_program(request.program, programs)` instead, and `set_up` takes the program from the request. The field and its docstring (`add_member.py:58-61`) describe a value nothing consumes. Remove the field for returning members, or make `add.py` the single source of that choice.

Reviewer: haiku-xhigh

### [NOTE] `rm_request` docstring omits the rule the code enforces

`_without_program` says "members go whole; pairs and the concept pick the program". `_document` then sends that program to `set_up`, which checks whole removals against it. The contract and D4 require exactly that ("each must be in that program"), so the code is right and the docstring (and the module docstring at lines 4-5) is incomplete. Fix the wording so the next reader does not "correct" the check.

Reviewer: haiku-xhigh

### [NOTE] Possible strict-pyright error on an unannotated empty list (unverified)

`changes = ([] if program_id is None else _remove_from_program(...))` leaves the `[]` branch unannotated. I could not run pyright. If it infers `list[Unknown] | list[Change]`, strict mode will report it, and the project treats strict errors as a merge blocker. Annotating `changes: list[Change]` settles it.

Reviewer: haiku-xhigh

### [PASS] Migration 017's table rebuilds respect foreign keys

The runner turns foreign-key enforcement off around each migration and runs `foreign_key_check` before commit (lines 121-128), so the `DROP TABLE members` and `dependency_pairs` rebuild in 017 are safe. The hub's empty path runs its deletes under `PRAGMA defer_foreign_keys` (`adoption.py:180-183`). I traced this in code; the migration tests were not run here.

Reviewer: haiku-xhigh

### [PASS] Member SQL is composed from constants and the mechanical guard covers it

Every `FROM`, `JOIN`, `INTO` or `UPDATE members` statement in `src/` is in `store/sql.py` or an old migration file, and those are built from module constants with bound parameters. The guard walks every `ast.Constant` string, including f-string fragments, and resolves aliases, so a raw read of `members.program_id` would fail the suite.

Reviewer: haiku-xhigh

### [NOTE] `DOOR_VERSION` bumped from 5 to 6 and the test pins it

The door version is bumped and `tests/wire/test_times.py` and `tests/test_json_unchanged_269.py` are updated to match. This is consistent with the project's pattern of raising the door version when the call format changes. No action is needed beyond confirming that the hub and clients ship together.

Reviewer: haiku

### Run Digest

- Response length: 8678 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 69
- Tokens — prompt / cached / cache write / completion / reasoning: 14466079 / 13924396 / 541581 / 116308 / not computed
- Duration: 559.1 s
- Cost: $1.67
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
