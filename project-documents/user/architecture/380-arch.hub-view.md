---
docType: architecture
layer: project
project: amoeba
archIndex: 380
component: hub-view
initiative: hub-view
parent: ../project-guides/001-initiative-plan.amoeba.md
dependencies: [240-arch.agent-messaging, 260-arch.the-hub]
relatedSlices: []
riskLevel: medium
audience: [human, ai]
description: Architecture for the hub view, a web page served by the hub where the PM sees everything Amoeba knows and can reach any running agent. It adds a third kind of caller (the PM's browser, acting as the owner), a report each session makes about what it is doing and whether it waits on a person, one definition of "needs you", an activity list read from records that already exist, and a message from the PM to one session. It works with today's sessions and assumes no provider. Revised 20261215 from its architecture review.
dateCreated: 20261215
dateUpdated: 20261217
status: in_progress
---

# Architecture: Hub View

## Overview

The hub holds everything Amoeba knows: programs, members, where each is checked out, live sessions, messages between repos, questions, answers and the PM's recorded words. A person can see almost none of it. `status` and `list` show narrow parts from a terminal, one command at a time, and the rest is visible only to agents through MCP. The PM called the result an inaccessible mystery.

The hub view is a web page, served by the hub, that shows all of it in one place and lets the PM act on what waits for him.

**Scope.** The page and the calls behind it; the browser as a caller, with its own sign-in; what a session reports about itself; the list of what needs the PM; the activity list; the page of what Amoeba knows; and a message from the PM to one running session, with its reply.

**Motivation.** Messaging between agents works and the hub is always up, but the PM cannot watch it work or find what is stuck on him without asking each session. The agent host (400) will add agents that nobody is sitting in front of, and those cannot be run blind. The view comes first, and 400 uses its session report.

**Not in this initiative.** Starting, stopping or tasking an agent (400). Getting a message in front of an agent in the middle of its turn (400). A shared chat (400). Cost and token figures. Reach from outside the LAN. More than one person.

## Design Goals

- **One place.** Everything the hub holds can be reached from the page without knowing a command: who is running where, what waits on the PM, what happened, and what Amoeba is set up to do.
- **What needs the PM comes first.** Every session, run and question that waits on him is in one list, on any provider, and the ones he can clear from the page are cleared there.
- **True or marked old.** Everything shown carries where it came from and how old it is. A session that stopped reporting is shown as silent, never as still working.
- **Any provider.** A session on any MCP client can report and can be written to. A provider's own hooks may make its report more exact; they are never the only way.
- **No hub needed.** A single machine that is not joined gets the same page from its own store.

## Changes to earlier decisions

| Earlier | Now |
|---|---|
| Every caller of the door is a machine with a token (260) | The PM's browser is a caller too, with its own sign-in. It acts as the owner and belongs to no machine. |
| Every write is made by an acting machine, and the record's owner is taken from it (260) | A write is made by an acting machine or by the owner directly. A record written from the page has its owner and no machine. |
| An operation's caller is the member whose checkout the call came from (222, 260) | The caller is a member or the owner. The page's operations accept the owner; `answer` and `dismiss` already mean "the PM decided", so they accept either. |
| An answer came through one of two doors, `cli` or `mcp` (220) | There is a third, the page, and an answer records it. |
| A message's recipient is a member, and delivery is per member (240) | A message from the owner has one session as its recipient, and only that session's `inbox` shows it. Agents still address members and programs, never a session (260). |
| A session row says it is alive, in which repo, on which client and machine (241, 263) | It also names the client process that started it, and has reports of what it is doing. |
| Runs on another machine show as last reported, and a machine reports only when `status` is run there (263) | Each machine reports its runs, and the rules files of its checkouts, while any session there is ticking. |
| A recorded word of the user's is an entry in a session's transcript (271) | It is that, or a message typed into the page. The record says which. |

## Architectural Principles

- **The view reads; it keeps no second copy.** Every panel is worked out from records that already exist, at the moment it is asked for. No log is written beside the records, and no counter is kept of what changed. The one new kind of record with history is the session report, and its rows are the history: the current state is the newest row.
- **The page is one more client of the operations.** Whatever the page shows or does is an operation with a document in and a document out, served through the door like the rest. The same operation called from the CLI gives the same result. Nothing is computed only in the page. "Needs you" in particular is defined once and `status` uses the same definition.
- **A browser can only do what is whole on the hub.** It has no repo, no `cf` and no run files, so it never calls an operation that gathers from a machine. What only a machine can read (its runs, its rules files) is shown as that machine last reported it, with the machine named and the age.
- **The page's reads never wait behind a write.** A read for the page is a read-only transaction on the store. It does not take the hub's call lock, so an open page cannot slow a session's tick or a command, however many panels it shows.
- **One report, several sources.** What a session is doing is one record in one shape. The agent can write it with an MCP tool, which works on any provider. Where a provider has hooks, Amoeba's hooks write the same record with exact turn starts and ends. The record says which source wrote it.
- **Reported is not known.** A report is what an agent or a hook said. The hub checks it only against what it does know: the session's heartbeat. A report older than its limit is shown as old.
- **The PM's words in the page are the PM's words.** A message typed into the page is his, on record with a `said` number, and an agent reads it as it reads what he types in its own session. That is what a browser sign-in is worth, and the sign-in is built to match.
- **The machine door does not change.** Tokens, the pinned certificate and the door version rules stay as 260 set them. A browser never holds a machine's token, and a browser sign-in never sets a wake command or runs an admin command.

## Current State

- The hub is a small web app with three routes: the operation call, the adoption upload and the join exchange. Every call but the join exchange needs a machine's token. It serves no page.
- Every operation call runs one at a time, under one lock, in a write transaction. The store is in WAL mode, so a read-only connection can read while a write is open.
- Its certificate is made by the hub and pinned by each client at join. Host names are not checked. A browser knows nothing of it and will warn.
- Every record's owner is taken from the acting machine, and a write with no acting machine is refused. Operations find their caller from the calling machine's checkout.
- A session row holds a member, a client name, a directory, a machine, a client version, a heartbeat and whether push is confirmed. Nothing says what the session is doing or whether its turn has ended on a question to the PM.
- Claude Code sessions have three Amoeba hooks: the stand-in at turn end, which already tells a closing message that hands something to the user from one that does not, and two that record what the PM types or chooses. They do not write to the session row, and the row does not know which client process it belongs to.
- `status` shows questions, requests, wakes, sessions and runs, for the caller's member or, with none, for every program. Runs and their fate are read from the calling machine's files; another machine's runs are shown as last reported, and that report is written only when `status` runs there.
- Questions waiting on the PM, refused resumes and paused runs with no record are each in `status`. A session that stopped to ask him something is nowhere. A run that paused as `BLOCKED` never reaches Amoeba (issue 55).
- Activity has no single list. Messages, answers, release reports, wakes and recorded words are separate tables, each with its own time column from the hub's clock. Delivery numbers order messages only, and nothing in the store counts changes across tables.
- Messages and deliveries name a member as recipient. `reply` checks that the caller is that member.
- A recorded word of the user's is keyed by a session and a transcript entry.
- The rules Amoeba reads (a repo's CLAUDE.md, AGENTS.md and their imports) are on each machine's disk. The hub sees their text only inside a call that sends it.
- A machine that is not joined runs every operation in the command's own process. Nothing on it stays running.

## Envisioned State

### The page and where it is served

The hub serves the page from the port it already has. The page is a React app (PM, 20261217). Its source lives in this repo and is built when Amoeba is released, and the built files ship inside the package. So the hub image and every installed machine need no Node, and the page fetches nothing from the internet, fonts and icons included.

**How it looks is the PM's, and changes often.** Colors, type, spacing and the shared pieces (a card, a state marker, a list row) are each defined once, apart from the panels that use them and apart from the calls that fetch data. Restyling the page touches no operation and no panel's logic.

On a machine that is not joined, `amoeba view` serves the same page from the same code on the loopback address, on that machine's own store, for as long as the command runs. This is 260's rule that one code path runs in two places, applied to the page.

The page has five parts:

- **Agents.** One card per live session on the hub, grouped by program and then by machine, sorted by state with "waiting on you" first. A card shows the member, the client, the machine, the state, the one line the session last reported, and how old that is. A member in two programs appears under both. A session whose member is in no program is listed under its machine.
- **Needs you.** The one list, described below.
- **Activity.** One list, newest first, described below.
- **What Amoeba knows.** Programs and their members, each member's checkouts by machine, which members depend on which, standing answers, machines with their versions, and for each checkout the rules files Amoeba reads there. The files are listed by path, size and when they last changed, as that machine last reported them. Their text is not sent to the hub or shown.
- **A session's page.** Its reports over time, the runs and questions from its checkout, the PM's recorded words from it, and the message box.

Each part is one read, hub-wide: the owner sees everything, so no read is scoped to a member.

**Keeping the page current.** The page reads the part it is showing again on a short timer, and stops while its tab is hidden. There is no change number and nothing is pushed. This is affordable because of the principle above: the reads are read-only and wait behind nothing.

### The browser as a caller

- **Signing in.** `amoeba view` on any joined machine asks the hub, with that machine's token, for a one-time code, and prints a link that carries it and opens it. The code is good for one sign-in and for a few minutes. The browser presents it at a route of its own, which, like the join exchange, takes no token and answers only a valid code. The hub answers with a browser sign-in, held in a cookie the page's scripts cannot read. A link can be opened on another device on the LAN, a phone included.
- **Where sign-ins live.** Codes and sign-ins are two new tables in the store, each holding a hash and never the value, so a restored or restarted hub keeps its sign-ins. The hub's sweep, which already removes old call results, invites and recorded words, is extended to remove expired codes and sign-ins.
- **How long it lasts.** A sign-in ends a set time after it was made. The time is a required setting beside the hub's other limits, with no default in code. It is checked against the hub's clock each time the sign-in is used, which needs no write, so a sign-in past its time is refused whether or not the sweep has removed it yet. There is no separate limit for time without use, because keeping one would make every read of the page a write. `amoeba view --sign-out-all` ends every browser sign-in at once.
- **The certificate.** The browser reaches the hub over the hub's own certificate, which no browser trusts and whose name does not match the hub's address. `amoeba view` prints the certificate's fingerprint beside the link, so the PM can compare it with what the browser's warning shows before accepting it, once per browser. The machine door's pinning is untouched.
- **Who is acting.** A call with a sign-in acts as the owner, with no machine. Records it writes carry the owner. Work that only a machine can do because of it (a resume after an answer) is claimed by that machine at its next call, as when the PM answers from another machine today.
- **What a sign-in can do.** Every read the page needs, and these writes: answer or dismiss a waiting question, write to a session and cancel that message, and mark what was decided while away as read. Everything else stays with the CLI. It cannot set a wake command, add or remove members or machines, or run an admin command.
- **Requests that change something** must come from the hub's own page. Two things enforce it, and both must hold: the cookie is marked so the browser does not send it with a request another site started, and the hub refuses a writing request whose `Origin` is not its own address. So a page elsewhere cannot act through an open sign-in.
- **On a machine that is not joined** the page is served on loopback only and uses the same one-time code, kept in that machine's store, so another user on that machine cannot open it.

### What a session reports

A report is a row tied to a session: a state, one line of what it is doing, when it was written on the hub's clock, and which source wrote it. Reports are only ever added. A session's current state is its newest report, by the store's own row order, so two sources writing at once cannot leave the state and the history in disagreement.

- **States.** Working. Waiting on a person. Idle, meaning its turn ended and it asked nothing. A session that has never reported has no state and is shown that way.
- **The agent's own report.** `amoeba-mcp` gains one tool for it, and the server's instructions say when to call it: when starting a piece of work, and before ending a turn that hands something to the user. This is the only source every provider has. It costs one tool call and one small write each time, which is why it is asked for at those two moments and not at every step.
- **Hooks, where a provider has them.** Amoeba's Claude Code hooks already run at the start and end of every turn. They write the same record: working when the PM's prompt arrives, and at turn end waiting or idle, by the stand-in's existing test of whether the closing message hands something to the user. When the stand-in settles the hand-off and sends the agent back to work, the state stays working.
- **Which session the agent's report belongs to.** `amoeba-mcp` already has an id of its own for its session row and sends it with every call. The tool's report goes to that row. No provider's session id is involved.
- **Which session a hook's report belongs to.** `amoeba-mcp` and a hook are both started by the same client process. The session row records that process, and a hook sends the processes above it; the hub ties the report to the live session on that machine with the same client process. Two sessions in one checkout are two client processes, so their reports cannot merge. A hook report that matches no live session is refused and written to the hook's log. It never becomes a card of its own. Read on the PM's laptop 20261215: seven `amoeba-mcp` processes, each the direct child of a different `claude` process, and a command that session runs has that same `claude` process as its parent.
- **Every report ends.** Reports belong to their session row. When the row goes, at exit or when its heartbeat goes stale, the session leaves the board. A "working" report older than a set limit is shown as silent since that time. Nothing waits on a person to clear it. Report rows are pruned with the store's other rows at `prune_after_days`.
- **In the terminal.** `status` shows each session's state and line beside the session it already lists.
- **For 400.** A hosted agent reports through the same tool or the same record. Nothing in the report names a provider's feature.

### Machines report what only they can read

Each machine sends the hub its Squadron runs, as `status` gathers them today, and for each of its checkouts the rules files Amoeba reads there. It does this without anyone running a command:

- A tick's reply already says when the machine has work to start. It says the same when the machine's report is due, which is when the newest one is older than a set interval.
- A session that sees this claims the report as other machine work is claimed, with a time limit, so one session per machine reads the files and sends them, however many are ticking.
- A machine with no session running sends nothing, and what it last sent is shown with its age.
- The hub keeps one report per machine, the newest, as it keeps a machine's runs today. A new report replaces the old one, so nothing accumulates, and removing the machine removes it.

### Needs you

One read, defined once, that lists everything waiting on the PM:

- a question no rule settled, waiting for his answer;
- an answered question whose resume was refused, with the reason;
- a paused run Amoeba has no record of, as its machine last reported it;
- a session whose newest report is "waiting on a person", with its line;
- a message from the PM to a session that could not be delivered (below).

Each entry names its machine and member and says how it is cleared. A waiting question is answered or dismissed on the page; the page says which machine the run is on and when it last called. A waiting session is answered in its message box or in the session itself. A refused resume and an unrecorded paused run each name the command and the machine to run it on. An undelivered message is sent again or dropped on the page.

### Activity

One list across everything, read from the records behind it: requests and notes between repos and what became of each, answers Amoeba gave and what it declined, the PM's own answers and standing answers, releases reported, wakes and their outcomes, sessions' reports, and the PM's recorded words.

- **Order.** Each kind has one time column from the hub's clock. The list is ordered by that time, then by kind, then by the row's own id, which is a total order that does not change as rows are added. A page of the list is read from one position in that order (a time, a kind and an id), and that one position says where every kind resumes.
- **Filters.** By program, member, machine or kind. Each kind says which members a row belongs to, from its own columns or from the record it hangs from (an answer from its question's run). Only some kinds happen on a machine (wakes, session reports, recorded words); the others are left out when a machine is chosen.
- **Cost.** Each kind is read by its time column, which is indexed, for one page at a time, and the pages are merged. No table is added that every write must also write to.

Every line links to the record it came from. Text that another repo's agent wrote is shown as text and never run or followed, as in 240.

### Writing to a session

- **Sending.** From a session's page the PM writes a message to that one session. It is a new kind of message beside the request and the note: its sender is the owner and its recipient is one session. It is recorded as his words with a `said` number, whose record names the page as its source. Deliveries name a member today, and every session of that member reads them. A delivery of this kind also names the session, and a session's tick and `inbox` read their member's deliveries that name no session or name their own. So only that session's `inbox` and push show the message, as from the user, with the record.
- **When it is seen.** The page says, before he sends, what 240 already knows: whether this session has confirmed push, in which case the client is told at once, or will see it only when it next checks its inbox. Getting it in front of an agent that is in the middle of a turn, on every provider, is 400's work.
- **The reply.** The agent answers with `reply`, which accepts the session the message was sent to as its caller. The answer is shown under the message on the session's page and in the activity list.
- **How it ends.** A message ends when it is replied to, when the PM cancels it on the page, when it expires as a request does, or when its session ends first. In the last case it is closed as undelivered and listed under "Needs you" with its text, where the PM sends it to another session of that member or drops it. Nothing is redelivered by itself, because a message to one agent in the middle of one conversation may mean nothing to another.
- **No session, no box.** A member with no live session has nothing to write to here. Reaching it is `send` between repos with a wake, as today, or 400's hosted agents.

## Operator walkthrough

Done as the PM running it.

1. **Start.** After upgrading the hub and this machine, `amoeba view` prints a link and the certificate's fingerprint and opens the browser. The browser warns about the certificate; the PM compares the fingerprint and accepts. The page opens on the agents board.
2. **Normal path.** Seven sessions are open across two machines. Each is a card under its program and machine. Claude Code sessions show working or waiting within a moment of each turn's start and end. A session on a client with no hooks shows what its agent last reported, with its age, or "no report" if it never called the tool.
3. **Something waits.** A pipeline run pauses on a question nothing settles. It is at the top of "Needs you". The PM answers on the page. The page says the run is on the desktop, which last called a minute ago, and the run resumes at the desktop's next tick. The entry goes.
4. **A session asked him something.** Its card moves to "waiting on you" with the question's first line. He opens its page, types the answer, and is told the session has confirmed push. The agent's reply appears under his message. The message has a `said` number, and a peer the agent passes the decision to can check it.
5. **He writes to a session that then closes.** The message is closed as undelivered and appears under "Needs you" with its text. He sends it to the member's other session, or drops it there.
6. **A machine goes to sleep.** Its sessions' heartbeats go stale and their cards go, as their rows do today. Its runs stay listed as last reported, with the machine named and the age growing. Nothing claims they are current.
7. **An agent stops reporting.** Its session is alive but its "working" report is old. The card says silent since that time. When the session ends, the card goes.
8. **The hub is down.** The page says it cannot reach the hub and keeps asking. When the hub is back, a sign-in that has not expired still works, because sign-ins are in the store.
9. **A sign-in expires, or a link is opened late.** The page says so and names `amoeba view`. A used or expired code signs nobody in.
10. **A laptop left open somewhere.** `amoeba view --sign-out-all` from any joined machine ends every browser sign-in.
11. **A machine joined but not upgraded.** Its sessions appear without reports, and its runs as last reported by `status` there, until it is upgraded. The machines list shows it is behind, as today.
12. **One laptop, no hub.** `amoeba view` serves the page on loopback until the command is stopped. Everything above works on the local store. With the command stopped there is no page and nothing is left running.
13. **Undo.** The view adds tables and files and changes no existing record. Not opening it leaves Amoeba as it was. `--sign-out-all` clears its sign-ins, and the report tool can be left uncalled.

Dead ends found: none. Two limits, stated in the design. A session on a client with no hooks is only as current as its agent's last report, and the card shows the age. A message to a session is seen when that client next looks, and the page says which case applies before he sends.

## Technical Considerations

- **A report depends on the agent.** On a client with no hooks, "waiting on a person" is known only if the agent called the tool before stopping. Instructions make this likely, not certain. The design does not hide this: age and source are on every card.
- **The client process as the tie.** Tying a hook to a session by their shared client process needs no provider's session id, so it holds for any client that starts both. A client may start a hook under a shell, which is why the hook sends every process above it and not only its parent. A process id can be reused after a session ends; the tie is made only to a live session row on the same machine, which bounds it. The slice checks the real process trees of the clients the PM uses before relying on it.
- **The browser and the certificate.** The hub's certificate was built for pinning. A browser warns on every new device, and comparing a fingerprint by eye is the only check. A certificate that named the hub's address would make the warning exact, but changing the certificate breaks every joined machine's pin, so it is not done here.
- **What a browser sign-in is worth.** It can answer questions, which become precedent, and write to sessions as the PM, which agents act on. It is kept out of script's reach, tied to the hub's own page for writes, short-lived, and ended by one command. It cannot reach wake commands, so it cannot start a command on any machine.
- **Acting without a machine.** Every table requires an owner, taken today from the acting machine, and operations find their caller from a checkout. Acting as the owner is a second way in to both, made in one place each. It is the first use of 260's owner seam, and it stays one owner.
- **Widened lists.** The store checks the door an answer came through, the kinds of message and the source of a recorded word against fixed lists. Each gains a value, by the store's established way of rebuilding a checked column.
- **The door version, and the order it forces.** New calls and new request fields leave it alone. `status` gaining a session's state, and `inbox` gaining a message from the user, are new keys in existing results, which a client refuses. Each of those slices changes the door version and is released hub first, then every machine, as 271 was. The slice plan carries this as a stated dependency.
- **Reads outside the call lock.** Today every call takes the one lock and a write transaction. The page's reads are the first that do not. They use their own read-only connection, which never runs a migration, and nothing they call may write, the sweep included.
- **Issue 55.** A run that pauses as `BLOCKED` never reaches Amoeba, so it cannot appear under "Needs you" as a question. A machine's report includes paused runs Amoeba has no record of, which `status` already finds, so it appears as one of those. The slice re-reads the issue before relying on this.
- **Building the page.** Releases run `uv build` in CI, with no Node step today. The publish job gains one that builds the page first, and a build with no page in it fails, so a release can never ship without one. `uv build` makes the wheel from the source archive, so the built files must be in both. They are not committed. The Python checks and tests run without Node; the page's own checks and tests are a separate CI job.
- **Working on the page.** Seeing a style change must not take a release or a restart of the hub. The app's development server runs on the developer's machine and passes calls to a local `amoeba view`, or to fixture data that covers every state a card can be in. The check that a writing request comes from the hub's own page stays on; the development server presents itself as that page.
- **Testing.** The page's calls are operations and are tested as the others are, in process against a throwaway store. The live fixture with one hub and two client homes covers sign-in, a report from each source, and a message to a session with its reply. The page itself is tested in a real browser against that fixture. A load test, as the Python rules require for network code, runs open pages reading while sessions tick and commands write, and asserts no tick is slowed.

## Anticipated Slices

Provisional. The first two can be built in either order; the rest need both. Two change the door version and are released hub first: the session report, for `status`, and writing to a session, for `inbox`.

- **Session report.** The report rows, the MCP tool and its instructions, the Claude Code hooks as a second source, the client process on the session row and the tie, silence and pruning, and the state in `status`.
- **The browser door.** `amoeba view`, the one-time code and its route, the two tables and the sweep, sign-ins and their end, acting as the owner, reads outside the call lock, the React app, its build in the release and its development set-up, the shared look, the same page on loopback for a machine that is not joined, and a first page that shows machines and sessions.
- **Agents and needs you.** The hub-wide board by program, machine and state, the session's page, the one "needs you" read (used by `status` too), answer and dismiss from the page with the page as an answer's door, and machines reporting their runs on the tick.
- **Activity.** The merged list, its order, filters and paging, and links to each record.
- **What Amoeba knows.** Programs, members, checkouts, dependencies, standing answers, machines, and the rules files each machine reports for its checkouts.
- **Writing to a session.** The message from the owner to one session, its `said` record from the page, delivery and push to that session only, `reply` from it, cancelling, and how an undelivered one ends.

## Related Work

- `001-initiative-plan.amoeba.md`, initiative 380: the scope this starts from. Initiative 400 uses the session report and shows its agents here.
- `260-arch.the-hub`: the door, tokens, the certificate, the door version, the owner, work that belongs to a machine, sessions across machines, and the rule that the hub never reads a client's disk.
- `240-arch.agent-messaging`: messages, delivery, push and push confirmation, presence, and expiry, which the message to a session reuses.
- Slice 271 (the user's words on record): `said`, which the PM's messages from the page are recorded with.
- Initiative 320 (the stand-in): its turn-end hook's test of whether a closing message hands something to the user is the hook's "waiting on a person".
- `notes/006-long-running-agents.amoeba.md`: observability as a need of long-running agents.
- Claude Code Agent Monitor: ideas for the layout only (cards, the board by state, the activity list, the session page). None of its code is used; it reads one provider's files.
- Issue 55 (`BLOCKED` pauses never reach Amoeba).
- `user/reviews/380-review.arch.hub-view.md`: the review this revision answers.
- `docs/cli-contract.md`, `docs/mcp-server.md`, `docs/store-contract.md`, `docs/hub-setup.md`: the contracts this changes.
