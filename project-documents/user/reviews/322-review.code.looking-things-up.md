---
docType: review
layer: project
reviewType: code
slice: looking-things-up
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: project-documents/user/slices/322-slice.looking-things-up.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: 145b68ccc58b1fceaca619e68add36b0cdc30b4d
reviewedTree: 1322e605952eadd27ba9006acb65d1a50d9f4e3f
reviewedBlob: 30f784d6f319d3d47162a6eaf2cab455c1e6b80d
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/cli/stand_in_look_ups.py"
  - "src/amoeba/look_ups/runs.py"
  - "src/amoeba/look_ups/registry.py"
  - "src/amoeba/look_ups/record.py"
  - "src/amoeba/upstream/squadron/review_file.py"
  - "src/amoeba/upstream/registry_read.py"
  - "project-documents/user/reviews/322-review.code.looking-things-up.md"
  - "src/amoeba/operations/stand_in_judge.py"
  - "tests/cli/test_stand_in_look_ups.py"
searches:
  - "grep standing_left_out|STANDING_MAX_CHARS|StandingText|\\.standing\\b|is_package_name|read_review\\(|class Review\\b|SOURCES_VARIABLE in /Users/manta/source/repos/manta/amoeba"
  - "grep \\.cut\\b|cut=|ANSWER_MAX|MAX_CHARS|def _cut|standing_fact|class Found|class _Shape|\\.fact\\b|known= in /Users/manta/source/repos/manta/amoeba/src"
  - "grep standing answer|in full|cut|one word|verdict|fact|git_commit|environment variable|128 in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep standing answer|one word|\\bfact\\b|verdict|in full|shortened|environment|100,000|2,500|branch or tag|package's name in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/322-slice.looking-things-up.md"
  - "grep shortened|is cut|cut there|not above|amoeba_record in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep ^(reviewType|verdict): in /Users/manta/source/repos/manta/amoeba/project-documents/user/reviews"
  - "grep _FILES_NAMED|uncommitted|not committed|status in /Users/manta/source/repos/manta/amoeba/src/amoeba/look_ups/history.py"
  - "grep def git_commit|commit|HEX|_HASH|NotValid in /Users/manta/source/repos/manta/amoeba/src/amoeba/look_ups/history.py"
  - "grep ^reviewType:\\s*(?!(arch|code|slice|tasks)\\s*$).+|^verdict:\\s*(?!(PASS|CONCERNS|FAIL|UNKNOWN)\\s*$).+ in /Users/manta/source/repos/manta/amoeba/project-documents/user/reviews"
  - "grep one_line|_valid\\(|def answer|FACT_MAX in /Users/manta/source/repos/manta/amoeba/src/amoeba/look_ups/answers.py"
  - "grep ^(reviewType|verdict): in /Users/manta/source/repos/manta/amoeba/project-documents/user/reviews"
turns: 21
promptTokens: 496099
cachedTokens: 412683
cacheWriteTokens: 83402
completionTokens: 7459
durationSeconds: 54.4
costUsd: 0.451455
runId: run-20261228-p456-2fab848d
squadronVersion: 0.26.11
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "Shortened standing answers are no longer treated as whole"
    location: "src/amoeba/look_ups/record.py:191-194"
  - id: F002
    severity: pass
    category: correctness
    summary: "The other changes match the surrounding code"
    location: "src/amoeba/look_ups/runs.py:149-158"
  - id: F003
    severity: note
    category: other
    summary: "Halving can shorten answers more than the size limit requires"
    location: "src/amoeba/cli/stand_in_look_ups.py:73"
---

# Review: code — slice 322

**Verdict:** PASS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 3, closed 3

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.4515 |

## Earlier findings

Round diff: e55593851de01fa809110211ef7d03c35554737c..145b68ccc58b1fceaca619e68add36b0cdc30b4d.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/amoeba/look_ups/table.py:74 | `git_commit` tells the judge it accepts a branch or tag, then refuses them | closed | judge | — |
| F002 | CONCERN | src/amoeba/cli/stand_in_look_ups.py:50-53 | Left-out standing answers can overflow the environment variable and fail every judgement | closed | judge | — |
| F003 | CONCERN | src/amoeba/look_ups/registry.py:90 | Unvalidated file text can reach a look-up's `fact`, which is given to the agent | closed | judge | — |

## Findings

### [PASS] Shortened standing answers are no longer treated as whole

A shortened answer now returns `cut=True` with a different `fact`. `_gives_in_full` (`src/amoeba/operations/stand_in_judge.py:188-195`) requires both the `standing_fact` text and `not cut`, so a shortened answer cannot be quoted as a basis for a decision. `tests/look_ups/test_record.py:280` covers this.

`_standing_texts` (`src/amoeba/cli/stand_in_look_ups.py:58-73`) limits the combined size of the answers. `tests/cli/test_stand_in_look_ups.py:271` covers ASCII, non-ASCII and JSON-escaped text.

Reviewer: sonnet-high

### [PASS] The other changes match the surrounding code

- **Review facts:** the review kinds and verdicts I checked in the 320–322 review files are each a single word, so `_word` keeps them whole. The full text still appears in the answer body.
- **Package names:** `read_package` and `published` now share `is_package_name`, so the name rule is defined in one place.
- **Text changes:** the `git_commit` argument description now matches the hexadecimal-only check in `history.py`.

Reviewer: sonnet-high

### [NOTE] Halving can shorten answers more than the size limit requires

When the answers exceed 100,000 bytes, the per-answer limit drops from 2,500 straight to 1,250 characters. That is below the 2,000 characters a look-up answer may hold (`ANSWER_MAX_CHARS`).

An answer of 1,251–2,000 characters is then marked as cut and cannot be cited, even if a limit near 2,000 would have fitted everything. This takes about 40 long ASCII answers left out of the prompt, or about 20 in two-byte text. It errs on the safe side, so no change is required.

Reviewer: sonnet-high

### Run Digest

- Response length: 1954 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 21
- Tokens — prompt / cached / cache write / completion / reasoning: 496099 / 412683 / 83402 / 7459 / not computed
- Duration: 54.4 s
- Cost: $0.45
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
