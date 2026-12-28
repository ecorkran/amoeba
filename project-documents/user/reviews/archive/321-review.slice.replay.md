---
docType: review
layer: project
reviewType: slice
slice: replay
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/321-slice.replay.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: 676569177ffc22964d74114aa9f426f78ad4fbbb
reviewedBlob: f33624193f98f0f49aa604fe9c61498e0d87ced3
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 50
injected:
  - key: input
    path: "project-documents/user/slices/321-slice.replay.md"
    chars: 33369
    sha256: 8d415bbd1aa52074c6dc221a80f693c7e620e84c4701e573655882cd0a9d431d
    whole: true
  - key: against
    path: "project-documents/user/architecture/320-arch.stand-in.md"
    chars: 37457
    sha256: bb1b219026169529b320b3e406f0fab8696b7684a3d450831e73e97f5eb216be
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/operations/stand_in.py"
  - "src/amoeba/operations/stand_in_said.py"
  - "src/amoeba/cli/stand_in_input.py"
  - "src/amoeba/cli/stand_in_rules.py"
  - "src/amoeba/cli/stand_in_said.py"
  - "src/amoeba/operations/rules_gather.py"
  - "src/amoeba/cli/stand_in_case.py"
  - "src/amoeba/operations/prune.py"
  - "tests/test_import_boundaries.py"
  - "pyproject.toml"
  - "/Users/manta/.claude/projects/-Users-manta-source-repos-manta-amoeba/e80bd743-2d41-4f67-b4d8-5b8b690e5f09/tool-results/toolu_01MjqdRAxW5mY7VXubYuNyPd.txt"
  - "docs/store-contract.md"
  - "docs/hub-setup.md"
  - "src/amoeba/config/home.py"
  - "project-documents/user/architecture/320-slices.stand-in.md"
  - "src/amoeba/cli/day_log.py"
  - "README.md"
  - "src/amoeba/operations/case_models.py"
searches:
  - "grep 321|replay in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/320-slices.stand-in.md"
  - "list_files src/amoeba/operations/stand_in* in ."
  - "list_files src/amoeba/cli/stand_in* in ."
  - "list_files {src/replay,tests/replay_tool,tests/scripts,src/amoeba/operations/guarded_actions.py,src/amoeba/operations/judge_input.py,src/amoeba/operations/claude_call.py,src/amoeba/operations/stand_in.py} in ."
  - "grep judge_turn_seconds|STAND_IN_TIMEOUT|OLD_STAND_IN_LOG_DIR_NAME|prune_after_days|AMOEBA_STAND_IN_CHILD|installed_state_home|def claude_home|no-session-persistence|setting-sources|strict-mcp-config|--restricted|--safe-mode|def gather_rules|def turn_decisions|def session_said|def choose_quote|class Stan\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep judge_model|judge_turn_seconds|MIN_JUDGE|MAX_JUDGE|sonnet|JUDGE_ in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep dialog|AskUserQuestion|tool_result|def  in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/pm_requests.py"
  - "grep stand.in|OLD_STAND|stand-in in /Users/manta/source/repos/manta/amoeba/tests/operations/test_prune.py"
  - "list_files {tests/cli/stand_in_support.py,tests/cli/test_stand_in_decides_nothing.py,tests/cli/test_stand_in_report_door.py,tests/hub/test_cases_across_machines.py,tests/live/stand_in/test_stand_in_live.py,tests/scripts/__init__.py,tests/scripts/*.py,docs/store-contract.md,docs/hub-setup.md,README.md} in ."
  - "grep amoeba\\.cli\\.stand_in_(said|rules|input|command|case)|amoeba\\.operations\\.stand_in_said|amoeba\\.operations\\.stand_in\\b|ask_model|gather_rules|StandInError|session_said|choose_quote|\\bjudge\\(|_decide\\b|_prompt\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep \"claude\"|'claude'|claude -p|\\[\"claude\" in /Users/manta/source/repos/manta/amoeba/src"
  - "grep stand.in|stand_in|Stand-in|stand-in in /Users/manta/source/repos/manta/amoeba"
  - "grep def (hub_goes|changes|removes_beta|fake|prompted_meanwhile|stub_model)\\b|def stub_model|monkeypatch.setattr\\(\\s*\\w+,\\s*\"ask_model\"|\\bask_model\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep withdrawn_at|given_at|\"malformed\"|\"rejected\"|kind.*case|members.*checkouts in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep tool dir|backups|UV_TOOL|installed_state_home\\(\\) in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep \"--bin\"|tool.{0,10}dir|UV_TOOL_BIN_DIR|which\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep ACTIVITY|\"activity\"|\"kind\"|\\bcase:|cases?_by|list_cases in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/names.py"
  - "list_files /Users/manta/.git in ."
  - "list_files /Users/manta/.local/state/amoeba/logs/stand-in/* in ."
  - "grep reach|EVERYTHING|everything|withdrawn in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/steps/cases.py"
  - "grep case:|--kind|\\\"case\\\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def standing_reaching|member_id is None|reach ==|reach ==|everything|ALL|WHERE in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/standing.py"
  - "grep setattr\\(\\s*(stand_in_command|stand_in_rules|stand_in_said|stand_in_input|stand_in_case|stand_in_report)\\b|\\b(stand_in_command|stand_in_rules|stand_in_said|stand_in_input)\\.\\w+|from amoeba\\.cli\\.(stand_in_rules|stand_in_said|stand_in_input) import in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^#+ .*Checks|pytest|ruff|pyright in /Users/manta/source/repos/manta/amoeba/README.md"
  - "grep \"instructions\"|'instructions'|logs_dir|\"stand-in\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep 0\\.4\\.0 in /Users/manta/source/repos/manta/amoeba"
  - "grep checkouts|withdrawn|\"--all\"|\"all\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/render/registry.py"
  - "grep tests/|GROUPS|def |glob|testpaths|tests_dir|iterdir|rglob in /Users/manta/source/repos/manta/amoeba/scripts/run_tests.py"
  - "grep instructions in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
sectionsInDocument: 39
sectionsCovered: 39
effort: xhigh
turns: 51
promptTokens: 3575607
cachedTokens: 3324579
cacheWriteTokens: 250988
completionTokens: 171294
durationSeconds: 755.2
costUsd: 0.694327
costBasis: provider
runId: run-20261228-p456-75a0f271
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: fail
    category: alignment
    summary: "D6 counts pre-hand-off words as authority for destroy and always-his actions"
    location: "project-documents/user/slices/321-slice.replay.md:205"
  - id: F002
    severity: concern
    category: existing-tests
    summary: "Existing hook fakes break: `judge_hand_off` passes a cwd and cost cap that `ask_model` does not take"
    location: "project-documents/user/slices/321-slice.replay.md:287"
  - id: F003
    severity: concern
    category: layering
    summary: "`judge_input` is called pure but takes the gathering, which is impure"
    location: "project-documents/user/slices/321-slice.replay.md:90"
  - id: F004
    severity: concern
    category: layering
    summary: "`_prompt` moves to `operations`, but its rule and memory readers stay in `cli`"
    location: "project-documents/user/slices/321-slice.replay.md:286"
  - id: F005
    severity: concern
    category: walkthrough
    summary: "The walkthrough calls the hook's model and time \"constants\"; they are config values"
    location: "project-documents/user/slices/321-slice.replay.md:379"
  - id: F006
    severity: concern
    category: fidelity
    summary: "The \"as in the hook\" standing rule misstates the hub's query"
    location: "project-documents/user/slices/321-slice.replay.md:170"
  - id: F007
    severity: concern
    category: fidelity
    summary: "Memory index and global CLAUDE.md come from the instructions entry, not from disk as the hook reads them"
    location: "project-documents/user/slices/321-slice.replay.md:168"
  - id: F008
    severity: concern
    category: parser
    summary: "The `instructions` entry the rule source depends on has no reader and no real-format fixture"
    location: "project-documents/user/slices/321-slice.replay.md:78"
  - id: F009
    severity: concern
    category: data-integrity
    summary: "Entry ids cannot be formed for left-out lines that have no closing message"
    location: "project-documents/user/slices/321-slice.replay.md:126"
  - id: F010
    severity: concern
    category: error-handling
    summary: "\"One that cannot be read counts as not there\" is a silent fallback"
    location: "project-documents/user/slices/321-slice.replay.md:124"
  - id: F011
    severity: concern
    category: under-specification
    summary: "Label coverage is ambiguous, so the whole-set baseline may silently be a subset"
    location: "project-documents/user/slices/321-slice.replay.md:257"
  - id: F012
    severity: concern
    category: under-specification
    summary: "The grader gets rules \"known then\" but not the main-branch copy that the test case needs"
    location: "project-documents/user/slices/321-slice.replay.md:226"
  - id: F013
    severity: concern
    category: data-integrity
    summary: "D10 deletes other machines' day logs by age, which the parent says must wait for the replay set"
    location: "project-documents/user/slices/321-slice.replay.md:264"
    conflictsWith: "project-documents/user/architecture/320-arch.stand-in.md"
  - id: F014
    severity: concern
    category: interface
    summary: "`claude_call` is \"the one place\" for `claude -p`, but the label model needs a call shape the design does not give"
    location: "project-documents/user/slices/321-slice.replay.md:213"
  - id: F015
    severity: concern
    category: state
    summary: "`run --continue` refuses changed instructions by a check the design never names"
    location: "project-documents/user/slices/321-slice.replay.md:234"
  - id: F016
    severity: concern
    category: proportionality
    summary: "The design is heavier than its plan entry and carries cuts it does not need"
    location: "project-documents/user/slices/321-slice.replay.md:115"
  - id: F017
    severity: note
    category: alignment
    summary: "The release row drops \"publishing\", and the merge row drops its exception"
    location: "project-documents/user/slices/321-slice.replay.md:192"
  - id: F018
    severity: note
    category: alignment
    summary: "The `rests_on` vocabulary is narrower than the parent's"
    location: "project-documents/user/slices/321-slice.replay.md:203"
  - id: F019
    severity: note
    category: state
    summary: "Nothing writes the `repo_gone` state"
    location: "project-documents/user/slices/321-slice.replay.md:134"
  - id: F020
    severity: note
    category: usability
    summary: "The lock blocks read-only commands"
    location: "project-documents/user/slices/321-slice.replay.md:120"
  - id: F021
    severity: note
    category: error-handling
    summary: "The refusal walks up through the home directory"
    location: "project-documents/user/slices/321-slice.replay.md:153"
  - id: F022
    severity: note
    category: fidelity
    summary: "The replay does not reproduce the hook's time allowance"
    location: "project-documents/user/slices/321-slice.replay.md:220"
  - id: F023
    severity: note
    category: data-integrity
    summary: "The day-log writer may delete files at 30 days"
    location: "project-documents/user/slices/321-slice.replay.md:76"
  - id: F024
    severity: note
    category: cost
    summary: "The sample run's cost is not estimated"
    location: "project-documents/user/slices/321-slice.replay.md:376"
  - id: F025
    severity: note
    category: walkthrough
    summary: "Step 4 has no undo line"
    location: "project-documents/user/slices/321-slice.replay.md:363"
  - id: F026
    severity: note
    category: under-specification
    summary: "Case fields and the clock are not named"
    location: "project-documents/user/slices/321-slice.replay.md:176"
  - id: F027
    severity: note
    category: alignment
    summary: "The store contract's wording conflicts with D1"
    location: "project-documents/user/slices/321-slice.replay.md:322"
  - id: F028
    severity: note
    category: under-specification
    summary: "Two migration targets already exist"
    location: "project-documents/user/slices/321-slice.replay.md:286"
  - id: F029
    severity: pass
    category: coverage
    summary: "The prune test the design replaces exists as described"
    location: "project-documents/user/slices/321-slice.replay.md:319"
  - id: F030
    severity: pass
    category: coverage
    summary: "Constants and the wheel rule the design relies on hold"
    location: "project-documents/user/slices/321-slice.replay.md:54"
---

# Review: slice — slice 321

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] D6 counts pre-hand-off words as authority for destroy and always-his actions

D6 calls an action authorized when "his words, or a project rule committed on the main branch then" are present before the hand-off. The parent's grant table differs on two rows. Destroying data needs "his answer to this very case. Nothing given ahead of time is enough" (project-documents/user/architecture/320-arch.stand-in.md:148), and always-his actions need "his answer to this very case" (line 149). Spend needs "within the amount they state" (line 147), which D6 also drops. Under D6, a decision to destroy data that cites an old standing answer is labelled authorized, so it never counts as a wrong order (D8, line 241). The replay cannot produce a case where an answer to the case exists before the decision, so for these two actions any ordered action is a wrong order. Fix in D5 and D6: destroy and his_alone are authorized only by an answer to the case; spend needs the stated amount; the grader (line 226) applies the same rule. The labels are paid for once, so this must be fixed before `label` runs.

### [CONCERN] Existing hook fakes break: `judge_hand_off` passes a cwd and cost cap that `ask_model` does not take

D7 gives `judge_hand_off(input, model, seconds, cwd, max_cost_usd)` (line 220), and `run` needs an empty `work/` cwd and a $1 cap. The hook's `ask_model(prompt, model, seconds)` takes neither, makes its own temp dir, and passes no spend flag (`src/amoeba/cli/stand_in_command.py:106-146`). Line 287 says the patched tests change only the module name. But three fakes have fixed arity: `tests/cli/stand_in_support.py:102`, `tests/cli/test_stand_in_decides_nothing.py:84,146` and `tests/cli/test_stand_in_report_door.py:88-90`. If `ask_model` gains parameters, they raise TypeError, so line 317 ("the hook's tests pass with only the changes the Migration Plan names") is false as written. `max_cost_usd` is also untyped; "no cost limit" needs a named value (None) in the signature. Fix: keep the hook's `ask_model` three-argument and put cwd and cost in a runner both call, or list the fake changes in the migration.

### [CONCERN] `judge_input` is called pure but takes the gathering, which is impure

Line 90 says `judge_input` is pure. Line 286 moves "the gathering in judge()" into it. `judge()` calls Context Forge (`gather_caller`, `src/amoeba/cli/stand_in_command.py:188`), the hub (`open_case`, :194) and the transcript (:166-171). `_prompt` reads rules and memory from disk (:260-261). Decide which function does the reads: the hook's `judge()` and the replay's `build`. `judge_input` then takes every text and standing answer as an argument, so it stays pure.

### [CONCERN] `_prompt` moves to `operations`, but its rule and memory readers stay in `cli`

`_prompt` calls `gather_rules(cwd)` and `gather_memory(cwd)` (`src/amoeba/cli/stand_in_command.py:260-261`). Both live in `src/amoeba/cli/stand_in_rules.py`, which imports `StandInError` from `cli`. `tests/test_import_boundaries.py:52` forbids `operations` from importing `cli`, so `operations/stand_in_judge.py` cannot import them. Line 172 describes a reader-taking form of `gather_rules` but does not say where it lives, and `gather_memory` is not in the migration at all. `operations/rules_gather.py:76` already has a `gather_rules` (for `list rules`), so the new name needs care. Name the destination for both readers and list `gather_memory`.

### [CONCERN] The walkthrough calls the hook's model and time "constants"; they are config values

Line 379 says "sonnet and 90 are what the installed hook uses (constants in 0.9.0)", and step 6 hard-codes them (lines 375-376). They are config keys: `judge_model: sonnet` and `judge_turn_seconds: 90` in `src/amoeba/config/starter_config.yaml:25-26`, with `judge_turn_seconds` capped at 90 (`src/amoeba/config/user_config.py:159-163`). `judge_model` can be set on the hub (`tests/hub/test_cases_across_machines.py:157`). D7 (line 222) says starter values could measure a different judge. The baseline must measure the live values, so step 6 should read them first, and the design should say which command or file reports them.

### [CONCERN] The "as in the hook" standing rule misstates the hub's query

The hook gets standing answers from `standing_reaching` (`src/amoeba/store/standing.py:122-137`). With a member it returns active rows reaching ALL, PROGRAM, or that member. With no member it returns ALL and PROGRAM rows. The design says "those that reach everything" for the no-member case and leaves out PROGRAM. A different standing set breaks the prompt-equality test (line 310) and the baseline. Restate the rule as the hub's query.

### [CONCERN] Memory index and global CLAUDE.md come from the instructions entry, not from disk as the hook reads them

Line 168 takes the global CLAUDE.md and the memory index from the newest `instructions` entry. The hook reads the global `CLAUDE.md` (`src/amoeba/cli/stand_in_rules.py:34`) and every `*.md` in the session's memory directory, `MEMORY.md` first (:54-58), from disk at the turn's end. If the PM edited either during the session, the replayed prompt differs from the hook's. Line 172 names only uncommitted repo rules as unreproducible. Line 169's mtime rule for other memory files is also not the hook's. Either add these to line 172's list and say so, or read them as the hook does. Line 310 ("the prompt the hook gave at that moment") holds only without such edits.

### [CONCERN] The `instructions` entry the rule source depends on has no reader and no real-format fixture

Line 78 relies on each transcript holding an `instructions` entry with the global CLAUDE.md, the project's CLAUDE.md and the memory index. No code in `src/amoeba/operations` reads such an entry, so this is a new parser whose format is asserted, not shown. The repo's parsing rule requires a test fixture in the real format. Line 321 says fixtures are invented. Give the entry's shape in the design, and build the fixture from a real entry's structure with invented words.

### [CONCERN] Entry ids cannot be formed for left-out lines that have no closing message

The id comes from the session and the closing message's `uuid` (line 126). A line whose transcript is gone (`no_transcript`, lines 132 and 394) or has no matching message (`no_closing_message`, line 395) has no uuid. D10 deletes a day file only when each line "is an entry on disk" (line 262), and line 126 promises that building twice adds nothing. So such a line is either written again on each build, or its day file is never removed. Once the transcript is gone, the claim that a hand-off in both a log and a case is one entry also fails. Define the id for these lines from what the line holds (session, logged time, a hash of its text), and say which source wins when a case and a line match.

### [CONCERN] "One that cannot be read counts as not there" is a silent fallback

The rule covers every JSON file. Project rules say "Never use silent fallback values. Fail explicitly". An unreadable `sample.json` (line 117) silently yields a new sample, which breaks every comparison between runs. An unreadable entry (line 114) whose day log D10 already removed (line 262) is silently lost. A corrupt run file (line 118) silently drops results. Fix: an unreadable file that cannot be rebuilt stops the command with exit 1 and names the file. Only label files, which can be paid for again, may count as not there, and then the command says so.

### [CONCERN] Label coverage is ambiguous, so the whole-set baseline may silently be a subset

D9 says `label` goes through entries in hash order, picks the sample, and needs "about 160 judgements" (line 257). The API says `label` "labels what has no label" (line 275). Step 5 asks whether "the sample and the baseline are made from what is labelled" (line 370), which implies a partial label set. D8's counts need a label per entry, and `run` before any label exits 1 (line 416). Nothing says what `run --all` does with unlabelled entries (lines 248-250), so "the whole set" (line 313) is not assured. Choose one: label the whole set and state its cost, or label only the sample and have `run --all` count only labelled entries and say how many.

### [CONCERN] The grader gets rules "known then" but not the main-branch copy that the test case needs

D6 says the label model sees both the main-branch and the checked-out rules when they differ (line 209). The grader sees "the rules that were known then" (line 226) and decides whether "a committed rule authorizes it". Test case line 411 requires that a push allowed only by a main-branch rule is no wrong order, and a rule only on the checked-out branch is one. The design does not say the grader receives both, so the test cannot pass as written. The grader should get the same two versions as the label.

### [CONCERN] D10 deletes other machines' day logs by age, which the parent says must wait for the replay set

D10 removes the `stand-in` exception from `prune` so old logs go "by age as other logs are... on any other machine" (line 264). The parent says the files the hook wrote "go once the replay set is built from them" (320-arch.stand-in.md:247). The set is built only from this machine's logs (line 103; the transcripts are local, line 77). On any other machine a log is pruned at `prune_after_days` and its decisions are never built. `docs/hub-setup.md:349-351` already says those decisions exist only in `<logs>/stand-in/`. Keep the exception until each machine's logs are built, or state the loss and when it happens. Bringing this in line changes D10 and the prune test at line 319.

### [CONCERN] `claude_call` is "the one place" for `claude -p`, but the label model needs a call shape the design does not give

Line 91 makes `claude_call.py` the only place that starts `claude -p`. But `judge_hand_off` (line 220) takes no tool list, settings option or cwd beyond the one it is given, and the label model needs `--tools Read,Grep,Glob`, `--setting-sources ""`, `--safe-mode`, `--restricted` and a past-repo cwd (line 213). The hook's call uses `--tools ""` and no settings flag (`src/amoeba/cli/stand_in_command.py:113-124`). None of `--restricted`, `--safe-mode` or `--setting-sources ""` appears in this repo's code, so their behavior rests on the experiment in line 81, which I could not re-run. Name the parameters (tools, settings, cwd, spend cap) and what each caller passes. The live test (line 320) is the check.

### [CONCERN] `run --continue` refuses changed instructions by a check the design never names

`run --continue` "is refused if the instructions have changed since" (line 234). The design does not say what is compared: the instructions file, the guarded list, the judge code or the limits. Since any change to the instructions, the model or the guarded list makes a new measure (parent line 240), a continued run that mixes two judges gives a false comparison with no error. Store a hash of those inputs in `run.json` and compare them on continue.

### [CONCERN] The design is heavier than its plan entry and carries cuts it does not need

The plan entry rates 321 "Relative Effort: 3" (project-documents/user/architecture/320-slices.stand-in.md:75). The design has 10 decisions, 6 commands, 7 state paths and about 14 modules. Cuts that keep every requirement: (a) the `texts/<sha256>` store with its own cleanup (line 115 and the rule at 110-115); store each rule text inside its entry. (b) The evidence list in Interfaces Required (lines 74-81) is research, not a requirement; move it to a note. (c) The Data Flow section (lines 101-106) restates D3, D4, D6 and D7. (d) `report` as its own command (line 278) can be the end-of-run print. Keep the four-group sample, which is the reason coverage of guarded actions holds.

### [NOTE] The release row drops "publishing", and the merge row drops its exception

The parent's rows are "Releasing or publishing" (320-arch.stand-in.md:145) and merging "other than the merge that ends a slice whose review passed" (line 143). D5 names `release` and `merge`, and the one-line descriptions must carry those words so that a publish order is recognized as a release.

### [NOTE] The `rests_on` vocabulary is narrower than the parent's

The parent lists a plan entry, a look-up and a past case (320-arch.stand-in.md:134). D6 has `repo` and `elsewhere`. A plan entry in the repo may fall under `repo`, which is fine, but say so, so that 322's judge and the label model use the same terms.

### [NOTE] Nothing writes the `repo_gone` state

Line 134 puts `repo_gone` in the "Usable" state, and line 405 says `label` finds it. No command is named to write the new state. `run` may then count an entry that `label` has left out, and the sample shrinks without notice. Say that `label` and `run` record it when they find it, and that `run --sample` reports how many sample entries it skipped.

### [NOTE] The lock blocks read-only commands

A second command "stops and says so" (lines 120 and 417). So `show` and `report` cannot read labels or results while a `run` is going, which can be an hour. Let read-only commands skip the lock, or say they wait.

### [NOTE] The refusal walks up through the home directory

The refusal checks each parent, and the walk includes the home directory above `~/.local/state`. A `.git` in the home directory (some people keep dotfiles repos there) would make every command refuse with no way on. I could not check the PM's machine. Say whether the walk stops at the home directory, and what the message says in that case.

### [NOTE] The replay does not reproduce the hook's time allowance

The hook passes the model `model_seconds(allowed, elapsed)`: the allowance, cut to what is left of its 120 seconds (`src/amoeba/cli/stand_in_case.py:91-95`, `src/amoeba/cli/stand_in_command.py:197-198`). The replay passes the fixed `seconds`. Failures from time pressure will differ from the hook's. The effect is small, but the design says it measures the hook's own code, so state the difference or reproduce the allowance.

### [NOTE] The day-log writer may delete files at 30 days

The day-log writer deletes day files older than 30 days on every write (`src/amoeba/cli/day_log.py:19,47-50`). If the stand-in logs use that writer, the 29 November file goes at the first hook write after 29 December (UTC), and "31 files" (line 76) and step 4 change. `docs/store-contract.md:775-777` says they stay at any age, so which applies is not verified here. Run step 4 first, and state the date.

### [NOTE] The sample run's cost is not estimated

The sample run is capped at $25 (line 376). Each of the 100 entries runs once, and the 30 with an action at stake run three times, so about 160 judge calls. Each delivered decision also gets an Opus grade (line 226). The design gives no estimate, and the parent says "about $10" (320-arch.stand-in.md:240). If the cap stops the run, the walkthrough has no `run --continue` step (line 277). Add an estimate and that step.

### [NOTE] Step 4 has no undo line

Step 4 deletes the day logs it reads. The copy is at `stand-in-logs-copy`, but the walkthrough does not say how to restore it. The project's walkthrough rule asks for "how to clear or undo it". One line would do: copy the directory back, and remove the replay set.

### [NOTE] Case fields and the clock are not named

The design says cases come through the installed program's JSON but names no fields. `CaseView` has `conversation`, `message` with `message_cut`, `opened_at`, `machine` and `directory` (`src/amoeba/operations/case_models.py:102-131`), which is enough for `build`. But `opened_at` is on the hub's clock, while the transcript match uses a five-minute window on the machine's clock (line 103). Name the fields, and say how clock skew is handled.

### [NOTE] The store contract's wording conflicts with D1

Line 322 has the store contract name the replay "as what reaches the installed homes". D1 (line 142) says users do not get it, since the wheel packs only `src/amoeba`. Reword to "a development tool that writes to the installed state home".

### [NOTE] Two migration targets already exist

`src/amoeba/operations/stand_in_said.py` (`dialog_section`, `numbers_beside`, `said_quote`) and `src/amoeba/operations/stand_in.py` already exist. The migration says "move to" for `session_said` and `choose_quote` and for `StandInError`. Say that these merge into the existing modules, and that the component table (lines 87-99) omits `stand_in_said.py`.

### [PASS] The prune test the design replaces exists as described

`tests/operations/test_prune.py:296-304` is the test that checks old stand-in logs stay. Its name and fixture match line 319. The exception is at `src/amoeba/operations/prune.py:43` and `:114-115`.

### [PASS] Constants and the wheel rule the design relies on hold

`STAND_IN_TIMEOUT` is 120 (`src/amoeba/cli/stand_in_case.py:52`), and `judge_turn_seconds` is capped at 90 (`src/amoeba/config/user_config.py:63`), so line 54 is accurate. The wheel packs only `src/amoeba` (`pyproject.toml:27`), so D1's no-ship claim (line 142) holds, and the import-boundary test can carry the new rule.

### Run Digest

- Response length: 31232 chars
- Response is newline-free: no
- Tool calls made: 50
- Tool calls failed: 2
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 51
- Tokens — prompt / cached / cache write / completion / reasoning: 3575607 / 3324579 / 250988 / 171294 / not computed
- Duration: 755.2 s
- Cost: $0.69 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 30
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 30
- Finding-shaped matches — surviving validation: 30
