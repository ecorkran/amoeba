---
docType: review
layer: project
reviewType: code
slice: the-check-and-the-grants
projectRules: [general.md, python.md, react.md, sql.md, testing.md, typescript.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: project-documents/user/slices/323-slice.the-check-and-the-grants.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: 0239f98ef9b3a352590501e7c52207e20d0ffb89
reviewedTree: 4c797c7ac4ce11b721d4968547d7fcd8718ec674
reviewedBlob: b53523bfe671586531cc21d4ecefb5671a46634d
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/operations/grants.py"
  - "src/amoeba/operations/check_input.py"
  - "src/amoeba/operations/case_models.py"
  - "src/amoeba/store/case_orders.py"
  - "src/amoeba/cli/render/orders.py"
  - "src/amoeba/operations/steps/case_basis.py"
  - "src/amoeba/operations/steps/case_grants.py"
  - "src/amoeba/store/cases.py"
  - "src/amoeba/store/case_values.py"
  - "src/replay/check_then.py"
  - "src/amoeba/operations/stand_in_check.py"
  - "src/amoeba/operations/stand_in_files.py"
  - "project-documents/user/slices/323-slice.the-check-and-the-grants.md"
  - "page/src/activity/case-view.tsx"
  - "src/amoeba/cli/render/case.py"
searches:
  - "grep text_cut|BasisView\\(|GrantView\\(|OrderView\\(|TypedWords\\(|BasisView\\.|model_validate.*(BasisView|CaseView) in /Users/manta/source/repos/manta/amoeba/src"
  - "grep CaseBasis|class Basis|Basis\\(|CaseOrder\\(|OrderGrant\\(|CaseGrant\\(|BasisKind\\. in /Users/manta/source/repos/manta/amoeba/src"
  - "grep BasisKind|basisSchema|based_on|caseSchema|BasisKind\\.Rule in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep words_left_out|left_out in /Users/manta/source/repos/manta/amoeba/src"
  - "grep _allowed\\(|order_lines|_LEFT_OUT|WORDS_LEFT_OUT|words_left_out|not everything you said|cut for length|oldest.*left out in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep cut as a record|once|WORDS_LEFT_OUT|left out|carried|used up|path is set|1,000 characters|4,000 in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/323-slice.the-check-and-the-grants.md"
  - "grep rules_paths_in|_RULES_HEADING in /Users/manta/source/repos/manta/amoeba/src"
  - "grep RULE|path in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/models_cases.py"
  - "grep BasisKind|based_on.*kind|`standing`, `said`|`look_up`|kind `rule`|a rules file|\"kind\": \"rule\" in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep twice|one decision|within one|cut.*left out|message that was cut in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/323-slice.the-check-and-the-grants.md"
  - "grep \"rule\"|kind.*rule|path in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema/029_case_orders.sql"
turns: 28
promptTokens: 589352
cachedTokens: 518107
cacheWriteTokens: 71229
completionTokens: 9931
durationSeconds: 65.7
costUsd: 0.438432
runId: run-20261229-p456-6bfe6e59
squadronVersion: 0.26.14
findings:
  - id: F001
    severity: note
    category: type-contract-debt
    summary: "`GrantView` does not check `commit`"
    location: "src/amoeba/operations/case_models.py:148-151"
  - id: F002
    severity: pass
    category: correctness
    summary: "The other changes match the code around them"
    location: "src/amoeba/operations/case_models.py:38-43"
---

# Review: code — slice 323

**Verdict:** PASS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 2, closed 4

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.4384 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | documentation-drift | CONCERN | src/amoeba/operations/grants.py:196-214 | Slice design does not record the two new rules for withholding grants |

## Earlier findings

Round diff: 565a419a0df3db7864aa5813a67fc65e5e287f98..0239f98ef9b3a352590501e7c52207e20d0ffb89.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | FAIL | src/amoeba/operations/stand_in_files.py:50 | The rules-heading regex matches across files, so a cited rule is dropped | closed | judge | — |
| F002 | FAIL | src/amoeba/operations/check_input.py:133 | A stop past 4,000 characters is cut away and nothing is marked as left out | closed | judge | — |
| F003 | CONCERN | src/amoeba/operations/grants.py:248 | One "yes" can carry two releases within a single decision | closed | judge | — |
| F004 | CONCERN | page/src/activity/case-view.tsx:14 | Nullable `number` and `path` are covered with fallback values | closed | judge | — |

## Findings

### [NOTE] `GrantView` does not check `commit`

`_check_names` checks `number` and `path` against the kind, but not `commit`. The field comment says `commit` is set only for a rule, and `Source` enforces that (`src/amoeba/operations/grants.py:74`). A rule grant with no commit would pass here, and `_allowed` would print it without "at …".

Reviewer: sonnet-high

### [PASS] The other changes match the code around them

- **Stored data:** the new validators accept everything that `case_basis.py` and `case_grants._stored` write. The design says `rule` and `judgment` bases are new in this slice, so older rows should not be refused.
- **Page schema:** the discriminated union follows the same naming rules as the Python validator.
- **Cut flag:** both the hook and the replay now pass it through, for recorded and unrecorded messages.
- **Rules headings:** the regex no longer lets a path run across lines, and it still skips a heading with no text after it.

Reviewer: sonnet-high

### Run Digest

- Response length: 1523 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 28
- Tokens — prompt / cached / cache write / completion / reasoning: 589352 / 518107 / 71229 / 9931 / not computed
- Duration: 65.7 s
- Cost: $0.44
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
