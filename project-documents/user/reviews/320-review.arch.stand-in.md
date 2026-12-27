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
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/architecture/320-arch.stand-in.md
aiModel: claude-fable-5-2
aiProfile: sdk
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: 41de54b838f8311a38174a5dc6d98d3379633292
reviewedBlob: 35299c802d45b811edfd79aea6f9f087aa7c048a
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 16
injected:
  - key: input
    path: "project-documents/user/architecture/320-arch.stand-in.md"
    chars: 32890
    sha256: 999191b0898b3444eaf54df3341a68b1d353bd84ec76d86143fe7b76c4cb51a9
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/config/starter_config.yaml"
searches:
  - "grep ^#{2,4} .*(320|400|Stand-In|stand-in) in /Users/manta/source/repos/manta/amoeba/project-documents/user/project-guides/001-initiative-plan.amoeba.md"
  - "grep answer_model|check_model|max_cost_usd|answer_limit|answering_wait_seconds|passages_max_chars|authorize_items in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep fts5|FTS5|MATCH  in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "list_files src/amoeba/stand_in*/**/*.py in ."
  - "list_files src/amoeba/answering/*.py in ."
  - "grep postgres|psycopg|sqlite3|asyncpg in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep 320|dreaming|Stand-in|stand-in in /Users/manta/source/repos/manta/amoeba/project-documents/user/project-guides/001-initiative-plan.amoeba.md"
  - "grep stand.in|stand_in in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep said_retention|retention_days|365 in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep wake_command|wakes_per_day|wake_limit|daily_wake in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep said_keep_days|keep_days in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep allowed|allows|scope|members in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/standing_models.py"
  - "grep wake_timeout_seconds|max_wakes_per_day in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep TIMEOUT|MODEL|claude|-- in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/stand_in_command.py"
sectionsInDocument: 20
sectionsCovered: 20
effort: medium
turns: 17
promptTokens: 201974
cachedTokens: 154864
cacheWriteTokens: 47100
completionTokens: 18464
durationSeconds: 203.2
costUsd: 1.525607
costBasis: provider
squadronVersion: 0.26.9
findings:
  - id: F001
    severity: concern
    category: consistency
    summary: "The check's inputs contradict its stated isolation and cannot decide what it is asked to decide"
    location: "project-documents/user/architecture/320-arch.stand-in.md:150-167"
  - id: F002
    severity: concern
    category: completeness
    summary: "Mandate, overrule and decline recognition all depend on a judge call the pre-filter skips"
    location: "project-documents/user/architecture/320-arch.stand-in.md:203"
  - id: F003
    severity: concern
    category: completeness
    summary: "Mandate advancement has no stated owner, and two triggers can deliver the same step"
    location: "project-documents/user/architecture/320-arch.stand-in.md:183-189"
  - id: F004
    severity: concern
    category: feasibility
    summary: "Carrying a mandate through the wake command collides with existing wake limits"
    location: "project-documents/user/architecture/320-arch.stand-in.md:185"
  - id: F005
    severity: concern
    category: completeness
    summary: "Run-side loops have no stated bound, and a closed case leaves a paused run in an undefined place"
    location: "project-documents/user/architecture/320-arch.stand-in.md:204-213"
  - id: F006
    severity: concern
    category: technology
    summary: "Kept config keys cannot serve both consumers, and one time limit cannot serve every entry point"
    location: "project-documents/user/architecture/320-arch.stand-in.md:236"
  - id: F007
    severity: concern
    category: abstraction
    summary: "\"Read-only\" look-ups with free parameters are a sending channel"
    location: "project-documents/user/architecture/320-arch.stand-in.md:121-130"
  - id: F008
    severity: concern
    category: completeness
    summary: "Standing-answer allow lists are derived \"from their own wording\" by an unnamed mechanism"
    location: "project-documents/user/architecture/320-arch.stand-in.md:159"
  - id: F009
    severity: concern
    category: consistency
    summary: "The guarded \"merging\" line contradicts the mandate and the project's own process"
    location: "project-documents/user/architecture/320-arch.stand-in.md:140-141"
  - id: F010
    severity: concern
    category: completeness
    summary: "\"One entry per question, sorted by what it stalls\" has no mechanism"
    location: "project-documents/user/architecture/320-arch.stand-in.md:217"
  - id: F011
    severity: concern
    category: antipattern
    summary: "The first slice is several slices, and as-of look-ups for replay are a second implementation of each look-up"
    location: "project-documents/user/architecture/320-arch.stand-in.md:286"
  - id: F012
    severity: note
    category: technology
    summary: "Full-text search over model-written queries needs query sanitising"
    location: "project-documents/user/architecture/320-arch.stand-in.md:197-199"
  - id: F013
    severity: note
    category: dependencies
    summary: "Until the shared rule changes, the agent is told to refuse mandate steps"
    location: "project-documents/user/architecture/320-arch.stand-in.md:191"
---

# Review: arch — initiative 320

**Verdict:** CONCERNS
**Model:** claude-fable-5-2

## Findings

### [CONCERN] The check's inputs contradict its stated isolation and cannot decide what it is asked to decide

Lines 58, 152 and 271 say the check sees nothing an agent wrote. Line 152 also gives it "the question each answered", which is agent-written text, so the isolation claim is false as written. Three further gaps:
- **Decisions by reference.** The check lists guarded actions from the decision text alone. A decision such as "go ahead with option B" or "continue as you proposed" orders whatever the agent's message said, which the check never sees, so it lists nothing and the decision is delivered. Line 167 admits wording can hide an order, but nothing requires a decision to be self-contained, or sends one that refers to unseen text to the PM.
- **"Work he did not name" is undecidable from its inputs.** This is the issue 46 failure. The check sees only the words the judge chose to cite, so the judge controls its view of what was asked. The case already holds "the PM's request it belongs to" (line 83), which is his words and selected by code, but line 152 does not give it to the check.
- **Several lines turn on facts, not wording.** "Removing what the agent itself created" (line 148, unguarded) versus "destroying data that cannot be recovered" (line 145); "outside his machines" (line 143); "beyond what the asked-for work needs" (line 144). The check has no look-up results, so it takes the judge's wording on trust, which is what the split was meant to prevent.

The document should state which code-selected inputs the check gets (the request, look-up results as data), require self-contained decisions, and say what a `said` grant's lifetime is: line 160 lets a "yes, release it" be cited again with no age limit or single use.

### [CONCERN] Mandate, overrule and decline recognition all depend on a judge call the pre-filter skips

Line 203 says the turn-end entry point works "as today", and line 67 describes today's pattern test. In `src/amoeba/operations/stand_in.py`, `HANDOFF_PATTERN` matches the agent's closing message only. Three new behaviours key on the PM's message or on mandate state instead:
- reading a mandate from his words (line 181);
- recognising an overrule "at the end of that turn" (lines 195, 276);
- moving a mandate on "when the carrying session's turn ends" (line 183).

If the agent closes with "Understood, starting 321." none of these runs. The document must say what triggers the judge for each. If the answer is "every turn after a PM message", the hold on every turn and the cost figure of 26 hand-offs a day (line 273) both change.

The agent's decline (lines 61, 96) has the same gap. No mechanism is given for how a session, a resumed run or an `ask` caller signals it, or what distinguishes a decline from the next hand-off.

### [CONCERN] Mandate advancement has no stated owner, and two triggers can deliver the same step

"Code does" (line 183) does not say where. Reading the plan needs the checkout, so it is a machine, but the mandate record is on the hub. Open points:
- **Double delivery.** The step is computed on two triggers, the carrying session's turn end and a finished run, which arrive by different paths (the hook, and the hub handing work after a machine report). "If no run of that initiative is under way" is a check with no claim, so both can deliver the same step. The document needs an atomic claim of the step on the hub.
- **Leftovers versus the next step.** A finished run triggers both the leftover check (line 208) and the next mandate step. Nothing says an open leftover case or its dispatched agent holds the mandate, so slice N+1 can start while slice N's leftovers are being fixed in the same checkout.
- **"The plan stands where it did"** (line 187) is not defined per step kind. What counts as movement after a design step or a task-breakdown step, and whether Context Forge's state reflects it, is left open.
- **A mandate given on the page** (line 171) has no "session he gave it in" (line 177). Where its first step runs is not stated.
- **A held mandate.** Walkthrough step 12 says "he answers it", but nothing says the answer lifts the hold.

### [CONCERN] Carrying a mandate through the wake command collides with existing wake limits

Line 185 says the wake command "starts a new one that carries it from then on". The starter config has `wake_timeout_seconds: 1800` and `max_wakes_per_day: 6`, and `store/models.py` fixes each wake's deadline at the claim. I read the values and the deadline field; I did not trace what happens at the deadline.

If a wake ends at 30 minutes, a woken session cannot carry a slice build that runs longer unless the run is detached and each later step is a fresh wake. At six wakes a day, an initiative of seven slices with three steps each takes four days of waiting, with leftover dispatches (line 208) drawing on the same limit. The document should say whether a mandate step is a detached run plus a wake per step, and what the wake budget means for it. Line 208 also does not say what happens to a leftover dispatch when the wake limit is hit; line 185 says so only for mandates.

### [CONCERN] Run-side loops have no stated bound, and a closed case leaves a paused run in an undefined place

The turn-end entry has a limit of five (line 203). Runs have none stated:
- **`BLOCKED:` loop.** A pause is judged, the run resumed, the agent leaves the line, and Squadron pauses again (line 206), which makes a new case. The same applies to "retried with instructions" for a review that did not converge (line 207).
- **`answer_limit`** is kept (line 236), but its meaning under the new design and what happens when it is hit are not stated. The project rule requires both.
- **`ask`** has no limit either. An agent can rephrase and ask again until it gets "settled".

Separately, line 109 lets a run's case close by age with the run still paused, and line 213 says "a run with no case gets one then". If that means no open case, the next machine report re-creates the case every age period. If it means no case ever, the same run is never re-surfaced, and line 106's exit never fires for the closed case. A dismissed case (line 105) for a paused run has the same question. The document should say which.

The state table also says Overruled is "Final" (line 97), while line 195 lets him remove an overrule. The table needs that transition and its target state.

### [CONCERN] Kept config keys cannot serve both consumers, and one time limit cannot serve every entry point

Line 236 keeps `answer_model`, `check_model`, `max_cost_usd`, `answer_limit` and `answering_wait_seconds` for "the judge and the check on every entry point". Against the code:
- **Value form.** `starter_config.yaml` documents `answer_model` and `check_model` as Squadron model aliases, shipped as `replace-with-answer-alias`. The judge runs on Claude Code's command line (line 280; today `JUDGE_MODEL = "sonnet"` in `cli/stand_in_command.py`). The answering pipeline is deleted only in the fifth slice (line 290), so from the first slice two consumers need different values in the same key.
- **Upgrade breakage.** On a machine that never answered paused runs, the key still holds the placeholder. With "no default in code" (line 117), the working turn-end hook fails after upgrade. Walkthrough step 1 covers only new keys.
- **Time limit.** `answering_wait_seconds` is 600. The turn-end hold must stay under the hook's 120 seconds (line 272), while a paused run or an `ask` can wait far longer. One key cannot be both. The document should name a limit per entry point or say which one the key becomes.
- **Runtime.** Line 117 says the runtime comes from config. No key is named for it.

### [CONCERN] "Read-only" look-ups with free parameters are a sending channel

Line 271 says the judge "has no tool that writes or sends". The GitHub, package-registry and "what a remote holds" look-ups (lines 123-125) make outbound requests whose arguments the judge writes. A judge led by injected text in a file or issue can put what it read (the checkout includes `.env` and other untracked files) into a registry package name or a repository path. That is "sending anything outside his machines" (line 143), done by the component the guard assumes cannot do it.

The look-up contract should bind arguments to values code derives: the member's own remotes, its own repository, its own package name. It should also say which paths file reading excludes. The same file text is stored in the case on the hub (line 84) and indexed for search across every member (line 197); line 231 treats the replay set as sensitive, but the case store gets no such statement.

### [CONCERN] Standing-answer allow lists are derived "from their own wording" by an unnamed mechanism

A standing answer's list of allowed actions is the durable grant for push, merge, release and send. For existing answers the list is produced "when this is installed, from their own wording". Nothing says what produces it: a model call, or a rule over the old `authorize_items` keys. Nothing says what an ambiguous wording yields.

If a model reads them, this is the one place where a model's reading becomes a standing grant without the "doubt is no" rule that line 154 applies to conversation words. The document should name the mechanism, state that ambiguity yields an empty list, and say whether the migration runs on the hub, which "runs no model" (line 63).

### [CONCERN] The guarded "merging" line contradicts the mandate and the project's own process

Line 141 guards "pushing, merging" without qualification and requires a standing answer or confirmed words. Line 140 gives a mandate as a grant only for "starting work he did not name". Yet a mandate runs "to the last merge" (line 176), and walkthrough step 3 has slices "merged by the session".

As written, every Phase 7 merge under a mandate fails its grant and becomes a case for the PM. The project rules also treat a reviewed slice's Phase 7 merge into the target as ordinary work, so guarding it sends back questions the rules already settle, against the first design goal. The old list distinguished `merge_to_main` and did not deny it by default. The table should say which merges are guarded (into `main`, outside a reviewed slice) and whether a mandate grants the merges inside its extent.

### [CONCERN] "One entry per question, sorted by what it stalls" has no mechanism

Line 52 and line 217 promise that Needs you lists a question once "however many sessions asked it", sorted by "what is stalled behind it". A case is defined as "one hand-off" (line 80). Nothing says:
- how two cases are recognised as the same question (a model, a text match, the judge's case search);
- which case the PM's answer is recorded against, and whether answering one closes and delivers to all;
- how "what is stalled" is computed.

Closure rule 2 (line 104) also closes a case on any next message in the asking session. That leaves the sibling cases of a merged question open or closed depending on a rule the document does not give. Per the project's no-deferral rule, either design this or remove the claim.

### [CONCERN] The first slice is several slices, and as-of look-ups for replay are a second implementation of each look-up

The first anticipated slice holds six things:
- moving types out of about forty importing modules;
- the case record on the hub;
- six families of look-ups;
- the check;
- the grants, with the standing-answer migration;
- the replay set, with model labelling and a baseline.

The replay additionally needs every look-up answered "as of the entry's time" (line 226): pull-request, CI and release state at a past moment, the registry at a date, the checkout's files at a commit. Uncommitted working-tree state, other sessions' reports and Squadron run state cannot be reconstructed at all.

Keep the agreed order, but split this into slices that each ship. For historic entries, limit dated answers to what git alone gives and answer the rest as unknown, which line 226 already allows. New cases replay exactly from stored results, so the dated GitHub and registry reconstruction buys little.

The replay also cannot measure search (line 199) at first. Historic entries have no past cases to search unless the day logs are converted into cases, and the document does not say they are.

### [NOTE] Full-text search over model-written queries needs query sanitising

The store is SQLite and there is no full-text table today, so this is FTS5. The judge searches "in its own words". FTS5's `MATCH` argument is its own query language: text such as `0.9.0`, `slice-324`, `BLOCKED:` or an unbalanced quote is a syntax error or a column filter, even when bound with `?`. The search look-up must turn the judge's text into quoted terms and report a failed query as unknown (line 272), not as no results. "Overruled first, then newest" also ignores match quality, so a weakly matching overrule outranks a close recent case.

### [NOTE] Until the shared rule changes, the agent is told to refuse mandate steps

The project rule says the next phase is not asked for, and the hook's own suffix (`REASON_SUFFIX` in `operations/stand_in.py`) tells the agent to leave undone anything the user did not ask for. Until the `ai-project-guide` change lands, each mandate step invites a decline, which sends the step to the PM (line 61). The quoted mandate is the only counterweight. The Squadron split for non-question pauses (line 274) is likewise an agreement in another repo that the Paused runs slice depends on.

### Run Digest

- Response length: 17223 chars
- Response is newline-free: no
- Tool calls made: 16
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: medium
- Turns: 17
- Tokens — prompt / cached / cache write / completion / reasoning: 201974 / 154864 / 47100 / 18464 / not computed
- Duration: 203.2 s
- Cost: $1.53 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 13
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 13
- Finding-shaped matches — surviving validation: 13
