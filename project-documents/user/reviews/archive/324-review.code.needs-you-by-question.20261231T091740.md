---
docType: review
layer: project
reviewType: code
slice: needs-you-by-question
projectRules: [general.md, python.md, react.md, sql.md, testing.md, typescript.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/324-slice.needs-you-by-question.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 95a65f0d9e334ad5a2d55b9ab9b03833dd974bbc
reviewedTree: dac3342c5d316e961edcd025f889745a0d5cdb5d
reviewedBlob: 4cda5605b5fdd39f2e9d5c0932612bd7ae125efb
reviewedBlobCurrent: true
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/operations/needs_you_cases.py"
  - "src/amoeba/operations/answer_case.py"
  - "src/amoeba/store/case_ends.py"
  - "src/amoeba/store/sql_cases.py"
  - "src/amoeba/store/sql_said.py"
  - "src/amoeba/store/said.py"
  - "src/amoeba/store/case_list.py"
  - "src/amoeba/store/sql_case_list.py"
  - "src/amoeba/operations/write_to_session.py"
  - "src/amoeba/operations/steps/case_grants.py"
  - "src/amoeba/operations/grants.py"
  - "src/amoeba/operations/check_input.py"
  - "src/amoeba/operations/steps/cases.py"
  - "src/amoeba/store/cases.py"
  - "src/amoeba/operations/inbox.py"
  - "src/amoeba/store/sql_activity_columns.py"
  - "page/src/answer/drafts.tsx"
  - "page/src/needs-you/rows.ts"
  - "page/src/needs-you/NeedsYouPage.tsx"
  - "src/amoeba/cli/render/activity_record.py"
  - "src/amoeba/operations/steps/page_words.py"
  - "src/amoeba/operations/steps/case_basis.py"
  - "src/amoeba/operations/stand_in_said.py"
  - "src/amoeba/store/case_sessions.py"
  - "page/src/data/writes.ts"
  - "src/amoeba/cli/render/needs_you.py"
  - "project-documents/user/slices/324-slice.needs-you-by-question.md"
  - "src/amoeba/wiring.py"
  - "src/amoeba/cli/render/runs.py"
  - "src/amoeba/operations/check_instructions.md"
  - "src/amoeba/cli/turn_events.py"
  - "src/amoeba/operations/steps/report.py"
  - "src/amoeba/cli/claude_hooks.py"
  - "project-documents/user/reviews/pr-60-review.code.md"
  - "project-documents/user/reviews/324-review.slice.needs-you-by-question.md"
  - "docs/cli-contract.md"
searches:
  - "grep words_left_out|bounded_input in /Users/manta/source/repos/manta/amoeba/src"
  - "grep MessageKind\\.|kind <>|kind !=|kind = '|FROM messages in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep adoption|RECORD_TABLES|MessageKind in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/adoption.py"
  - "grep said_entry_uuid|to_machine|cases\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep delete_session|DELETE FROM sessions|delete_stale in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep Section\\b.*level|level\\??:|function Section in /Users/manta/source/repos/manta/amoeba/page/src/look/Section.tsx"
  - "grep sendAnswer|sendDismissal in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep def (wrapped|indented|prose_line)\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/text.py"
  - "grep session_said\\(|judge_input\\(|page_words in /Users/manta/source/repos/manta/amoeba/src"
  - "grep needs|recommendation|Recommend in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_prompt.py"
  - "grep page_calls|QUESTION_WRITES|run_page_write in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep closed_words|closed_said in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def run_recorded_answer in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/answer.py"
  - "grep \\[\"run_id\"\\]|\\.run_id\\b.*document|document.*\"run_id\"|get\\(\"run_id\"\\)|DismissResult|result\\.key\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def printable_model|def printable\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/printable.py"
  - "list_files project-documents/user/**/*324* in ."
  - "grep DISMISS|dismiss\\(|answer_module|answer\\( in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep render_status|needs_you_lines|status_needs|ScopedNeeds|\\.needs_you\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep for_pm|needs|recommendation|by_hand|question in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_instructions.md"
  - "grep page|Do what Amoeba recommends|message N|said N in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/check_instructions.md"
  - "grep amoeba_notices|DOOR_VERSION|case:|not_open|no_recommendation|measure|took_recommendation in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep notice|030|answered|dismissed|schema 29|version 30 in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep 324|needs.you|case in /Users/manta/source/repos/manta/amoeba/CHANGELOG.md"
  - "grep NOT_ENOUGH|destroy|his_alone|words_left_out|source in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in_check.py"
  - "grep can_grant|BY_REPLY|AUTHORIZED_BY in /Users/manta/source/repos/manta/amoeba/src"
  - "grep TAKEN_OPENING|Do what Amoeba recommends in /Users/manta/source/repos/manta/amoeba"
  - "grep SAID_TEXT_MAX_CHARS\\b.*=|SAID_LIST_LIMIT\\b.*=|MAX_BODY_LENGTH\\b.*=|CASE_TEXT_MAX_CHARS\\b.*=|REPORT_LINE_MAX_CHARS\\b.*= in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep WRITE_TO_SESSION_TEXT|text.*max_length|MAX_BODY_LENGTH in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/user_message_models.py"
  - "grep page_words|PageWordsView|class CaseTerms|CASE_OPEN_REPLY|max_bytes|MAX_REPLY|RESPONSE_MAX|MAX_BYTES in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire"
  - "grep sweep_cases\\(|\\bsweep\\(transaction|sweep_due\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep session_said\\(|writing_to\\(|_writing\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep writing|session_behind|differs_from_hub|send in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/session_view.py"
  - "grep export function reasonWords in /Users/manta/source/repos/manta/amoeba/page/src/activity/case-words.ts"
  - "grep looked_at.*name|LookUpName|reason: z\\. in /Users/manta/source/repos/manta/amoeba/page/src/data"
  - "grep SessionState\\.|UserPromptSubmit|PreToolUse|PostToolUse|Notification|\"Stop\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep channel in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep UserPromptSubmit|channel.*(hook|prompt|turn)|(hook|prompt).*channel in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep origin|isMeta|queue|channel in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/pm_requests.py"
  - "grep case_facts|needs-you.*behind|upgrade, so answer in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
turns: 76
promptTokens: 10651626
cachedTokens: 10117805
cacheWriteTokens: 533775
completionTokens: 38030
durationSeconds: 255.4
costUsd: 3.677418
runId: run-20261231-p456-3b21308a
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "An earlier answered, dismissed or aged case can hide a later wait"
    location: "src/amoeba/operations/needs_you_cases.py:237-240"
  - id: F002
    severity: note
    category: consistency-rot
    summary: "The \"Do this\" opening words are written out a second time in the check's instructions"
    location: "src/amoeba/operations/check_instructions.md:62"
  - id: F003
    severity: note
    category: documentation-drift
    summary: "A comment names a function that does not exist"
    location: "src/amoeba/store/sql_case_list.py:14"
  - id: F004
    severity: pass
    category: correctness
    summary: "Answering, grants and page words hold up on reading"
    location: "src/amoeba/operations/answer_case.py:107-151"
---

# Review: code — slice 324

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $3.6774 |

## Findings

### [CONCERN] An earlier answered, dismissed or aged case can hide a later wait

`_part_of_session` returns `None` when any case of the conversation was dealt with after the session's last report that was not `waiting` (`SELECT_LAST_WORKED`, `src/amoeba/store/sql_case_list.py:49-52`). It does this even if the session has started a new wait since that case closed.

The hooks report `working` only on `UserPromptSubmit` and after a question dialog (`src/amoeba/cli/turn_events.py:65-67`). A turn started by the pushed answer itself may report no `working` at all. I did not verify whether Claude Code fires `UserPromptSubmit` for a turn woken by a channel event; `pr-60-review.code.md:128` records the same open question.

If it does not fire, after case A is answered and the session is told:

- **Nothing asked:** the next turn's case B has `needs: nothing`. B is not listed, and A hides the session. D3 says such a session stays listed.
- **Settled but reply lost:** B is `settled`, and A hides the session. D2 says it stays listed.
- **Question dialog:** the new `waiting` report does not undo the hiding.
- **Permission prompt:** `_superseded` (`src/amoeba/operations/steps/report.py:93-97`) drops the line-less `waiting`, because the newest report is already `waiting`. The session is blocked on the user and appears nowhere in the list.

A possible fix is to let an ended case hide only the wait it closed. `_session_entries` already holds `report.reported_at`, so require the case to have closed at or after it. That does not cover the permission prompt, which needs its own handling, for example by not superseding it once a case has closed since the last `waiting`.

`tests/operations/test_needs_you_case_sessions.py` covers a second wait only with a `working` report in between. Add one without it for each of the situations above, and check the channel-turn hook behaviour in the live tier.

Reviewer: sonnet-high

### [NOTE] The "Do this" opening words are written out a second time in the check's instructions

`TAKEN_OPENING` (`src/amoeba/operations/case_recommendation.py:15`) is repeated as a literal in the check's instructions. The check uses those words to decide that a recommendation the user accepted can allow a guarded action. I found no test that ties the two together. If the constant changes, the instructions silently stop matching. Fill the text from the constant, as `{{ACTIONS}}` is filled, or assert in a test that the instructions contain it.

Reviewer: sonnet-high

### [NOTE] A comment names a function that does not exist

The comment says `store.case_list._listed` reads these columns by position. The function is `_waiting` (`src/amoeba/store/case_list.py:149`).

Reviewer: sonnet-high

### [PASS] Answering, grants and page words hold up on reading

- **One write:** an answer sweeps, checks the case, records the words, closes it and sends them inside the caller's single transaction.
- **Doors:** only the page creates a `said` record. An answer from the CLI or MCP becomes a notice.
- **Guarded actions:** `destroy` and `his_alone` are allowed only by the page answer to the case just before this one. The stop, wrote-since and words-left-out checks still run first (`src/amoeba/operations/grants.py:256-279`).
- **SQL:** the new statements I read are built from module constants and bind their values.

Reviewer: sonnet-high

### Run Digest

- Response length: 3658 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 76
- Tokens — prompt / cached / cache write / completion / reasoning: 10651626 / 10117805 / 533775 / 38030 / not computed
- Duration: 255.4 s
- Cost: $3.68
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
