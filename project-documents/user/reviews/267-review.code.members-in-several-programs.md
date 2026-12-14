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
reviewedSha: 8a2f999682202450908e900fd7f32aedf68255d7
reviewedBlob: 7c31f5b409d749ada4536f3e415f96c65a4868a3
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 27165
    sha256: 965f3cf5607f0ae53fa41d3ab0d7963c16151c634d4de22c3e72e9e336ec3883
    whole: true
filesRead:
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/operations/add.py"
  - "src/amoeba/operations/set_up.py"
  - "src/amoeba/operations/set_up_checks.py"
  - "src/amoeba/cli/render/commands.py"
  - "src/amoeba/operations/send_note.py"
  - "src/amoeba/operations/status.py"
  - "src/amoeba/operations/set_up_remove.py"
  - "src/amoeba/operations/set_up_resolve.py"
  - "src/amoeba/operations/list_registry.py"
  - "src/amoeba/cli/render/scope.py"
  - "src/amoeba/operations/steps/sources.py"
  - "src/amoeba/operations/reject_codes.py"
  - "src/amoeba/operations/release_notes.py"
  - "src/amoeba/cli/render/registration.py"
  - "src/amoeba/operations/merged_pairs.py"
  - "src/amoeba/operations/rm_request.py"
searches:
  - "grep SEPARATOR\\s*[:=]|^class PlacedMember|def unknown_program_problem in /Users/manta/source/repos/manta/amoeba/src"
  - "grep MEMBER_OF_OTHER_PROGRAM|member_of_other_program in /Users/manta/source/repos/manta/amoeba"
  - "grep upsert_member\\(|remove_pair\\(|get_pair\\(|standing_reaching\\(|read_program_sources\\(|read_every_program\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep (member|stored|found|resolved|row|m|existing|target|provider|consumer)\\.program(_id)?\\b|\\bprogram_of\\[|\\.concept_checkout\\b|\\bprogram= in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files tests/fixtures/before_269*/** in /Users/manta/source/repos/manta/amoeba"
  - "grep \"program(s)?\": in /Users/manta/source/repos/manta/amoeba/tests/fixtures/before_269"
  - "grep door_version|\"programs\" in /Users/manta/source/repos/manta/amoeba/tests/fixtures/before_269"
  - "grep ^from |^import |_concept_path\\(|def _read_from_asker|path =  in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/program_sources.py"
  - "grep reregister|get_member_any|def member\\(|def for_removal|plan= in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep owner_required|owner_id\\s+INTEGER|ADD COLUMN owner_id|UPDATE members SET owner_id|backfill in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep \\.concept_checkout|reply\\.members|reply\\.program\\b|sources\\.program\\b|sources\\.members\\b|PauseSourcesReply\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep program_required|sender_not_in_program|unknown_program|subject.*membership|memberships in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep \\bdef (find_member_for_removal|find_member|find_caller)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/caller.py"
  - "grep working_directory in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
  - "grep resolve_removal\\(|RemovedMember\\(|ResolvedRemoval\\(|check_removal\\(|apply_removal\\(|build_request\\(|single_member_request\\(|call_program\\(|program_required\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep \\btext\\(|\\bCheckout\\b|\\bDependencyPair\\b|\\bget_program\\b|\\bpairs_of\\b|\\bmembers_of\\b|\\bStoreIntegrityError\\b|\\bget_member_any\\b|\\bfind_member_for_removal\\b|\\bget_program\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def _decision\\(|def _settled\\(|programs=programs_of|programs=programs_of\\(transaction, member_id\\)|from_source`` when the pair is in any|working_directory=None|def _unchanged|was never a member of any|def _program_required_problems|def program_required|def test_the_size_check_of_reach_all in /Users/manta/source/repos/manta/amoeba"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba"
turns: 40
promptTokens: 6242590
cachedTokens: 5790601
cacheWriteTokens: 451941
completionTokens: 94876
durationSeconds: 440.1
costUsd: 1.12163
runId: run-20261214-p6-4d548e1b
squadronVersion: 0.25.12
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`_write_member` marks a re-registered member as \"joined\" using a stale `stored` check"
    location: "src/amoeba/operations/set_up.py#_write_member"
  - id: F002
    severity: concern
    category: correctness
    summary: "`member_removed` ordering in `_program_problems` builds `members_after` with an operator-precedence-dependent expression"
    location: "src/amoeba/operations/set_up_checks.py#_program_problems"
  - id: F003
    severity: concern
    category: correctness
    summary: "Schema migration 017 rebuilds `members` and `dependency_pairs` while foreign keys are on"
    location: "src/amoeba/store/schema/017_memberships.sql"
  - id: F004
    severity: note
    category: consistency-rot
    summary: "Unchanged `rm` result drops the working directory"
    location: "src/amoeba/operations/rm_request.py:177"
  - id: F005
    severity: note
    category: architectural-decay
    summary: "Same refusal worded two ways in two places"
    location: "src/amoeba/operations/set_up_checks.py:65"
  - id: F006
    severity: note
    category: architectural-decay
    summary: "`set_up_resolve.py` is over the file-size guideline"
    location: "src/amoeba/operations/set_up_resolve.py:256"
  - id: F007
    severity: note
    category: test-debt
    summary: "Test pins the call shape of `standing_reaching`, not the size result"
    location: "tests/operations/test_membership_reads.py:318"
  - id: F008
    severity: pass
    category: correctness
    summary: "Migration 017 is safe with the foreign-key rebuilds"
    location: "src/amoeba/store/migrations.py#migrate"
  - id: F009
    severity: note
    category: architectural-decay
    summary: "Several diff hunks are long, and some functions exceed the ~50-line guideline"
    location: "src/amoeba/operations/rm_request.py#build_request"
  - id: F010
    severity: note
    category: documentation-drift
    summary: "Two comments and one docstring contain wording that differs from the code"
    location: "src/amoeba/operations/set_up_remove.py#_concept_problems"
---

# Review: code — slice 267

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.8899 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.2317 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/amoeba/store/decisions.py:76-84 | Per-row `programs_of` query replaces the SQL join in decisions and settled reads |
| haiku-xhigh | documentation-drift | CONCERN | src/amoeba/operations/set_up_models.py:248 | Public `consumed` field docs describe a rule the code does not apply |

## Findings

### [CONCERN] `_write_member` marks a re-registered member as "joined" using a stale `stored` check

`joined = added and stored is not None` reads `stored` from before `upsert_member` ran. `stored` is the value read before the write, so for a returning removed member `stored` is not None (the row exists, with `removed_at` set), and the "added membership" change is reported. That matches the test `test_a_member_joins_a_program_that_is_there`. The concern is the reverse case: a brand-new member (`stored is None`) joining its first program gets no membership change line, while its `added member` line is written separately. That is intentional per the comment, but the boolean is hard to follow. Verify against the full function before relying on it, since I only see the hunk.

Reviewer: haiku

### [CONCERN] `member_removed` ordering in `_program_problems` builds `members_after` with an operator-precedence-dependent expression

The expression is `frozenset(member.project_id for member in members_of(...)) - request.removal.leaving_ids | {member.project_id for member in request.members}`. In Python, `-` binds tighter than `|`, so the value is `(members - leaving) | new_members`, which is what is intended. It works, but it depends on operator precedence and no parentheses make it explicit. Add parentheses so a reader does not have to recall the precedence rule.

Reviewer: haiku

### [CONCERN] Schema migration 017 rebuilds `members` and `dependency_pairs` while foreign keys are on

The migration drops `dependency_pairs` and `members` and renames the `_new` tables. SQLite only enforces foreign keys during that rebuild when `PRAGMA foreign_keys` is on, and `dependency_pairs` now references `memberships`, which is created earlier in the file. The migration test (`test_migration_017.py`) covers the happy path and a failing-partway case, so the rebuild is tested. I could not confirm from the diff alone that the migration runner disables foreign keys before the script, which the SQLite rename-table procedure requires. Check that the runner does this.

Reviewer: haiku

### [NOTE] Unchanged `rm` result drops the working directory

`_unchanged` returns `working_directory=None`. Every other `set_up` result fills it with `working_directory_of(transaction, here)`, including `set_up._apply`. `build_request` never receives `here`, so `rm` of a pair in no program shows `working_directory: null` in `-j`, while its other unchanged results carry the object. Text output is unaffected: the renderer reads `working_directory` only on a rejection (`src/amoeba/cli/render/registration.py:77`). Passing `here` through would make the shape match.

Reviewer: haiku-xhigh

### [NOTE] Same refusal worded two ways in two places

"is not and was never a member of any program" appears in `rm_request.py:150` and in `set_up_remove.py:55-64`. `PROGRAM_REQUIRED` also has two builders: `_program_required_problems` (`set_up_checks.py:65`, "a request with no program only changes registered members and removes members; add `program`") and `program_required` (`set_up_programs.py:22`, "... works on one program and ... is in ...; add --program ID"). The `add` pre-check (`add.py:209`) uses the second, so the same code reads differently depending on which check caught it. One builder per code would prevent the drift.

Reviewer: haiku-xhigh

### [NOTE] `set_up_resolve.py` is over the file-size guideline

The file is 315 lines, past the ~300-line guideline. `_is_last_program` is a store predicate built from `get_member` and `programs_of`, so it belongs beside `programs_of` in `src/amoeba/store/memberships.py`. Moving it would bring the resolver back under the limit and let other callers reuse it.

Reviewer: haiku-xhigh

### [NOTE] Test pins the call shape of `standing_reaching`, not the size result

`test_the_size_check_of_reach_all_measures_a_shared_member_once` monkeypatches `standing_fit.standing_reaching` and asserts the ids it was called with. That tests how `overflow` iterates, not what it decides. A test that pushes a shared member's standing answers over the limit and checks that `overflow` reports the same result as for a solo member would test behavior and survive a refactor.

Reviewer: haiku-xhigh

### [PASS] Migration 017 is safe with the foreign-key rebuilds

`migrate` turns foreign keys off before its immediate transaction and runs `foreign_key_check` before commit, and it rolls back on any failure. So `DROP TABLE members`, which `memberships` rows reference, and the `dependency_pairs` rebuild do not trip constraints. The owner triggers that the copy relies on are safe because migration 011 backfilled `members.owner_id` before any member could lack one.

Reviewer: haiku-xhigh

### [NOTE] Several diff hunks are long, and some functions exceed the ~50-line guideline

`rm_request.py` is a new 203-line file with several branching helpers. `set_up_remove.py` also grows past the project's file-size guidance. These are not defects, but they are the kind of growth the Code Structure rules ask to keep in check. Consider splitting the pair-resolution and concept-resolution helpers into their own module at a later point.

Reviewer: haiku

### [NOTE] Two comments and one docstring contain wording that differs from the code

The docstring says a member removed whole "may hold no program's concept". The code refuses only when the held concept's program is not settled by this request, and it names the concept programs. The wording is close enough to mislead a reader who has not read the body. Tighten the docstring to match the check.

Reviewer: haiku

### Run Digest

- Response length: 6443 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 40
- Tokens — prompt / cached / cache write / completion / reasoning: 6242590 / 5790601 / 451941 / 94876 / not computed
- Duration: 440.1 s
- Cost: $1.12
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
