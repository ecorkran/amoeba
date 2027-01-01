import { QueryClientProvider } from "@tanstack/react-query";
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { loadFixture } from "../../dev/fixture-server.ts";
import { hrefOf } from "../address/addresses";
import { DraftsProvider } from "../answer/drafts";
import { CALL_PATH_PREFIX, READ_INTERVAL_MS } from "../data/constants";
import { needsYouViewSchema } from "../data/needs-you-schemas";
import { replyEnvelopeSchema } from "../data/schemas";
import { createQueryClient } from "../data/use-reads";
import { MessageDraftsProvider } from "../message/message-drafts";
import { done, refused } from "../testing/fake-hub";
import { elapse, follow, open, resetPage, settle, signedInHub, startClock } from "../testing/open-page";
import { countOf } from "../testing/page-hub";
import { caseEntryBody, entryRunBody, needsYouBody, questionEntryBody, reportedMachineBody } from "../testing/samples";
import { NeedsYouPage } from "./NeedsYouPage";

const NEEDS_YOU_PATH = CALL_PATH_PREFIX + "needs_you";
const LIST_PATH = CALL_PATH_PREFIX + "list";
const HREF = "#/needs-you";

beforeEach(startClock);
afterEach(resetPage);

function show(body: unknown): void {
  const read = { data: needsYouViewSchema.parse(body), hubTime: new Date("2026-12-21T12:00:00Z"), receivedAt: 0 };
  render(
    <QueryClientProvider client={createQueryClient()}>
      <DraftsProvider>
        <MessageDraftsProvider>
          <NeedsYouPage read={read} mandates={undefined} failed={false} board={{ kind: "board", layout: "program" }} />
        </MessageDraftsProvider>
      </DraftsProvider>
    </QueryClientProvider>,
  );
}

function showFull(): void {
  const { needsYou } = loadFixture("full");
  if ("drop" in needsYou) throw new Error("the full set drops the read");
  const envelope = replyEnvelopeSchema.parse(needsYou.body);
  if (envelope.outcome !== "done") throw new Error("the full set refuses the read");
  show(envelope.result);
}

function part(name: string): HTMLElement {
  return screen.getByRole("region", { name });
}

/** The entries as they stand on the page; an entry's own facts are lists inside it. */
function entries(): HTMLElement[] {
  return Array.from(part("Needs you").querySelectorAll<HTMLElement>("section > ul > li, details > ul > li"));
}

/** The entry of a case. */
function caseEntry(number: number): HTMLElement {
  const href = hrefOf({ kind: "activity_record", record: `case:${number}` });
  const entry = entries().find((each) => each.querySelector(`a[href="${href}"]`) !== null);
  if (entry === undefined) throw new Error(`case ${number} is not listed`);
  return entry;
}

function machine(name: string): HTMLElement {
  const row = within(part("Machines")).getByText(name).closest("li");
  if (row === null) throw new Error(`${name} is in no row`);
  return row;
}

test("each part is shown under its heading, its entries in the hub's order", () => {
  showFull();
  const messages = ["your message was not answered", "your message was not answered"];
  const cases = Array.from({ length: 9 }, () => "question");
  // The fifth is a held mandate: after what stalls a run, before what stalls a session.
  const decide = ["question", "answer refused", "question", "question", "question", "session waiting", ...messages, ...cases];
  const kinds = [...decide, "question", "paused run", "paused run", "question", "question", "session waiting"];
  expect(within(part("You decide")).getAllByText(/^(?:question|session waiting)$/)).toHaveLength(14);
  expect(part("Ready to release")).toHaveTextContent("Amoeba recommends: Release 0.9.1.");
  expect(part("Only you can do")).toHaveTextContent("Log in to the package index");
  const folded = screen.getByText("Waiting, with nothing asked (1)").closest("details");
  expect(folded).not.toHaveAttribute("open");
  expect(folded).toHaveTextContent("The index is rebuilt.");
  expect(entries()).toHaveLength(kinds.length);
  entries().forEach((entry, place) => {
    expect(entry).toHaveTextContent(new RegExp(`^${kinds[place] ?? ""}`));
  });
});

test("a question names its member, machine, age, run, slice and why it waits", () => {
  showFull();
  const [removed, , question] = entries();
  expect(question).toHaveTextContent(/squadron.*on laptop.*1h ago.*Which one stands\?/);
  expect(question).toHaveTextContent("reason: answerer_declined: the plan names both");
  expect(question).toHaveTextContent(/run-20261219-p5-90 · 90 retries · \/Users\/manta\/repos\/squadron · manta/);
  expect(question).toHaveTextContent("Run on any machine:");
  expect(removed).toHaveTextContent("its machine was removed");
});

test("a waiting session names the window to answer in, links to its page, and has no command", () => {
  showFull();
  const session = entries()[5];
  expect(session).toHaveTextContent("Answer it in that session: claude-code on desktop, /home/manta/repos/amoeba");
  expect(session?.querySelector("a")).toHaveAttribute("href", "#/session/session-1");
  expect(session?.querySelector("code")).toBeNull();
});

test("an undelivered message says what is known of it, has its texts, and no command", () => {
  showFull();
  const [first, second] = entries().slice(6);
  expect(first).toHaveTextContent(/trading.*on desktop.*You wrote:Quote both sides/);
  expect(second).toHaveTextContent(/amoeba.*This session ended before it answered\. It may have read this\.said 396/);
  expect(second).toHaveTextContent(
    "amoeba asked:Which name should the flag have?You wrote:Use the second name. The first one is taken.",
  );
  expect(second?.querySelector("code")).toBeNull();
});

test("a refused resume has the answer, why it was refused, and its command with the machine to run it on", () => {
  showFull();
  const refusedResume = entries()[1];
  expect(refusedResume).toHaveTextContent("your answer: Yes, up to two ticks.");
  expect(refusedResume).toHaveTextContent("refused: sq run --resume exited 1");
  expect(refusedResume).toHaveTextContent(
    "Run on desktop:cd '/home/manta/repos/trading bot' && amoeba handle-pause run-20261221-p4-trading",
  );
});

test("a paused run has why it stopped and its resume command; one with no member says what is wrong", () => {
  showFull();
  const [blocked, lost] = within(part("Only you can do")).getAllByRole("listitem").filter((item) => entries().includes(item));
  expect(blocked).toHaveTextContent("BLOCKED: publishing the package needs a credential");
  expect(blocked).toHaveTextContent("stopped at: awaits_human");
  expect(blocked).toHaveTextContent(/Run on laptop:cd .* && sq run --resume run-20261221-p6-377/);
  expect(lost).toHaveTextContent(/no member.*time not recorded/);
  expect(lost).toHaveTextContent("problem: its directory is gone");
  expect(lost).not.toHaveTextContent("stop reason not recorded");
});

test("a paused run with neither a text nor a problem says its reason is not recorded", () => {
  const run = entryRunBody({ paused_at: null, pipeline: "p6-implement" });
  show(needsYouBody({ entries: [questionEntryBody({ kind: "paused_run", text: null, run })] }));
  expect(entries()[0]).toHaveTextContent("stop reason not recorded");
});

test("a case has what Amoeba recommends, why it is the PM's, what was looked at, and where all of it is", () => {
  const session = { session_id: "session-1", client: "claude-code", directory: "/tmp" };
  const lookedAt = [
    { name: "git_history", known: true, fact: "3 commits since v0.26.8" },
    { name: "ci_runs", known: false, fact: "" },
  ];
  show(needsYouBody({ entries: [caseEntryBody({}, { session, looked_at: lookedAt })] }));
  const entry = caseEntry(21);
  expect(entry).toHaveTextContent(/^question.*Should the page keep the old layout\?/);
  expect(entry).toHaveTextContent("Amoeba recommends: Use the new layout.");
  expect(entry).toHaveTextContent("why it is yours: The layout is a matter of taste.");
  expect(entry).toHaveTextContent("looked at: git_history · 3 commits since v0.26.8 ci_runs told nothing");
  expect(entry).toHaveTextContent("stalled: that session waits");
  expect(within(entry).getByRole("link", { name: "the session" })).toHaveAttribute("href", "#/session/session-1");
  expect(within(entry).getByRole("link", { name: "the whole case" })).toBeVisible();
});

test("a held mandate says what is stalled, and one whose session is gone how to start it again", () => {
  showFull();
  expect(entries()[4]).toBe(caseEntry(21));
  expect(caseEntry(21)).toHaveTextContent("Stopped before 324, as you asked. Go on with its design?");
  expect(caseEntry(21)).toHaveTextContent("why it is yours: carrying on has stopped");
  expect(caseEntry(21)).toHaveTextContent("stalled: carrying on with 320, 8 steps left");
  const gone = caseEntry(22);
  expect(part("Only you can do")).toContainElement(gone);
  expect(gone).toHaveTextContent("stalled: carrying on with 140, 1 step left");
  expect(gone).toHaveTextContent(
    "Run on laptop:cd /home/manta/repos/atlas && claude --resume conversation-22 'Carry on with initiative 140.'",
  );
});

test("a mandate whose plan was not looked at yet names its initiative alone", () => {
  const mandate = { mandate: 3, initiative: 320, step: null, steps_left: null };
  show(needsYouBody({ entries: [caseEntryBody({ stalls: "mandate" }, { mandate })] }));
  expect(within(caseEntry(21)).getByText("stalled:").closest("li")).toHaveTextContent(/^stalled: carrying on with 320$/);
});

test("a case with no session, or that was not judged, says so", () => {
  showFull();
  expect(caseEntry(8)).toHaveTextContent("why it is yours: not judged: cf failed, so its member is not known");
  expect(caseEntry(8)).toHaveTextContent("nothing is told: the session that asked is not running.");
  expect(within(caseEntry(8)).queryByRole("link", { name: "the session" })).toBeNull();
  expect(caseEntry(8)).not.toHaveTextContent("Amoeba recommends");
  expect(caseEntry(17)).toHaveTextContent(
    "why it is yours: not judged: the check of the decision failed: the check gave no reply within 20 seconds",
  );
  expect(caseEntry(11)).toHaveTextContent("Amoeba recommends: Keep the old name.");
  expect(caseEntry(11)).toHaveTextContent("the agent did not act on the decision: That name is taken");
});

test("a part with no entry has no heading, and all of a case is shown as text", () => {
  const markup = (name: string): string => `<img src=x alt="${name}">`;
  const held = {
    recommendation: markup("advice"),
    why: markup("why"),
    looked_at: [{ name: "issue", known: true, fact: markup("fact") }],
  };
  show(needsYouBody({ entries: [caseEntryBody({ part: "release", text: markup("asked") }, held)] }));
  for (const name of ["asked", "advice", "why", "fact"]) {
    expect(part("Ready to release")).toHaveTextContent(markup(name));
  }
  expect(document.querySelector("img")).toBeNull();
  expect(screen.queryByText("You decide")).toBeNull();
  expect(screen.queryByText(/nothing asked/)).toBeNull();
});

test("a form that is typed in stays in its part, in its place, when its entry goes", async () => {
  const before = caseEntryBody({ stalls: "none" }, { case: 22 });
  const listed = [questionEntryBody(), before, caseEntryBody({ part: "release" })];
  const hub = signedInHub({ needsYou: done(needsYouBody({ entries: listed })) });
  window.history.replaceState(null, "", HREF);
  open();
  await settle();
  const box = within(screen.getByRole("group", { name: "Answer run-1" })).getByRole("textbox");
  fireEvent.change(box, { target: { value: "The second one." } });
  box.focus();
  hub.needsYou = done(needsYouBody({ entries: listed.slice(1) }));
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(box).toHaveFocus();
  expect(box).toHaveValue("The second one.");
  expect(entries()).toHaveLength(3);
  expect(entries()[0]).toContainElement(box);
  // The part itself is left only by the form.
  hub.needsYou = done(needsYouBody({ entries: listed.slice(2) }));
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(box).toHaveFocus();
  expect(part("You decide")).toContainElement(box);
});

test("each machine has its report's age, what it could not read, and the work that waits for it", () => {
  showFull();
  expect(machine("desktop")).toHaveTextContent("last call 12s ago");
  expect(machine("desktop")).toHaveTextContent("runs reported 2m ago");
  expect(machine("laptop")).toHaveTextContent("runs may be missing: sq is not on the PATH");
  expect(machine("laptop")).toHaveTextContent(
    "Waits for its next call: your answer is not handed back yet · amoeba · run-20261220-p6-docs · 50m ago",
  );
  expect(machine("laptop")).toHaveTextContent("amoeba dismiss run-20261220-p6-docs");
  expect(machine("tablet")).toHaveTextContent("has never reported its runs");
});

test("no entries says so, and names a machine that never reported or whose report cannot be read", () => {
  const machines = [
    reportedMachineBody({ runs_reported_at: null }),
    reportedMachineBody({ name: "laptop", runs_problem: "not JSON" }),
  ];
  show(needsYouBody({ machines }));
  expect(part("Needs you")).toHaveTextContent("Nothing needs you.");
  expect(machine("desktop")).toHaveTextContent("has never reported its runs");
  expect(machine("laptop")).toHaveTextContent("runs may be missing: not JSON");
  cleanup();
  show(needsYouBody({ machines: [] }));
  expect(part("Machines")).toHaveTextContent("No machines.");
});

test("a question, a run's facts, a command and a problem holding markup are shown as text", () => {
  const markup = (name: string): string => `<img src=x alt="${name}" onerror=alert(1)>`;
  const run = entryRunBody({
    directory: markup("directory"),
    waiting_reason: "uncited",
    waiting_detail: markup("detail"),
    answer: markup("answer"),
  });
  show(
    needsYouBody({
      notice: "Data to judge.",
      entries: [
        questionEntryBody({ text: markup("text"), commands: [markup("command")], run }),
        questionEntryBody({ kind: "paused_run", text: markup("blocker"), run: entryRunBody({ run_id: "run-2" }) }),
      ],
      machines: [reportedMachineBody({ runs_problem: markup("problem") })],
    }),
  );
  for (const name of ["text", "directory", "detail", "answer", "command", "blocker", "problem"]) {
    expect(document.body).toHaveTextContent(markup(name));
  }
  expect(document.querySelector("img")).toBeNull();
  expect(screen.getByText("Data to judge.")).toBeVisible();
});

test("what became of the questions of each of the last days is below the list, the newest first", () => {
  showFull();
  const rows = within(part("Questions of the last days")).getAllByRole("row");
  expect(rows.map((row) => Array.from(row.children, (cell) => cell.textContent))).toEqual([
    ["asked", "reached you", "answered as recommended", "settled without you"],
    ["last 24 hours", "14", "2", "11"],
    ["1 to 2 days ago", "9", "3", "16"],
    ["2 to 3 days ago", "7", "1", "12"],
    ["3 to 4 days ago", "0", "0", "0"],
    ["4 to 5 days ago", "4", "0", "9"],
    ["5 to 6 days ago", "11", "4", "20"],
    ["6 to 7 days ago", "6", "2", "8"],
  ]);
});

test("the header links to it, it is read with the mandates alone every five seconds, and the way back is the board", async () => {
  const hub = signedInHub({ needsYou: done(needsYouBody({ entries: [questionEntryBody()] })) });
  open();
  await settle();
  const link = screen.getByRole("link", { name: "Needs you" });
  expect(link).toHaveAttribute("href", HREF);
  expect(link).not.toHaveAttribute("aria-current");
  expect(countOf(hub, NEEDS_YOU_PATH)).toBe(0);
  follow(HREF);
  await settle();
  expect(link).toHaveAttribute("aria-current", "page");
  expect(entries()).toHaveLength(1);
  const lists = countOf(hub, LIST_PATH);
  hub.needsYou = done(needsYouBody());
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(screen.getByText("Nothing needs you.")).toBeVisible();
  expect(countOf(hub, NEEDS_YOU_PATH)).toBe(2);
  // `list mandates`, and no other list.
  expect(countOf(hub, LIST_PATH)).toBe(lists + 1);
  const last = hub.requests.slice(-2).map(({ body }) => body);
  expect(last).toEqual(expect.arrayContaining([{ document: {} }, { document: { subject: "mandates" } }]));
  follow(screen.getByRole("link", { name: "‹ Board" }).getAttribute("href") ?? "");
  await settle();
  expect(screen.getByRole("region", { name: "Sessions" })).toBeVisible();
});

test("an older hub that does not serve the list shows its message", async () => {
  signedInHub({ needsYou: refused("not_served", "needs_you is not served to the page", 404) });
  window.history.replaceState(null, "", HREF);
  open();
  await settle();
  expect(screen.getByRole("alert")).toHaveTextContent("needs_you is not served to the page");
  expect(screen.queryByText("Reading…")).toBeNull();
});
