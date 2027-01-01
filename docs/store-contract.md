---
docType: reference
layer: project
project: amoeba
audience: [human, ai]
description: The Amoeba store contract: the home, every table and column of the schema with its vocabulary and the operation that writes it, and the migration rule.
dateCreated: 20261109
dateUpdated: 20261228
status: complete
---

# Store contract

Amoeba keeps one SQLite file, `amoeba.sqlite3`, in its home. This document is the
reference for what is in it. `tests/test_contract_docs.py` fails if a table or column
of the schema is missing here.

## The homes

- **Config home:** `$AMOEBA_HOME` when set, otherwise `~/.config/amoeba/`. It holds
  `config.yaml` (see `config-contract.md`), which a person edits, and nothing else.
- **State home:** `$AMOEBA_HOME` when set, otherwise `~/.local/state/amoeba/`. It holds
  everything Amoeba writes: `amoeba.sqlite3` (with its `-wal` and `-shm` files),
  `answering/` (one scratch directory per answering run), and `logs/` with `answering/`,
  `resume/<run_id>/`, `calls/<UTC date>.jsonl` and, from slice 226, `mcp/`. With
  `AMOEBA_HOME` set both homes are that one directory.
- `amoeba.sqlite3.legacy-<UTC stamp>` in the state home is an old store that the move of
  an earlier release set aside because it differed; nothing reads it, and deleting it is
  its exit.
- `replay/` in the state home is there only on a machine where `python -m replay` was run
  from a checkout, with mode 0700, since it holds private text: `entries/<id>.json` (one
  past hand-off with what was known then; `build` deletes it after 365 days),
  `labels/<id>.json` (the right answer to it; ends with its entry or by `clear --labels`),
  `sample.json`, `runs/<run id>/` (one measured judge; ends by `clear --run` or with the
  labels), `work/` (empty between commands) and `lock`. `clear --yes` deletes it all, and
  `prune` never touches it.
- `XDG_CONFIG_HOME` and `XDG_STATE_HOME` are not consulted: the pause hook and an
  interactive shell may differ in them, and one command must find one store. A set but
  empty or relative `AMOEBA_HOME` is an error (`AmoebaHomeError`), never a fall back to
  the default.
- Only `config/home.py` reads the variable. The CLI (and the MCP layer, slice 226)
  build a `StateLayout` once and pass the paths down; operations take an open store and
  a config. The store is opened only by the local opener,
  `operations.local_store.open_state_store(layout)`, and by the hub's opener,
  `hub.store_open.open_hub_store(layout)`.
- Tests set `AMOEBA_HOME` to a fresh temporary directory for every test.
- **A development build has its own homes.** An editable install (what `uv sync` makes
  in the checkout) defaults to `~/.config/amoeba-dev/` and `~/.local/state/amoeba-dev/`,
  so unreleased code and its migrations never touch the installed amoeba's store. Set
  the development home up once with `uv run amoeba init` in the checkout. `AMOEBA_HOME`
  still names both homes when set. Two things that run from the checkout reach the
  installed homes. `scripts/update_live.py`, at release, installs a released build before
  it migrates anything. `python -m replay` reads the logs and the client file there and
  writes under `replay/`; it removes the old day files it has used, and it asks the
  installed program for all that is in the store.

## Concurrency

Writers are short-lived processes. The store opens in WAL mode with foreign keys on
and a 5-second busy timeout. `Store.write()` takes the write lock when the transaction
begins, so a read-then-write cannot fail halfway; `Store.read()` is one consistent
read. A writer that waits past the timeout gets `StoreBusyError`. There is no lock
file, pid file or read-only mode, and a missing store is created.

**Every time is the store's own clock (slice 262).** Every timestamp in the store is
taken by the process that owns the store: on a laptop the command that opened it, on a
hub the hub, never a joined machine. A step a joined machine sends carries no date or
time field; the hub stamps the rows it writes, and judges every age, claim and expiry,
with its own clock. A client's clock only names its own log files and times its own
waits.

## Migrations

- Numbered files in `src/amoeba/store/schema/` (`001_baseline.sql`, `002_pause_handling.sql`,
  `003_question_lifecycle.sql`, `004_answer_via.sql`, `005_member_rules_from.sql`, `006_messages.sql`, `007_sessions.sql`, `008_waiting_on_request.sql`, `009_wakes.sql`, `010_standing_answers.sql`, `011_hub_and_door.sql`, `012_members_by_name.sql`, `013_local_work.sql`, `014_sessions_across_machines.sql`, `015_adoption.sql`, `016_join_by_code.sql`, `017_memberships.sql`, `018_said_records.sql`, `019_view_sign_ins.sql`, `020_session_reports.sql`, `021_report_conversation.sql`, `022_page_answers_and_reports.sql`, `023_activity_indexes.sql`, `024_machine_rules.sql`, `025_user_messages.sql`, `026_answers_without_outcome.sql`, `027_cases.sql`, `028_look_ups.sql`, `029_case_orders.sql`, `030_case_answers.sql`, `031_mandates.sql`), shipped in the wheel. `EXPECTED_SCHEMA_VERSION` equals the highest number (31).
- Opening applies the missing files in order inside one write transaction and stamps
  `schema_meta.version`. A store stamped higher than the code expects is refused
  (`StoreSchemaError`) and left untouched.
- **No edits to `001`, `002`, `003` or `004`**, or any applied migration. A store may already
  exist. `ALTER TABLE ... ADD COLUMN` stays the default: an added column is nullable or `NOT NULL` with a constant
  default, may carry a `CHECK`, and may `REFERENCES` only with a null default.
- **The one exception is `003`.** A new question state means widening
  `questions.state`'s `CHECK` list, which SQLite cannot change in place, and a
  `closed_at` column beside an unchanged `state` would split one state across two
  columns that every reader has to combine. So `003` rebuilds `questions` once (create
  `questions_new`, copy, drop, rename). The runner turns foreign keys off around a
  migration, runs `PRAGMA foreign_key_check` before commit (any row raises
  `StoreCorruptError` and rolls back) and turns them back on. A later migration that
  needs another rebuild needs the same justification in its slice design.
- **`008` is the second rebuild, with that justification (slice 242, D2).** The
  `waiting_on_request` state widens the same `CHECK` list, and a held flag beside an
  unchanged `state` would split one state across two columns. `008` rebuilds
  `questions` by the same procedure, copying every row and key, so `answers` keeps its
  references; no index exists on `questions`, so none is recreated.
- **`013` is the third and fourth rebuild, with that justification (slice 262, D14).**
  `machine_removed` widens `questions.closed_reason`'s and `wakes.outcome`'s `CHECK` lists, which
  SQLite cannot change in place. `013` rebuilds `questions` and `wakes` by the same procedure,
  carrying every column, index and trigger, and creates the two machine triggers last because a
  trigger fires on `INSERT ... SELECT`.
- **`022` is the fifth rebuild, with that justification (slice 383, D5).** The page's door
  widens `answers.via`'s `CHECK` list, and a second column for one value would split one
  fact in two. `022` rebuilds `answers` by the same procedure, its owner trigger last. It
  also carries the table's `sqlite_sequence` value over, so an answer's number is never
  given twice, even after `amoeba hub empty`.
- **`023` only adds indexes and changes no row (slice 384, D2).** `activity` reads each
  table by one of them and names it (`INDEXED BY`), so a missing index makes that read
  fail. A later migration that rebuilds one of these tables must make its indexes again,
  the partial ones with the same condition word for word.
- **`024` adds the table `machine_rules` and the column `machines.rules_claim_id`, and
  changes no row (slice 385, D3, D5).** The table starts empty and the column null: each
  machine's next report fills them.
- **`025` is the sixth and seventh rebuild, with that justification (slice 386, D2, D4,
  D5).** A message of the user's is a third kind with states of its own, no sender and no
  subject, and words typed on the page have no session, machine or directory. SQLite cannot
  widen a `CHECK` or drop a `NOT NULL` in place. `025` rebuilds `messages` and
  `said_records` by the same procedure, carrying every column, index and trigger, the owner
  triggers last, and `said_records`' `sqlite_sequence` value, so a record's number is never
  given twice. Every existing record gets the source `session` and every new column is null.
  It also adds `deliveries.session_id`.
- **`027` adds the table `cases` and the column `pm_marker.last_seen_decision`, and
  changes no row (slice 320).** The table starts empty and the marker at 0.
- **`028` adds the column `cases.look_ups`, and changes no row (slice 322).** A case from
  before it has no look-ups.
- **`029` is the eighth rebuild, with that justification (slice 323, D4, D7).** A case is
  the user's for three reasons more, `no_grant`, `unclear` and `check_failed`, which widens
  `cases.reason`'s `CHECK` list, and a second column for some of the reasons would split
  one fact in two. `029` rebuilds `cases` by the same procedure, carrying every column,
  index and trigger, the owner trigger last, and the table's `sqlite_sequence` value, so a
  case's number is never given twice. It adds the columns `orders` and `check_model` and
  the index `cases_ordering`. A case from before it has no orders and no model of a check.
- **`030` is the ninth and tenth rebuild, with that justification (slice 324, D3, D4,
  D7).** A case can also end by an answer or a dismissal, whose words did not always come
  from a record of the user's, and a notice is a fourth kind of message, with no sender
  and no state. SQLite cannot widen a `CHECK` in place, and a second column for some of
  the endings, or a second table for some of the messages, would split one fact in two.
  `030` rebuilds `cases` and `messages` by the same procedure, carrying every column,
  index and trigger, the owner triggers last, and the `sqlite_sequence` value of `cases`.
  It adds five columns to `cases` and two to `messages`, null (or 0) in every row it finds, and
  the indexes `cases_of_conversation` and `messages_notices`.
- **`031` is the eleventh rebuild, with that justification (slice 325, D7).** A mandate that
  is held opens a case that no agent's turn did, for one of two new reasons, and a case can
  close because what it asked about is over. SQLite cannot widen a `CHECK` in place, and a
  second column for some of the entry points, reasons or endings would split one fact in
  two. `031` rebuilds `cases` by the same procedure, carrying every column, index and
  trigger, the owner trigger last, and the table's `sqlite_sequence` value. It adds the
  column `mandate_id`, null in every row it finds, the index `cases_holding`, and the tables
  `mandates` and `mandate_steps`, which start empty.
- Times are UTC ISO-8601 text. A member's id is an opaque key, never parsed (a member made before slice 261 keeps the Context Forge project id it was registered under; a later one gets `uuid4().hex`). Every closed
  vocabulary is a `StrEnum` (`store/vocabulary.py`, `store/answer_values.py`, `store/case_values.py`, `store/mandate_values.py`), and a test
  pins each `CHECK` list to its enum.

## Tables

### `schema_meta`

| Column | Meaning |
|---|---|
| `id` | Always 1. |
| `version` | The schema version stamped by migrations. |

### `programs` (written by `set_up`, slice 222)

| Column | Meaning |
|---|---|
| `program_id` | Key; the program's name. |
| `concept_member` | Project id of the member holding the concept document; null when none. |
| `concept_path` | Repo-relative path of the concept document in that member; null when none. |
| `registered_at`, `updated_at` | UTC times; `updated_at` moves only when a stored value changes. |

`concept_member` and `concept_path` are both null or both set (a `CHECK`).
`concept_member` must be a member of this program; that is checked in code, because
a foreign key would be circular.

### `members` (`set_up`)

| Column | Meaning |
|---|---|
| `project_id` | Key; the member's id, an opaque text key that is never parsed (slice 261, D1). A member that existed before migration `012` keeps the Context Forge project id it was registered under; a later one gets `uuid4().hex`. Which programs it is in is in `memberships`. |
| `rules_paths` | JSON array of repo-relative rules paths (a `*` allowed in the last segment). |
| `authorize_allow` | JSON array of config item keys taken off this member's not-authorized list. |
| `authorize_deny` | JSON array of config item keys put on it. |
| `registered_at`, `updated_at` | As above. |
| `removed_at` | Migration `003`. UTC time `set_up` removed the member; null for an active one. The row stays, because the member's questions and answers reference it and are the record. |
| `rules_from` | Migration `005`. `named` or `config_default` (`RulesFrom`, a `CHECK`), `NOT NULL`, default `named`. `named` means the member's own `rules_paths` entries (an empty list is a valid named choice: no rules); `config_default` means the config's `default_rules_paths`, read at answering time, and the stored `rules_paths` is unused (written as `[]`). Existing members stay `named`. |
| `wake_command` | Migration `009`, slice 244. Retired by slice 261: the command lives on the member's checkouts (`checkouts.wake_command`). The naming step copies a command to the member's checkout and sets this column to null, and nothing writes it afterwards. Kept as a column because the migration cannot move it (a checkout needs a machine, and the local opener makes that). |
| `name` | Migration `012`, slice 261. Text with `COLLATE NOCASE`, matching `[A-Za-z0-9][A-Za-z0-9._-]*`, at most 64 characters. Null only on a row from before the migration, until the naming step runs (`operations.naming`, or `name_by_id` on a hub store); a `BEFORE INSERT` trigger refuses a new member with no name, so only old rows can be unnamed. A partial unique index over active members (`removed_at IS NULL`) makes a name unique among them, in any case; a removed member keeps its name for display and does not hold it against anyone. |
| `origin` | Migration `012`. Text, nullable: the reduced remote (`host[:port]/path`, lower case, no scheme, user or password, no trailing slash or `.git`) that says which repo this is, so checkouts on other machines attach to one member. Null when the repo has none. A partial unique index over active members keeps two from sharing one; any number may have none. |

### `memberships` (migration `017`, slice 267)

One row per member and program: a member can be in any number of programs. Whether a
membership is active is the member's `removed_at`, so the table has no state of its own.
A removed member keeps its rows: they say which programs it was in, `decisions` and
`list --all` still show them, and `add` brings the member back into them.

| Column | Meaning |
|---|---|
| `member_id` | Key (with `program_id`); references `members`. |
| `program_id` | The program; references `programs`. A unique index on `(program_id, member_id)` backs the pair foreign keys and the "who is in this program" read. |
| `added_at` | UTC time the member joined the program. Migration `017` set it to the member's `registered_at`. |
| `owner_id` | The owner; references `owners`; a `BEFORE INSERT` trigger (`memberships_owner_required`) aborts when it is null, as on the other record tables. |

A row is written by `add` and by a bulk `set_up` request and deleted by `rm` taking the
member out of one program, or by `add --program` bringing a removed member back into
another. Removing the whole member deletes none.

### `dependency_pairs` (`set_up`; read by slice 227)

| Column | Meaning |
|---|---|
| `program_id` | Key (with the two ends): the program the pair is in. Two members that share two programs can hold the pair in each. |
| `provider_id`, `consumer_id` | Key (with `program_id`). Each, with `program_id`, references `memberships (program_id, member_id)`, so a pair cannot cross programs and a membership a pair names cannot be deleted. `CHECK (provider_id <> consumer_id)`. |
| `consumed` | `from_source` or `from_release` (`ConsumedMode`): which of the provider's reports the consumer sees. |
| `registered_at`, `updated_at` | As above. |

### `releases` (written by slice 227)

| Column | Meaning |
|---|---|
| `seq` | Key; autoincrement, so a withdrawn commit that is reported again gets a higher `seq`. |
| `member_id` | The reporting member. `UNIQUE (member_id, commit_sha)`: one row per commit a member reported. |
| `commit_sha` | The reported commit: the full hash, lower-case (40 or 64 hex characters). |
| `version` | The release tag; null until the report has one. |
| `changed`, `touched` | What the report says changed (text) and what that touched (`touched` is a JSON array of strings, in the order given, without duplicates). |
| `reported_at` | When the report was made, or last corrected. |
| `versioned_at` | When the report got its version, or was last corrected while holding one; null while `version` is null. |

Written only by `report_release`, one `BEGIN IMMEDIATE` transaction per call; `changes`
only reads. A report is identified by its member and commit:

- A new commit inserts a row (`reported_at` now; `versioned_at` now when a version is
  given). A repeat of the commit is `unchanged` whatever its wording: the stored text
  is kept.
- A version that is new, or given to a row with none, sets `version` and `versioned_at`
  and replaces `changed` and `touched`; `reported_at` and `seq` do not move, so a
  `from_source` reader does not see the commit twice.
- A correction replaces `changed` and `touched` (and `version`, if given) and moves
  `reported_at` to now, and `versioned_at` to now when the row has a version, so readers
  whose starting time predates it see it again.
- Withdrawal deletes the row; it is the explicit cancel for a registered member's report.
- No read record is kept: `changes` takes its starting time from the caller, so
  there is no per-reader position to clean up.
- A removed member's rows stay as the record (228 D8) and no cleanup runs. The table is
  bounded by what agents report: one small row per commit a member reported, written by
  an explicit call, never by a loop.

Both reads filter by `member_id` first, which the index behind
`UNIQUE (member_id, commit_sha)` serves, and then by time within one member's rows, which
is one small row per reported commit. Migration `023` adds `(reported_at)` and
`(versioned_at)`: `activity` reads every member's releases by them, and a later rebuild
of the table must make them again.

What a consumer sees follows its pair's `consumed`: `from_source` reads `reported_at`,
`from_release` reads `versioned_at` and only rows with a `version`.

### `questions` (written by slice 223)

| Column | Meaning |
|---|---|
| `run_id`, `paused_at` | Key (together). `paused_at` is Squadron's value verbatim. |
| `member_id` | The member whose run paused. |
| `question` | The question text. |
| `checkout` | The checkout the run paused in. |
| `state` | `claimed`, `answered`, `waiting_on_pm`, `closed` or `waiting_on_request` (`QuestionState`; `closed` from migration `003`, `waiting_on_request` from `008`). A `CHECK` requires `request_id` on a `waiting_on_request` row. |
| `answering_run_id` | The answering run, null before one starts. |
| `waiting_reason` | Why the PM must answer, a `DeclineReason`; unconstrained in SQL, checked in code. Written with the `waiting_on_pm` insert or move; a PM answer does not clear it. |
| `claimed_at`, `updated_at` | UTC times. A held row keeps the hold time in `claimed_at` while it waits; its claim (slice 242) resets both to the claim time, so the dead-claim rules age the claim from then. |
| `slice_label` | Migration `002`. The slice label (`<index> <name>`, or `none`) the passages were gathered for; reused on precedent passages. Written with the claim insert by `handle_pause`; null when the question waited before context was gathered. |
| `source_commit` | Migration `002`. The commit the passages were read at. Written with the claim insert. |
| `passages` | Migration `002`. JSON array of passage references (`id`, `source`, `question_id`, `date`). Written with the claim insert; rewritten by `replace_claim` for a dead claim. |
| `waiting_detail` | Migration `002`. Bounded detail for `waiting_reason`. Written with `waiting_reason`. |
| `evidence` | Migration `002`. JSON object: `proposed_answer`, `cited`, `verdict`, `reason`, as far as the answering run got. Written when the claim settles, to `answered` or `waiting_on_pm`. |

| `closed_reason` | Migration `003`. Null, or `dismissed`, `run_moved_on`, `run_gone` or `machine_removed` (`ClosedReason`, a `CHECK`; `machine_removed` from migration `013`, written by `hub rm`). Written with the move to `closed` by `dismiss`, `handle_pause` and `status`; kept as history if `answer` later reopens the question. |
| `closed_detail` | Migration `003`. The dismissal reason, or the run's state when the sweep closed it. Written with `closed_reason`. |
| `closed_at` | Migration `003`. UTC time the question was closed. Written with `closed_reason`. |
| `request_id` | Migration `008`. The request a held question waits on; null for any other question. Written by `handle_pause` with the held insert and never changed, so the row keeps it through every later state. No foreign key to `messages`, because 240's sweep prunes terminal requests by age. |
| `start_attempted_at` | Migration `008`. UTC time `claim_work` last started `handle_pause` for a held row or a stale claim; null before the first start. Written by `claim_work` as a compare-and-set on the state and the value it read, so two concurrent callers never both start one row; it leaves `updated_at` alone, because `updated_at` is the close compare-and-set's guard. It also adds one to `start_count`. |
| `machine_id` | Migration `013`. The machine the run paused on, references `machines`. Bound from the store's acting machine at insert and never changed; set to null by `hub rm`, which closes the row. A `BEFORE INSERT` trigger (`questions_machine_required`) refuses a null. The local opener gives a row from before `013` the machine `local`. Index `(machine_id, state)`. |
| `start_count` | Migration `013`. How many automatic starts `claim_work` has handed out for the row; at the cap the row moves to `waiting_on_pm` with the reason `starts_exhausted`. Never reset. |

Migration `023` adds two indexes `activity` reads by, which a later rebuild of the table
must make again: `(claimed_at, run_id, paused_at)`, and `(closed_at, run_id, paused_at)`
for the rows whose `state` is `closed`.

### `answers` (written by slice 223; counted by slice 224)

Append-only, so an automatic answer and a later PM answer are both kept.

| Column | Meaning |
|---|---|
| `seq` | Key; autoincrement. What the `decisions` marker counts. |
| `run_id`, `paused_at` | The question answered. |
| `answered_by` | `answerer` or `pm` (`AnsweredBy`). |
| `answer` | The answer text. |
| `recorded_at` | UTC time. |
| `resume_outcome` | Null, or `resumed`, `refused` or `not_delivered` (`ResumeOutcome`). Written by the shared resume; `resumed` and `not_delivered` are never overwritten, `refused` may be. |
| `cited` | Migration `002`. JSON array of the passage ids an automatic answer cites; null for a PM answer. Written with the `answerer` row. |
| `resume_detail` | Migration `002`. Refusal or not-delivered detail. Written with `resume_outcome`. |
| `resume_log` | Migration `002`. Path of the resume's stdout log. Written with `resume_outcome`. The file may have been pruned (see below); the path stays as history and a missing file is not an error. |
| `resume_at` | Migration `002`. UTC time the resume outcome was recorded. Written with `resume_outcome`. |
| `retracted_at` | Migration `003`. UTC time a PM answer was retracted; null otherwise. Written once by `retract`. The answer stays delivered and stays in `decisions`. |
| `retract_reason` | Migration `003`. Why it was retracted. Written with `retracted_at`. |
| `resume_started_at` | Migration `003`. UTC time just before a resume was spawned, retries included, so the sweep never marks an answer `not_delivered` under a resume in flight. Written by the shared resume. |
| `resume_claim_id` | Migration `013`. The id of the attempt that holds the resume claim; null when free. Set with `resume_started_at` by the one claim statement; cleared by `record_resume` only when it is the caller's. |
| `resume_start_count` | Migration `013`. How many resumes `claim_work` has handed out for the answer; at the cap the outcome is recorded `refused`. |
| `via` | Migration `004`; `022` adds `page`. `cli`, `mcp` or `page` (`Door`, a `CHECK`): the door that carried a PM answer. `page` is a signed-in browser: only the hub's page handler sets it, and a machine that sends it is refused. Null for an answer from before `004` and for the answerer's automatic answers, which no door carries; read as "no door", never a guessed one. Written with the `pm` row by `answer`. |

Migration `023` adds two indexes `activity` reads by, which a later rebuild of the table
must make again: `(recorded_at)`, and `(run_id, paused_at)`, by which it asks whether
Amoeba answered a question.

### `messages` (migration `006`, slice 240)

One row per request, note, message of the user's or notice. 240 wrote only requests; `note` rows and `to_program` were
in the table already (SQLite cannot widen a `CHECK` in place), so 243 has no migration.
Notes are written by `send` and, for a release report, by `report_release`. A message of
the user's (`user`, migration `025`, slice 386) is typed on Amoeba's page to one session;
no command and no tool writes one. A notice (`notice`, migration `030`, slice 324) is from
Amoeba to one session, about a case of its conversation; only Amoeba writes one.

| Column | Meaning |
|---|---|
| `message_id` | Key; the id the sender chose (1 to 64 characters, `[A-Za-z0-9][A-Za-z0-9._-]*`). A message of the user's has `user:` and its `said` number, which no sender can choose: an id holds no colon. A notice has `case:`, its case's number, `:` and its event, so a case has one notice of each event. |
| `kind` | `request`, `note`, `user` or `notice` (`MessageKind`, a `CHECK`). |
| `from_member` | The sender's project id; references `members`. Null for a message of the user's and a notice. |
| `to_member` | The addressee's project id; references `members`. Set for a request, a direct note, and a message of the user's and a notice (their session's member); null for a program note. |
| `to_program` | References `programs`; set for a program note, null otherwise. |
| `parent_id` | The request this one serves, as given; not a foreign key, because a terminal parent can be pruned while a child is open. |
| `depth` | At least 1: the parent's depth plus one, or 1 for a root; always 1 for a note, a message of the user's and a notice. Stored at send so pruning never changes it. |
| `subject`, `body` | The sender's text. A message of the user's has his text in `body` and no `subject`. A notice has the words of the answer in `body`, or an empty text, and no `subject`. |
| `state` | `open`, `accepted`, `done`, `declined`, `cancelled` or `expired` (`RequestState`); for a message of the user's `open`, `answered`, `cancelled`, `expired` or `undelivered` (`UserMessageState`); one `CHECK` holds both. Null for a note and a notice. Read through `effective_state`, which shows an `open` request past `expires_at` as `expired` before the sweep records it. |
| `result`, `result_commit`, `result_version` | The `done` reply's text, commit and version. For a message of the user's `result` is the agent's answer, and the other two are null. |
| `reason` | The decline text, or the cancel reason (`member_removed` when a member's removal cancelled it; `sent again as user:<n>` when the user sent his message to another session). |
| `accepted_at` | UTC time of the accept. |
| `created_at`, `state_changed_at` | UTC times; `state_changed_at` moves with every state change (an expiry records the sweep's own time); a note's and a notice's equals `created_at`. |
| `expires_at` | `created_at` plus `request_open_ttl_hours`, fixed at send, so a config change never moves it; null for a note and a notice. |
| `wake_wanted_at` | Migration `013`. UTC time `send` wanted a wake for this open request, on the store's own clock; null when it did not. A mark gets one wake. |
| `said_id` | Migration `018`. The number of the record of the user's words the message was sent with (`send --said`); null when it named none. Not a foreign key: a message outlives the record. |
| `said_entry_uuid` | Migration `018`. That record's entry id, kept beside the number: a view shows a record only when both match. Null with `said_id`. For a message of the user's it is the key the page made for that press of Send, unique among his messages, so a second press sends nothing twice. |
| `to_session` | Migration `025`. The session a message of the user's or a notice was sent to; null for the other kinds. Not a foreign key: the message outlives the session. |
| `to_machine` | Migration `025`. The name of that session's machine, as text; not a reference. Null for the other kinds. |
| `question` | Migration `025`. The line of the session the user answered, as he saw it; null when he answered none, and for a request and a note. For a notice, and for a message that answers a case, it is the case's question. |
| `case_id` | Migration `030`. The case a notice is about, or the one a message of the user's answers; null otherwise, and always for a request and a note. Not a foreign key: cases and messages are pruned at their own ages. |
| `notice_event` | Migration `030`. `aged` (the case closed with no answer) or `answered` (an answer from a terminal or over MCP) (`NoticeEvent`, a `CHECK`); set exactly for a notice. |

Table `CHECK`s: a request has `to_member`, a state and `expires_at` and no `to_program`;
a note has exactly one of `to_member` and `to_program`, and no state or `expires_at`.
Both have a sender and a subject, none of the three columns of `025`, and are never
`answered` or `undelivered`. A message of the user's has a member, a session, a machine, an
`expires_at`, a `said` number with its entry id and a state, and no sender, subject,
program or parent. A notice has a member, a session, a machine, a question, a case and an
event, and no sender, subject, program, parent, state, `expires_at` or `said` columns. The
other kinds have no `notice_event`, and a request or a note has no `case_id`.
A note's id is the sender's, or `release:` and a random hex string for a release note
(a sender's id cannot hold a colon, so it cannot start with `release:`).
`depth` is at least 1. Indexes: `(to_member, state)`, `(from_member, state)`,
`(parent_id)` and `(state, expires_at)`. Migration `023` adds two that `activity` reads
by, which a later rebuild of the table must make again: `(created_at, message_id)`, and
`(state_changed_at, message_id)` for the rows that have ended. Migration `025` makes all
six again, the last one for `answered`, `cancelled`, `declined`, `done`, `expired` and
`undelivered`, listed in that order as the queries list them. It adds two that hold only the
user's messages: `(to_session, created_at)`, and a unique one on `(said_entry_uuid)`. Migration
`030` makes all eight again and adds one that holds only the notices:
`(to_session, created_at)`.

### `deliveries` (migration `006`)

| Column | Meaning |
|---|---|
| `seq` | Key; autoincrement, so `sqlite_sequence` holds the highest number ever assigned even after rows are pruned. `inbox` returns it as `as_of_seq`. |
| `member_id` | The member the delivery is for; references `members`. |
| `message_id` | The request it concerns; references `messages`. |
| `event` | `sent`, `accepted`, `declined`, `done`, `cancelled` or `expired` (`DeliveryEvent`, a `CHECK`). |
| `created_at` | UTC time. |
| `session_id` | Migration `025`. The one session the delivery is for, when it concerns a message of the user's or a notice; null for a delivery to every session of the member. A read for a session takes the member's deliveries that name none or name it; a read for no session takes those that name none. |

Indexes: `(member_id, seq)`, and `(message_id)` for the prune's delete of a request's
deliveries and the foreign-key check.

### `message_rejections` (migration `006`)

A `send`, `reply` or `cancel` rejected once its caller was known leaves one row, so a
call that cannot be applied does not vanish. `status` shows a member's rows under it.

| Column | Meaning |
|---|---|
| `id` | Key. |
| `member_id` | The caller; references `members`. |
| `operation` | `send`, `reply` or `cancel` (an `OperationName` value; no `CHECK`). |
| `to_ref` | The recipient as given; `send` only. |
| `message_id`, `parent_id` | The request id and parent as given; null when the document gave none. |
| `code` | A `RejectCode` value; no `CHECK`, so a new code is not a migration. |
| `detail` | The reason text. |
| `created_at` | UTC time. |

Index: `(created_at)`.

### `said_records` (migration `018`, slice 271)

What a user typed in a session, or answered in a question dialog, or typed on Amoeba's page
to a session (slice 386) or as the answer to a case (slice 324). A row is written once, by
the `said_record` step or by the page's `write_to_session` and `answer`, and never changed.
A row of the page's names no conversation. It is found through what it was written for:
`cases.closed_said` of a case closed as `answered` by the page, or `messages.said_id` of a
message with no `case_id` to the session that is in the conversation now. It ends when `expires_at` passes: `said_record`
and `said` delete expired rows first, and a hub deletes them at every call it serves. Every
read treats a row whose `expires_at` is not after the read's time as not there.

| Column | Meaning |
|---|---|
| `id` | The record's number. Key; `AUTOINCREMENT`, so a number is never given twice within one store, and `sqlite_sequence` holds the highest ever given. |
| `source` | Migration `025`. `session` or `page` (`SaidSource`, a `CHECK`). A second `CHECK` requires `session_id`, `machine` and `directory` for `session`, and that they and `project_id` are null for `page`: the page is in no conversation, project or directory. |
| `session_id` | The session the words were given in; null for the page. `UNIQUE (session_id, entry_uuid)`: the same entry recorded again writes nothing. |
| `entry_uuid` | The transcript entry's `uuid`; for the page, the key of that press of Send, or for an answer to a case one that the hub made. |
| `machine` | The name of the machine that wrote it, as text; not a reference. Null for the page. |
| `project_id` | The Context Forge project id of the directory, as text; not a reference. Null for a directory in no project, and for the page. |
| `directory` | The session's working directory. Null for the page. |
| `text` | The user's words, at most 4,000 characters, the start kept. |
| `text_cut` | 1 when `text` was cut. |
| `question` | The agent's text before the words, at most 2,000 characters, the end kept; null when there was none. |
| `question_cut` | 1 when `question` was cut. |
| `written_at` | UTC time written, by the clock of whoever runs the step. |
| `expires_at` | `written_at` plus `said_keep_days`, fixed at the write. |
| `owner_id` | The owner; references `owners`; a `BEFORE INSERT` trigger (`said_records_owner_required`) aborts when it is null, as on the other record tables. |

Indexes: `(expires_at)` and `(machine, project_id, id)`. Migration `023` adds
`(written_at)`, by which `activity` reads; a later rebuild of the table must make it
again, as `025` does.

### `cases` (migrations `027` to `031`, slices 320 and 322 to 325)

One row for each end of a turn that handed something to the user: what was asked, what
Amoeba's judge was shown, what it decided or why it left it, and how the case ended. The
steps `case_open`, `case_settle` and `case_decline` write it, `said_record` closes it, and
the sweep ends what no step did ("Cases and who writes them"). A mandate that is held, or
that ended by age, opens one of its own.

| Column | Meaning |
|---|---|
| `case_id` | The case's number. Key; `AUTOINCREMENT`, so a number is never given twice. |
| `entry_point` | Where the question came from (`CaseEntryPoint`, a `CHECK`): `turn_end`, or `mandate` for a case that Amoeba opened about a mandate (slice 325). |
| `member_id` | The member of the directory, as text; not a reference. Null for a directory in no member's checkout. |
| `machine` | The name of the machine that opened it, as text; not a reference. |
| `mandate_id` | Migration `031`. The mandate a case is about, set exactly for the entry point `mandate`; not a foreign key, since cases and mandates are deleted at their own ages. |
| `directory` | The session's working directory. |
| `conversation_id` | The client's id of the conversation, which `said_records.session_id` holds too. |
| `asked` | The line that hands something over, at most 200 characters. |
| `message`, `message_cut` | The agent's closing message, at most 12,000 characters, the start kept; 1 when it was cut. |
| `requests` | JSON list of what the judge was shown of the user's last messages: `entry_uuid`, `text`, `cut`. |
| `seen_entries` | JSON list of the entries of the user's that the transcript already held: none of them closes the case. |
| `state` | `judging`, `settled`, `for_pm` or `closed` (`CaseState`, a `CHECK`). |
| `reason` | Why it is the user's (`CaseReason`, a `CHECK`, widened by `029`): `left_to_pm`, `declined`, `model_failed`, `no_reply`, `turn_limit`, `other_hook`, `member_unknown`, `decisions_stopped`, `no_grant` (the decision orders a guarded action that nothing allows), `unclear` (the check could not tell what it orders), `check_failed`, `mandate_held` (carrying on stopped) or `mandate_ended` (nobody answered in time). The last two go exactly with the entry point `mandate`. A second `CHECK` requires one for `for_pm` and `closed`, and none for `judging` and `settled`. |
| `detail` | What failed, the agent's message when it declined, which order has no grant and why (`no_grant`), or what the check could not tell (`unclear`); null when there is nothing to say. |
| `state_changed_at` | When it came to its state. |
| `opened_at` | When it was opened, by the clock of whoever runs the step, as every time here. |
| `judge_by` | A judgement not back by then is `for_pm`. Required for `judging`; null for a case that was never judged. |
| `judged_at` | When the judge's verdict was stored; null when none was. |
| `closes_at` | When a case that waits for the user closes unanswered. |
| `expires_at` | `opened_at` plus `case_keep_days`, fixed at the opening. A case settled on a record of the user's words is kept at least until that record expires, so that a use never ends before the record. |
| `decision` | The judge's text, for either verdict; null when it gave none. With `no_grant`, `unclear` and `check_failed` it is what Amoeba recommends. |
| `based_on` | JSON list of what the decision rests on: `kind` (`BasisKind`, `mandate` among them from slice 325), `number` (null for a `rule` and a `judgment`, which are no records), `given_at`, `text`, `question` for recorded words, and `path` for a `rule`. An entry from before slice 323 has no `path`, which reads as null. |
| `look_ups` | Migration `028`. JSON list of what the judge looked up, at most 20, in the order it asked: `number`, `name`, `arguments`, `known`, `fact`, `answer` (its first 2,000 characters), `cut` and `seconds`. Kept with every verdict, and when the judgement failed. `[]` when it looked nothing up. Read by a statement of its own for one case (`look_ups_of`), never by a list. |
| `orders` | Migration `029`. JSON list of the guarded actions the decision orders, at most 20: `action`, `on` (what it acts on), `amount_usd` and `limit_usd` (only for a spend), `grant` (what allows it: `kind`, `number` or `path` and `commit`, and `words`; or null) and `missing` (why nothing allows it, in words; or null). `[]` when it orders none, or was not checked. Read by statements of their own (`orders_of` for one case, `uses_in` for the uses of a session's words), never by a list. |
| `check_model` | Migration `029`. The model that checks the decision; null for a case that was never to be judged, or is from before it. |
| `decision_no` | The decision's number, given once when the case is settled and unique; the marker is one of these. Null for a case never settled. |
| `model`, `cost_usd`, `seconds` | The judge's model, and what its reply said it cost and took; null when not known. |
| `needs` | Migration `030`. What the judge says that a question it left to the user needs of them (`CaseNeeds`, a `CHECK`): `decision`, `release` (only a yes to a release that is ready), `by_hand` (something only they can do) or `nothing` (the message asks nothing that waits on them). Null with any other verdict, and for a case from before it. |
| `question`, `recommendation` | Migration `030`. The question in one sentence, and what Amoeba would do; each null when the judge gave none, and always null with no `needs`. |
| `closed_reason` | `he_wrote`, `aged`, `answered`, `dismissed` or `moved_on` (what it asked about is over, with no word of theirs) (`CaseClosedReason`, a `CHECK`, widened by `030` and `031`); set exactly when `closed`. |
| `closed_said` | The record of the user's words that closed it: with `he_wrote`, and with `answered` exactly when it came from the page. |
| `closed_words` | The user's own words when there is a `closed_said`; else the text that came through the door in `closed_via`. Always set with `answered`, the reason if any with `dismissed`, never with `aged` and `moved_on`. |
| `closed_via` | Migration `030`. The door it came through (`Door`, a `CHECK`): `page`, `cli` or `mcp`, always with `answered` and `dismissed`; `page` with a `he_wrote` by a message from the page; else null. |
| `took_recommendation` | Migration `030`. 1 when the user took the recommendation with one press on the page, else 0. |
| `owner_id` | The owner; references `owners`; required by a trigger, as on the other record tables. |

Indexes: `(opened_at, case_id)`; `(state_changed_at, case_id)` where `closed`;
`(decision_no)`, unique, and `(judged_at)`, both where `decision_no` is not null;
`(conversation_id)` and `(closes_at)` where `for_pm`; `(judge_by)` where `judging`;
`(expires_at)`; `(conversation_id)` where `settled` with orders (migration `029`);
`(conversation_id, case_id)` (migration `030`); and `(mandate_id)`, unique, where the reason is
`mandate_held` and the case is `for_pm` (migration `031`). A later rebuild of the table must make them again with the same conditions.

### `mandates` (migration `031`, slice 325)

One row for each time the user told a session to carry on with an initiative. The steps
`mandate_give` and `mandate_next`, `carry_stop`, `answer`, the page's `give_mandate`, the
removal of a member and the sweep write it ("Mandates and who writes them").

| Column | Meaning |
|---|---|
| `mandate_id` | The mandate's number. Key; `AUTOINCREMENT`, so a number is never given twice: the run ids of its steps hold it. |
| `member_id` | The member whose plan it is; references `members`. |
| `initiative` | The initiative's number. |
| `directory` | The member's checkout on `machine`, where the plan is read and the runs are started. |
| `machine` | The name of the machine the session is on, as text; not a reference. |
| `conversation_id` | Claude Code's conversation, which carries it and which a resumed window keeps. |
| `work_order` | `slices` (each end to end) or `phases` (all designs, all tasks, all builds) (`WorkOrder`, a `CHECK`). |
| `through_phase` | The last phase, `design`, `tasks` or `build` (`StepPhase`, a `CHECK`). |
| `last_slice` | The last slice; null for the whole plan. |
| `stops` | JSON list of the places to stop before: `slice`, `phase` and `passed_at`, null until the user lifts the hold there. |
| `conditions` | JSON list of the user's words on anything else to stop at. |
| `said_ids`, `first_said` | JSON list of the records it was given with, and the lowest of them that gave no mandate before. `first_said` is unique: one record gives one mandate. A record that gave one can be named again only beside newer words that change it, while it goes on. |
| `words` | The records' text, copied in, since a record can expire first. |
| `given_via` | The door it was given through (`Door`, a `CHECK`). |
| `given_at` | When. |
| `state` | `standing`, `held` or `ended` (`MandateState`, a `CHECK`). |
| `hold_reason` | Why it is held (`HoldReason`, a `CHECK`): `stop`, `he_wrote`, `open_decisions`, `review_failed`, `run_paused`, `not_moved`, `not_started`, `not_in_plan`, `unnumbered`, `unreadable` or `session_ended`. Set exactly when `held`. |
| `hold_detail` | What the hold is about, in words; may hold the start of an agent's message or a pause's reason. For a `stop` it is the step the mandate stopped before, as `324:design`, which says which stops a lift passes. Only when `held`. |
| `hold_run` | The run a hold is about, or null. It stays when the user lifts the hold, and through a later hold that is about no run, so that the same pause does not hold the mandate again. |
| `hold_also` | JSON list of the other stuck runs that the user was asked about: those the question about `hold_run` named, and those of the holds before it. The user's answer was given with them before them, so none of them holds the mandate again either, until it was seen in another state itself; that `hold_run` went on, was claimed again or became another run changes nothing for them. When a hold about a run ends by itself and the user said nothing to its question, the list is emptied, so a run that is still stuck holds the mandate and is asked about. A run that is in neither column holds it. |
| `end_reason` | How it ended (`MandateEnd`, a `CHECK`): `finished`, `withdrawn`, `replaced`, `aged` or `member_removed`. Set exactly when `ended`. |
| `ended_via` | The door it was stopped through; set exactly for `withdrawn`. |
| `state_changed_at` | When it came to its state. |
| `closes_at` | When it ends by age: `case_open_days` after the last change, or later while an open case keeps it waiting. |
| `last_entry`, `last_page_said` | The last of the user's words that was read: the transcript's entry, and the number up to which their records from the page were read (for a new mandate, its newest record). Null when there is none. |
| `lost_at` | Since when nothing was seen of the session that carries it; null while a live one does. A report of the machine that has the run of the claimed step as running moves it to that report's time, so `session_ended` comes `session_silent_seconds` after the last sign. |
| `steps_left` | How many steps were left at the last look; null before the first one of a mandate given on the page. The plan itself is never read from here. |
| `owner_id` | The owner; references `owners`; required by a trigger. |

Indexes: `(member_id, initiative)` and `(conversation_id)`, both unique, and `(closes_at)`, all
where it has not ended; `(first_said)`, unique; and `(state_changed_at)` where `ended`.

### `mandate_steps` (migration `031`, slice 325)

One row for each attempt at a phase of a slice that was claimed for a mandate.

| Column | Meaning |
|---|---|
| `step_id` | Key; `AUTOINCREMENT`. The order of a mandate's steps. |
| `mandate_id` | The mandate; references `mandates`. |
| `slice`, `phase`, `attempt` | What the step is, and which try at it, from 1. Unique with the mandate. |
| `run_id` | The Squadron run it is worked in; the same for an attempt that resumes a run. |
| `state` | `claimed`, `done` (the plan shows it), `failed` (its run ended, or the user said to try again, and the plan does not) or `left` (its mandate ended first) (`StepState`, a `CHECK`). A mandate has at most one `claimed` step (a partial unique index). |
| `given` | 1 or 2: how often its command was given. |
| `claimed_at`, `ended_at` | When it was claimed, and when it ended; the latter null exactly while `claimed`. |
| `owner_id` | The owner; references `owners`; required by a trigger. |

Index: `(mandate_id, step_id)`.

### `sessions` (migration `007`, slice 241)

One row per serving `amoeba-mcp` whose working directory resolved to a member. Written
by that server's heartbeat; see "Sessions" below for the stale rule, the prune and push
confirmation.

| Column | Meaning |
|---|---|
| `session_id` | Key; a random hex id the server makes once at start. |
| `member_id` | The member it serves; references `members`. |
| `client` | The client's `clientInfo.name` when it matches `[A-Za-z0-9._ -]{1,64}`, otherwise `unrecognized`. Shown by `status`, so never free text. |
| `directory` | The server process's working directory. |
| `started_at` | UTC time the server started; kept when a pruned row is re-created. |
| `heartbeat_at` | UTC time of the last beat. |
| `push_confirmed_at` | UTC time the session's agent first answered a channel event with an `inbox` call; null until then. |
| `client_version` | Migration `014`. The package version of the program serving the session. Null only in a row from before the migration; a `BEFORE INSERT` trigger (`sessions_versions_required`) aborts an insert with a null here or in `door_version`. |
| `door_version` | Migration `014`. The door version of that program, an integer. A row with none is never live, and the next prune deletes it. |
| `client_process` | Migration `020`. The process id, on the session's machine, of the client that started the server, set by every tick; it ties a hook of that client to the session. Null when the server could not find it. |

Every time in `sessions` is the store's own clock: the hub's when the call came through the door, never the client's.

Indexes: `(member_id)` and `(heartbeat_at)`. No `CHECK` list.

### `session_reports` (migration `020`, slice 381)

What a session said it was doing. A row is written once, by the `session_report` step,
and never changed: a session's state is its newest row, the one with the highest
`report_id`. A state is shown only while the session has a live row in `sessions`; the
report rows stay as history until the sweep prunes them. See "Session reports and who
writes them" below.

| Column | Meaning |
|---|---|
| `report_id` | Key; `AUTOINCREMENT`. The newest report has the highest. |
| `session_id` | The session that reported. Not a reference: the rows outlive the session. |
| `member_id` | The session's member when the row was written, as text; not a reference. |
| `machine` | The name of the session's machine, as text; not a reference. |
| `state` | `SessionState` (a `CHECK`): `working`, `waiting`, `idle`. That a session is silent is worked out when it is read, never stored. |
| `line` | One line of at most 200 characters about it; null when the report had none. Text an agent wrote: shown, never acted on. |
| `source` | `ReportSource` (a `CHECK`): `agent` (the `report_state` tool) or `hook` (a hook of the client). |
| `reported_at` | UTC time written, by the clock of whoever runs the step. |
| `hook_order` | The machine's monotonic clock, in nanoseconds, when the hook started; null from the agent. Compared only with other rows of the same session, to drop a hook report that arrives late. |
| `conversation_id` | Migration `021`. Claude Code's id of the conversation the hook ran in, the one `said_records.session_id` holds; it ties the user's recorded words to the session. Null in the agent's reports, when the hook's input named no usable id, and in every row from before the migration. |
| `owner_id` | The owner; references `owners`; a `BEFORE INSERT` trigger (`session_reports_owner_required`) aborts when it is null, as on the other tables. |

Indexes: `(session_id, report_id)` and `(reported_at)`. `activity` reads by the second,
and by `(conversation_id, report_id)`, which migration `023` adds to find the session of
recorded words. A later rebuild of the table must make both again.

### `wakes` (migration `009`, slice 244)

One row per wake of a member's `wake_command`, kept after the wake ends. The claim in
`send` writes the row (`claim_wake`); the `amoeba wake-run` wrapper writes `command_pid`
and the end fields, and `wake_after_send` writes them for a start failure it sees
itself. See "Wakes and who writes them" below for the live rule, the limit and the
retention.

| Column | Meaning |
|---|---|
| `wake_id` | Key; `uuid4().hex`, so a restored store never collides with an existing log file. |
| `member_id` | The member woken; references `members`. |
| `directory` | The checkout the command runs in (Context Forge's `projectPath`); null only for a `start_failed` row Context Forge gave no path for. |
| `command` | The member's `wake_command` as claimed, so a later edit changes nothing running. |
| `started_at` | UTC time of the claim. |
| `deadline_at` | `started_at` plus `wake_timeout_seconds`, fixed at the claim. |
| `log_stem` | The log files' path without the `.stdout.log` and `.stderr.log` suffix; null when nothing was started. |
| `command_pid` | The command's pid, also its process group id; written by the wrapper right after the command starts, null until then. It is a compare-and-set: only the first run of a wake records one, and a second `wake-run` of the same id stops its own command. Shown by `status` for an overdue row; Amoeba never signals it. |
| `ended_at` | UTC time the wake was recorded as ended; null while it has not. |
| `outcome` | `WakeOutcome` (a `CHECK`): `exited` (the command ran and exited), `timed_out` (it ran past `deadline_at` and its group was stopped), `start_failed` (it could not be started), `wrapper_failed` (the wrapper hit an unexpected error after the start), `machine_removed` (migration `013`: `hub rm` ended a row of the removed machine). Null until `ended_at` is set. |
| `exit_code` | The command's exit code; set only for `exited`. |
| `machine_id` | Migration `013`. The machine the wake was claimed for, references `machines`; bound from the acting machine by `claim_wake`. Null after `hub rm`, which also clears `log_stem`. A `BEFORE INSERT` trigger (`wakes_machine_required`) refuses a null. Index `(machine_id)`. |
| `detail` | Why, for a failure, never the wake command's text: from the wrapper an exception class and its OS message (`wake_detail`, the one place it makes one); for a start failure `wake_after_send` sees, the launch error's or missing-script error's own text, which names a path. |

`ended_at` and `outcome` are both null or both set, and `exit_code` is set only for
`exited` (table `CHECK`s). Indexes: `(member_id, started_at)` and `(started_at)`, which
the prune searches. Migration `023` adds `(started_at, wake_id)`, by which `activity`
reads; a later rebuild of the table must make it again.

### `standing_answers` (migration `010`, slice 230)

One row per ruling the PM gave ahead of time, in the PM's own words, with the members it
reaches. A row is active until it is withdrawn, and withdrawn is terminal. Rows are
never deleted. See "Standing answers and who writes them" below.

| Column | Meaning |
|---|---|
| `id` | Key; `AUTOINCREMENT`, so an id is never reused. A delivered answer cites the row as `standing:<id>`. |
| `text` | The PM's words, situation and ruling in one field, so the agent never rewrites what the PM said. Never edited: a changed ruling is a withdraw and a new row. Not blank (a `CHECK`). |
| `reach` | `StandingReach` (a `CHECK`): `all` (every member), `program` (every member with a membership in `program_id`), `member` (the one member `member_id`). |
| `program_id` | The program reached; set only for reach `program`; references `programs`. |
| `member_id` | The member reached, by project id; set only for reach `member`; references `members`. |
| `given_at` | UTC time the ruling was given; the date of its passage, so a newer ruling wins under the prompts' "later date wins" rule. |
| `withdrawn_at` | UTC time it was withdrawn; null while active. |
| `withdraw_reason` | Why: the text given to `withdraw`, or `member_removed` when `rm` withdrew it. Null while active. |

The reach `CHECK`s tie `program_id` and `member_id` to the reach, and `withdrawn_at` and
`withdraw_reason` are both null or both set. The table grows only with the PM's rulings.
Its one index is `(given_at)`, from migration `023`: `activity` reads by it, and a later
rebuild of the table must make it again.

### `owners` (migration `011`, slice 260)

The owner of every record. The migration inserts exactly one row, named `pm`; nothing
else writes this table, and `the_owner` fails unless it holds exactly one row.

| Column | Meaning |
|---|---|
| `owner_id` | Key; `AUTOINCREMENT`. |
| `name` | Unique. `pm` for the one row. |
| `created_at` | UTC time the row was made (the migration's time). |

### `machines` (migration `011`)

One row per machine that acts on the store: `local` for a store opened on a laptop, and
one per machine invited with `amoeba hub invite` on a hub. The migration makes none.

| Column | Meaning |
|---|---|
| `machine_id` | Key; `AUTOINCREMENT`, so a later rename touches one row. |
| `name` | Unique; `[a-z0-9][a-z0-9._-]*`, at most 64 characters. |
| `owner_id` | The owner; not null; references `owners`. |
| `token_hash` | SHA-256 of the machine's token, hex; unique; null for a machine with no token (`local`), and for an invited machine whose code is not yet used (`amoeba hub invite` nulls it; the join exchange sets it). The token itself is never stored. |
| `created_at` | UTC time the machine was made. |
| `last_called_at` | UTC time of its last call to the hub; null until one. |
| `client_version` | The package version its last call reported; null until one. A session's tick or exit call does not set it (slice 263). |
| `door_version` | Migration `014`. The door version its last call reported, an integer; null until one or when the header did not parse. Set with `client_version`. |
| `invite_key` | Migration `016`. BLOB, nullable: the 32-byte key of the waiting join code; null when none waits. Set by `invite`; cleared by the exchange that uses the code, by the wrong try that is the fifth, by a try made after the end time, and by the next call of any machine after the end time (the call's scope clears every ended code). |
| `invite_expires_at` | Migration `016`. Text, nullable: when the waiting code ends, on the hub's clock. Set and cleared with `invite_key`; `hub list` also reads one at or before now as no code, and writes nothing. |
| `invite_wrong_tries` | Migration `016`. Integer, not null, default 0: wrong proofs since the `invite`; the fifth clears the code. Set to 0 by `invite` and by the exchange that uses or ends the code. |
| `report_claim_id` | Migration `022`. The claim of the process that is reading this machine's Squadron runs, given by `claim_work`. The step `machine_report` stores a report only under this id. Cleared when a report is stored, by that step or by `status`. |
| `report_claimed_at` | Migration `022`. When the claim was given, UTC, on the hub's clock. The next report is due when `machine_report_seconds` have passed since this, and since `machine_runs.reported_at` or `machine_rules.reported_at` (slice 385), so a claim whose process died runs out by itself. |
| `report_problem` | Migration `022`. Why this machine's last report gave no runs (`sq` failed or is missing); the runs of the last good report stay. Cleared by the next good report. |
| `rules_claim_id` | Migration `024`. The claim this machine's rules may be stored under: the same id as `report_claim_id`, set in the same statement. The step `machine_rules` stores a report only under this id. Only storing the rules clears it, so runs stored meanwhile do not turn the rules away; the next claim replaces it. |

### `machine_runs` (migration `014`, slice 263)

One row per machine: the `runs` document that machine last sent, with `status` or in its own report (`machine_report`, slice 383), so other machines can show its runs. The hub replaces it, with the hub's own time, in the call's transaction. A machine's removal deletes it (`remove_machine`).

| Column | Meaning |
|---|---|
| `machine_id` | Key; references `machines`. |
| `owner_id` | The owner; references `owners`; a `BEFORE INSERT` trigger (`machine_runs_owner_required`) aborts when it is null, as on the other record tables. |
| `reported_at` | UTC time of the store's own clock when the document was stored. |
| `document` | The `runs` document, JSON text; read back through the same model that validated it, and a document that no longer validates is reported, not repaired. |

### `machine_rules` (migration `024`, slice 385)

One row per machine: the rules files Amoeba reads in that machine's checkouts, as the machine last reported them (the step `machine_rules`). It holds paths, sizes and dates, and never a file's text. The hub replaces it, with the hub's own time, in the call's transaction. A machine's removal deletes it (`remove_machine`), and so does `amoeba hub empty`, because it describes checkouts.

| Column | Meaning |
|---|---|
| `machine_id` | Key; references `machines`. |
| `owner_id` | The owner; references `owners`; a `BEFORE INSERT` trigger (`machine_rules_owner_required`) aborts when it is null, as on the other record tables. |
| `reported_at` | UTC time of the store's own clock when the document was stored. |
| `document` | The rules document, JSON text of at most 512 KiB. Each checkout in it is named by its id, which is never used twice, so one that was removed since is simply not shown. Read back through the same model that validated it; a document that no longer validates is reported, not repaired. |

### `call_results` (migration `011`)

The kept result of a writing call, so a call repeated with the same id applies once.
Written in the same transaction as the operation, and deleted by the next call once
older than `CALL_RESULT_LIFETIME_SECONDS`, or with its machine by `hub rm`.

| Column | Meaning |
|---|---|
| `machine_id` | The calling machine; references `machines`. Part of the key. |
| `call_id` | The client's call id. Part of the key, so another machine's same id is a different row. |
| `operation` | The served operation's name. |
| `request_hash` | SHA-256 of the request body, hex; a repeat with another body is refused as `call_id_reused`. |
| `reply` | The reply body, as sent. |
| `recorded_at` | UTC time kept; the index `(recorded_at)` serves the expiry delete. |

### `closed_mark` (migration `011`)

At most one row (a `CHECK` on `mark_key`), empty in a store in use. When a row is
there, every write transaction rolls back and raises `LocalStoreClosedError` naming the
hub. Written by `join --set-aside-local` and `adopt` (reason `handed_over`) and by a hub's load of an adoption (reason `loading`), cleared by `leave`, and by the load or the hub's start.

| Column | Meaning |
|---|---|
| `mark_key` | Always 1. |
| `hub_address` | With reason `handed_over`, the hub's `host:port` the store went to. With reason `loading`, the path of the hub's own store being loaded into: the hub's process knows its store path there, not an address, and nothing reads the column for that reason. |
| `closed_at` | UTC time the mark was written. |
| `reason` | Migration `015`. `handed_over` (the store went to a hub; `leave` puts the machine back) or `loading` (a hub is loading an adoption into this store; run the command again). The migration sets a mark written before it to `handed_over`, so it is never null in a migrated store; a null is refused as store damage. |

### `adoption` (migration `015`, slice 264)

At most one row (a `CHECK` on `adoption_key`). Empty in a local store; only a hub's load of an adopted store writes it, and `amoeba hub empty --yes` deletes it. It lets the hub answer a repeat of the same upload without loading it twice.

| Column | Meaning |
|---|---|
| `adoption_key` | Always 1. |
| `loaded_sha256` | The SHA-256 (hex) of the store file that was loaded. |
| `loaded_at` | UTC time the load ran, by the hub's clock. |
| `counts` | JSON object of each record table's name to the row count the load answered with. |

### `view_codes` (migration `019`, slice 380)

One row per one-time code `amoeba view` asked for. The code is 32 random bytes; the row holds only its SHA-256. The row is deleted when the code is spent, when `expires_at` passes (the hub's call scope and `view_code` sweep expired rows), by `amoeba view --sign-out-all` and by `amoeba hub empty --yes`. The adoption load deletes it from the laptop's copy.

| Column | Meaning |
|---|---|
| `code_hash` | The SHA-256 (hex) of the code. Key. |
| `owner_id` | The owner, taken from the acting machine; references `owners`; a `BEFORE INSERT` trigger (`view_codes_owner_required`) aborts when it is null. |
| `created_at` | UTC time the code was made. |
| `expires_at` | `created_at` plus five minutes, fixed at the write. Indexed. |

### `view_sign_ins` (migration `019`, slice 380)

One row per browser signed in to the page: the SHA-256 of the cookie's value. It ends at `expires_at` (`view_sign_in_hours` after the sign-in, fixed at the write), by `--sign-out-all` and by `hub empty`; expired rows are swept as `view_codes` rows are. Using a sign-in writes nothing.

| Column | Meaning |
|---|---|
| `sign_in_hash` | The SHA-256 (hex) of the cookie's value. Key. |
| `owner_id` | The owner, copied from the code that made the sign-in, which is how the owner is known with no machine; references `owners`; a `BEFORE INSERT` trigger (`view_sign_ins_owner_required`) aborts when it is null. |
| `created_at` | UTC time of the sign-in. |
| `expires_at` | The end of the sign-in. Indexed. |

### `checkouts` (migration `012`, slice 261)

One copy of a repo on one machine. A member has one per machine and clone, and all of
them share the member's inbox. Written by `add`, deleted by `rm`, `rm --checkout` and
`amoeba hub rm`.

| Column | Meaning |
|---|---|
| `checkout_id` | Key; `AUTOINCREMENT`. Order by `added_at`, then this, gives "the one added first". |
| `member_id` | The member; not null; references `members.project_id`. Indexed. |
| `machine_id` | The machine the copy is on; not null; references `machines`. |
| `cf_project_id` | The Context Forge project id that machine knows the repo by; not null. `UNIQUE (machine_id, cf_project_id)`: one project on one machine is one checkout of one member. |
| `path` | The directory the checkout was registered at; not null; set when the row is made and never changed by `add` (a registered worktree has the same project id and its own directory, so updating it would move the checkout between worktrees). A moved repo is `rm --checkout <old path>`, then `add` in the new place. |
| `wake_command` | Text, nullable: the command a wake starts here (slice 244, moved from `members.wake_command`). Null means no wake. Set by `add --wake-command` in this checkout and cleared by `--no-wake-command`; `list members` shows it in plain text, so it holds no secret. |
| `owner_id` | The owner; references `owners`; a `BEFORE INSERT` trigger (`checkouts_owner_required`) aborts when it is null, as on the other record tables. |
| `added_at`, `updated_at` | UTC times. |

### `owner_id` and `sessions.machine_id` (migration `011`)

`owner_id` is on the twelve tables that hold records: `programs`, `members`,
`dependency_pairs`, `releases`, `questions`, `answers`, `standing_answers`, `messages`,
`deliveries`, `message_rejections`, `sessions` and `wakes`. It references `owners` and is
set to the one owner on every row that existed. A column cannot be added `NOT NULL`
without a default, and a default owner would be a silent fallback, so each table has a
`BEFORE INSERT` trigger (`<table>_owner_required`) that aborts when `owner_id` is null.
Every insert binds it from the store's acting machine. A store with no acting machine
fails its first insert with `NoActingMachineError`.

Migration `012` adds `checkouts` with the same trigger (`checkouts_owner_required`), so
the owner is on thirteen tables. Migration `017` adds `memberships` with the same trigger
(`memberships_owner_required`), and migration `018` adds `said_records` with its own
(`said_records_owner_required`), so fifteen tables now carry `owner_id`; `sessions` is
emptied with the records but is not one of the record tables `STORE_TABLES` lists.
Migration `020` adds `session_reports` with its own trigger; like `sessions`, it is emptied
with the records and is not one of them. Migration `027` adds `cases` with its own trigger
(`cases_owner_required`), a record table, and migration `031` adds `mandates` and
`mandate_steps` with theirs (`mandates_owner_required`, `mandate_steps_owner_required`), record
tables too.

Migration `013` adds `machine_id` to `questions` and `wakes`, with the same kind of trigger
(`questions_machine_required`, `wakes_machine_required`) and an index on each table
(`questions(machine_id, state)`, `wakes(machine_id)`). Both inserts bind it from the acting
machine. A row with no machine is never work, and an answer to such a question is not delivered.

`sessions.machine_id` references `machines`, with the same kind of trigger
(`sessions_machine_required`). Rows written before the migration keep a null machine;
the heartbeat prune removes them.

### `pm_marker` (moved by slice 224)

| Column | Meaning |
|---|---|
| `id` | Always 1; the table holds one row. |
| `last_seen_seq` | The `answers.seq` the PM has seen; created at 0, meaning nothing seen. |
| `last_seen_decision` | Migration `027`. The `cases.decision_no` the PM has seen; created at 0. |

## Why each column exists

The schema holds no state that Context Forge or Squadron already says; every column is
one of ten things. `tests/store/test_schema_holds_no_mirrored_state.py` pins the same
columns under the same reasons, so a new column fails it until it is listed in both
places and its reason is stated.

A checkout's Context Forge id and path, and a member's `origin`, are the keys Amoeba
recognises a caller and a repo by. They are taken when `add` runs in that checkout and
are never read as Context Forge's or git's current state.

- **record**: what happened, written once when it did and never updated to follow anything else. A column here is never read as current state: `questions.checkout` is where a pause ran and `questions.slice_label` the slice its passages were gathered for, not where the member is or what slice it is on. Columns: `answers.answer`, `answers.answered_by`, `answers.cited`, `answers.paused_at`, `answers.recorded_at`, `answers.resume_at`, `answers.resume_detail`, `answers.resume_log`, `answers.resume_outcome`, `answers.resume_claim_id`, `answers.resume_start_count`, `answers.resume_started_at`, `answers.retract_reason`, `answers.retracted_at`, `answers.run_id`, `answers.seq`, `answers.via`, `cases.asked`, `cases.based_on`, `cases.case_id`, `cases.check_model`, `cases.closed_reason`, `cases.closed_said`, `cases.closed_via`, `cases.closed_words`, `cases.closes_at`, `cases.conversation_id`, `cases.cost_usd`, `cases.decision`, `cases.decision_no`, `cases.detail`, `cases.directory`, `cases.entry_point`, `cases.expires_at`, `cases.judge_by`, `cases.judged_at`, `cases.look_ups`, `cases.machine`, `cases.mandate_id`, `cases.member_id`, `cases.message`, `cases.message_cut`, `cases.model`, `cases.needs`, `cases.opened_at`, `cases.orders`, `cases.question`, `cases.reason`, `cases.recommendation`, `cases.requests`, `cases.seconds`, `cases.seen_entries`, `cases.state`, `cases.state_changed_at`, `cases.took_recommendation`, `questions.answering_run_id`, `questions.checkout`, `questions.claimed_at`, `questions.closed_at`, `questions.closed_detail`, `questions.closed_reason`, `questions.evidence`, `questions.member_id`, `questions.passages`, `questions.paused_at`, `questions.question`, `questions.request_id`, `questions.run_id`, `questions.slice_label`, `questions.source_commit`, `questions.machine_id`, `questions.start_attempted_at`, `questions.start_count`, `questions.state`, `questions.updated_at`, `questions.waiting_detail`, `questions.waiting_reason`, `releases.changed`, `releases.commit_sha`, `releases.member_id`, `releases.reported_at`, `releases.seq`, `releases.touched`, `releases.version`, `releases.versioned_at`, `said_records.directory`, `said_records.entry_uuid`, `said_records.expires_at`, `said_records.id`, `said_records.machine`, `said_records.project_id`, `said_records.question`, `said_records.question_cut`, `said_records.session_id`, `said_records.source`, `said_records.text`, `said_records.text_cut`, `said_records.written_at`, `session_reports.conversation_id`, `session_reports.hook_order`, `session_reports.line`, `session_reports.machine`, `session_reports.member_id`, `session_reports.report_id`, `session_reports.reported_at`, `session_reports.session_id`, `session_reports.source`, `session_reports.state`.

- **membership**: who is in a program, the PM's registration and the one thing only Amoeba knows; a checkout is the registration of one copy of a repo on one machine. Columns: `checkouts.added_at`, `checkouts.cf_project_id`, `checkouts.checkout_id`, `checkouts.machine_id`, `checkouts.member_id`, `checkouts.path`, `checkouts.updated_at`, `dependency_pairs.consumer_id`, `dependency_pairs.program_id`, `dependency_pairs.provider_id`, `dependency_pairs.registered_at`, `dependency_pairs.updated_at`, `members.name`, `members.origin`, `members.project_id`, `members.registered_at`, `members.removed_at`, `members.updated_at`, `memberships.added_at`, `memberships.member_id`, `memberships.program_id`, `programs.program_id`, `programs.registered_at`, `programs.updated_at`.

- **settings**: what the PM chose for a program or member, and the store's own schema version. Columns: `checkouts.wake_command`, `dependency_pairs.consumed`, `members.authorize_allow`, `members.authorize_deny`, `members.rules_from`, `members.rules_paths`, `members.wake_command`, `programs.concept_member`, `programs.concept_path`, `schema_meta.id`, `schema_meta.version`.

- **messages**: what agents said to each other and the user to them, and where each request and message stands. Amoeba is the only place this exists, and a request's state is Amoeba's own, never read from Context Forge or Squadron. Columns: `deliveries.created_at`, `deliveries.event`, `deliveries.member_id`, `deliveries.message_id`, `deliveries.seq`, `deliveries.session_id`, `message_rejections.code`, `message_rejections.created_at`, `message_rejections.detail`, `message_rejections.id`, `message_rejections.member_id`, `message_rejections.message_id`, `message_rejections.operation`, `message_rejections.parent_id`, `message_rejections.to_ref`, `messages.accepted_at`, `messages.body`, `messages.case_id`, `messages.created_at`, `messages.depth`, `messages.expires_at`, `messages.from_member`, `messages.kind`, `messages.message_id`, `messages.notice_event`, `messages.parent_id`, `messages.question`, `messages.reason`, `messages.result`, `messages.result_commit`, `messages.result_version`, `messages.said_entry_uuid`, `messages.said_id`, `messages.state`, `messages.state_changed_at`, `messages.subject`, `messages.to_machine`, `messages.to_member`, `messages.to_program`, `messages.to_session`, `messages.wake_wanted_at`.

- **waking**: what Amoeba started with nobody present and how each start ended. Amoeba is the only place this exists, and a wake's end is what its own wrapper recorded. Columns: `wakes.command`, `wakes.command_pid`, `wakes.deadline_at`, `wakes.detail`, `wakes.directory`, `wakes.ended_at`, `wakes.exit_code`, `wakes.log_stem`, `wakes.machine_id`, `wakes.member_id`, `wakes.outcome`, `wakes.started_at`, `wakes.wake_id`.

- **rulings**: the rulings the PM gave ahead of time and whether each still holds. Amoeba is the only place they exist. Columns: `standing_answers.given_at`, `standing_answers.id`, `standing_answers.member_id`, `standing_answers.program_id`, `standing_answers.reach`, `standing_answers.text`, `standing_answers.withdraw_reason`, `standing_answers.withdrawn_at`.

- **mandates**: what the user told a session to carry on with, and how far Amoeba got with it. Amoeba is the only place this exists; what of the plan is done is read from Context Forge at each look, and `mandates.steps_left` only says what the last one found. Columns: `mandate_steps.attempt`, `mandate_steps.claimed_at`, `mandate_steps.ended_at`, `mandate_steps.given`, `mandate_steps.mandate_id`, `mandate_steps.phase`, `mandate_steps.run_id`, `mandate_steps.slice`, `mandate_steps.state`, `mandate_steps.step_id`, `mandates.closes_at`, `mandates.conditions`, `mandates.conversation_id`, `mandates.directory`, `mandates.end_reason`, `mandates.ended_via`, `mandates.first_said`, `mandates.given_at`, `mandates.given_via`, `mandates.hold_also`, `mandates.hold_detail`, `mandates.hold_reason`, `mandates.hold_run`, `mandates.initiative`, `mandates.last_entry`, `mandates.last_page_said`, `mandates.last_slice`, `mandates.lost_at`, `mandates.machine`, `mandates.mandate_id`, `mandates.member_id`, `mandates.said_ids`, `mandates.state`, `mandates.state_changed_at`, `mandates.steps_left`, `mandates.stops`, `mandates.through_phase`, `mandates.words`, `mandates.work_order`.

- **marker**: how far the PM has read the decisions. Columns: `pm_marker.id`, `pm_marker.last_seen_decision`, `pm_marker.last_seen_seq`.

- **ownership**: who owns each record and which machine wrote it, the machines that may call the hub, and the kept results and closed mark of the door (slice 260). Amoeba is the only place this exists. Columns: `answers.owner_id`, `call_results.call_id`, `call_results.machine_id`, `call_results.operation`, `call_results.recorded_at`, `call_results.reply`, `call_results.request_hash`, `cases.owner_id`, `mandates.owner_id`, `mandate_steps.owner_id`, `checkouts.owner_id`, `closed_mark.closed_at`, `closed_mark.hub_address`, `closed_mark.mark_key`, `closed_mark.reason`, `adoption.adoption_key`, `adoption.counts`, `adoption.loaded_at`, `adoption.loaded_sha256`, `deliveries.owner_id`, `dependency_pairs.owner_id`, `machines.client_version`, `machines.door_version`, `machines.invite_expires_at`, `machines.invite_key`, `machines.invite_wrong_tries`, `machines.created_at`, `machines.last_called_at`, `machines.machine_id`, `machines.name`, `machines.owner_id`, `machines.report_claim_id`, `machines.report_claimed_at`, `machines.report_problem`, `machines.rules_claim_id`, `machines.token_hash`, `members.owner_id`, `memberships.owner_id`, `message_rejections.owner_id`, `messages.owner_id`, `owners.created_at`, `owners.name`, `owners.owner_id`, `programs.owner_id`, `questions.owner_id`, `releases.owner_id`, `said_records.owner_id`, `session_reports.owner_id`, `view_codes.code_hash`, `view_codes.created_at`, `view_codes.expires_at`, `view_codes.owner_id`, `view_sign_ins.created_at`, `view_sign_ins.expires_at`, `view_sign_ins.owner_id`, `view_sign_ins.sign_in_hash`, `sessions.machine_id`, `sessions.owner_id`, `standing_answers.owner_id`, `wakes.owner_id`.

- **presence**: which `amoeba-mcp` processes are serving now, as their own heartbeats say, and what each machine last said its runs were (`machine_runs`, replaced by each `status` call of that machine, shown with when it was reported) and which rules files it reads (`machine_rules`, replaced by each report). Nothing else knows this, and a row that stops beating stops counting. Columns: `machine_rules.document`, `machine_rules.machine_id`, `machine_rules.owner_id`, `machine_rules.reported_at`, `machine_runs.document`, `machine_runs.machine_id`, `machine_runs.owner_id`, `machine_runs.reported_at`, `sessions.client`, `sessions.client_process`, `sessions.client_version`, `sessions.directory`, `sessions.door_version`, `sessions.heartbeat_at`, `sessions.member_id`, `sessions.push_confirmed_at`, `sessions.session_id`, `sessions.started_at`.

## Question lifecycle and who writes it (slices 223 and 228)

A question moves `claimed` to `answered` or `waiting_on_pm`; a PM answer moves it to
`answered` from any state, `closed` included. A question marked with a request its
repo sent starts `waiting_on_request` instead (slice 242) and leaves it for `claimed`
or `waiting_on_pm` by the request's state. It is **open** while it is `claimed`,
`waiting_on_pm`, `waiting_on_request`, or `answered` with its latest answer unresumed
(`resume_outcome` null or `refused`). Every move out of `claimed` names the claim it holds
(`answering_run_id`), and every close, dismissal and retraction is a compare-and-set in
one short write transaction, so a PM answer made meanwhile wins.

| Operation | Writes |
|---|---|
| `handle_pause`, a new question | one `questions` row, inserted in one transaction: `claimed` with `answering_run_id`, `slice_label`, `source_commit` and `passages`, or `waiting_on_pm` with `waiting_reason` and `waiting_detail` (and the context columns when the failure came after the context was gathered) |
| `handle_pause`, a new question marked with a request (slice 242) | `waiting_on_request` with `request_id`, through the held insert; a marker that names no request this member sent gives `waiting_on_pm` with `request_unknown` instead |
| `handle_pause`, a held question | the request `done`: `claimed` through the held claim (`answering_run_id`, `passages` with the request's `request_result` passage, `slice_label`, `source_commit`, and `claimed_at` and `updated_at` reset to now), then settled as any claim. `declined`, `cancelled`, `expired` or no longer stored: `waiting_on_pm` with `request_declined`, `request_cancelled`, `request_expired` or `request_unknown` and the request's reason as `waiting_detail`. `open` or `accepted`: nothing |
| `claim_work`, in the after-step of any call but an MCP `answer` (slices 242, 262) | `start_attempted_at` and `start_count` on each held row whose request has ended and each stale claim, `resume_claim_id`, `resume_started_at` and `resume_start_count` on each answer to resume, and a `wakes` row for each wake due; at most `MAX_WORK_PER_CLAIM` items per claim; the move itself is the started command's. At `MAX_AUTOMATIC_STARTS` a question moves to `waiting_on_pm` as `starts_exhausted` and an answer is recorded `refused` |
| `handle_pause`, settling an answering run | `answered`: `questions.evidence` and an `answerer` `answers` row with `cited`, in one transaction through the answer gate. Otherwise `waiting_on_pm`: `waiting_reason`, `waiting_detail`, `evidence` |
| `handle_pause`, a dead claim | `replace_claim` (`answering_run_id` and `passages`, for a claimant that died before it started), or `waiting_on_pm` with `answering_run_stalled` |
| `answer` | a `pm` `answers` row with `via` (the door that carried the call) and `answered`, in one transaction; `waiting_reason`, `waiting_detail` and any `closed_*` columns are not cleared |
| the shared resume (both) | `answers.resume_started_at` just before every spawn, then `resume_outcome`, `resume_detail`, `resume_log`, `resume_at` |
| `dismiss` | `closed` with `closed_reason` `dismissed`, `closed_detail` (the PM's reason) and `closed_at`, from `claimed`, `waiting_on_pm`, `waiting_on_request` or `answered` with an unresumed answer; that answer becomes `not_delivered` (`dismissed`) in the same transaction |
| `retract` | `answers.retracted_at` and `retract_reason` on a PM answer, once |
| the close sweep: `handle_pause` (that run's rows at other pauses), `status` (open rows of the members in scope), `machine_report` (every member's open rows on the reporting machine whose `updated_at` is before the report was claimed, slice 383) | `closed` with `closed_reason` `run_moved_on` or `run_gone` and the run's state as `closed_detail`; a claim only once its `updated_at` is `pause_claim_seconds` old; a `refused` answer whose newest sign of life is `resume_claim_seconds` old becomes `not_delivered`, and an answer with no outcome is left to its resume attempt (slice 262) |
| `set_up` removal | `members.removed_at`; the member's `dependency_pairs` rows are deleted |

How each state ends with nobody editing a file: `claimed` settles, or is replaced or
swept; `waiting_on_pm` is answered, dismissed or swept; `waiting_on_request` is
resumed (its request `done` and the answer passes), moves to `waiting_on_pm` (its
request ended without a result, or the answer did not pass), or is answered by the PM,
dismissed or swept, and `claim_work` starts its `handle_pause` once the request
ends; `answered` unresumed is resumed,
dismissed or swept; `closed` is terminal and `answer` reopens it; a retracted answer is
terminal and a new PM answer replaces it as precedent. A PM answer resets the answer
limit, which counts `answerer` answers after the run's newest `pm` answer (a retracted
one still counts as the last). Precedent is each question's newest PM answer, left out
when retracted or when the question is `closed`; an older answer is not revived.

A wake (slice 244) ends by its wrapper recording `exited`, `timed_out`, `start_failed` or
`wrapper_failed`, or `wake_after_send` recording `start_failed`; a row whose wrapper was
killed stays unended, stops counting as live at its `deadline_at` and shows as overdue,
and every row, ended or not, is deleted by the sweep once `started_at` is past
`prune_after_days`. The daily limit exits by the clock alone: a row older than 24 hours
no longer counts, so the next `send` wakes again.

Pruning (`prune_after_days`, run by `handle_pause` and `status`) removes only files:
answering scratch and logs of settled or orphaned answering runs, resume logs of runs
with no open question, calls-log day files, other old files under `logs/`, and the
`start-gate/` directory left by releases up to 0.3.0. The other old files include those
under `logs/stand-in/`, the judgements logged up to 0.9.0; nothing writes there any more.
Anything tied to an open question is kept at any age. Store rows are never pruned: they
are the record, and the sweep, `dismiss` and set-up removal bound how many are open.

A prune walks the trees at most once an hour: it records the walk in the mtime of one
empty file, `<state home>/.last-prune`, and a call within the hour does nothing.
Deleting the file only makes the next call walk.

`questions.waiting_reason` holds a `DeclineReason` (`store/answer_values.py`); SQL does not
constrain it. The values `handle_pause` writes: `answer_limit_reached`,
`reserved_term`, `sources_too_large`, `sources_missing`, `sources_unreadable`,
`answering_launch_failed`, `answering_run_failed`, `answering_run_stalled`,
`answering_cost_cap`, `answering_run_orphaned`, `artifact_missing`,
`artifact_malformed`, `answerer_declined`, `uncited`, `unknown_citation`,
`check_said_no`, and for a held question (slice 242) `request_declined`,
`request_cancelled`, `request_expired` and `request_unknown`, and `claim_work` (slice 262)
writes `starts_exhausted` when a row has had its automatic starts. The remaining members (`node_already_blocked`, `question_missing`,
`answerer_not_configured`, `no_answer_on_file`, `answer_discarded`) come from before the
cut and are not written.

An answer with `resume_outcome` null or `refused` is "answered, not resumed": the next
`handle_pause` for that question resumes with the latest answer and starts no answering
run. `resumed` and `not_delivered` are never overwritten.

## Request lifecycle and who writes it (slice 240)

A request is `open` when `send` stores it. `reply accept` makes it `accepted`; `done`,
`decline` and `cancel` end it. Expiry and the removal of a member end it too. Nothing
else changes a request's `state`, and every change goes through one writer that also
writes the deliveries, in the same transaction.

| Operation | Writes |
|---|---|
| `send` | one `messages` row (`open`, `depth` the parent's plus one, `expires_at` fixed from the config) and one `sent` delivery for the addressee; a resend of the same content changes nothing |
| `reply accept` | `accepted` and `accepted_at`, from `open`; a `accepted` delivery for the sender |
| `reply decline` | `declined` and `reason`, from `open` or `accepted`; a `declined` delivery for the sender |
| `reply done` | `done` with `result`, `result_commit` and `result_version`, from `accepted` only; a `done` delivery for the sender |
| `cancel` | `cancelled` and `reason`, from `open` or `accepted`; a `cancelled` delivery for the other party, or for both when the caller is neither or unknown |
| the sweep | `expired` for every `open` request at or past `expires_at`, with an `expired` delivery for each party; then the prune |
| `rm`, and `add`'s remove path | `cancelled` with `reason` `member_removed` for every `open` or `accepted` request the member sent or received, with a delivery for the party that is still a member; the same for every `open` or `undelivered` message of the user's to the member, with no delivery |

A rejected `send`, `reply` or `cancel` writes one `message_rejections` row for its
caller, in the transaction that found the problem; two cases write none, because there
is no member to show it under: `not_a_member`, and a `cancel` by a caller that is
unknown.

**Effective state.** Every read goes through `effective_state`: an `open` request whose
`expires_at` has passed reads `expired`, whether or not the sweep has recorded it yet.
`inbox`, `status` and the checks of `reply` and `cancel` all use it, so nobody
sees a stale `open`. An `accepted` request never expires: the work can take days, and it
leaves by `done`, `decline` or `cancel`.

**Who is told.** A state change writes one delivery for each party except the actor, and
skips a party that is no longer an active member. So `accept`, `decline` and `done`
reach the sender, a sender's `cancel` reaches the addressee, and a `cancel` from a
session that is neither party, expiry and the removal cascade reach both (less a removed
member). `send` writes one delivery, for the addressee.

**The delivery sequence.** `deliveries.seq` is autoincrement. The highest number ever
assigned is read from `sqlite_sequence`, so it does not fall when the prune deletes
rows; `inbox` returns it as `as_of_seq`, read in the same transaction as the rows. A
caller keeps it and passes it as `since`; a `since` above it was never assigned and is
rejected `beyond_last_record`. Nothing is marked read: two readers with different
`since` values each see every delivery after their own.

**The sweep.** `send`, `reply` and `cancel` run it at the start of their own write
transaction. `status` and `handle-pause` run it through a wrapper that reads
first and takes the write lock only when something is due, so a quiet store is never
write-locked by a poll; a store that stays locked for the busy timeout is reported as a
problem in `status` (`sweep_problem`) and as a note in `handle-pause`'s
`detail`, and the call still returns.

**Caps.** Retention is also by count. `send` keeps a sender within 200 requests: before
storing a new one it deletes the sender's oldest terminal requests (deliveries first)
to make room, and is rejected `too_many_open` when all of them are `open` or `accepted`,
dropping nothing in that case. `send` and `report-release` keep a sender within 200
notes the same way, deleting its oldest notes (deliveries first) to make room and
refusing nothing. Each rejection row written trims its member to the newest
100 rows, and cuts the text the caller gave to 500 characters (`…` marks a cut). So the
rows `inbox` and `status` read are bounded by these caps times the members.

**Retention.** The prune deletes terminal requests (`done`, `declined`, `cancelled`,
`expired`) whose `state_changed_at` is older than `prune_after_days`, their deliveries
first, and `message_rejections` rows older than that. `open` and `accepted` requests are
never pruned: each has an exit. A pruned request's id sent again is a new request. A
member that is registered again keeps its retained history and starts with no live
request.

**The user's messages (slice 386).** A message of the user's is a `messages` row of kind
`user`, stored `open` with one `sent` delivery that names its session. It is `open` only
while its session is live: every read shows it `undelivered` once no live session has its
session id and its member, and `expired` past `expires_at` while one has.

| Who records it | What |
|---|---|
| the exit call, a tick that finds no member, a tick's refresh, `amoeba hub rm` and an adoption's load | `undelivered` for every `open` message whose session has no row for its member, after the row is gone and in the same transaction; no delivery |
| a tick refused for its door version | `undelivered` for every `open` message to that session; no delivery |
| the sweep | first `undelivered` for every `open` message whose session is not live, with no delivery; then `expired` for every `open` one at or past `expires_at`, with an `expired` delivery that names the session; then the prune |

A recorded `undelivered` stays when the session comes back. The prune deletes the
`answered`, `cancelled` and `expired` ones whose `state_changed_at` is older than
`prune_after_days`, their deliveries first. An `undelivered` message is the user's own
text waiting for the user: it does not expire and is never pruned.

**Notes (slice 243).** A note is a `messages` row of kind `note` with no state and no
expiry and one `sent` delivery per recipient; nothing changes it afterwards. Its only
exit is the prune: the sweep deletes notes whose `created_at` is older than
`prune_after_days`, read or not, with their deliveries (the sweep's due check counts an
aged note, and `report_release` runs the due-checked sweep before its own write, so every
write that adds a note also prunes). The expire step never touches a note (null state),
the request prune never touches one, and removing a member leaves its notes and their
deliveries until the prune. A release note is written by `report_release` inside the
report's own transaction, for `recorded`, `versioned`, `corrected` and `withdrawn`: if a
note write fails the report rolls back with it.

**Notices (slice 324).** A notice is a `messages` row of kind `notice` with no state and
no expiry and one `sent` delivery that names its session. The sweep writes `aged` in the
transaction that closes a case by age, when the case's `needs` is not `nothing` and a live
session is in its conversation, so a case has one at the most. An answer to a case that
comes from a terminal or over MCP writes `answered`. Nothing changes a notice afterwards.
Its only exit is the prune: the sweep deletes notices whose `created_at` is older than
`prune_after_days`, read or not, with their deliveries, and the sweep's due check counts
an aged one. Removing a member leaves its notices until then.

Text from other repos is data: `subject`, `body`, `result` and `reason` are written by
other repos' agents and stored as given, with the limits of the CLI contract. Amoeba
never acts on a request's text.

## Machines, owners and who writes them (slice 260)

One owner, `pm`, is inserted by migration 011 and is the owner of every record. A
laptop's store has one machine, `local`, made by the local opener on its first open
(`open_state_store`, never by a migration, so a hub's store gets none). A hub's store
has one machine per `amoeba hub invite`, made or given a new code in one transaction (its token is made when it joins); the
hub opens its store with `open_hub_store`, which creates no machine and sets no acting
machine, and `handle_call` sets the calling machine for the one call.

| Writer | Writes |
|---|---|
| `open_state_store` | the machine `local` (once) |
| `amoeba hub invite` | a `machines` row, or the code columns (`invite_key`, `invite_expires_at`, `invite_wrong_tries`) of an existing one, with its `token_hash` nulled in either case |
| the join exchange (`POST /join`, slice 270) | in one write transaction: a right proof writes the machine's `token_hash` and clears the code columns; a wrong one counts `invite_wrong_tries` and clears the columns at the fifth; a try after the end time clears them |
| every hub call | `machines.last_called_at` and `client_version` (the touch, committed even when the call is refused); for a writing call, a `call_results` row in the same transaction as the operation |
| a machine's report (slice 383) | `claim_work` sets `machines.report_claim_id`, `rules_claim_id` and `report_claimed_at`; `machine_report`, while that claim is still the machine's, replaces the `machine_runs` row and clears `report_claim_id` and `report_problem`, or keeps the row and sets `report_problem` when the listing failed; `status` storing its runs clears both too; `machine_rules`, while `rules_claim_id` is still its claim, replaces the `machine_rules` row and clears `rules_claim_id` (slice 385) |
| the next call scope | deletes `call_results` rows older than `CALL_RESULT_LIFETIME_SECONDS`, and clears the code columns of every machine whose `invite_expires_at` is at or before the hub's now (slice 270) |
| `amoeba hub rm` | in one transaction: closes the machine's open questions as `machine_removed` (detail naming the machine), marks each such answered question's latest answer `not_delivered` and clears its resume claim, ends its unended wakes as `machine_removed`, sets `machine_id` to null on its question and wake rows and `log_stem` to null on its wakes, then deletes its `sessions` (and makes the user's open messages to them `undelivered`, slice 386), `call_results`, `machine_runs` and `machine_rules` rows and the machine (slices 262, 263, 385) |
| `amoeba join --set-aside-local` | the `closed_mark` row, on a plain connection, then the store is copied aside and the original deleted |
| `amoeba leave` | deletes the `closed_mark` row of the set-aside store, which is renamed back |
| `amoeba adopt` (slice 264) | on the laptop, in one write transaction that holds the lock through the upload: the `closed_mark` row with `reason` `handed_over` naming the hub; it carries the `local` machine's records only |
| the adoption's load, on the hub (slice 264) | the `closed_mark` row with `reason` `loading` (cleared when the load ends or at the next start), then every record table from the uploaded copy and the one `adoption` row, in one transaction; `sessions`, `session_reports`, `machine_runs`, `machine_rules` and `call_results` are not carried; the copy's `local` in `said_records.machine` and `messages.to_machine` becomes the calling machine's name |
| `amoeba hub empty --yes` (slice 264) | after a timed backup, in one write transaction deletes every row of every record table and of `sessions`, `session_reports`, `machine_rules`, `call_results` and `adoption`; keeps `machines`, `owners`, `schema_meta` and each machine's `machine_runs` |

How each ends with nobody editing a file: a kept result is deleted by the next call
after its lifetime; a machine ends with `hub rm` (and a token with a re-invite); the
closed mark ends with `leave`, or with the same `join` run again. Every write transaction
reads the mark first, so a store that is set aside takes no more writes
(`LocalStoreClosedError`).

## Sessions and who writes them (slice 241)

Only a serving `amoeba-mcp` writes `sessions`, and only for its own row, from its
tick (slice 263: the `session_tick` and `session_end` steps, a door call on a joined
machine, so the row carries the calling machine and the hub's clock); `status`
reads it. `amoeba hub rm` deletes a removed machine's rows with its
stored runs. Nothing else touches the table. Migration `014` adds the two version
columns and the `machine_runs` table (below).

- **Register and beat are one statement.** An upsert on `session_id` sets
  `heartbeat_at` and `push_confirmed_at` and, on a first insert, the other columns, so a
  row re-created after a prune keeps the server's original `started_at`. The first beat
  runs at a session's first tick, then every tick (`notify_poll_seconds`).
- **The stale rule.** A row whose `heartbeat_at` is not newer than now minus
  `session_stale_seconds` counts as gone. It is one predicate (`LIVE_SESSION` in
  `store/sql_sessions.py`), used by the display read, the waking read and the prune, so a
  stale row is never shown whether or not it has been pruned.
- **The prune.** Each tick deletes every member's stale rows before its upsert, in
  the same write transaction. `sweep` is not involved. The table therefore holds the
  live rows plus the rows of servers killed since the last beat of any server; with no
  server running those stay until one starts, each a few dozen bytes and never shown.
- **Push confirmation.** `push_confirmed_at` is null until the session's agent answers a
  channel event with an `inbox` call within 300 seconds; the server remembers that in
  memory and its next beat writes it. `live_member_ids` (what slice 244's waking reads)
  returns active members with a fresh row whose `push_confirmed_at` is set: the same
  members `status` shows with a confirmed session.
- **Cleanup.** A clean exit deletes the row (shielded, bounded by twice the busy
  timeout). A killed server's row goes stale and the next tick of any server
  deletes it. A held store skips a tick; the next tick retries.
- A removed member's server keeps beating; its rows are never shown and never count for
  waking, because both reads keep active members only.

## Session reports and who writes them (slice 381)

Only the `session_report` step writes `session_reports`: one row for a live session of the
calling machine, at the store's own clock. A repeated or late hook report writes nothing.
Nor does a hook's `waiting` with no line when a `waiting` is already the newest report, or
a hook's `idle` when the newest report is the agent's own `waiting`.

**Retention.** The sweep deletes rows whose `reported_at` is older than
`prune_after_days`, except the newest row of a session that still has its row in
`sessions`, which is that session's state. Its due check counts them. The table is so
bounded by age, plus one row for each session. A report never prunes. `amoeba hub rm`
deletes a machine's sessions and leaves their reports to retention.

## Standing answers and who writes them (slice 230)

- **Give.** `standing` inserts a row with `given_at` now, after checking the program
  exists or the member is active. When an active row already has the same text, reach,
  program and member, nothing is written and that row's id is returned; the check and
  the insert are one write transaction, so a repeated call never makes a second row.
- **Withdraw.** `withdraw` sets `withdrawn_at` and `withdraw_reason` by compare-and-set
  on `withdrawn_at IS NULL`, so a second call changes nothing. Withdrawn is terminal:
  there is no un-withdraw, and giving the ruling again is a new row.
- **Removal.** `rm` of a member withdraws, in its own transaction, the member's active
  member-reach rows with reason `member_removed`. Program and `all` rows are untouched:
  `rm` never deletes a program.
- **The reach read.** Each question's context reads the active rows whose reach is
  `all`, any program the member is in, or the member, by the member's `project_id` bound
  as a parameter: its `memberships` rows say which programs' rows reach it, and `members`
  is not read. It runs in the same read transaction as the PM precedent, before any claim
  is written.
- **Rows are kept.** No statement deletes from `standing_answers`. A delivered answer
  cites a standing answer by its passage, and the question's stored passage record
  keeps the `standing:<id>` source, its id and date, never the text, so the row is
  where that text stays readable. The table is bounded by the number of rulings the PM
  gives, as stored PM answers are.

## Wakes and who writes them (slice 244)

- **Live.** A wake is live while its row is not ended and `deadline_at` is later than
  now. It is one predicate (`LIVE_WAKE` in `store/sql_wakes.py`), used by the claim and
  every read. A row whose wrapper was killed stays unended, reads as gone once its
  deadline passes, and `status` shows it as overdue.
- **The day's count is read, not stored:** every row of the member with `started_at` in
  the last 24 hours, whatever its outcome (`WAKE_WINDOW`). The limit is
  `max_wakes_per_day`; a start failure counts like any wake.
- **Retention.** The sweep deletes every `wakes` row whose `started_at` is older than
  `prune_after_days`, ended or not, and the sweep's due check counts an aged row, so a
  quiet store is not write-locked by a poll. `logs/wake/` files are removed by
  `prune`'s rule for old logs. Removing a member leaves its rows to retention.

## Cases and who writes them (slices 320 and 324)

A case is one end of an agent's turn that handed something to the user. The machine and
the owner are the caller's, and every time is the hub's clock.

| Writer | What it does |
|---|---|
| `case_open` | Sweeps the cases, then inserts one row: `judging`, or `for_pm` with its reason when nothing is to be judged. `judge_by`, `closes_at` and `expires_at` are fixed here |
| `case_settle` | Only an open judgement of the calling machine and conversation, before its `judge_by`: `judging` → `settled` with the next `decision_no`, when each guarded action it orders has its grant by the hub's own rows (the user's answers on the page to the conversation's cases among them), or `for_pm` with its reason and a new `closes_at`. When the user wrote in that conversation since the opening, a case that ends `for_pm` is `closed` at once with the first such record. What they wrote on the page meanwhile withholds a guarded order and closes nothing |
| `case_decline` | Only a settled case of the calling machine and conversation: `settled` → `for_pm`, reason `declined`, with the agent's message in `detail` and a new `closes_at`. The decision stays |
| `said_record` | Sweeps the cases, records the entry, then closes every `for_pm` case of that conversation, but for the hold of a mandate, that opened no later than the record and does not hold its entry in `seen_entries`: `closed`, `he_wrote`, with the record's number and words |
| `answer` | Sweeps the cases, then closes one `for_pm` case: `closed`, `answered`, with the words, the door and, from the page alone, the number of the record it makes |
| `dismiss` | The same: `closed`, `dismissed`, with the door and the reason, if one was given |
| the page's `write_to_session` | Sweeps the cases, then closes every `for_pm` case of the session's conversation, but for the hold of a mandate: `closed`, `he_wrote`, door `page`, with the record's number and words. A message sent again closes none, and neither does one to a session whose conversation a newer one is in |
| the message sweep and every writer above that sweeps | `judging` past `judge_by` → `for_pm`, `no_reply`; `for_pm` past `closes_at` → `closed`, `aged`; each with `state_changed_at` at the time it fell due. Then it deletes `settled` and `closed` rows past `expires_at` |
| the adoption's load | The laptop's `local` in `machine` becomes its name on the hub |

Every read works out the first two rules of the sweep itself, so a stale `judging` or
`for_pm` is never shown. A `for_pm` row is never deleted: it is closed first.

## Mandates and who writes them (slice 325)

A mandate is the user's instruction to one session to carry on with an initiative. Every
change of its state is made by `store/mandate_ends.py`, which writes the case of a hold in the
same transaction; every time is the hub's clock.

| Writer | What it does |
|---|---|
| `mandate_give`, and the page's `give_mandate` | Inserts one row, `standing`. The member's other mandate for that initiative ends as `replaced` |
| `mandate_next` | Ends the claimed step, then claims the next one, holds the mandate and opens the hold's case, lifts a hold and closes its case, or ends the mandate as `finished`. Moves `closes_at`, `last_entry`, `last_page_said` and `steps_left` |
| `answer` on the page | "Do this" on the case of a hold closes it and lifts the hold; a `stop` is marked as passed |
| `carry_stop` | `standing` or `held` → `ended`, `withdrawn`, with the door |
| the removal of a member | `ended`, `member_removed` |
| the message sweep and every writer of a case that sweeps | Sets and clears `lost_at`; `standing` → `held`, `session_ended`; past `closes_at` → `ended`, `aged`, with a new case that says so. Then it deletes `ended` rows `case_keep_days` old, with their steps |
| the adoption's load | The laptop's `local` in `machine` becomes its name on the hub |

When a mandate ends, its claimed step becomes `left` and the case of its hold closes: as
`aged` with the mandate, as `answered` or `he_wrote` when the user lifted the hold, and else as
`moved_on`.

## Derivations the schema deliberately has no column for

- **An answering run's scratch directory.** It is `answering_dir() / <answering_run_id>`
  (slice 223, D6 and D12), so `questions.answering_run_id` is its only record. A later
  explicit call reads `answer.json` and `check.json` from the claim's
  `answering_run_id` alone. Do not add a path column: it would be a second source of
  truth.
- **Whether a member answers at all.** Answering has no per-member switch: program
  membership is the opt-in. A repo is opted in by being a member and having the pause
  hook configured, and opted out by not being registered or leaving the hook
  unconfigured. A pause from a directory that is not a member is skipped
  (`resolve_member` returns `NotInProgram`). There is no `answering_enabled` column and
  no `answerer:` section; a second switch would be a second place for the two to
  disagree.
