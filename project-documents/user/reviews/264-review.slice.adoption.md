---
docType: review
layer: project
reviewType: slice
slice: adoption
targetKind: slice
rulesSource: project
conventionsSource: AGENTS.md
projectRules: []
project: amoeba
verdict: CONCERNS  # all findings checked 20261129, see Resolution
verdictSource: stated
sourceDocument: project-documents/user/slices/264-slice.adoption.md
aiModel: minimax/minimax-m3.1-flash
aiProfile: openrouter
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: 4e26ea77afd3584a93930c8d7f1ae0b68fd3a1e4
reviewedBlob: 303f75f480c14f0193ff789453f73eedd73eb1b3
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 37
injected:
  - key: input
    path: "project-documents/user/slices/264-slice.adoption.md"
    chars: 40320
    sha256: 00b18a0d7edda310e178f1a5fd0e8645a67633d4b3e23c77da265e73b9837ebe
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.the-hub.md"
    chars: 47790
    sha256: 1777c07e62911dba4b2f5cd6cbf2f4193ef0196621e22c8240d265872e7d478b
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 24525
    sha256: 2387512002bb2a73aa247bc36bc98d7162c5b5110ded41f56319d098d282ddbc
    whole: true
filesRead:
  - "project-documents/user/architecture/260-slices.the-hub.md"
  - "src/amoeba/store/set_aside.py"
  - "src/amoeba/store/machines.py"
  - "src/amoeba/store/sql_machines.py"
  - "src/amoeba/store/vocabulary.py"
  - "src/amoeba/store/relocate.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/hub/call_work.py"
  - "src/amoeba/hub/admin.py"
  - "src/amoeba/hub/app.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/store/store.py"
  - "src/amoeba/cli/parser.py"
  - "src/amoeba/cli/main.py"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/cli/stand_in_command.py"
  - "src/amoeba/cli/join_command.py"
  - "src/amoeba/hub/store_open.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/client/join.py"
  - "src/amoeba/client/client_file.py"
  - "src/amoeba/client/errors.py"
  - "src/amoeba/store/migrations.py"
  - "src/amoeba/wire/atomic_file.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/wiring.py"
  - "src/amoeba/cli/wake_command.py"
  - "src/amoeba/operations/state_move.py"
  - "src/amoeba/hub/serve.py"
  - "src/amoeba/hub/start.py"
  - "src/amoeba/hub/call_refusals.py"
  - "src/amoeba/hub/backups.py"
  - "src/amoeba/hub/restore.py"
  - "src/amoeba/hub/hub_config.py"
  - "src/amoeba/store/schema/011_hub_and_door.sql"
  - "tests/load/test_no_cf_under_write_lock.py"
  - "tests/hub_fixture.py"
  - "src/amoeba/store/errors.py"
  - "src/amoeba/operations/errors.py"
  - "tests/store/test_vocabulary_pinning.py"
  - "src/amoeba/operations/list_view.py"
  - "src/amoeba/operations/list_registry.py"
  - "tests/test_contract_docs.py"
  - "project-documents/user/slices/260-slice.hub-and-door.md"
  - "src/amoeba/operations/name_by_id.py"
  - "src/amoeba/wiring_gather.py"
  - "src/amoeba/cli/exit_codes.py"
  - "tests/wire/test_times.py"
  - "tests/wire/test_protocol.py"
  - "tests/store/test_migrations.py"
  - "src/amoeba/operations/served.py"
  - "tests/store/test_schema.py"
  - "tests/store/test_migration_014.py"
  - "tests/store/seed.py"
  - "tests/store/test_closed_mark.py"
  - "tests/hub/test_set_aside.py"
  - "src/amoeba/store/schema/007_sessions.sql"
  - "src/amoeba/store/schema/009_wakes.sql"
  - "src/amoeba/store/schema/010_standing_answers.sql"
  - "src/amoeba/store/schema/014_sessions_across_machines.sql"
  - "src/amoeba/store/schema/001_baseline.sql"
  - "src/amoeba/store/schema/012_members_by_name.sql"
  - "src/amoeba/operations/served_runners.py"
  - "tests/hub/in_process_hub.py"
searches:
  - "list_files * in ."
  - "list_files * in project-documents/user"
  - "list_files * in src"
  - "list_files * in tests"
  - "grep CLI_ONLY_COMMANDS in src"
  - "grep name_members|def invoke|def open_store in src"
  - "grep CREATE TABLE in src/amoeba/store/schema"
  - "grep laptop_home in tests"
  - "grep closed_mark|hub empty|adopt in docs"
  - "grep write_closed_mark|CLI_ONLY_COMMANDS|holds_closed_mark|REPLACE_CLOSED_MARK|SELECT_CLOSED_MARK in ."
sectionsInDocument: 40
sectionsCovered: 35
sectionsNotCovered:
  - "Technical Decisions"
  - "D1 \u2014 What `adopt` refuses, and what a cut-off leaves"
  - "D7 \u2014 The stand-in hook on a joined machine"
  - "Provides to Other Slices"
  - "Consumes from Other Slices"
turns: 20
promptTokens: 2197576
cachedTokens: 1844451
completionTokens: 124175
reasoningTokens: 110836
durationSeconds: 450.0
costUsd: 0.155141
costBasis: alias_pricing
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: concern
    category: alignment
    summary: "`STORE_TABLES` classification contradicts the emptiness rule: `call_results` is emptied but not counted"
    location: "264-slice.adoption.md:167-176"
  - id: F002
    severity: concern
    category: alignment
    summary: "`adopt_begin` is described as refusing a non-empty hub, but its own flow says the refusal happens before the laptop's store is opened — while also running inside the call scope"
    location: "264-slice.adoption.md:93-94, 180"
  - id: F003
    severity: concern
    category: error-handling
    summary: "The `hub empty` \"emptied\" set includes `call_results`, but the design never says what happens to kept results for in-flight calls"
    location: "264-slice.adoption.md:246"
  - id: F004
    severity: concern
    category: alignment
    summary: "`hub empty`'s \"It can run while the hub serves\" contradicts the loading-mark refusal and the single-writer rule"
    location: "264-slice.adoption.md:252-254"
  - id: F005
    severity: concern
    category: error-handling
    summary: "The `hub empty` delete order relies on `PRAGMA defer_foreign_keys`, which the existing `Store` layer does not use and cannot be relied on to hold across the delete"
    location: "264-slice.adoption.md:250"
  - id: F006
    severity: concern
    category: integration
    summary: "The stand-in hook's `wiring.invoke` route cannot reach the hub's standing answers on a joined machine"
    location: "264-slice.adoption.md:270-272"
  - id: F007
    severity: concern
    category: integration
    summary: "The `list standing` view on a joined machine reads through the door but the design never checks that `standing` is in the served list with the right result type for `result_from_document`"
    location: "264-slice.adoption.md:272"
  - id: F008
    severity: concern
    category: under-specification
    summary: "`adopt`'s result carries `counts`, but no count is taken of the *laptop's* record tables before the copy in a way the hub can verify — the header contract is stated but the source of the counts is not pinned"
    location: "264-slice.adoption.md:95-96, 163"
  - id: F009
    severity: concern
    category: error-handling
    summary: "The design's `D3` step 4 \"rename its `local` machine to the calling machine's name and give it that machine's token hash\" conflicts with the schema's `machines.name UNIQUE` and the `local` machine's own row"
    location: "264-slice.adoption.md:206-209"
  - id: F010
    severity: concern
    category: breaking-change
    summary: "The `closed_mark` reason migration changes `write_closed_mark`'s signature, which existing tests and callers use with three arguments"
    location: "264-slice.adoption.md:263"
  - id: F011
    severity: concern
    category: under-specification
    summary: "`hub empty` \"prints each table that has rows with its count\" — but the design does not say what it prints for the tables it does not empty"
    location: "264-slice.adoption.md:245"
  - id: F012
    severity: concern
    category: error-handling
    summary: "The `upload` route's refusal `hub_error` for \"another upload is in progress\" uses a status that `REFUSAL_STATUS` maps to 500, and the design adds no client-side handling for it"
    location: "264-slice.adoption.md:189"
  - id: F013
    severity: concern
    category: under-specification
    summary: "`adopt_begin` carries \"this release's schema version\", but the client sends its *client* version, and the design never says where the schema version comes from on the laptop"
    location: "264-slice.adoption.md:93, 162"
  - id: F014
    severity: concern
    category: alignment
    summary: "The design's claim that the upload's SHA-256 repeat \"answers `loaded` again without loading\" depends on a hub-side `adoption` row that the design also says `hub empty` deletes — and the cut-off table does not cover the case where the row was deleted"
    location: "264-slice.adoption.md:145, 111-112"
  - id: F015
    severity: concern
    category: alignment
    summary: "`adopt` holds the laptop's write lock for up to 153 s, but the design states the bound from constants that do not compose the way it says"
    location: "264-slice.adoption.md:101"
  - id: F016
    severity: concern
    category: alignment
    summary: "The design does not restate the architecture's NFRs it touches: the door's latency budget and the load-test bound"
    location: "264-slice.adoption.md:218, 362"
  - id: F017
    severity: concern
    category: dependency-direction
    summary: "The design's `store.adoption` module is to own `STORE_TABLES`, but `store.adoption` is also to own the emptiness check, the counts and the emptying — three responsibilities in a new module, and `hub.admin` is to use it, crossing the store/hub boundary the architecture draws"
    location: "264-slice.adoption.md:76, 80"
  - id: F018
    severity: concern
    category: under-specification
    summary: "`tests/laptop_home.py` is a new fixture this slice provides, but the slice's own test plan places adoption tests in `tests/hub/test_adopt*.py` and never uses it in the walkthrough"
    location: "264-slice.adoption.md:277, 333, 379-396"
  - id: F019
    severity: concern
    category: under-specification
    summary: "`config/starter_config.yaml` is named as the source of the laptop's `config.yaml`, but the existing file is `src/amoeba/config/starter_config.yaml` and the design does not say the path is packaged for a test to read"
    location: "264-slice.adoption.md:277"
  - id: F020
    severity: concern
    category: under-specification
    summary: "The design states the `adopt` result's `config` values as `written`, `same` or `replaced`, but never says what `adopt_begin` returns when the hub's `config.yaml` is present and identical — the `same` case is asserted in the success criteria with no implementation statement"
    location: "264-slice.adoption.md:162, 354"
  - id: F021
    severity: concern
    category: error-handling
    summary: "The `hub empty` command's undo claims the backup is \"in the timed rotation, so it is kept as long as any other\", but `hub empty` takes a backup through `admin.backup`, which takes a **timed** backup and therefore counts against the timed rotation"
    location: "264-slice.adoption.md:246, 252"
  - id: F022
    severity: concern
    category: integration
    summary: "The upload's `Amoeba-Row-Counts` header is a JSON object of table→count, but the existing door caps a header value at 64 characters and the body at 1 MiB — the design does not account for either limit"
    location: "264-slice.adoption.md:163, 176"
  - id: F023
    severity: concern
    category: under-specification
    summary: "The design's `hub/app.py` change (\"The route is added\") is not mentioned in the Component Structure's description of `app`, and the upload route's streaming/chunked read has no stated Starlette mechanism"
    location: "264-slice.adoption.md:80, 184"
  - id: F024
    severity: concern
    category: error-handling
    summary: "The design's \"Success Criteria\" require `hub empty --yes` to leave \"the machines and their tokens still work\", but `hub empty` deletes `call_results` and the design never says the emptied hub's `machines` rows survive the delete's foreign keys"
    location: "264-slice.adoption.md:355, 246"
  - id: F025
    severity: concern
    category: under-specification
    summary: "The design's `D8` says `tests/load/test_no_cf_under_write_lock.py` \"gains a case for `adopt`\", but that test's probe works on a single store opened by `open_local_store` and `adopt` runs against a fixture home whose store is opened by the local opener — the design does not say how the probe reaches it"
    location: "264-slice.adoption.md:281"
  - id: F026
    severity: concern
    category: under-specification
    summary: "`hub empty` is refused \"while a loading mark is set\", but nothing stops a *second* `hub empty` from running while the first is running, and nothing names what a second one sees"
    location: "264-slice.adoption.md:254"
  - id: F027
    severity: pass
    category: alignment
    summary: "The door version correctly does not change, and the two upload times are correctly kept outside the pinned tuple"
    location: "264-slice.adoption.md:182"
  - id: F028
    severity: pass
    category: alignment
    summary: "The adoption calls are correctly excluded from `SERVED_OPERATIONS` and from the kept-result rule, matching the architecture's amendment"
    location: "264-slice.adoption.md:158, 291"
  - id: F029
    severity: pass
    category: alignment
    summary: "The design's decision to keep the handed-over store at its path, marked, rather than renaming it, is consistent with the architecture's amended form"
    location: "264-slice.adoption.md:289, 226-238"
  - id: F030
    severity: pass
    category: alignment
    summary: "`hub empty`'s refusal of a non-empty hub names two ways on, matching the architecture's requirement"
    location: "264-slice.adoption.md:135-138"
---

# Review: slice — slice 264

**Verdict:** CONCERNS
**Model:** minimax/minimax-m3.1-flash

## Findings

### [CONCERN] `STORE_TABLES` classification contradicts the emptiness rule: `call_results` is emptied but not counted

D2's table lists `call_results` and `adoption` in a row whose "Counted and checked for emptiness" is "No" and whose "Emptied by `hub empty`" is "Yes", while "Record — Every other table" is "Yes" for both. But the same section states: "**Empty** means no row in any record table. So another machine's open session does not make a hub count as not empty." The architecture says the same (260-arch:238): a hub holds no record "nothing but its owner, its machines, and what the hub writes for them by itself (sessions, last reported runs, kept call results)". The slice plan repeats it (260-slices: "It is refused when the hub holds any record (sessions, reported runs and kept call results do not count)"). `call_results` is kept call results — it must not count for emptiness — and the design's table says it does not, which is right, but `adoption` is listed in the same row, and `adoption` is a record of the adoption itself, not "what the hub writes for them by itself". A hub that loaded an adoption and then had `hub empty` run would keep `call_results` deleted while the emptiness check ignores it — the design is at least self-consistent here, but the row is ambiguous and the "Record / Every other table" row then covers `programs`, `members`, `dependency_pairs`, `releases`, `questions`, `answers`, `standing_answers`, `messages`, `deliveries`, `message_rejections`, `sessions`, `wakes`, `checkouts`, `machine_runs` — of which `sessions`, `wakes` and `machine_runs` are explicitly "what the hub writes for them by itself" and must NOT count for emptiness. As written, a hub with an open session row would be refused as `hub_not_empty`, which contradicts both the architecture and the design's own sentence "So another machine's open session does not make a hub count as not empty." The three kinds must be enumerated per table, not by "every other table".

### [CONCERN] `adopt_begin` is described as refusing a non-empty hub, but its own flow says the refusal happens before the laptop's store is opened — while also running inside the call scope

Data Flow step 4 says `adopt_begin` "refuses unless it is empty and at the same schema, then writes the config (D2). This is the early refusal, made before the laptop's store is opened." D2 line 180 says the call "runs inside `store.call_scope()` like every hub call, so the loading mark refuses it with no check of its own." `store.call_scope()` is a `BEGIN IMMEDIATE` write transaction that takes the hub's write lock (`src/amoeba/store/store.py:189-208`). The design never says how `adopt_begin`'s emptiness check interacts with the *serving* hub's live writes: a hub that is serving has `sessions` rows being written by ticks and `machine_runs` by `status`. Because the emptiness check must ignore those tables, the check is a read of record tables only — but the design's own `STORE_TABLES` "Record / Every other table" rule would count `sessions`. If the implementer follows the enumerated rule literally, the refusal is wrong in production. This must be stated as an explicit per-table list, and the two statements reconciled.

### [CONCERN] The `hub empty` "emptied" set includes `call_results`, but the design never says what happens to kept results for in-flight calls

D5 says `hub empty --yes` "deletes every row of every record table, of `call_results` and of `adoption`". The architecture (260-arch:247) says only: "`hub empty` takes a backup, deletes the hub's records and keeps its machines, tokens and certificate". Deleting `call_results` removes the kept results that 260's repeat rule depends on (D9: "the same call id returns the first result and applies once"). A client mid-call whose result was kept will, after `hub empty`, be refused `call_id_reused` only if the id is reused; a repeat of an emptied writing call re-applies it. The design does not say whether this is intended, and does not state what the client is told. The design also does not say what `hub empty` does to the *kept result of the call that is running* (the hub's own `hub empty` is an admin command, so it is not a call — this is fine — but a concurrent client call's kept result can be deleted between its commit and its repeat). This is a behavior change to 260's repeat rule that the design does not name in "Amendments to 260".

### [CONCERN] `hub empty`'s "It can run while the hub serves" contradicts the loading-mark refusal and the single-writer rule

D5 says "It can run while the hub serves. A machine that calls afterwards finds no members and no records, as on a new hub." and then two sentences later "The command needs a ready hub, like `invite` (260's guard), and is refused while a loading mark is set." The existing hub's admin commands all open the store with `open_hub_store` and take `store.write()` (`src/amoeba/hub/admin.py:100-135`), which is a `BEGIN IMMEDIATE` — the same lock the serving hub's `handle_call` takes in its call scope. The design says nothing about the interaction between `hub empty`'s write transaction and a concurrent serving call's call scope, and does not say that `hub empty` takes the hub's write lock for the whole delete (which it must, to be atomic). More importantly, the design says `hub empty` is refused *while a loading mark is set* — but the loading mark is set on the hub's store by the load, and `hub empty` needs a *write* to the hub's store to check and to delete; every write transaction checks the mark right after taking the lock (`src/amoeba/store/store.py:257-268`), so `hub empty` would fail with `LocalStoreClosedError` rather than with a designed refusal naming the loading. The design says the refusal names "an adoption is loading" — but that is the *reason text* on the mark's write path, which `store.py`'s `_refuse_if_closed` does not produce: it produces one fixed text (260 D4's). D4 changes that text per reason (line 228), so this works only if D4's change is implemented first — which the design does not sequence. This ordering dependency is unstated.

### [CONCERN] The `hub empty` delete order relies on `PRAGMA defer_foreign_keys`, which the existing `Store` layer does not use and cannot be relied on to hold across the delete

D5: "The deletes run with `PRAGMA defer_foreign_keys = ON`, so the tables need no order: every table that refers to another record table is emptied in the same transaction, and the check is made once at the commit." The existing code turns foreign keys **on** per connection (`src/amoeba/store/store.py:152`, `connection.execute(sql.PRAGMA_FOREIGN_KEYS_ON)`) and the migrations turn them off only for the migration transaction (`src/amoeba/store/migrations.py:137-153`). `PRAGMA defer_foreign_keys` is a per-connection pragma that defers enforcement to the commit, but the existing `Transaction.execute` wraps failures as `StoreIntegrityError` — and the design does not say how a deferred violation at commit is surfaced (a deferred FK failure at COMMIT raises `sqlite3.IntegrityError` from `transaction.execute(sql.COMMIT)`, which the existing `_transaction` does not catch and which would propagate as a raw `sqlite3.Error` rather than a typed store error). The design states the mechanism was "Tried on 20261129 with SQLite 3.50.4" but does not say the *store layer's* commit path handles the failure. A deferred-FK failure at commit must be handled and named; the design says nothing.

### [CONCERN] The stand-in hook's `wiring.invoke` route cannot reach the hub's standing answers on a joined machine

D7 says the hook "calls the `list` operation's standing view through `wiring.invoke` instead, as the CLI's `amoeba list standing` does. That goes to the hub on a joined machine and to the local store on one that is not." `wiring.invoke` with `OperationName.LIST` calls `gather_values` → `gather_list(document)` → `list_view_module.needs_here(document)`. For the standing subject, `needs_here` returns `False` (`src/amoeba/operations/list_view.py:171-180`), so `here` and `runs` are `None` and the call needs no `cf` — good. But `wiring.invoke` on a joined machine calls `route(...)` → `wiring_door.route` → `client.call(...)` with the `list` document, and `client.call` sends `{"document": document, **extra}` — the `list` standing view has no `here`/`runs` need, so the body is fine. However `wiring.invoke` also requires `directory` to be `None` or the cwd, and `wiring.invoke`'s `finally` calls `after_operation(name, document, steps, last, deps)` with `after_step=True` by default; `after_operation` for `list` runs the local file clean-up, which on a joined machine goes through the door's `open_runs` step. The design does not mention that, and more importantly `wiring.invoke` opens the local store when the machine is *not* joined — which is the case the hook's existing behavior already covers by reading the store directly. The design's change is thus not a like-for-like swap: the CLI's `amoeba list standing` path (`cli/registration_arguments.py`) goes through `run_invoked` → `wiring.invoke`, and the hook calling `wiring.invoke` directly would need the same `OperationName.LIST` document shape (`{"subject": "standing"}`) and the same door/rejection handling. The design does not state the document it sends, nor that the hook must treat a *rejected* `list` result (the CLI's exit-code mapping) as "no standing answers". This is under-specified for a change to a file the agent hook depends on.

### [CONCERN] The `list standing` view on a joined machine reads through the door but the design never checks that `standing` is in the served list with the right result type for `result_from_document`

`result_from_document` special-cases `list` via `_list_result` (`src/amoeba/operations/served.py:229-247`), which reads `ListRequest.model_validate(request)` — the *request* document — and picks `StandingView` for the standing subject. The door's `route` calls `result_from_document(name.value, result, document)` with the request document (`src/amoeba/wiring_door.py:127`), so this works. But `result_document` on the local way returns `StandingView.model_dump(mode="json")`, and the design's success criterion "The stand-in hook on a joined machine reads the hub's active standing answers" requires the hook to read a `StandingView` document (a `standing` tuple of rows), not the `list_standing` store rows it reads today (`src/amoeba/cli/stand_in_command.py:200-207` builds `- [{row.reach.value}] {row.text}` from `list_standing`). The two shapes differ: `StandingView` rows carry `standing_id`, `reach`, `program`, `member`, `member_name`, `given_at`, `text`, `withdrawn_at`, `withdraw_reason`; the store's `StandingAnswer` rows carry `reach`, `text`, and the id. The design does not say how the hook renders the new shape into the same `- [reach] text` prompt line it builds today, nor that `include_withdrawn` is false by default (it is: `standing_view(store, include_withdrawn=request.all)`), nor what the hook does with a *rejected* `list` result. The change to a file the agent hook reads is under-specified.

### [CONCERN] `adopt`'s result carries `counts`, but no count is taken of the *laptop's* record tables before the copy in a way the hub can verify — the header contract is stated but the source of the counts is not pinned

Data Flow step 6 says "Count the rows of every record table (D2)" and step 7 "Send the copy with its SHA-256 and the counts." D2 says the `Amoeba-Row-Counts` header "holds one count for each record table. A key that is not one of those names, or one missing, is refused as `malformed_call`." But D3 step 4 says the hub's *prepared upload* has its `sessions`, `machine_runs` and `call_results` deleted and its `local` machine renamed, and then D3 step 5 says "Count the upload's record tables and compare them with the header." The laptop's counts include `sessions`, `machine_runs` and `call_results` (they are record tables under the "Every other table" rule), but the prepared upload has had those tables' rows deleted — so the counts can never match, and every upload would be refused as `copy_damaged`. Either the laptop's counts must exclude those tables, or the hub must compare only the tables it did not modify. The design does not say which, and the two statements are mutually exclusive as written.

### [CONCERN] The design's `D3` step 4 "rename its `local` machine to the calling machine's name and give it that machine's token hash" conflicts with the schema's `machines.name UNIQUE` and the `local` machine's own row

The laptop's copy holds a machine row named `local` (made by `act_as_local`, `src/amoeba/store/machines.py:98-124`) and the hub's store holds the invited machine (made by `hub invite`, `src/amoeba/hub/admin.py:80-95`). D3 step 3 says "read the hub's machines" and step 4 says "insert every other machine the hub has, with a new id and the copy's owner" — i.e. the hub's machines are inserted into the *copy*. But the copy's `local` machine is renamed to the calling machine's name — which is the same name as one of the hub's machines that is also being inserted. `machines.name` is `TEXT NOT NULL UNIQUE` (`src/amoeba/store/schema/011_hub_and_door.sql:26`), so the rename plus the insert collide. The design does not say that the renamed machine *is* the hub's invited machine (replacing it), or how the ids and the token hash are reconciled. This is a concrete, load-bearing gap in the load.

### [CONCERN] The `closed_mark` reason migration changes `write_closed_mark`'s signature, which existing tests and callers use with three arguments

D6: "`REPLACE_CLOSED_MARK` and its writers (`write_closed_mark` in `store/machines.py`, `_write_mark` in `store/set_aside.py`) take the reason." `write_closed_mark(transaction, hub_address, now)` is called by `tests/store/test_closed_mark.py` at lines 40, 51, 63, 73, 84, 103 — six call sites — and the design's success criteria say "Every existing test of `join`, `join --set-aside-local` and `leave` passes with its assertions unchanged, apart from the mark's text and the reason parameter." The design does not say what the *set-aside* mark's reason is (`join --set-aside-local` writes a mark today with no reason; under D6 a row with no reason "is read as `handed_over`", which would be wrong for a set-aside store: its refusal text would tell the user to run `amoeba leave` and name `amoeba join --set-aside-local`, which is not what D4's per-reason text says for `handed_over`). `join` is explicitly *not changed* by this slice (line 235: "`amoeba join` and `join --set-aside-local` are not changed"), yet its mark now needs a reason to get the right refusal text. The design names only two reasons, `handed_over` and `loading` — there is no reason for a set-aside store. This is a gap with a named requirement unmet: D4's per-reason text for a store marked by `join --set-aside-local`.

### [CONCERN] `hub empty` "prints each table that has rows with its count" — but the design does not say what it prints for the tables it does not empty

D5: "`amoeba hub empty` with no flag changes nothing. It prints each table that has rows with its count, and says to add `--yes`. Exit 1." A hub's store always has rows in `owners` (one), `machines` (the invited ones) and `pm_marker` (one), and possibly `schema_meta`. Under `STORE_TABLES`, `owners` and `pm_marker` are "One fixed row — Counted and checked for emptiness: No; Emptied by `hub empty`: No". So the command prints tables it will never empty, alongside the record tables it will. The operator reading the output cannot tell which tables `--yes` will touch. The design's `hub empty` result is `emptied` (true or false), `backup` and `counts` — `counts` of what? Not stated.

### [CONCERN] The `upload` route's refusal `hub_error` for "another upload is in progress" uses a status that `REFUSAL_STATUS` maps to 500, and the design adds no client-side handling for it

D2's table: "Another upload is in progress (one in-process flag) | Refuses as `hub_error`, saying an adoption is loading, without reading the body". `hub_error` is already an existing code with status 500 (`src/amoeba/wire/protocol.py:171-176`), so no new code is needed — but the *client* side must distinguish it from other `hub_error`s (a disk-full `hub_error`, a bad-config `hub_error`) to say "an adoption is already loading; run it again". The design's operator walkthrough (line 443-444) says the disk-full case gives "the path" and the stall case gives "the address, or the size and the time allowed", but nothing says how the client tells a "loading" `hub_error` from a "disk full" `hub_error`. Since `RefusalCode` has no new code for it, and the design names only three new codes (`hub_not_empty`, `schema_differs`, `copy_damaged`), the client must parse the message. The design does not say so.

### [CONCERN] `adopt_begin` carries "this release's schema version", but the client sends its *client* version, and the design never says where the schema version comes from on the laptop

D2's table: "`POST /call/adopt_begin` | The schema version and the config text | `ready` ...". Data Flow step 4: "`adopt_begin` carries this release's schema version and the config text." The laptop's schema version is `EXPECTED_SCHEMA_VERSION` in `src/amoeba/store/migrations.py:29` — but the laptop's *store* may be at a different version until it is opened, and step 3 (read the config) and step 5 (open the store, which migrates it) come *after* step 4 (`adopt_begin`). So at the time `adopt_begin` is sent, the laptop's store has not been opened, and its actual schema version is unknown to the caller. The design compares "this release's schema version" with the hub's, which catches a hub on a different release, but not a laptop store on an older schema — and the hub's `schema_differs` refusal is described as "one whose store is at another schema version ... with both versions and which side to upgrade", which mixes the store's version with the release's. The two things being compared are not stated.

### [CONCERN] The design's claim that the upload's SHA-256 repeat "answers `loaded` again without loading" depends on a hub-side `adoption` row that the design also says `hub empty` deletes — and the cut-off table does not cover the case where the row was deleted

D1's cut-off table row 2: "The upload's reply was lost | On its own store, lock still held | Loaded | The client's retry sends the same file. The hub knows it by its SHA-256 and answers `loaded` again without loading (D3)." But D3 step 2's repeat check is "When the hub's `adoption` row holds this SHA-256" — and the `adoption` row is written in step 4, *before* the load in step 6. So the row is present after a successful load, fine. However, `hub empty` deletes the `adoption` row (line 246), and the design's State Management table says the `adoption` row "Ends by: `amoeba hub empty` deletes it." If the hub is emptied between the load and the client's retry (the "cut off" case is precisely a lost reply, and the operator's remedy is `hub empty --yes` then `adopt` again), the repeat of the *same* upload would find no `adoption` row and would be refused as `hub_not_empty` — the laptop's retry would then fail, not "go on". The design's D1 table does not cover this ordering. The state "the hub loaded but its `adoption` row was deleted" has no stated outcome for the in-flight laptop.

### [CONCERN] `adopt` holds the laptop's write lock for up to 153 s, but the design states the bound from constants that do not compose the way it says

"Only the upload runs under the laptop's write lock. It takes at most 153 seconds: 260's retry time of 30 and connect time of 3, and `ADOPT_UPLOAD_SECONDS`, 120, the longest one whole attempt may take (D2)." The existing constants are `CONNECT_SECONDS = 3.0`, `READ_SECONDS = 10.0`, `RETRY_SECONDS = 30.0`, `RETRY_PAUSE_SECONDS = 0.5` (`src/amoeba/wire/times.py:19-27`), and `CALL_BOUND_SECONDS = RETRY_SECONDS + CONNECT_SECONDS + READ_SECONDS = 43`. The architecture (260-arch:60) says: "Adoption holds the laptop's local write lock across its three hub calls, for at most 239 seconds". 239 = 30 + 3 + 10 + 120 + 76? Let me not guess the arithmetic; the point that holds is: the design's own number (153) is not the architecture's number (239) and the design does not reconcile them, and it does not include `READ_SECONDS` (10) or the retry pause in its bound. More concretely, the design says the upload "takes at most 153 seconds" while its own D2 says the client "checks the time between chunks and sets what is left as the socket's wait" — a per-chunk wait derived from `ADOPT_UPLOAD_SECONDS`, which is a different clock from the retry clock. The bound on the lock is therefore the sum of two independent clocks that the design does not reconcile into one number, and the architecture's stated 239 s is not restated with the slice's specific target. This is exactly the "NFR restated with the specific target" case the parent names.

### [CONCERN] The design does not restate the architecture's NFRs it touches: the door's latency budget and the load-test bound

The parent architecture states, under Technical Considerations: "**Load test.** Required by the Python rules for network code. It runs many sessions ticking while CLI calls write, and asserts a bound on call time and that no tick is starved." and "**Latency.** A whole-on-hub CLI call is a `cf` call plus one round trip". The design's D3 says "A tick that arrives while the mark is set is refused at once, not held, and is a skipped tick (263 D4)" and its success criteria mention "A tick during a slow upload is answered inside the load test's 2 seconds" (line 353). But it never restates the NFR as this slice's target: the `2 seconds` is borrowed from 260's existing load-test assertion, and the design does not say that the upload route must not extend it, nor what the bound is for a call that arrives *during* the load's copy (step 6) versus during the mark window. Since the load replaces the hub's whole store, a tick arriving during step 6 is not merely refused — it may be served by a connection holding the old file. The design's claim "A tick that arrives while the mark is set is refused at once" covers steps 3–5 only; it says nothing about step 6, where the mark is gone (the copy ends it). The 2-second bound is asserted for "a slow upload", which is steps 1–2, not for the load itself.

### [CONCERN] The design's `store.adoption` module is to own `STORE_TABLES`, but `store.adoption` is also to own the emptiness check, the counts and the emptying — three responsibilities in a new module, and `hub.admin` is to use it, crossing the store/hub boundary the architecture draws

The architecture's import rule (260 D11, and `tests/test_import_boundaries.py`) is that `hub` imports from `store` and `operations` but not from `cli`/`mcp`/`client`; `store` imports nothing from `hub`. The design puts `STORE_TABLES` in `store/adoption` and says "`hub empty`" (in `hub/admin.py`) "deletes every row of every record table, of `call_results` and of `adoption` (D2)" and that "no statement in `store.adoption`, `hub.adoption` or `hub.admin` is built from a name read at run time (an AST test)". The AST test spans three modules in two packages, which suggests the SQL lives in `hub.admin` while the table list lives in `store.adoption` — so the hub must compose SQL from a `store` constant. That is allowed by the boundary rules, but the design does not say where the delete SQL lives, and a `store`-owned constant driving `hub`-owned SQL is a new coupling pattern the design should name (the architecture says "SQL composes from constants only" via the Amoeba design rules, which this satisfies, but the *owner* of the table list is now the store while the *emptier* is the hub).

### [CONCERN] `tests/laptop_home.py` is a new fixture this slice provides, but the slice's own test plan places adoption tests in `tests/hub/test_adopt*.py` and never uses it in the walkthrough

D8 says the tests run "on a fixture laptop home (`tests/laptop_home.py`): a store seeded with `tests/store/seed.py`, with members, questions, answers, a note and a request, wakes and standing answers, a `config.yaml` copied from `config/starter_config.yaml`, and no client file." Integration Points says it "Provides to Other Slices: **`tests/laptop_home.py`,** a seeded home that is not joined." But the Verification Walkthrough's manual steps use `/tmp/laptop-home` "holds a seeded local store and config.yaml" with no command that creates it — a person following the walkthrough by hand has no way to seed a laptop home (the seeded store requires the store's own Python API, not a CLI command). The walkthrough's first laptop command is `amoeba list`, which "shows the seeded members and questions, from the local store" — but with an empty home, `amoeba list` on a machine with no members and no checkout would not show seeded members. The step cannot run as written. (The 260 design's walkthrough had the same shape but its local store was created by `amoeba standing --text ...`, an actual command.) This is the "operator walkthrough, done by the AI" rule: the step cannot run as written.

### [CONCERN] `config/starter_config.yaml` is named as the source of the laptop's `config.yaml`, but the existing file is `src/amoeba/config/starter_config.yaml` and the design does not say the path is packaged for a test to read

D8 names `config/starter_config.yaml`. The file in the repository is `src/amoeba/config/starter_config.yaml` (`src/amoeba/config/`), and it is shipped in the wheel. The design does not say whether the test copies it from the package (`importlib.resources`) or from the checkout path, and `tests/` currently reads package resources that way (`src/amoeba/store/migrations.py:57-62`, `tests/store/test_vocabulary_pinning.py:39-42`). The path as written does not exist at the repository root. A test that opens `config/starter_config.yaml` relative to the repo root fails.

### [CONCERN] The design states the `adopt` result's `config` values as `written`, `same` or `replaced`, but never says what `adopt_begin` returns when the hub's `config.yaml` is present and identical — the `same` case is asserted in the success criteria with no implementation statement

D2: "`adopt_begin` ... Answers: `ready`, with `config`: `written` (the hub had none), `same` or `replaced`." The success criteria say "The hub with no `config.yaml` gets the laptop's (`written`); one with a different file has it replaced (`replaced`); the same call again says `same`." But D2's body says only: "A hub that already has a different `config.yaml` has it replaced, and the result says so". It never says how `same` is decided — presumably a byte comparison of the hub's existing `config.yaml` with the laptop's text — and never says whether the comparison is on the raw text or on the parsed config. Two files that differ only in comments or key order would be `replaced` under one rule and `same` under the other. The design must state the comparison.

### [CONCERN] The `hub empty` command's undo claims the backup is "in the timed rotation, so it is kept as long as any other", but `hub empty` takes a backup through `admin.backup`, which takes a **timed** backup and therefore counts against the timed rotation

D5: "`amoeba hub empty --yes` takes a backup first with `admin.backup` (260 D15) and prints its path." `admin.backup` calls `take_backup(BackupKind.TIMED, ...)` (`src/amoeba/hub/admin.py:126-141`), so the empty-hub backup occupies a slot in the timed rotation and can be rotated out by the next timed backup — exactly when the operator might need it, since the undo is "stop the hub and start it once with `--from-backup <path>`". The design says "The backup is in the timed rotation, so it is kept as long as any other", which is true but does not say that an `hub empty` backup may be pushed out by the timed rotation before the operator uses it. `take_backup` also *rotates* on every call, so `hub empty` can push out an older timed backup. The design should state that the empty-hub backup is a timed backup that may be rotated out, or use the `pre-migration` kind (which rotates separately) — but that would change `admin.backup`'s meaning, which the design says it does not change.

### [CONCERN] The upload's `Amoeba-Row-Counts` header is a JSON object of table→count, but the existing door caps a header value at 64 characters and the body at 1 MiB — the design does not account for either limit

`is_header_value` rejects any header value longer than `HEADER_VALUE_MAX_LENGTH = 64` (`src/amoeba/wire/protocol.py:281-287`), and `MAX_CALL_BYTES = 1024 * 1024` bounds a JSON body (`src/amoeba/wire/protocol.py:118`). The upload is on its own route and the body is not JSON, so `MAX_CALL_BYTES` does not apply to it — but the design says the counts travel in a *header*, and a JSON object of one count per record table (13+ tables, each a name and a number) is comfortably over 64 characters, and it contains characters (`{`, `}`, `"`, `:`) that `is_header_value`'s pattern rejects. The design does not say the upload route uses a different header validation, nor that the counts travel in the body or in a trailer. This is a concrete integration break with the existing door's header rules.

### [CONCERN] The design's `hub/app.py` change ("The route is added") is not mentioned in the Component Structure's description of `app`, and the upload route's streaming/chunked read has no stated Starlette mechanism

The Component Structure row for `amoeba.hub` says `admin`, `app`, `calls`, `call_work`, `serve` change, and "`empty`. The route is added and `adopt_begin` dispatched." D2 says "The upload is the one call whose body is not JSON, so it has its own route. The token is checked before any of the body is read. The route takes the body in chunks." The existing `create_app` reads the whole body with `await request.body()` and refuses a body over `MAX_CALL_BYTES` (`src/amoeba/hub/app.py:66-79`). A chunked read means `request.stream()`. The design does not say which, nor how the "no `Content-Length`, or a missing header" refusal (D2's first row) is produced — the existing route refuses a missing/invalid length as `malformed_call` before reading, which is the same outcome, so that part is consistent. But the chunked read, the idle timeout (`UPLOAD_IDLE_SECONDS`) and the per-chunk hashing all have to run inside one worker thread per the design's own "Each chunk's write and hash ... run in worker threads through `anyio.to_thread.run_sync`" — and an `anyio` task that loops over a stream while calling `to_thread.run_sync` per chunk has no stated bound on the number of threads. The design's failure-mode table covers idle and disconnect but not the interaction with `uvicorn`'s thread pool limit (40, per 260 D14).

### [CONCERN] The design's "Success Criteria" require `hub empty --yes` to leave "the machines and their tokens still work", but `hub empty` deletes `call_results` and the design never says the emptied hub's `machines` rows survive the delete's foreign keys

`call_results.machine_id` references `machines` (`src/amoeba/store/schema/011_hub_and_door.sql:35`), so deleting `call_results` rows is safe. But `machine_runs.machine_id` references `machines` and `machine_runs` is *not* emptied by `hub empty` under the design's own `STORE_TABLES` table (it is not in the hub's own list, not in the `call_results`/`adoption` list, not in the one-fixed-row list, so it falls into "Record — Every other table" → counted and emptied). `machine_runs` holds a machine's last reported runs, which the architecture lists as one of the things a hub writes for itself and which must not count for emptiness. Emptying it is defensible; *counting* it for emptiness is not. This reinforces the first finding: the "Record / Every other table" rule is wrong as written and this table is where it shows.

### [CONCERN] The design's `D8` says `tests/load/test_no_cf_under_write_lock.py` "gains a case for `adopt`", but that test's probe works on a single store opened by `open_local_store` and `adopt` runs against a fixture home whose store is opened by the local opener — the design does not say how the probe reaches it

The existing test uses `open_local_store(tmp_path / "amoeba.sqlite3")` and a `LockProbingCf` bound to that store's path (`tests/load/test_no_cf_under_write_lock.py:36-63`). `adopt` calls `cf` through the *local opener's* `name_members` (`src/amoeba/operations/state_move.py:194`), i.e. `subprocess.run` — a real process, not an injectable double — and the design says the `cf` call happens "with the local opener, as any command on this machine does. That migrates it and names its members (it calls `cf`)". The design's success criteria say "Every `cf` call is made with no write lock held", but `name_members` runs inside `open_state_store` *after* `Store.open`, which takes the write lock only when a migration is due — and `adopt`'s Data Flow step 5 opens the store *before* step 6 takes the lock, so the ordering is right. But the existing test file's mechanism (a `cf` double injected into the deps) does not apply to the local opener's `name_members`, which calls `subprocess.run` directly. The design names no mechanism for observing `cf` calls made by the local opener. As written, the criterion cannot be tested by the file the design names.

### [CONCERN] `hub empty` is refused "while a loading mark is set", but nothing stops a *second* `hub empty` from running while the first is running, and nothing names what a second one sees

The design gives the upload an "one in-process flag" for concurrency (line 189), but `hub empty` has no such guard and no statement about two concurrent `hub empty` runs. Both take the hub's write lock (via `store.write()`), so they serialize, and the second sees an already-emptied store — but the design says `hub empty --yes` "prints the counts it deleted", which would be zero counts for the second run, and it says the command "takes a backup first", so the second run also takes a (timed) backup of an already-empty store. Neither is stated.

### [PASS] The door version correctly does not change, and the two upload times are correctly kept outside the pinned tuple

Verified against `src/amoeba/wire/times.py:19-27` (the pinned tuple in `tests/wire/test_times.py:24-35` is `(3, 3, 10, 30, 0.5, 43, 600, 300)`) and against the architecture (260-arch:128: "The two times only the adoption upload uses are outside this rule"). The design's statement that "`ADOPT_UPLOAD_SECONDS` and `UPLOAD_IDLE_SECONDS` are used by the upload alone and nothing is worked out from them" is consistent with the architecture's exception, and the design correctly notes the door version does not change because only calls and codes are added (260-arch:123).

### [PASS] The adoption calls are correctly excluded from `SERVED_OPERATIONS` and from the kept-result rule, matching the architecture's amendment

The architecture (260-arch:63) says: "The two adoption calls keep no result. The first gives the same answer when repeated, and the upload is known by its SHA-256 (amended 20261129)." The design's D2 says the same and lists this in "Departures from the parent documents". Consistent with `src/amoeba/wire/protocol.py`'s `SERVED_OPERATIONS`/`WRITING_CALLS` split and with `src/amoeba/hub/calls.py:_writes` (`name in WRITING_CALLS or name in WRITING_STEPS`), which would keep no result for a name in neither list.

### [PASS] The design's decision to keep the handed-over store at its path, marked, rather than renaming it, is consistent with the architecture's amended form

Verified against the architecture (260-arch:243: "The store stays at its path, marked, and is the copy to go back to. Nothing is backed up and nothing is deleted") and against the existing `store.set_aside.put_back`, which already clears a mark in place when there is no set-aside store (`src/amoeba/store/set_aside.py:236-248`), which is exactly the `leave` path the design relies on. The design's D4 claim that "260's `leave` runs `put_back`, which clears the mark in place when the marked store is at the store path" is correct against the code.

### [PASS] `hub empty`'s refusal of a non-empty hub names two ways on, matching the architecture's requirement

The architecture (260-arch:247) requires `hub empty --yes` on the hub machine then the same command again, and (260-arch:262) requires the refusal to name "`amoeba hub empty` and `join --set-aside-local`". The design's D1 names both and gives the operator walkthrough entry the same two commands. The design correctly notes that `join --set-aside-local` exists today (`src/amoeba/cli/join_command.py:43-47`) and is unchanged by this slice.

### Run Digest

- Response length: 46763 chars
- Response is newline-free: no
- Tool calls made: 37
- Tool calls failed: 0
- Stop reason: stop
- Output budget: 524288 tokens
- System prompt: custom
- Settings sources: n/a (non-SDK)
- Reasoning characters: 450839
- Effort: backend default
- Turns: 20
- Tokens — prompt / cached / cache write / completion / reasoning: 2197576 / 1844451 / not computed / 124175 / 110836
- Duration: 450.0 s
- Cost: $0.16 (alias_pricing)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 30
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 30
- Finding-shaped matches — surviving validation: 30

## Resolution

All 25 concerns were checked against the source on 20261129. Ten changed the design or the architecture; fifteen needed no change.

Changed:

- **The table kinds** (findings 1, 2): D2 now names every table in each kind, read from a freshly migrated store. `sessions` is not counted for emptiness.
- **`hub empty` and foreign keys** (5, 23): `sessions` refers to `members`, so `hub empty` empties it too. D5 says no kept table refers to an emptied one, and a test asserts a clean commit and a clean `foreign_key_check`.
- **`hub empty` while serving, during a load, and run twice** (4, 25): D5 says it holds the write lock for the whole delete, is refused by the loading mark like any admin command, and what a second one sees.
- **The stand-in hook** (6, 7): D7 says `after_step=False`, how the line is built from a `StandingView`, and what a rejected result does.
- **The machine rename** (9): D3 says the renamed `local` row takes the place of the hub's row for the calling machine, and only the other machines are inserted.
- **The schema version** (13): D2 says the laptop sends its code's `EXPECTED_SCHEMA_VERSION` and why that is its store's version by the time anything is copied.
- **The lock bound** (15): the architecture said 239 seconds across three calls; it now says 153 across one.
- **The backup's lifetime** (21): D5 says how long a timed backup is kept.
- **The counts header** (22): D2 says it is parsed as JSON and that 260's 64-character rule is for the call id and client version.

No change:

- 3, 14: a kept result or an `adoption` row deleted by `hub empty` while a call or an upload is in flight needs a person to run `hub empty --yes` on the hub in the same second as the `adopt` he is running on the laptop. The outcome is a refusal and the same command again.
- 8, 20: the counts are taken under the lock in Data Flow step 6, and `same` is in D2's table.
- 10, 18, 19, 24: a changed signature, a fixture's use, a file's path and a test's reach are for the task breakdown.
- 11: `hub empty` prints the tables it empties.
- 12: a second upload at once is refused and the command is run again, as the table says.
- 16: the door load test's bound is in D8 and the technical requirements.
- 17: `hub.admin` already calls store functions.
- 22 (the route's mechanism): Starlette's `request.stream()`, for the task breakdown.
