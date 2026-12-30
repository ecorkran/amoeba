---
docType: review
layer: project
reviewType: code
slice: the-check-and-the-grants
projectRules: [general.md, python.md, react.md, sql.md, testing.md, typescript.md]
project: amoeba
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/323-slice.the-check-and-the-grants.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: 565a419a0df3db7864aa5813a67fc65e5e287f98
reviewedTree: 4c797c7ac4ce11b721d4968547d7fcd8718ec674
reviewedBlob: 583dfb9b36fd725491757bfd8c5b50af38a73759
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/operations/stand_in_judge.py"
  - "project-documents/user/slices/323-slice.the-check-and-the-grants.md"
  - "src/amoeba/operations/pm_requests.py"
  - "src/amoeba/committed_files/source_files.py"
  - "src/amoeba/committed_files/rule_entries.py"
  - "src/amoeba/operations/stand_in_said.py"
  - "src/amoeba/operations/judge_input.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/stand_in_files.py"
searches:
  - "grep def (fresh_user_entries|transcript_newest_first|session_entries|newest_lines|_user_entry|_entry)\\b|SAID_TEXT_MAX_CHARS\\b.*=|def choose_quote in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files project-documents/user/**/323* in ."
  - "grep text_cut|SAID_TEXT_MAX_CHARS in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def git_root in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/here.py"
  - "grep def read_committed_sources in /Users/manta/source/repos/manta/amoeba/src/amoeba/committed_files/source_reads.py"
  - "grep def model_seconds in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_case.py"
  - "grep judge_check_model|judge_turn_seconds in /Users/manta/source/repos/manta/amoeba/src"
  - "grep class RulesChoice in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/setting_types.py"
  - "grep glob|fnmatch|def _locate|def _matches|def select in /Users/manta/source/repos/manta/amoeba/src/amoeba/committed_files"
  - "grep RulesPath\\b.*=|def _checked_rules_path|def _rules_path in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/setting_types.py"
  - "grep BasisKind|based_on in /Users/manta/source/repos/manta/amoeba"
  - "grep def first_said_since|def standing_reaching in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep judge_hand_off\\(|\\.quotes\\b|quotes= in /Users/manta/source/repos/manta/amoeba/src"
  - "grep SELECT_FIRST_SAID_SINCE|SELECT_STANDING_REACHING in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep SaidSource\\.PAGE in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep said=|terms\\.said|SAID_LIST_LIMIT|said_of in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/cases.py"
  - "grep rules_paths_in in /Users/manta/source/repos/manta/amoeba"
  - "grep def _cut\\b|def _cut\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_prompt.py"
  - "grep SAID_TEXT_MAX_CHARS\\]|return tuple\\(words\\), bool|words_left_out=left_out|def typed_words in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/check_input.py"
  - "grep def confirm|return tuple\\(_confirmed|return Missing\\.USED|source\\.number or 0|missing = _RULES in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/grants.py"
  - "grep \\?\\? \"\"|number: z|path: z in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep order\\.missing or|grant\\.path or|item\\.path in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render"
turns: 32
promptTokens: 3213004
cachedTokens: 2896387
cacheWriteTokens: 316595
completionTokens: 27790
durationSeconds: 180.9
costUsd: 1.935382
runId: run-20261229-p456-6bfe6e59
squadronVersion: 0.26.14
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "The rules-heading regex matches across files, so a cited rule is dropped"
    location: "src/amoeba/operations/stand_in_files.py:50"
  - id: F002
    severity: fail
    category: correctness
    summary: "A stop past 4,000 characters is cut away and nothing is marked as left out"
    location: "src/amoeba/operations/check_input.py:133"
  - id: F003
    severity: concern
    category: correctness
    summary: "One \"yes\" can carry two releases within a single decision"
    location: "src/amoeba/operations/grants.py:248"
  - id: F004
    severity: concern
    category: type-contract-debt
    summary: "Nullable `number` and `path` are covered with fallback values"
    location: "page/src/activity/case-view.tsx:14"
  - id: F005
    severity: note
    category: architectural-decay
    summary: "Some wording and quoting logic now lives in two places"
    location: "src/amoeba/operations/stand_in_judge.py:171"
---

# Review: code — slice 323

**Verdict:** FAIL
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $1.9354 |

## Findings

### [FAIL] The rules-heading regex matches across files, so a cited rule is dropped

`_RULES_HEADING` is `^--- (.+) ---\n(?=.)` with `MULTILINE | DOTALL`. Under `DOTALL`, the greedy `(.+)` crosses newlines. It runs from the first heading to the last ` ---\n` that has text after it.

With the real `rules_text` format and two files, `findall` returns one string, roughly `"/a/CLAUDE.md ---\n<text>\n\n--- /b/CLAUDE.md"`. Neither real path is in the set. So `stand_in_judge.py:181` sets `judgement.rule` to `None`. That is the normal case, for example a global `CLAUDE.md` plus a repo one.

The effects:
- The case loses its `rule` basis, against D6.
- If nothing else is cited and no order rests on a source, the agent is told "no words of the user's decide it", and the case records Amoeba's own judgment. Both are wrong when the judge relied on a rule.

`test_only_a_rules_file_that_was_shown_is_kept` passes only because its cut leaves one heading with text after it. The other tests I saw use a single rules file.

Fix: drop `DOTALL` and use `(?=[\s\S])` for the lookahead. Add a test with two whole files built by `rules_text`.

Reviewer: sonnet-high

### [FAIL] A stop past 4,000 characters is cut away and nothing is marked as left out

`typed_words` cuts an unrecorded message to `SAID_TEXT_MAX_CHARS`. For a recorded one (line 135) it uses `record.text`, which `record_said_command.py:227` has already cut, and ignores `record.text_cut`. Neither path sets `words_left_out`.

Take a long pasted log that ends "don't push anything yet". The check never sees that sentence, `stopped` stays false, and a push allowed by a standing answer or rule is delivered. The judge's copy of the requests is cut too.

This breaks the invariant stated on `CheckInput.words_left_out`: missing words may hold a stop, so nothing guarded is granted. D2 does say "Each is cut as a record is", but its reason for withholding on omitted words applies equally to cut ones.

Fix: keep the cut, report it as left out when `len(entry.words) > SAID_TEXT_MAX_CHARS` or `record.text_cut`, and update D2. `test_a_message_with_no_record_is_cut_as_a_record_is` should also assert `words_left_out`.

Reviewer: sonnet-high

### [CONCERN] One "yes" can carry two releases within a single decision

`_said` looks only at `facts.uses`, which holds uses from earlier settled cases. `confirm` (lines 193–195) judges each order on its own. So "Release 0.9.0 and then 0.9.1", with two `release` orders both citing `said 1`, passes both.

D4 says one message carries one of each action, and the success criterion says a second release resting on the same "yes" goes to the user. Only the check model's reading stands in the way here.

Fix: have `confirm` also count the `(number, action)` pairs it has already granted in this call, and add a test. This also holds a check that lists one release twice, which is the safe side D4 asks for.

Reviewer: sonnet-high

### [CONCERN] Nullable `number` and `path` are covered with fallback values

`BasisView` and `GrantView` allow `number` and `path` to be null for any kind. Readers then fill the gap with placeholders, against the rule "Never use silent fallback values":
- `case-view.tsx:14`, `:16`, `:41` and `:78` use `?? ""`, so a bad record renders as `look-up ` or links to `said:`.
- `grants.py:235` and `:242` use `source.number or 0`.
- `cli/render/orders.py:31` uses `order.missing or ""`, which prints "no words of yours allow it: " with no reason.
- `cli/render/orders.py:52` (`grant.path or grant.number`) and `cli/render/case.py:96` can print `None`.

A discriminated union by `kind` in the zod schema, or an explicit error at these points, would make the bad state visible.

Reviewer: sonnet-high

### [NOTE] Some wording and quoting logic now lives in two places

- `judge_hand_off` still builds `quotes` (lines 171–172). `decide` replaces them for every delivered decision, so in the hook they are never used. They only show up in the replay's text for held decisions.
- `_GRANT_WORDS` in `cli/render/orders.py` repeats three strings of `_BASIS_WORDS` in `cli/render/case.py`.
- `_BRANCHES` in `replay/check_then.py` repeats the `HEADS` and `REMOTES` constants from `upstream/main_branch.py`.

Reviewer: sonnet-high

### Run Digest

- Response length: 4526 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 32
- Tokens — prompt / cached / cache write / completion / reasoning: 3213004 / 2896387 / 316595 / 27790 / not computed
- Duration: 180.9 s
- Cost: $1.94
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
