---
docType: review
layer: project
reviewType: code
slice: the-check-and-the-grants
projectRules: [general.md, python.md, react.md, sql.md, testing.md, typescript.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/323-slice.the-check-and-the-grants.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: 6ec1e0d052f9dc43b6eb8321b92eb59db3f0cfbd
reviewedTree: 5fc83c4752862f10120e0c591598824c4863453d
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
  - "src/amoeba/operations/stand_in_check.py"
  - "src/amoeba/operations/steps/case_grants.py"
  - "src/replay/check_then.py"
  - "src/replay/check_count.py"
  - "src/amoeba/operations/steps/case_basis.py"
  - "src/amoeba/store/cases.py"
  - "src/amoeba/store/case_orders.py"
  - "src/amoeba/cli/render/orders.py"
  - "page/src/activity/case-view.tsx"
  - "page/src/data/case-schemas.ts"
  - "src/amoeba/operations/stand_in_files.py"
  - "src/amoeba/operations/stand_in_decide.py"
  - "docs/cli-contract.md"
  - "src/amoeba/store/schema/029_case_orders.sql"
  - "project-documents/user/slices/323-slice.the-check-and-the-grants.md"
  - "src/amoeba/operations/check_instructions.md"
  - "project-documents/user/reviews/323-review.code.the-check-and-the-grants.md"
  - "src/amoeba/operations/pm_requests.py"
searches:
  - "grep BasisView\\(|GrantView\\(|OrderView\\(|TypedWords\\(|text_cut|SAID_TEXT_MAX_CHARS|words_left_out in /Users/manta/source/repos/manta/amoeba/src"
  - "grep BasisKind\\.(RULE|JUDGMENT|LOOK_UP|SAID|STANDING)|BasedOn\\(|CaseOrder\\(|OrderGrant\\(|class CaseBasis|class CaseOrder|based_on in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep rules_paths_in|confirm\\(|why_withheld in /Users/manta/source/repos/manta/amoeba/src"
  - "grep case_models|BasisView|hide_input|_Model in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep RULE|class BasisKind in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep BasisKind|'rule'|\"rule\"|based_on in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/schema"
  - "grep case:\\d|based_on in /Users/manta/source/repos/manta/amoeba/page/src/testing"
  - "grep based_on:|kind: \"(rule|judgment|look_up|said|standing)\"|BasisKind\\. in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep BasisKind|basis.*kind.*(rule|judgment)|`rule`.*(path|basis) in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep (?i)carr(y|ies|ied).*once|once.*carr|each order|one order|per order|twice in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/323-slice.the-check-and-the-grants.md"
  - "grep (?i)order|once|each action in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/check_instructions.md"
  - "grep (?i)cut|left out|left_out|words_left_out in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/323-slice.the-check-and-the-grants.md"
  - "grep def fresh_user_entries|def _user_entry|isCompactSummary|isMeta|def user_words|command-name|<command|local-command|task-notification in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep another order|within one decision|twice in one|longer than a record|text_cut|cut message|4,000 char in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep 323 in /Users/manta/source/repos/manta/amoeba/DEVLOG.md"
  - "grep the 323 tasks|reopen|judge's rule|_RULES_HEADING|rules_paths_in in /Users/manta/source/repos/manta/amoeba/project-documents/user/tasks/323-tasks.the-check-and-the-grants.md"
  - "grep def _pm_words|def session_entries|def dialog_answer_of in /Users/manta/source/repos/manta/amoeba/src/amoeba"
turns: 40
promptTokens: 1303067
cachedTokens: 1192731
cacheWriteTokens: 110310
completionTokens: 13357
durationSeconds: 88.5
costUsd: 0.696554
runId: run-20261229-p456-6bfe6e59
squadronVersion: 0.26.14
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "One long message blocks every grant for the rest of the session"
    location: "src/amoeba/operations/check_input.py:115-117"
  - id: F002
    severity: note
    category: type-contract-debt
    summary: "`GrantView` accepts grants that can't exist"
    location: "src/amoeba/operations/case_models.py:148-151"
  - id: F003
    severity: pass
    category: other
    summary: "The other changes match the surrounding code"
    location: "src/amoeba/operations/stand_in_files.py:50"
---

# Review: code — slice 323

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 3, closed 0

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.6966 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | documentation-drift | CONCERN | src/amoeba/operations/grants.py:209-212 | The slice design doesn't record the two new withholding rules |

## Earlier findings

Round diff: 6ce7b4d85eecdb2ec51670625ea8126fafcc290f..5fc83c4752862f10120e0c591598824c4863453d.

## Findings

### [CONCERN] One long message blocks every grant for the rest of the session

Any shown message with `cut=True` now sets `words_left_out`. The cut is at 4,000 characters, set at `check_input.py:142` for unrecorded messages and `check_input.py:150` for recorded ones.

`_missing` returns `WORDS_LEFT_OUT` before it looks at any source (`grants.py:245`). So after one long paste or handoff brief, no standing answer, recorded "yes" or committed rule can allow anything. This lasts for the whole session, because the message stays in the transcript. The only way out is to answer the agent yourself or start a new session.

The hook doesn't need to lose that text. `entry.words` is the whole message (`pm_requests.py:291`), and `_within_bound` already limits the total to 60,000 characters.

**Fix:** pass the whole `entry.words` to the check for both kinds of message, and mark words as left out only when the 60,000 bound drops some. The hub still compares copied words with the cut `record.text`, so words past 4,000 characters can't grant anything. The replay only has cut records, so `check_then.py:62` should keep passing `text_cut`.

Reviewer: sonnet-high

### [NOTE] `GrantView` accepts grants that can't exist

`_check_names` lets through a `GrantView` of kind `look_up` or `judgment`, which `_GRANT_WORDS[grant.kind]` in `cli/render/orders.py:57` would fail on with a `KeyError`. It also doesn't check `commit`, which is meant to be set only for a rule. The current writer (`case_grants._stored`) builds grants only from a validated `Source`, so neither happens today.

Reviewer: sonnet-high

### [PASS] The other changes match the surrounding code

- **Rules headings:** the new regex no longer lets a path run across lines, and a heading with no text after it still doesn't count.
- **New validators:** they accept what `case_basis.py` and `case_grants._stored` write.
- **Page schema:** its union follows the same number and path rules as `BasisView`.
- **Replay:** `check_then.py` keeps the cut flag for both the older and the newest records.

Reviewer: sonnet-high

### Run Digest

- Response length: 2613 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 1303067 / 1192731 / 110310 / 13357 / not computed
- Duration: 88.5 s
- Cost: $0.70
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
