---
docType: review
layer: project
reviewType: arch
slice: hub-view
targetKind: arch
rulesSource: project
conventionsSource: AGENTS.md
projectRules: []
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/architecture/380-arch.hub-view.md
aiModel: minimax/minimax-m3.1-flash
aiProfile: openrouter
status: complete
dateCreated: 20261215
dateUpdated: 20261215
reviewedSha: 1f9dd25e3a65af29073b1184a958114fd523f2fa
reviewedBlob: d9475cb1469516608f494648c75b3058f46dd25a
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 67
injected:
  - key: input
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 25326
    sha256: 69b0e2d4e4d29a97396b79c1a23ac5b919f0492722149afed4a294683d70e5a5
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "project-documents/user/architecture/380-arch.hub-view.md"
  - "project-documents/user/architecture/260-arch.the-hub.md"
  - "project-documents/user/architecture/240-arch.agent-messaging.md"
  - "src/amoeba/hub/app.py"
  - "src/amoeba/hub/serve.py"
  - "src/amoeba/client/trust.py"
  - "pyproject.toml"
  - "src/amoeba/store/schema/007_sessions.sql"
  - "src/amoeba/store/schema/014_sessions_across_machines.sql"
  - "src/amoeba/operations/changes.py"
  - "src/amoeba/operations/prune.py"
  - "src/amoeba/mcp/tick.py"
  - "src/amoeba/operations/status.py"
  - "src/amoeba/operations/message_sweep.py"
  - "src/amoeba/operations/question_sweep.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/hub/init_owner.py"
  - "src/amoeba/store/schema/011_hub_and_door.sql"
  - "src/amoeba/mcp/server.py"
  - "src/amoeba/store/schema/006_messages.sql"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/operations/inbox.py"
  - "src/amoeba/operations/mark_read.py"
  - "src/amoeba/store/store.py"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/operations/reply.py"
  - "src/amoeba/operations/said.py"
  - "src/amoeba/store/sessions.py"
  - "src/amoeba/operations/steps/session.py"
  - "src/amoeba/hub/call_sessions.py"
  - "src/amoeba/config/user_config.py"
  - "src/amoeba/wire/protocol.py"
  - "project-documents/user/project-guides/001-initiative-plan.amoeba.md"
  - "src/amoeba/store/decisions.py"
  - "src/amoeba/store/deliveries.py"
  - "src/amoeba/store/push_reads.py"
  - "src/amoeba/operations/send_write.py"
  - "src/amoeba/operations/answer.py"
  - "src/amoeba/store/message_sweep.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/hub/certificate.py"
  - "src/amoeba/store/schema/001_baseline.sql"
  - "src/amoeba/operations/served.py"
  - "src/amoeba/hub/store_open.py"
  - "src/amoeba/config/starter_config.yaml"
  - "src/amoeba/store/schema/013_local_work.sql"
  - "src/amoeba/store/said.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/cli/claude_hooks.py"
  - "src/amoeba/store/schema/004_answer_via.sql"
  - "src/amoeba/store/machine_invites.py"
  - "src/amoeba/mcp/in_process.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/operations/served_runners.py"
  - "src/amoeba/operations/message_member.py"
  - "src/amoeba/hub/hub.yaml.example"
  - "src/amoeba/hub/hub_config.py"
  - "src/amoeba/operations/caller.py"
  - "src/amoeba/operations/status_models.py"
  - "src/amoeba/operations/rm.py"
  - "src/amoeba/operations/here_document.py"
searches:
  - "list_files * in ."
  - "list_files * in src"
  - "list_files * in project-documents/user/architecture"
  - "list_files * in docs"
  - "grep initiative 380|380 in project-documents/user/project-guides"
  - "list_files * in project-documents/user/project-guides"
sectionsInDocument: 16
sectionsCovered: 16
turns: 20
promptTokens: 1534790
cachedTokens: 1286912
completionTokens: 97768
reasoningTokens: 89379
durationSeconds: 593.7
costUsd: 0.115146
costBasis: alias_pricing
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: concern
    category: completeness
    summary: "The browser sign-in has no store table, no sweep and no schema slice to land in"
    location: "project-documents/user/architecture/380-arch.hub-view.md:91-98"
  - id: F002
    severity: concern
    category: technology
    summary: "The one-time link and the browser cookie have no stated transport, and the link crosses a self-signed TLS hop"
    location: "project-documents/user/architecture/380-arch.hub-view.md:93-95"
  - id: F003
    severity: concern
    category: consistency
    summary: "`status` cannot carry a session's state without breaking every old client, and only one slice of six is allowed to break it"
    location: "project-documents/user/architecture/380-arch.hub-view.md:109"
  - id: F004
    severity: concern
    category: feasibility
    summary: "The message to a session needs a per-session inbox, and no such channel exists"
    location: "project-documents/user/architecture/380-arch.hub-view.md:132-135"
  - id: F005
    severity: concern
    category: completeness
    summary: "The hook-to-session-row join is left to slice design, with a fallback that contradicts the \"one report, several sources\" principle"
    location: "project-documents/user/architecture/380-arch.hub-view.md:160"
  - id: F006
    severity: concern
    category: consistency
    summary: "The \"change number\" the page polls does not exist, and the existing sequence numbers cannot serve it"
    location: "project-documents/user/architecture/380-arch.hub-view.md:89"
  - id: F007
    severity: concern
    category: completeness
    summary: "The activity list is a cross-table merge with no index, and the \"index or a view\" fallback is not a decision the design has made"
    location: "project-documents/user/architecture/380-arch.hub-view.md:126"
  - id: F008
    severity: concern
    category: feasibility
    summary: "Machines reporting their runs on every tick moves a read of local files into the session's hottest path"
    location: "project-documents/user/architecture/380-arch.hub-view.md:165"
  - id: F009
    severity: concern
    category: abstraction
    summary: "The browser sign-in is a third authority class with no place in the store's ownership model"
    location: "project-documents/user/architecture/380-arch.hub-view.md:45"
  - id: F010
    severity: concern
    category: consistency
    summary: "The design's own \"one operation, three doors\" principle is broken by the browser writes"
    location: "project-documents/user/architecture/380-arch.hub-view.md:54"
  - id: F011
    severity: concern
    category: consistency
    summary: "The report's history contradicts the \"no second copy\" principle and doubles the write path of every report"
    location: "project-documents/user/architecture/380-arch.hub-view.md:53-54"
  - id: F012
    severity: concern
    category: consistency
    summary: "\"Answer or dismiss a waiting question\" in the browser contradicts the answer's provenance rules"
    location: "project-documents/user/architecture/380-arch.hub-view.md:96"
  - id: F013
    severity: concern
    category: feasibility
    summary: "The idle/waiting distinction depends on a hook decision the design treats as already-made, but the stand-in is not an architecture"
    location: "project-documents/user/architecture/380-arch.hub-view.md:106"
  - id: F014
    severity: concern
    category: consistency
    summary: "The page's \"one card per live session\" board is fed by a `status` result that is scoped to the calling member, not to the whole hub"
    location: "project-documents/user/architecture/380-arch.hub-view.md:83"
  - id: F015
    severity: concern
    category: completeness
    summary: "The rules-files panel depends on a mechanism the design explicitly declines to decide"
    location: "project-documents/user/architecture/380-arch.hub-view.md:86"
  - id: F016
    severity: concern
    category: completeness
    summary: "A browser that can answer questions is a new capability with no visible provenance in the store"
    location: "project-documents/user/architecture/380-arch.hub-view.md:96"
  - id: F017
    severity: concern
    category: feasibility
    summary: "The page's freshness mechanism has no stated bound on hub load, and the design calls it free"
    location: "project-documents/user/architecture/380-arch.hub-view.md:89"
  - id: F018
    severity: concern
    category: antipattern
    summary: "The scope carries five substantial slices for a page whose hardest parts are all deferred to slice design"
    location: "project-documents/user/architecture/380-arch.hub-view.md:173-182"
---

# Review: arch — initiative 380

**Verdict:** CONCERNS
**Model:** minimax/minimax-m3.1-flash

## Findings

### [CONCERN] The browser sign-in has no store table, no sweep and no schema slice to land in

The design introduces a third caller kind — a browser sign-in — and says at line 94 that "Expired sign-ins and unused codes are removed by the hub's existing sweep," but the sweep in the codebase (`src/amoeba/hub/calls.py` `_serve`) only deletes expired call results, expired join invites and expired `said` records. There is no sign-in table and no removal of sign-ins anywhere. The "existing sweep" cannot remove rows that have no table. The design also names no schema migration for browser sign-ins or one-time codes, and `Anticipated Slices` (lines 173-182) lists "The browser door" without a store slice, so the slice plan will have nowhere to put the table. This is a concrete gap: either the "existing sweep" claim is wrong (it is), or a new table plus sweep step plus migration is missing from the design.

### [CONCERN] The one-time link and the browser cookie have no stated transport, and the link crosses a self-signed TLS hop

`amoeba view` "asks the hub, with that machine's token, for a one-time link" and the browser then exchanges the code for a sign-in. Two mechanisms the Hub architecture fixed are not restated here: the door has exactly one route family (`/call/{name}`, `/adopt/store`, `/join` — `src/amoeba/hub/app.py`) with token-only auth and a `MAX_CALL_BYTES` guard, and every route runs `handle_call` under a global `CALL_ORDER` write lock (`src/amoeba/hub/calls.py`). The design never says where the link-exchange call lives (a `/call/` operation? a new route?), nor that the hub holds the store's write lock for its whole scope — so a page poll that happens to be a write would block every other call. More seriously, the design asks the browser to talk to a route that is not the token door without any stated rule for how the one-time code is carried, and asks the hub to issue a "one-time link" over a pinned TLS connection whose certificate no browser trusts (line 64, 95). Since the certificate's host name is not checked and its CN is the constant `amoeba-hub` (`src/amoeba/hub/certificate.py`), a browser on the LAN will warn on every load — and the design's mitigation is a fingerprint the PM compares by eye. The document states this is "the starting point," but it does not reconcile it with a browser that must make a write request on the same origin as the page.

### [CONCERN] `status` cannot carry a session's state without breaking every old client, and only one slice of six is allowed to break it

Line 109 says `status` "shows each session's state and line beside the session it already lists," and line 167 says the door version changes for it and it is "released hub first." But `Anticipated Slices` puts "the state in `status`" in the **Session report** slice (line 177), which the document says "the first two can be built in either order" (line 175) — so the Session report slice can land before the browser door exists. That is fine only if the hub ships first, which the slice plan does not state. Worse: `status` is listed in `src/amoeba/wire/protocol.py` as a *served operation whose document and result shape the door pins*, and a client "refuses a result key it does not know" per the Hub architecture's door-version rule. Adding `state` to `SessionEntry` (`src/amoeba/operations/status_models.py`) makes every un-upgraded client's `status` call fail, so the hub-first release discipline is a hard sequencing constraint that "Provisional" slices with "either order" language does not preserve. The document should name the constraint in the slice list, not only in Technical Considerations.

### [CONCERN] The message to a session needs a per-session inbox, and no such channel exists

Line 132 says the PM's message "is recorded as his words with a `said` number and delivered through 240's delivery and push: the session's `inbox` shows it as from the user, with the record. Other sessions of the same member do not receive it." But 240's addressing rule is the opposite: a request goes to a **member**, and "all worktrees of a repo are one member" (240, "Members by name"), and the deliveries table is keyed on `member_id` (`src/amoeba/store/schema/006_messages.sql`). There is no per-session delivery channel in the store at all: `deliveries.member_id` is the only recipient column. Delivering to one session and not the member's other sessions therefore requires either a new addressing kind in `messages` (a `to_session` column, a new `kind` value, a new CHECK-list migration) or a new table — and the design says at line 46 that it changes 260's decision that "an address is a member or a program, never a session," but only names the *permission*, not the *mechanism*. `Anticipated Slices` (line 182) lists "a message addressed to one session" as slice work, so the schema work may be intended, but the document never says the existing `messages`/`deliveries` shape cannot carry it. This is the single largest unbuilt piece of the design and it is under-specified: the `reply` path also has to target that session (line 134: "The agent answers with `reply`"), and `reply` currently requires `message.to_member == caller` (`src/amoeba/operations/reply.py`), which a session-scoped message has no room for.

### [CONCERN] The hook-to-session-row join is left to slice design, with a fallback that contradicts the "one report, several sources" principle

Line 160 says "The slice design finds what each side can learn about the other … and says what the page shows when a report cannot be tied to a row. Showing it as its own card is acceptable." But the Anticipated Slices list puts "tying a hook to its session row" in the Session report slice, so this is in-scope work for this initiative, not slice-design trivia — and it is the load-bearing hard part of the slice. The design's own "True or marked old" goal and "Everything shown carries where it came from" are at risk: a hook report that cannot be tied to a row becomes a card with no session, while 400 is promised "the same tool or the same record" and agents board by program and machine. Leaving this to "the slice design" with a permissive fallback is exactly the under-specification the design goals forbid. The document should state the tie mechanism it will rely on, or state that hooks that cannot be tied produce *no* card (rather than an extra pseudo-card that would break the board's "one card per live session" invariant at line 83).

### [CONCERN] The "change number" the page polls does not exist, and the existing sequence numbers cannot serve it

Line 89 says the page "asks the hub for a change number on a short timer, the way a session's tick does, and reads again only what changed." The session tick's number is `highest_assigned_seq()` from `sqlite_sequence` for the `deliveries` table (`src/amoeba/store/deliveries.py`) — it orders *messages only*, exactly as line 69 of this document says ("delivery numbers order messages only"). The page's contents are far wider than messages: reports, session starts/ends, releases, wakes, decisions, said records, machine runs. None of those write a delivery row. There is no global change counter in the store, and the document never says one will be added — yet "The browser door" slice (line 178) lists "the change number the page polls" as work. Worse, the sentence "the way a session's tick does" invites the implementer to reuse `sqlite_sequence` for `deliveries`, which would make the page miss every non-message change: a session's report, a released answer, a wake outcome. If a new global counter is intended, it must write on every relevant write, which contradicts the principle at line 53 that the view "keeps no second copy" and "There is no event log written beside the records."

### [CONCERN] The activity list is a cross-table merge with no index, and the "index or a view" fallback is not a decision the design has made

The activity list merges "about eight kinds of record" (line 166: requests, notes, answers, rejections, releases, wakes, session lifecycle, report state changes, PM said records), "ordered by the hub's clock, filtered by program, member, machine or kind, and read a page at a time" (line 126). Every one of those tables has a *different* primary time column and a different set of scope columns: `messages.created_at`/`state_changed_at` with `from_member`/`to_member`, `answers.recorded_at` with `run_id`, `releases.reported_at`, `wakes.started_at` with `machine_id`, `sessions.started_at`, `said_records.written_at` with `machine`/`project_id`. None of them carries `program` or `member` in the same shape, so the filter and the ordering both need a UNION over heterogeneous schemas — and paging "a page at a time" across a UNION requires a stable total order, which means a tiebreaker across eight tables, which means either an index per table or a copy. The design's own rule at line 166 says "If the merge is too slow on the PM's store, the answer is an index or a view inside the store, not a copy" — but "too slow" is unmeasured and an index alone does not give a merged, filtered, paged order. This is the hardest-feasibility item in the document and it has no decision, only a fallback.

### [CONCERN] Machines reporting their runs on every tick moves a read of local files into the session's hottest path

Line 165 proposes that each machine's run report "ride on something that already runs there: the session tick," and admits this "is a read of local run files on every tick, on every session." The proposal is to bound it with "at most one report per machine per interval, claimed like other machine work." But the session tick already goes through the hub's `CALL_ORDER` global write lock for its whole scope (`src/amoeba/hub/calls.py`), and it runs on *every* session on the machine — the design's own walkthrough has seven sessions across two machines (line 143). The tick's period is `notify_poll_seconds` (5s in the starter config). So the claim mechanism has to be a store-backed claim on a machine's tick, taken from the same write-locked path that the tick already uses, which means either every session's tick contends for a write lock to check the claim, or the claim is a local file (which each machine may do, but the design does not say so). The document does not state who claims, where the claim lives, or what happens when two sessions on one machine race. Given the Hub architecture's D18 note that the lock must not starve a waiter, this is a real load-bearing decision left open.

### [CONCERN] The browser sign-in is a third authority class with no place in the store's ownership model

Line 45 says the PM's browser "acts as the owner and belongs to no machine." The Hub architecture made "an owner on every record" a principle and put `owner_id` on every record table, with triggers that refuse a null owner (`src/amoeba/store/schema/011_hub_and_door.sql`). The door determines the acting machine from the token, and the store stamps every insert with `transaction.acting(...).owner_id` (`src/amoeba/store/machines.py`, `src/amoeba/store/store.py`). A browser sign-in belongs to no machine, so the writes it causes — answering a question, dismissing one, writing to a session — have **no acting machine**. `Transaction.acting()` raises `NoActingMachineError` with no default, and the owner trigger aborts a null owner. The design never says which machine a browser-initiated write is attributed to, who owns the `said` record of a message the PM typed into the page, or which machine the resulting resume claim belongs to. This is a genuine seam that 260 deliberately left for "a later version with more than one person" — but the doc does not say how 380 fills it. Without a decision, the first browser answer cannot be written at all.

### [CONCERN] The design's own "one operation, three doors" principle is broken by the browser writes

Line 54 says "Whatever the page shows or does is an operation with a document in and a document out, served through the door like the rest, and usable from the CLI and MCP." But the operations the browser needs — `answer`, `dismiss`, `reply` — all resolve their caller from the *acting machine's checkout* (`src/amoeba/operations/message_member.py` `resolve_caller`, `src/amoeba/operations/caller.py` `find_caller`): a browser has no checkout and no gathered `here`. `gather_caller_always` puts the caller's `here` in the call body (`src/amoeba/operations/served_runners.py`), and there is no browser equivalent of a checkout. So either the browser gets a synthetic member identity (contradicting "belongs to no machine"), or new operations with different caller resolution are introduced (contradicting "usable from the CLI and MCP" and "Nothing is computed only in the page"). The document asserts both properties and neither is reconciled with the existing caller-resolution code.

### [CONCERN] The report's history contradicts the "no second copy" principle and doubles the write path of every report

Line 53 allows "history the store does not keep today (how a session's report changed)" to be "a record of its own with a stated clean-up," and line 108 says "Each change of state is kept." But this makes the report write a *two-table* write: the session row's current state plus a history row. Line 106 says "A hook's report replaces an older report from the agent, and the reverse, by time alone" — i.e. last-writer-wins by timestamp, with no tiebreak and no atomicity. Two sources writing concurrently (a hook and an agent) can interleave such that the *current* state and the *history* disagree, and "by time alone" gives no deterministic order when two reports carry the same hub-clock time. It also means every report is a write, and a report happens at "the start of a piece of work and before a hand-off" (line 105) — a write in the agent's tool-call path, on the hub's global write lock, in a store where the tick already holds that lock every few seconds. The design bounds the report's *tool-call cost* (line 162) but never its *store* cost.

### [CONCERN] "Answer or dismiss a waiting question" in the browser contradicts the answer's provenance rules

The browser may "answer or dismiss a waiting question," and line 164 says the sign-in "can answer questions, which become precedent." But 220 and 240 both constrain who may answer and what an answer means: the answer is the PM's decision and becomes precedent for later questions, the `answer` operation skips the reserved-term screen and the answer limit (`src/amoeba/operations/answer.py`), and `answers.via` records the door that carried it — a `Door` enum with exactly two values, `cli` and `mcp` (`src/amoeba/store/vocabulary.py`, `src/amoeba/store/schema/004_answer_via.sql`). A browser is a third door, and the schema has a CHECK list that cannot hold it. The document changes "the user's recorded words come from what they type in a session" (line 49) but never mentions that the door column needs a third value and that the CHECK list must be rebuilt (migration 013 shows the project's established procedure for widening a CHECK). The `Door` enum is used for `answers.via` and nothing else — it is not a place to hang browser semantics, and the design does not say what "via" means for a browser answer.

### [CONCERN] The idle/waiting distinction depends on a hook decision the design treats as already-made, but the stand-in is not an architecture

Line 106 says the hooks write "waiting or idle at turn end (the stand-in already decides whether a closing message hands something to the user)". The initiative plan records that 320 (the stand-in) is *still in progress* and "has no architecture yet," and that only the turn-end hook exists. The stand-in's current behavior, per `src/amoeba/cli/stand_in_rules.py` and `src/amoeba/cli/stand_in_command.py`, is to settle what blocks work the PM asked for — not to classify a closing message as "hands something to the user." The design builds a three-state report vocabulary on an unbuilt capability, and 320's architecture (which the plan says "settles the split" with 400) does not exist. Meanwhile 400 is the initiative that will supply hosted agents and is explicitly deferred. So the report's two most important producers — hooks and hosted agents — are both not built, and the design's "Dead ends found: none" (line 156) is asserted over paths that do not exist yet.

### [CONCERN] The page's "one card per live session" board is fed by a `status` result that is scoped to the calling member, not to the whole hub

The Agents board is "One card per live session, grouped by program and then by machine" and lists "A session whose member is in no program … under its machine" — i.e. it is a hub-wide view of every session. But `status` resolves its scope from the *caller's* member or, failing that, every program (`src/amoeba/operations/status.py` `resolve_scope`), and the browser has no member. `read_member_sessions` reads the sessions of the members in scope, not all sessions. The `sessions` table itself is hub-wide (`src/amoeba/store/sessions.py` `live_sessions` returns every fresh row), so the data exists, but the operation the page is said to reuse does not produce this view. The design needs a new hub-wide read (a new operation, or a `list machines`-like subject) and does not name one. The same problem recurs for "What Amoeba knows" (line 86), which lists all programs, members, checkouts and machines — `list` with its `programs`/`members`/`dependencies`/`standing`/`machines` subjects is hub-wide except for the default view, so this one is closer to existing, but "each member's checkouts by machine" and "which members depend on which" across *all* programs is a scope the current `list` does not give the browser.

### [CONCERN] The rules-files panel depends on a mechanism the design explicitly declines to decide

The "What Amoeba knows" panel shows "for each member the rules files Amoeba reads, as that member's machine last reported them," and line 169 says "Showing their text means a client uploading it on the same bounded report as its runs; the slice design decides whether that earns its place." This is a decision left open on a panel that is listed as a whole slice (line 181: "What Amoeba knows … and the rules files each member's machine reported"). The `Anticipated Slices` list therefore commits to a delivery mechanism the Technical Considerations say may not be built. Under the project's "No deferral" rule, a design must either build the behavior or delete it from the design. The same deferral appears for "the slice design finds what each side can learn about the other" (line 160) and for "Whether they are written by hand or built is slice design" (line 168) — the last of which hides a real technology decision: the project ships a Python wheel with no JavaScript toolchain (`pyproject.toml` has hatchling, no node build), so hand-written static files or a Python-side templating step are the realistic options, and the constraint "a release must not need a second toolchain on the hub" implies the former.

### [CONCERN] A browser that can answer questions is a new capability with no visible provenance in the store

The browser may "answer or dismiss a waiting question," and the message it types is "recorded as his words with a `said` number" (line 132). `said_records` today holds "one row per entry of the user's in a session's transcript … what they typed or chose, the agent's text before it, and where and when" (`src/amoeba/store/schema/018_said_records.sql`), with `session_id`, `entry_uuid`, `machine`, `project_id` and `directory` — every field describing a *session transcript*. A message typed in a browser page is not a session transcript entry: it has no Claude Code `entry_uuid`, no session, and no directory. The `UNIQUE (session_id, entry_uuid)` constraint makes reuse awkward, and nothing in the design says what a browser-typed message's `session_id` is, or that a `said_records` shape is widened. The design asserts at line 58 that "the sign-in is built to match" the transcript's provenance, but the transcript's record shape cannot hold it.

### [CONCERN] The page's freshness mechanism has no stated bound on hub load, and the design calls it free

"A page left open costs one small read per tick" is stated as a fact, but every call through the hub takes the **global write lock** for its whole scope (`src/amoeba/hub/calls.py` `CALL_ORDER`, and `Store.call_scope` opens `BEGIN IMMEDIATE`). A page polling on a timer therefore competes with every session tick, every CLI call and every MCP tool call for the one lock the hub has. The design's page has five panels, one of which is an activity list merged across eight tables (line 126) and one of which is "Needs you" over every session, run and question (line 114) — and the design says the page "reads again only what changed," but the change number has no defined granularity (see the finding above), so "only what changed" is not implementable as specified. Nothing in the design bounds the number of open pages or the cost of a poll, and the page's own claimed cost ("one small read per tick") assumes a read path the hub does not have.

### [CONCERN] The scope carries five substantial slices for a page whose hardest parts are all deferred to slice design

The initiative lists six provisional slices — session report, browser door, agents and needs you, activity, what Amoeba knows, writing to a session — plus a new caller kind, a new sign-in mechanism, a change-number protocol, a per-session delivery channel, a hub-wide board read and a browser-typed `said` provenance. Several of the design's genuinely hard mechanisms are explicitly pushed into "slice design" (hook-to-row join at line 160; rules upload at line 169; activity merge fallback at line 166; page file build at line 168). Under the repository's "Always resist adding complexity" and "No deferral" rules, the parts that are cut should be named: the "What Amoeba knows" panel (line 86) is a static directory view that `list` already nearly provides and that contributes nothing to "what needs the PM"; the rules-files sub-panel is the most speculative piece in the document and has no decision attached; and the activity list's eight-way merge can start with the three or four kinds that already have a total order. The session report and the browser door are the irreducible core; the other four can be deferred wholesale without making the page useless.

### Run Digest

- Response length: 26597 chars
- Response is newline-free: no
- Tool calls made: 67
- Tool calls failed: 0
- Stop reason: stop
- Output budget: 524288 tokens
- System prompt: custom
- Settings sources: n/a (non-SDK)
- Reasoning characters: 389294
- Effort: backend default
- Turns: 20
- Tokens — prompt / cached / cache write / completion / reasoning: 1534790 / 1286912 / not computed / 97768 / 89379
- Duration: 593.7 s
- Cost: $0.12 (alias_pricing)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 18
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 18
- Finding-shaped matches — surviving validation: 18
