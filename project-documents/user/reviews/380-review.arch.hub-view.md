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
reviewedBlob: 5174154eabf3ab5d31fd783b20aaee5a24b2b69a
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 44
injected:
  - key: input
    path: "project-documents/user/architecture/380-arch.hub-view.md"
    chars: 29634
    sha256: bf36829d6ab82ebb5f2b377d28b8d039df4edca236984526be56c2c79d8b8d29
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27629
    sha256: 35779966785bf62c13b37e25da5ca1828d0460747e72b911b6cd76ff74adeb6a
    whole: true
filesRead:
  - "project-documents/user/architecture/260-arch.the-hub.md"
  - "project-documents/user/architecture/240-arch.agent-messaging.md"
  - "project-documents/user/project-guides/001-initiative-plan.amoeba.md"
  - "project-documents/user/slices/271-slice.the-user-s-words-on-record.md"
  - "src/amoeba/store/store.py"
  - "src/amoeba/hub/app.py"
  - "src/amoeba/hub/call_work.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/hub/serve.py"
  - "src/amoeba/store/schema/001_baseline.sql"
  - "src/amoeba/store/schema/007_sessions.sql"
  - "src/amoeba/store/schema/014_sessions_across_machines.sql"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/store/schema/011_hub_and_door.sql"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/store/schema/006_messages.sql"
  - "src/amoeba/store/schema/009_wakes.sql"
  - "src/amoeba/store/schema/010_standing_answers.sql"
  - "src/amoeba/store/schema/013_local_work.sql"
  - "src/amoeba/store/schema/012_members_by_name.sql"
  - "src/amoeba/store/schema/017_memberships.sql"
  - "src/amoeba/store/schema/018_said_records.sql"
  - "src/amoeba/store/schema/003_question_lifecycle.sql"
  - "src/amoeba/store/push_reads.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/hub/hub.yaml.example"
  - "src/amoeba/store/sql_messages.py"
  - "src/amoeba/store/work.py"
  - "src/amoeba/operations/steps/work.py"
  - "src/amoeba/hub/store_open.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/operations/answer.py"
  - "src/amoeba/store/schema/004_answer_via.sql"
  - "src/amoeba/store/sql_sessions.py"
  - "src/amoeba/hub/call_sessions.py"
searches:
  - "list_files * in project-documents/user/architecture"
  - "list_files * in project-documents/user"
  - "list_files * in ."
  - "grep WAL|journal_mode|busy_timeout in ."
  - "list_files * in src/amoeba/hub"
  - "list_files * in src/amoeba/store"
  - "list_files * in src/amoeba/store/schema"
  - "grep CALL_ORDER|threading.Lock in ."
  - "grep def answer|AnswerRequest|via|VIA_BODY_KEY in ."
sectionsInDocument: 17
sectionsCovered: 17
turns: 20
promptTokens: 1358997
cachedTokens: 1166464
completionTokens: 92003
reasoningTokens: 84817
durationSeconds: 505.3
costUsd: 0.101579
costBasis: alias_pricing
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: concern
    category: consistency
    summary: "The browser door's writes contradict the door's own machine-bound authorisation rule"
    location: "project-documents/user/architecture/380-arch.hub-view.md:107-109"
  - id: F002
    severity: concern
    category: completeness
    summary: "The delivery model is not extended to address a session, so \"writing to a session\" has no delivery path"
    location: "project-documents/user/architecture/380-arch.hub-view.md:156-158"
  - id: F003
    severity: concern
    category: consistency
    summary: "\"A report is the newest row by the store's own row order\" is under-specified and conflicts with the project rule on ordering"
    location: "project-documents/user/architecture/380-arch.hub-view.md:114"
  - id: F004
    severity: concern
    category: feasibility
    summary: "The \"client process\" tie for hook reports is unverified against real clients and is load-bearing for every provider-independent claim"
    location: "project-documents/user/architecture/380-arch.hub-view.md:119"
  - id: F005
    severity: concern
    category: technology
    summary: "The report's \"source\" and the MCP tool are counted as \"any provider\", but the MCP server resolves its member from its working directory and the report carries no member"
    location: "project-documents/user/architecture/380-arch.hub-view.md:117"
  - id: F006
    severity: concern
    category: feasibility
    summary: "\"Reads outside the call lock\" is stated as affordable but the design does not account for the hub's single-write-lock and its own migration-on-open"
    location: "project-documents/user/architecture/380-arch.hub-view.md:99,191"
  - id: F007
    severity: concern
    category: consistency
    summary: "The Activity list claims filters by program, member and machine \"from columns it already has\", but most kinds have no such columns"
    location: "project-documents/user/architecture/380-arch.hub-view.md:149-150"
  - id: F008
    severity: concern
    category: feasibility
    summary: "The merged Activity list's \"total order that does not change as rows are added\" cannot be produced from the documented per-kind indexed reads"
    location: "project-documents/user/architecture/380-arch.hub-view.md:150"
  - id: F009
    severity: concern
    category: completeness
    summary: "The machine report has no owner for the \"rules files\" it reports, and the rules files' content is explicitly excluded — yet \"What Amoeba knows\" lists them"
    location: "project-documents/user/architecture/380-arch.hub-view.md:94,126-130"
  - id: F010
    severity: concern
    category: completeness
    summary: "The sign-in lifetime is \"a set time without use and after a set total time\" with no values, and the sweep that enforces it is the write-path sweep the page's reads may not run"
    location: "project-documents/user/architecture/380-arch.hub-view.md:105,104"
  - id: F011
    severity: concern
    category: completeness
    summary: "\"Requests that change something must come from the hub's own page\" is specified as a refusal but no mechanism or check is named"
    location: "project-documents/user/architecture/380-arch.hub-view.md:109"
  - id: F012
    severity: concern
    category: antipattern
    summary: "The document is materially larger than the initiative needs, and several slices can be cut"
    location: "project-documents/user/architecture/380-arch.hub-view.md:195-204"
  - id: F013
    severity: note
    category: other
    summary: "The door-version sequencing rule is stated but the slice plan does not carry it as an explicit dependency"
    location: "project-documents/user/architecture/380-arch.hub-view.md:190,197"
---

# Review: arch — initiative 380

**Verdict:** CONCERNS
**Model:** minimax/minimax-m3.1-flash

## Findings

### [CONCERN] The browser door's writes contradict the door's own machine-bound authorisation rule

The browser sign-in "acts as the owner, with no machine" (line 107), and the page may "answer or dismiss a waiting question" (line 108). But `answer`'s existing implementation decides locally vs. remote by comparing the question's machine with `transaction.acting("answers").machine_id` (`src/amoeba/operations/answer.py:190-195`). With no acting machine, `transaction.acting(...)` raises `NoActingMachineError` (`src/amoeba/store/store.py:83-94`), so the owner path has no defined behaviour. The document's Technical Considerations say "Acting without a machine... is made in one place each" (line 188) but never say what "the owner" resolves to in the machine comparison. `answers.via` also has a `CHECK (via IN ('cli', 'mcp'))` constraint (`src/amoeba/store/schema/004_answer_via.sql:6`), and the document's Changes table says "There is a third, the page, and an answer records it" (line 48) — a third `via` value requires a table rebuild, not the "ADD COLUMN only" rule the store contract pins (`src/amoeba/store/schema/003_question_lifecycle.sql:4-12`). The document's own Technical Considerations say "Each gains a value, by the store's established way of rebuilding a checked column" (line 189) — this covers only `answers.via` and message kinds, and it is not stated that `answers.via` needs a rebuild the way `questions.state` did.

### [CONCERN] The delivery model is not extended to address a session, so "writing to a session" has no delivery path

Line 49 says "A message from the owner has one session as its recipient, and only that session's `inbox` shows it", and line 156 says its delivery "goes to that session, and only that session's `inbox` and push show it". But the delivery table is keyed by member: `deliveries.member_id TEXT NOT NULL REFERENCES members (project_id)` with `message_id` (`src/amoeba/store/schema/006_messages.sql:48-55`), and the push watcher reads `member_high_seq` / `push_rows_after` by member (`src/amoeba/store/push_reads.py:22-40`). The MCP tick reads "its member's highest delivery number" per 260. There is no per-session delivery addressed to a session, and `messages.to_member` is a member foreign key with a CHECK that requires exactly one of `to_member`/`to_program` (`src/amoeba/store/schema/006_messages.sql:43-46`). The document never states how the new recipient kind is stored, whether `deliveries` gains a session column, or how the MCP push tick for one session of a member avoids delivering the message to that member's *other* sessions (which line 159 implies must not happen: "Nothing is redelivered by itself, because a message to one agent in the middle of one conversation may mean nothing to another"). The whole "message to a session" slice depends on this and the design does not cover it.

### [CONCERN] "A report is the newest row by the store's own row order" is under-specified and conflicts with the project rule on ordering

"A session's current state is its newest report, by the store's own row order, so two sources writing at once cannot leave the state and the history in disagreement." The document elsewhere insists the store's sequence numbers, not timestamps, carry the order (240: "Readers resume from that number, never from timestamps"). A report table would need an explicit autoincrement id to have a "row order"; the document's own Activity section (line 148) uses "(time, kind, row's own id)" and its own `said_records` precedent uses `AUTOINCREMENT` ids (`src/amoeba/store/schema/018_said_records.sql:8`). But line 56's principle says "the current state is the newest row" and line 114 says "by the store's own row order" — this is a second, different ordering rule from the one used for Activity, and the two sources writing at once (the MCP tool and the hook, lines 117-118) can interleave so that the *later written* row is not the *newest by row order*. The document does not say which source wins, nor that the row order is the tie-break rather than the write time. The "two sources writing at once cannot leave the state and the history in disagreement" claim is asserted, not shown.

### [CONCERN] The "client process" tie for hook reports is unverified against real clients and is load-bearing for every provider-independent claim

Line 119's whole mechanism is "The session row records that process, and a hook sends the processes above it; the hub ties the report to the live session on that machine with the same client process." But `amoeba-mcp` is "a local process started by the session" (260, "Sessions across machines"), and the session row is written by `session_tick`, which carries the session's identity in HTTP *headers* — `session_id`, project, client, directory (`src/amoeba/wire/protocol.py`, `HEADER_SESSION_*`) — not a process id (`src/amoeba/hub/call_sessions.py:88-107`). So the session row does not today carry a client process, and the document acknowledges the row "does not know which client process it belongs to" (line 72). Line 185 says "The slice checks the real process trees of the clients the PM uses before relying on it" — that is deferring a load-bearing premise to a future slice, and line 117-118 make the Claude Code hooks write session state (working at turn start, waiting/idle at turn end) entirely through this tie. If a client starts its MCP server under a shell rather than as a direct child, both the hook's "processes above it" walk and the row's process id need a common ancestor definition that the document does not give. The provider-independence claim in Design Goals (line 38, "A session on any MCP client can report and can be written to") rests on this.

### [CONCERN] The report's "source" and the MCP tool are counted as "any provider", but the MCP server resolves its member from its working directory and the report carries no member

The report row is "tied to a session" (line 114), and the MCP tool is how an agent writes it (line 117). The `session_tick` step's identity comes from the four session headers, and `write_behind_session` resolves a member from `HEADER_SESSION_PROJECT` (`src/amoeba/hub/call_sessions.py:82-104`). The report tool, as described, is a *new MCP tool* on `amoeba-mcp` — but `amoeba-mcp` is the thing that *is* the session, and its server does not know "which session it serves" in a way the store can key a report on: 271 D4 states plainly "the MCP server does not know which session it serves, and other providers' agents have no session id to give." 271 solved this by making `said_record` a *step* carrying `session_id` explicitly from the hook. The document does not say how the agent's MCP tool call carries the session id the report row is keyed on. Without it, the report cannot be tied to a session row at all, and the tie falls back on the process mechanism that line 185 flags as unverified.

### [CONCERN] "Reads outside the call lock" is stated as affordable but the design does not account for the hub's single-write-lock and its own migration-on-open

Line 99 says the page's reads "are affordable because of the principle above: the reads are read-only and wait behind nothing." Line 191 says they "use their own read-only connection, and nothing they call may write, the sweep included." Two concrete problems. First, the reason reads are cheap today is not only WAL: every hub call takes `CALL_ORDER`, a process-wide `threading.Lock` (`src/amoeba/hub/calls.py:375,404`) specifically because SQLite's busy handler "starves a waiter for seconds once dozens of sessions tick every half second" (the comment at `src/amoeba/hub/calls.py:368-374`). The document's claim that a read "does not take the hub's call lock, so an open page cannot slow a session's tick" (line 59) is the right goal, but the document never says the page's reads bypass `CALL_ORDER` — it only says they bypass "the hub's call lock", which in the codebase is the same object that serialises writes. A page read that touches the store while holding `CALL_ORDER` would still compete with ticks. Second, `Store.open` runs `migrate(connection)` on every open (`src/amoeba/store/store.py:155`), and a migration takes `BEGIN IMMEDIATE` (`src/amoeba/store/migrations.py:139`). Since 380 adds tables (codes, sign-ins, reports), the hub will migrate at its next start — but any page-read connection opened against a store mid-migration, or a second hub process, takes the writer lock. The document says nothing about a read connection running migrations, and the load test it specifies (line 193, "open pages reading while sessions tick and commands write") would not catch a migration stall because it does not run one.

### [CONCERN] The Activity list claims filters by program, member and machine "from columns it already has", but most kinds have no such columns

"Each kind says which members and which machine a row belongs to from columns it already has, and a kind with no machine is left out when a machine is chosen." Checking the actual schemas: `messages` has `from_member`, `to_member`, `to_program` but **no machine column** (`src/amoeba/store/schema/006_messages.sql:8-46`); `answers` has `run_id` and **no member and no machine column** (`src/amoeba/store/schema/001_baseline.sql:72-81`); `releases` has `member_id` but no machine (`src/amoeba/store/schema/001_baseline.sql:38-46`); `wakes` has `member_id` and `machine_id` (`src/amoeba/store/schema/013_local_work.sql`, `wakes_new`); `said_records` has `machine` and `project_id` as text (`src/amoeba/store/schema/018_said_records.sql:12`); `standing_answers` has `program_id`/`member_id` but no machine (`src/amoeba/store/schema/010_standing_answers.sql:6-9`). So for the majority of kinds the filter "from columns it already has" is false — the machine for a message is only reachable by joining `sessions`/`checkouts`/`machines` on the member, which is ambiguous when a member is checked out on two machines (the document's own card model has "A member in two programs" and "checkouts by machine", line 91, 94). "The list is ordered by that time, then by kind, then by the row's own id" (line 148) also requires each kind's time column to be *the* time, but `messages` has both `created_at` and `state_changed_at` and `answers` has `recorded_at` while its resume outcome is stamped later.

### [CONCERN] The merged Activity list's "total order that does not change as rows are added" cannot be produced from the documented per-kind indexed reads

"Each kind is read by its time column, which is indexed, for one page at a time, and the pages are merged." Merging *k* independently paginated per-kind streams by a global order and returning a page of the merged stream requires either reading every kind's whole time range to find the next page boundary, or a cursor that is a *position* in the merged order — but the page is "read from a position in that order" (line 148), and the order's tie-break is the row's own id, whose namespace is per-table (`messages.message_id` is TEXT; `answers.seq`, `releases.seq`, `wakes.wake_id` are different types). A position in the merged order is therefore not expressible as a single cursor the next page can resume from without re-reading all *k* tables from the beginning, which contradicts "for one page at a time" and the cost claim. This is the classic k-way merge pagination problem and the document's phrasing hides it; nothing says the page cursor is a tuple of per-kind positions or that the merge is exhaustive past the page.

### [CONCERN] The machine report has no owner for the "rules files" it reports, and the rules files' content is explicitly excluded — yet "What Amoeba knows" lists them

"What Amoeba knows" promises "for each checkout the rules files Amoeba reads there. The files are listed by path, size and when they last changed, as that machine last reported them" (line 94). But line 126 says "Each machine sends the hub its Squadron runs, as `status` gathers them today, **and for each of its checkouts the rules files Amoeba reads there**", and line 129 says "A session that sees this claims the report as other machine work is claimed, with a time limit, so one session per machine reads the files and sends them". This is a *new* body of data — file paths, sizes and mtimes for CLAUDE.md/AGENTS.md and their imports — that no existing record holds (line 78: "The rules Amoeba reads... are on each machine's disk. The hub sees their text only inside a call that sends it"). The document introduces a new per-machine report document that the hub must store, index by checkout, and prune, but never names the table, the shape, or its owner (line 188 says every table requires an owner). It also contradicts line 58's principle: "What only a machine can read (its runs, its rules files) is shown as that machine last reported it" — but the *store* has no place to keep that report unless a new table or a widening of `machine_runs.document` (`src/amoeba/store/schema/014_sessions_across_machines.sql:29-34`) is specified.

### [CONCERN] The sign-in lifetime is "a set time without use and after a set total time" with no values, and the sweep that enforces it is the write-path sweep the page's reads may not run

Line 105: "A sign-in ends after a set time without use and after a set total time. Both are required settings beside the hub's other limits, with no default in code." This matches the project's "no magic defaults" rule, so the settings themselves are fine — but the *enforcement* has no owner. The hub's sweep of expired codes and sign-ins (line 104) runs inside the call scope of every hub call (`delete_expired`, `clear_expired_invites`, `delete_expired_said` at `src/amoeba/hub/calls.py:344-346`). The page's reads "use their own read-only connection, and nothing they call may write, the sweep included" (line 191). So on a hub where the only traffic is browser page reads, expired sign-ins are never swept, and the "set time without use" is enforced only by a check at use time — which the document does not say exists (the sign-in's "last use" would need a *write*, which a read-only page read may not do). A sign-in therefore either survives past its idle limit until the next machine call, or its last-use timestamp cannot be updated by the page at all. This is a state-with-no-exit rule from AGENTS.md ("Every state has an exit") left unsatisfied on the path the document explicitly exempts from the sweep.

### [CONCERN] "Requests that change something must come from the hub's own page" is specified as a refusal but no mechanism or check is named

"A request from any other site is refused, so a page elsewhere cannot act through an open sign-in." The document does not say how the hub decides "the hub's own page": no `Origin`/`Referer` check is named, no CSRF token, no `SameSite` cookie attribute is specified (line 103 says the sign-in "is held in a cookie the page's scripts cannot read" — which describes `HttpOnly`, not `SameSite`). The design's whole claim that a sign-in "cannot reach wake commands, so it cannot start a command on any machine" (line 187) rests on the ability-deny list (line 108) *and* on the same-origin refusal. If the same-origin refusal is not implemented as specified (a common failure mode is to check `Referer`, which is absent or spoofable), the sign-in cookie is a bearer credential with the PM's full authority. This is the single highest-consequence security decision in the document and it has no named mechanism.

### [CONCERN] The document is materially larger than the initiative needs, and several slices can be cut

Six slices are planned, of which "What Amoeba knows" (line 203) and "Activity" (line 202) are, by the document's own description, pure read-only projections of records that already exist, and neither is needed for the PM's stated goal ("where the PM sees everything Amoeba knows and can reach any agent"). The initiative plan (380 entry) lists them, so they are in scope — but the *scale* is not. Consider: "Activity" needs a k-way merge across seven tables with heterogeneous time columns and a filter that the underlying columns do not support (finding above); "What Amoeba knows" needs a new per-machine rules-file report that no record holds, plus "standings answers, machines with their versions" renderings that `hub machines` and `amoeba status` already print today. Both are also the two items that contribute nothing to "reach any agent" and nothing to "what needs the PM". The PM's core loop — see what waits, answer it, write to a session — needs only "The browser door", "Agents and needs you" and "Writing to a session". The natural cut is to build those three, ship the page with an "Activity" panel that renders one table at a time from existing operations (`status`, `inbox`, `decisions`) rather than a new merged list, and defer "What Amoeba knows" (including the rules-files report, which is the most expensive and least useful panel) to a later initiative. As written, the design pays the k-way-merge and new-report-table costs early, before anything proves the PM opens the page.

### [NOTE] The door-version sequencing rule is stated but the slice plan does not carry it as an explicit dependency

Line 190 correctly states that `status` gaining a session's state and `inbox` gaining a message from the user are new *result keys*, which a client refuses, so they change the door version and must be released hub-first. Line 197 says "Two change the door version and are released hub first". But line 197 also says "The session report, for `status`, and writing to a session, for `inbox`" — these are the door-version bumps — while the slice list also has "The browser door" as a separate slice that "the rest need". If "The browser door" ships before the two door-version slices, the page's `status`/`inbox` calls would return results the *hub* produces with new keys that any *machine* client of the same door version rejects. The revision is currently door version 7 (`src/amoeba/wire/protocol.py`, `DOOR_VERSION`; 271 D10 raised it to 7). Two more bumps (to 8 and 9) with a hub-first release each is a real operational cost, and the document's own claim that "The slice plan carries this as a stated dependency" is a claim about a document I was not given; the architecture says "Provisional" (line 197) and does not itself name the dependency.

### Run Digest

- Response length: 23038 chars
- Response is newline-free: no
- Tool calls made: 44
- Tool calls failed: 0
- Stop reason: stop
- Output budget: 524288 tokens
- System prompt: custom
- Settings sources: n/a (non-SDK)
- Reasoning characters: 362963
- Effort: backend default
- Turns: 20
- Tokens — prompt / cached / cache write / completion / reasoning: 1358997 / 1166464 / not computed / 92003 / 84817
- Duration: 505.3 s
- Cost: $0.10 (alias_pricing)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 13
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 13
- Finding-shaped matches — surviving validation: 13
