---
docType: slice-plan
layer: project
project: amoeba
parent: user/architecture/380-arch.hub-view.md
archIndex: 380
component: hub-view
audience: [human, ai]
description: Slice plan for Amoeba initiative 380. The browser door and the React page first; then what a session reports about itself; then the agents board; then the list of what needs the PM, with answering from the page; then the activity list; then the page of what Amoeba knows; then writing to a session.
dateCreated: 20261217
dateUpdated: 20261217
status: not_started
---

# Slice Plan: Hub View

## Parent Document

`380-arch.hub-view.md`

## Planning Context

Architecture-level. Initiative 260 left one hub, a door that machines call with a token, and sessions listed across machines. This plan adds a page a person opens in a browser. Four things shape it:

- **A real page comes first.** The first slice ends with a page the PM can open on his hub and restyle. Every slice after it adds something he can see, or the data the next one shows.
- **The look is the PM's and will change throughout.** The first slice defines it in one place and sets up live editing, so restyling never waits on a slice. No slice's success depends on a final look.
- **Every panel is an operation first.** Each slice adds the read or write as an operation, tested in process, then the panel that shows it. The CLI gets the same result. What a program reports about itself, such as a session's state, is a step and not an operation, because no person calls it.
- **Three slices change the door version:** 381, 383 and 386. Each adds keys or values to results that older clients refuse, so its release goes to the hub first, then to every machine. The others only add calls, and 382 also adds an optional field to a step's request, which an older hub refuses, so it goes to the hub first too.

Slice numbers are execution order. The first slice takes the plan's index (380).

## Foundation Work

1. [x] **(380) Browser Door** — The PM opens a page served by his hub, signed in.
   - **Signing in.** `amoeba view` asks the hub for a one-time code, prints the link and the certificate's fingerprint, and opens the browser. The code has a route of its own and gives a sign-in held in a cookie scripts cannot read. Codes and sign-ins are two new tables holding hashes. The sign-in's length is a required setting, which `amoeba hub init` adds to an existing hub's file as it does other new keys. `amoeba view --sign-out-all` ends every sign-in. The sweep removes what has expired.
   - **Reading as the owner.** A call with a sign-in acts as the owner, with no machine, and can reach only the operations listed for the page. Its reads use a read-only connection outside the hub's call lock.
   - **The React app.** Its source, its build in the release, the built files in both the wheel and the source archive, and a CI job for its own checks and tests. A package build with no page in it fails.
   - **The look.** Colors, type, spacing and the first shared pieces, each defined once, in light and dark. The starting point is the PM's manta-templates components.
   - **Working on it.** A development server with live changes, against a local `amoeba view` or against fixture data.
   - **The first page.** Machines with their versions and last call, and live sessions by program and machine, read again on a timer that stops while the tab is hidden.
   - **No hub.** On a machine that is not joined, `amoeba view` serves the same page on loopback until it is stopped.

   **Value:** User value. The PM sees his machines and sessions in a browser, and has a page to shape.
   **Success Criteria:**
   - From a fixture client, `amoeba view` gives a link that signs a real browser in and shows both fixture machines and their sessions.
   - A used, expired or wrong code signs nobody in, and the page names `amoeba view`. `--sign-out-all` ends an open page's sign-in at its next read. A sign-in survives a hub restart.
   - A sign-in is refused on every operation not listed for the page, admin and wake-command calls included. A machine's calls behave as before.
   - A package built by the release steps and installed where there is no Node serves the page, which requests nothing from any other host.
   - With pages open and reading, the load test shows no session tick slowed past its bound.
   - The same page works on loopback on a machine with no hub, and nothing is left running when the command stops.

   **Dependencies:** 260 to 271 (complete).
   **Interfaces:** Provides the sign-in, the owner as a caller for reads, read-only reads, the app and its build, the shared look and the fixture data. Every later slice adds panels to this page.
   **Risk Level:** High. It is a new way into the hub and adds a second toolchain to the release.
   **Relative Effort:** 5

## Feature Slices (in implementation order)

2. [ ] **(381) Session Report** — A session says what it is doing and whether it waits on a person.
   - **The record.** Report rows tied to a session: working, waiting on a person, or idle; one line of text; the hub's time; and the source. The newest row is the current state. Rows are pruned at `prune_after_days`.
   - **Any agent.** One new MCP tool, and the server's instructions on when to call it: when starting a piece of work, and before a turn that ends by handing something to the user.
   - **Claude Code hooks.** Amoeba's hooks write the same record when the PM's prompt arrives, at turn end, and while a question dialog or a permission prompt is open. `amoeba init` installs what is new, and `--remove-hooks` removes it.
   - **The tie.** The session row records its client process, and a hook's report goes to the live session on that machine with the same one. A report that matches none is refused, and logged when its repo is a member.
   - **Silence.** A "working" report older than a set limit is shown as silent since that time.
   - **Where it shows.** `status`, and the sessions on the first page.

   **Value:** User value. The PM can tell which sessions are working and which stopped to ask him something.
   **Success Criteria:**
   - A session on a client with no hooks reports through the tool, and its state and age show in `status` and on the page.
   - In a live Claude Code session the state goes to working at a prompt, to waiting at a closing question or an open dialog, and to idle at a turn that asks nothing. When the stand-in sends the agent back to work, it stays working.
   - Two sessions in one checkout keep separate states.
   - An old "working" report shows as silent. A session that ends takes its state off the board.
   - A hook that cannot reach the hub does not hold up or fail the user's turn.

   **Dependencies:** [380] for the page, and for the migration that this slice's follows.
   **Interfaces:** Provides the session report, which 382, 383 and 384 read and initiative 400 uses. Changes `status` and the door version.
   **Risk Level:** Medium. The hooks run on every turn.
   **Relative Effort:** 4

3. [ ] **(382) Agents Board** — One card per live session, and a page for each.
   - **The board.** Cards grouped by program and then by machine, and a view by state with "waiting on you" first. A card shows the member, client, machine, state, line and age. A member in two programs is under both, and a session in no program is under its machine.
   - **The session's page.** Its reports over time, the questions and runs from its checkout, and the PM's recorded words from it. It is one new operation, `session`, which the CLI and MCP have too.
   - **The tie to his words.** A hook's report also names the client's conversation, which is what recorded words are stored under.

   **Value:** User value. The main view the PM keeps open.
   **Success Criteria:**
   - With fixture sessions in every state, across two machines and two programs, each is on the right card in the right place.
   - A session that reports waiting moves to the first column at the next read, with no reload.
   - A session with no report, a silent one and one on a machine that is behind each look different from a working one.
   - The session's page shows only that session's reports and words when a second session is open in the same checkout.
   - The board can be used on a phone's width.

   **Dependencies:** [380, 381]
   **Interfaces:** Provides the card, the order of states and the session's page, which 383 and 386 add to, and the conversation on a session report, which 384 can use.
   **Risk Level:** Low
   **Relative Effort:** 3

4. [ ] **(383) Needs You** — Everything waiting on the PM in one list, cleared from the page where it can be.
   - **The read.** One new operation, `needs_you`, which the CLI and MCP have too, and which `status` uses for its scope: questions waiting for his answer, refused resumes, paused runs with no record, and sessions waiting on a person. Each entry names its machine and member and how it is cleared.
   - **Answer and dismiss.** The first writes from the page. The owner can make them with no machine, an answer records the page as the way it came, and a writing request must come from the hub's own page.
   - **Runs without a command.** Each machine reports its runs while a session there is ticking, and when an `amoeba` command is run there. One session at a time claims the report, at a set interval. A report also closes the questions whose run has moved on, as `status` does.

   **Value:** User value. The PM clears what is stuck on him from one place.
   **Success Criteria:**
   - Each kind of entry appears from a fixture, names the right machine, and goes when it is cleared.
   - A question answered on the page resumes its run on the fixture machine that holds it, and the page says which machine that is and when it last called.
   - A run that pauses on a machine where nobody runs `status` appears within the interval and the time of one report. With several sessions ticking there, one reads and sends the files.
   - A run that paused on a `BLOCKED:` line appears as a paused run, with the command to handle it.
   - A writing request with another site's `Origin` is refused.
   - `status` and the page list the same entries.

   **Dependencies:** [381, 382]
   **Interfaces:** Provides writes as the owner and the machine report, which 384 to 386 use. Changes `status`, the values an answer's door can have, and the door version.
   **Risk Level:** Medium. The page starts making decisions that become precedent.
   **Relative Effort:** 4

5. [ ] **(384) Activity** — One list of what happened, across everything.
   - **The list.** Requests and notes and what became of them, Amoeba's answers and declines, the PM's answers and standing answers, releases, wakes, session reports and the PM's recorded words, newest first by the hub's clock.
   - **Reading it.** Filters by program, member, machine and kind, a page at a time, each line linking to its record.
   - **While he was away.** The decisions since his marker are set apart, and he can mark them read from the page.

   **Value:** User value. The PM can see what his agents and Amoeba did without asking them.
   **Success Criteria:**
   - Every kind appears from a fixture in the right order, including rows with the same time.
   - Reading further pages while new rows arrive repeats and skips nothing.
   - Each filter, and two together, return only matching rows.
   - Text written by another repo's agent that contains markup is shown as text.
   - Marking decisions read on the page moves the same marker the CLI uses.

   **Dependencies:** [380, 381, 382, 383]
   **Interfaces:** Consumes the session reports and writes as the owner. Provides the list, which 386 adds a kind to.
   **Risk Level:** Medium. It merges tables that share no common shape.
   **Relative Effort:** 3

6. [ ] **(385) What Amoeba Knows** — How Amoeba is set up, readable in one place.
   - **The panel.** Programs and their members, checkouts by machine, which members depend on which, standing answers, and machines with their versions.
   - **Rules files.** The machine report gains, for each checkout, the rules files Amoeba reads there: path, size and when each last changed. Their text is not sent.

   **Value:** User value. The PM can check what Amoeba is working from, and spot a repo that is missing or set up wrong.
   **Success Criteria:**
   - Two programs that share a member, with checkouts on two machines, show correctly, dependencies included.
   - A standing answer set or withdrawn in the CLI shows at the next read.
   - A checkout's list matches the files Amoeba reads there, imports included, with the machine and age shown. A test proves no rules text leaves the machine.
   - A member with no checkout, and a machine that is behind, are visibly marked.

   **Dependencies:** [380, 382, 383, 384]
   **Interfaces:** Extends the machine report.
   **Risk Level:** Low
   **Relative Effort:** 3

7. [ ] **(386) Writing to a Session** — The PM writes to one agent from its page and reads the reply there.
   - **The message.** A new kind, from the owner to one session, recorded as his words with a `said` number that names the page as its source. Only that session's `inbox` and push show it.
   - **Before he sends.** The page says whether the session will be told at once or will see the message when it next checks.
   - **The reply.** The agent answers with `reply` and the new action `answer`, shown under the message and in the activity list.
   - **The end.** Replied to, cancelled, expired, or closed as undelivered when the session ends first. An undelivered one is listed under "Needs you", where the PM sends it to another session of that member or drops it.

   **Value:** User value. The PM can reach any running agent without finding its window.
   **Success Criteria:**
   - A message to one of two sessions in the same checkout reaches only that one, and its reply shows under the message.
   - A live Claude Code session with push confirmed is told of the message and replies.
   - `said` with the message's number gives his words and the page as their source, from another repo's session too.
   - Each of the four ends is reached in a fixture, and nothing is sent again by itself.
   - An agent cannot send this kind of message or address a session.

   **Dependencies:** [382, 383, 384, 385]
   **Interfaces:** Changes `inbox`, `reply`, `said`, `needs_you`, `status`, `session`, `activity`, the session tick and the door version. Its two writes are calls only the page has. Initiative 400 builds on it to reach an agent in the middle of a turn.
   **Risk Level:** Medium. Agents act on these messages as the PM's own words.
   **Relative Effort:** 4

## Integration Work

None of its own. Each slice updates the contracts it changes (`docs/cli-contract.md`, `docs/mcp-server.md`, `docs/store-contract.md`, `docs/config-contract.md`, `docs/hub-setup.md`) and adds its path to the live fixture.

## Implementation Order

`380 → 381 → 382 → 383 → 384 → 385 → 386`

- **Dependencies.** 381 comes after 380: its migration follows 380's, and it adds its state to the page. 385 uses 382's page and the programs read of 384, and its migration follows 384's. 386 needs only its migration, which comes before 386's own.
- **Risk.** 380 is first because every later slice trusts its sign-in and its build.
- **Value.** After 383 the PM can see who waits on him and clear most of it. 384 to 386 widen that.

## Notes

- **Fixtures, not real use.** No slice waits on the PM using the page. The two-machine fixture is one hub and two client homes on one computer.
- **Checked when designed.** 381 re-reads the process tie on each client the PM uses (read 20261215 for Claude Code in VS Code) and which hook events Claude Code offers. 383 re-reads issue 55, which stays open: the page shows a `BLOCKED` pause, and judging one is that issue's own work.

## Future Work

Living backlog; entries may be added during slice design, task breakdown, or implementation.
