---
docType: review
layer: project
reviewType: code
slice: cases
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: project-documents/user/slices/320-slice.cases.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: 40240c49b8d12dfcda724add0ecbdeeea53429ff
reviewedBlob: d0ba877c41ec44da6b84d4a7924ddce3c5ea173e
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/cli/stand_in_case.py"
  - "src/amoeba/cli/stand_in_rules.py"
  - "tests/cli/test_stand_in_decides_nothing.py"
  - "src/amoeba/operations/steps/models_cases.py"
  - "tests/cli/stand_in_support.py"
  - "src/amoeba/operations/pm_requests.py"
searches:
  - "grep gather_rules|gather_memory|read_text|UnicodeDecodeError|UnicodeError|ShownRequest in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files **/stand_in* in /Users/manta/source/repos/manta/amoeba"
  - "grep def pm_prompt in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \\\\xe9|\\\\xff|\\\\ud[89a-f]|UnicodeDecodeError|UnicodeError|TextIOWrapper|UTF-8|utf_8 in /Users/manta/source/repos/manta/amoeba/tests"
turns: 12
promptTokens: 217160
cachedTokens: 154339
cacheWriteTokens: 62813
completionTokens: 5591
durationSeconds: 37.0
costUsd: 0.324242
runId: run-20261228-p456-00571084
squadronVersion: 0.26.9
findings:
  - id: F001
    severity: note
    category: correctness
    summary: "The model call's encoding depends on the locale"
    location: "src/amoeba/cli/stand_in_command.py:137-138"
  - id: F002
    severity: pass
    category: error-handling-observability
    summary: "Unreadable rules and memory files stop the judgement"
    location: "src/amoeba/cli/stand_in_rules.py:14-19"
  - id: F003
    severity: pass
    category: error-handling-observability
    summary: "Malformed transcript IDs are handled at the validation boundary"
    location: "src/amoeba/cli/stand_in_case.py:124-132"
---

# Review: code — slice 320

**Verdict:** PASS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 3, closed 1

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.3242 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | src/amoeba/cli/stand_in_command.py:277 | Two of the new encoding failure paths have no test |

## Earlier findings

Round diff: 7d9fcd7c6c4d076f53ab3d9fac1b0974dbc84109..40240c49b8d12dfcda724add0ecbdeeea53429ff.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/amoeba/cli/stand_in_command.py:220-225 | Some errors bypass the hook's failure handling | closed | judge | — |

## Findings

### [NOTE] The model call's encoding depends on the locale

The comment says the error means a reply "that is no UTF-8". However, `subprocess.run` at line 131 passes `text=True` without `encoding`, so both directions use the locale's encoding. The rules files, by contrast, are read explicitly as UTF-8. Passing `encoding="utf-8"` would make the comment true on every machine. It would also keep the `'utf-8' codec` assertion in `tests/cli/test_stand_in_decides_nothing.py:239` from depending on the test machine's locale.

Reviewer: sonnet-high

### [PASS] Unreadable rules and memory files stop the judgement

Both `gather_rules` and `gather_memory` read through `_read`, which names the file in a `StandInError`. `_decide` catches that error and settles the case as `FAILED` before re-raising, so no model is asked with a rule missing. The rules-file path is tested, and the memory path uses the same helper.

Reviewer: sonnet-high

### [PASS] Malformed transcript IDs are handled at the validation boundary

The requests are now plain dicts, so `ShownRequest` validation happens in `_run`, where `ValidationError` is caught and reported without the input values. The new test checks that no model is asked, no case is opened, and the message text and ID stay out of stderr.

Reviewer: sonnet-high

### Run Digest

- Response length: 1810 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 12
- Tokens — prompt / cached / cache write / completion / reasoning: 217160 / 154339 / 62813 / 5591 / not computed
- Duration: 37.0 s
- Cost: $0.32
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
