---
docType: review
layer: project
reviewType: arch
slice: stand-in
targetKind: arch
rulesSource: project
conventionsSource: AGENTS.md
projectRules: []
project: amoeba
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/architecture/320-arch.stand-in.md
aiModel: claude-fable-5-2
aiProfile: sdk
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: 41de54b838f8311a38174a5dc6d98d3379633292
reviewedBlob: 77a2e6a219d6341e3c9cf6974ec2b30348b7f218
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 10
injected:
  - key: input
    path: "project-documents/user/architecture/320-arch.stand-in.md"
    chars: 27623
    sha256: 7cdafc9a5f6d62504def7df5e5651f1a15620b14d8c172d8b9948efad93396db
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/answering/gate.py"
  - "src/amoeba/config/starter_config.yaml"
searches:
  - "grep authorize_items in /Users/manta/source/repos/manta/amoeba/src"
  - "grep 320|400|stand-in in /Users/manta/source/repos/manta/amoeba/project-documents/user/project-guides/001-initiative-plan.amoeba.md"
  - "list_files src/amoeba/**/*stand* in ."
  - "grep from amoeba\\.answering|import answering|amoeba\\.answering in /Users/manta/source/repos/manta/amoeba/src"
  - "grep fts5|MATCH|VIRTUAL TABLE in /Users/manta/source/repos/manta/amoeba/src"
  - "grep fts|VIRTUAL in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
  - "grep timeout|TIMEOUT|MODEL|claude|subprocess|max_blocks|MAX_ in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/stand_in.py"
  - "grep awaits_human|loop_exhausted|wake_command|wake command in /Users/manta/source/repos/manta/amoeba/src/amoeba"
sectionsInDocument: 20
sectionsCovered: 20
effort: medium
turns: 11
promptTokens: 109475
cachedTokens: 71533
cacheWriteTokens: 37936
completionTokens: 13368
durationSeconds: 146.2
costUsd: 1.158284
costBasis: provider
squadronVersion: 0.26.9
findings:
  - id: F001
    severity: fail
    category: feasibility
    summary: "\"Authority is code's\" rests on two judgments the model makes, and the replay cannot detect when they are wrong"
    location: "project-documents/user/architecture/320-arch.stand-in.md:121-140"
  - id: F002
    severity: concern
    category: consistency
    summary: "The phrase screen sends decisions that forbid or report an action to the PM"
    location: "project-documents/user/architecture/320-arch.stand-in.md:138"
  - id: F003
    severity: concern
    category: feasibility
    summary: "A mandate cannot run \"each slice end to end\" under the limits the document keeps"
    location: "project-documents/user/architecture/320-arch.stand-in.md:142-159"
  - id: F004
    severity: concern
    category: completeness
    summary: "Several states and limits have no exit"
    location: "project-documents/user/architecture/320-arch.stand-in.md:90-100"
  - id: F005
    severity: concern
    category: feasibility
    summary: "The replay set cannot measure the improvement that motivates the look-ups"
    location: "project-documents/user/architecture/320-arch.stand-in.md:188-195"
  - id: F006
    severity: concern
    category: abstraction
    summary: "Replacing a `BLOCKED:` line puts the judge's sentence into the repo"
    location: "project-documents/user/architecture/320-arch.stand-in.md:175"
  - id: F007
    severity: concern
    category: technology
    summary: "The judge's runtime and `ask` leave three things unsaid"
    location: "project-documents/user/architecture/320-arch.stand-in.md:242"
  - id: F008
    severity: concern
    category: completeness
    summary: "\"The store's own full-text index\" does not exist"
    location: "project-documents/user/architecture/320-arch.stand-in.md:165"
  - id: F009
    severity: concern
    category: antipattern
    summary: "Notes and the curation pass are more mechanism than the goal needs, and the slice order contradicts them"
    location: "project-documents/user/architecture/320-arch.stand-in.md:166-168"
  - id: F010
    severity: concern
    category: dependencies
    summary: "Removing the answering package is much larger than line 199 implies"
    location: "project-documents/user/architecture/320-arch.stand-in.md:197-201"
  - id: F011
    severity: note
    category: consistency
    summary: "Frontmatter and fallback wording"
    location: "project-documents/user/architecture/320-arch.stand-in.md:9"
---

# Review: arch — initiative 320

**Verdict:** FAIL
**Model:** claude-fable-5-2

## Findings

### [FAIL] "Authority is code's" rests on two judgments the model makes, and the replay cannot detect when they are wrong

Line 57 says code "checks that the words it names exist and apply". Line 137 specifies only that the reference "must exist, still stand, and reach this member". Code can check those three things, but not whether the words authorize this action.

- **Whether the words apply is the judge's call.** Whether `said` 412 ("yes") authorizes this release is a reading of his words, and nothing in the document checks it. A judge that cites any live `said` record passes every "His words" row, including "Destroying data" (line 134).
- **The kind of action is the judge's call.** The second check (line 138) is a phrase search over `authorize_items`. The starter config (`src/amoeba/config/starter_config.yaml:26-46`) has five keys: `push`, `merge_to_main`, `release`, `destructive_database_statement`, `policy_change`. None covers "Starting work he did not name", "Spending", "updating an installed copy" or "sending anything outside his machines". The first of those is the row behind issue 46 and the 54-question group in line 67. For those rows the judge's own label is the only gate.
- **The injection claim does not hold.** Line 231 says what remains after injection is "a bad choice inside asked-for work". An injected judge that labels a release as "a choice inside work he asked for", resting on engineering judgment, passes the table whenever the phrase list misses the wording.
- **The measure is circular.** "Wrong orders" (line 193) are "decisions on a guarded row with no valid words behind them", and the bar is none. No independent source for the row is named, and line 190 says he labels nothing. A decision wrongly placed on row 1 is never counted, so the bar of none can be met while the failure it exists to catch occurs.
- **The existing config conflicts with the table.** `authorize_items` carries `denied_by_default` (false for `merge_to_main`) and is read per member in `src/amoeba/operations/member_answering.py`. The table says merging always needs his words. The document does not say which wins.

Three things need to be specified before slice 1 ("the authority table", line 248) can be designed:

1. What code checks structurally for each kind of reference. For example: a mandate's member, initiative and stop list; a standing answer that names an `authorize_items` key; a `said` record whose question is this case's.
2. Which kinds of action have a code-side screen, and what the screen is for the rows `authorize_items` does not cover.
3. Where the replay's kind labels come from, independent of the judge under test.

### [CONCERN] The phrase screen sends decisions that forbid or report an action to the PM

The current screen (`src/amoeba/answering/gate.py:39-53`) is a substring match on the question and the answer. Line 138 keeps it and applies "the stricter of the two". A decision such as "do not cut a release, 0.9.0 is already published" contains a guarded phrase, so it lands on the release row and goes to the PM. That is the case walkthrough step 2 (line 216) says he never sees, and the three wrong releases in line 67 are the motivating example. The screen has to tell a decision that orders an action from one that forbids it or says it is done, or the document has to accept the needless-question cost and say so.

### [CONCERN] A mandate cannot run "each slice end to end" under the limits the document keeps

- **The send-back limit.** Line 155 delivers each next step to the finishing session "as its decision", which is a block that continues the same turn. Line 172 keeps that at five per turn, then "the question goes to the PM". Walkthrough step 3 (line 217) has more steps than that for one initiative. The mandate stops at the fifth step, and the document does not say so.
- **The wake limit.** The wake command path has `max_wakes_per_day: 6` in the starter config. The document does not say what a mandate does when it is hit.
- **What advances it.** Line 66 says a pattern test skips turns "that hand nothing over". A session that reports "slice 321 merged" and stops may hand nothing over. The only stated recovery is "nothing has moved under it for a number of days" (line 157).
- **Who builds the record.** A mandate is a structured record (lines 146-149) that later authorizes starting work. In a session it is extracted from free text, and the document does not say whether the judge or code does this. A missed "stop before 324" is a wrong order, and the one-line repeat-back (line 217) goes to a PM who is usually away.
- **"A live session in that checkout" (lines 155, 177).** That session may be doing unrelated work. The document does not say how the step reaches it (inbox, or its next turn end), or what happens when it is busy.

### [CONCERN] Several states and limits have no exit

- **Settled is not final.** Line 95 says it is "final once delivered". Lines 85, 96 and 163 let the agent decline it and the PM overrule it, both after delivery. The table needs those transitions.
- **A decision that was not delivered.** Line 95 sends it to `failed`. At a turn end, delivery is the hook's output to the client. The document does not say how the hub learns it failed.
- **A paused run whose case expires.** Line 100 says the run "is told to drop that line of work". A paused run cannot be told anything. The run record's exit (cancel, or resume with an instruction) is not given.
- **The hub is down when a run pauses or finishes.** Line 222 covers only the turn-end hook. Squadron starts the pause command once (line 70), and "Nothing is queued for later". The run is then paused with no case and no "Needs you" entry. Nothing says the machine report creates the case later.
- **"The work moves on without it" (line 98).** Nothing says what detects this.
- **Retention.** The starter config has `said_keep_days: 30`, while line 71 says 365. Cases are deleted by age. A mandate, a note or a past decision can outlive the `said` record or case it cites, and line 137 then fails "must exist". The document should say what a mandate does when its words have been pruned.

### [CONCERN] The replay set cannot measure the improvement that motivates the look-ups

- **The headline case is excluded.** Line 192 answers GitHub and registry look-ups "as unknown". The motivating failure (line 67) was a release already live, which only those look-ups settle. Those entries replay as left to the PM, which raises "needless questions" for the change that fixes them.
- **Rebuilding the past.** "Git, plans and rules are read as they stood at that time" needs a checkout of every repo at each entry's timestamp. Session memory and the standing answers at that moment are in neither git nor the day logs described.
- **Who labels.** "Worked out from his reply" (line 190) does not say by what. If a model does it, the label is another judgment with its own error.
- **A bar of none on a model run.** The judge is not deterministic. The document does not say how many runs make a pass.
- **Cost and time.** At the trial's figures (line 117), roughly 800 entries cost about $55 and take hours in series. Line 194 requires this for "every change to the instructions, the model or the table". Line 233 costs only daily use.

### [CONCERN] Replacing a `BLOCKED:` line puts the judge's sentence into the repo

Line 56 says the look-ups cannot change a repo, and line 48 gives the reason: the judge "reads text other agents wrote". Here code commits a sentence the model wrote into a task file, and the resumed agent reads it as its instruction. Text injected into the judge reaches a repo by that path.

Three things are unspecified:
- Which branch and working tree the commit lands in, when the paused run may have uncommitted work.
- What decides that a reason is "on the PM's rows". It is the judge again, with no screen.
- That Squadron resumes an `awaits_human` pause after a file edit. Line 235 says the first half "does not wait" for Squadron, without evidence.

The table (lines 125-135) also has no row for "credentials or access you do not have", which is a valid `BLOCKED:` reason in the project rules. It has no stated default for a kind that fits no row.

### [CONCERN] The judge's runtime and `ask` leave three things unsaid

- **Recursion.** The judge is a Claude Code command-line run on a machine where `amoeba init` installed a turn-end hook in the PM's user settings. Line 180 says pipeline agents do not load his hooks. Nothing says the judge's own run does not. If it does, each judgement ends by starting another. The seam's list of required limits should add: no user hooks, no MCP servers, no user memory.
- **A caller with no checkout.** Line 62 says the judge runs on the machine holding the checkout. Line 208 has 400's coordinator, an agent on the hub, call `ask`. The document does not say which machine judges, or what `ask` returns when that machine is asleep. This is the one interface the 320/400 split rests on.
- **`ask` blocks for up to the judge's limit.** That is 90 seconds today (line 232). The document does not say what the agent receives if its client's tool-call timeout is shorter.

### [CONCERN] "The store's own full-text index" does not exist

There is no FTS table or `MATCH` query anywhere under `src/amoeba/store`. The index is new schema, a migration, and maintenance on case write and prune. It has to meet line 240's "reads of cases use an index from the start". It belongs in the slice list, not described as an existing facility.

### [CONCERN] Notes and the curation pass are more mechanism than the goal needs, and the slice order contradicts them

The goal "it gets better without him writing rules" is met by storing overrules and searching past cases (lines 163-165). Notes add:
- a second memory with its own reach rules;
- a per-member cap with merge-or-drop behaviour (line 239);
- a scheduled pass claimed by a machine;
- suggested standing-answer wording.

Line 166 gives a note no authority. It is evidence only for rows 1 and 2, where "anything" already suffices. Line 168 says of the pass that "nothing depends on it".

The order is also inconsistent. Notes ship in slice 3 (line 250), but only the pass, slice 8 (line 255), creates them.

Cut notes and the curation pass from this architecture. Keep overrules and case search. Add notes back only if the replay shows that search misses.

Judge-made matching of the same question across sessions (lines 184, 237) is a second candidate. The document itself says a wrong match hides a question.

### [CONCERN] Removing the answering package is much larger than line 199 implies

`amoeba.answering` is imported well beyond "the settings types, the passage kinds":
- `AnsweredBy` and `DeclineReason` are used by the renderers, `needs_you_models`, `activity_models`, `decisions_models`, `claim_waiting` and `list_view`.
- `user_config.py` imports its settings types.
- `gate.py`, the screen that line 138 reuses, lives inside the package being deleted.

Slice 1 needs that screen, and slice 5 deletes the package. The document should say where the screen and the shared types go, and in which slice. The same applies to `answer_limit`, `answering_wait_seconds` and `max_cost_usd`, which line 199 does not mention.

### [NOTE] Frontmatter and fallback wording

- `dependencies` omits 140, whose question record the design keeps (lines 88, 261).
- Line 177 gives finished-run leftovers two fallbacks: a live session, else the wake command. Line 155 gives three. Line 227 implies the third applies to both.

### Run Digest

- Response length: 15036 chars
- Response is newline-free: no
- Tool calls made: 10
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: medium
- Turns: 11
- Tokens — prompt / cached / cache write / completion / reasoning: 109475 / 71533 / 37936 / 13368 / not computed
- Duration: 146.2 s
- Cost: $1.16 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 11
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 11
- Finding-shaped matches — surviving validation: 11
