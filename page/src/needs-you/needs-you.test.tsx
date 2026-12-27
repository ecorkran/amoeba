import { QueryClientProvider } from "@tanstack/react-query";
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { loadFixture } from "../../dev/fixture-server.ts";
import { DraftsProvider } from "../answer/drafts";
import { CALL_PATH_PREFIX, READ_INTERVAL_MS } from "../data/constants";
import { needsYouViewSchema } from "../data/needs-you-schemas";
import { replyEnvelopeSchema } from "../data/schemas";
import { createQueryClient } from "../data/use-reads";
import { MessageDraftsProvider } from "../message/message-drafts";
import { done, refused } from "../testing/fake-hub";
import { elapse, follow, open, resetPage, settle, signedInHub, startClock } from "../testing/open-page";
import { countOf } from "../testing/page-hub";
import { entryRunBody, needsYouBody, questionEntryBody, reportedMachineBody } from "../testing/samples";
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
          <NeedsYouPage read={read} failed={false} board={{ kind: "board", layout: "program" }} />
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
  const list = part("Needs you").querySelector("ul");
  return list === null ? [] : Array.from(list.children).filter((item) => item instanceof HTMLElement);
}

function machine(name: string): HTMLElement {
  const row = within(part("Machines")).getByText(name).closest("li");
  if (row === null) throw new Error(`${name} is in no row`);
  return row;
}

test("each kind is shown, in the hub's order", () => {
  showFull();
  const questions = ["question", "question", "question"];
  const messages = ["your message was not answered", "your message was not answered"];
  const kinds = [...questions, "session waiting", ...messages, "answer refused", "paused run", "paused run"];
  expect(entries()).toHaveLength(kinds.length);
  entries().forEach((entry, place) => {
    expect(entry).toHaveTextContent(new RegExp(`^${kinds[place] ?? ""}`));
  });
});

test("a question names its member, machine, age, run, slice and why it waits", () => {
  showFull();
  const [removed, question] = entries();
  expect(question).toHaveTextContent(/squadron.*on laptop.*1h ago.*Which one stands\?/);
  expect(question).toHaveTextContent("reason: answerer_declined: the plan names both");
  expect(question).toHaveTextContent(/run-20261219-p5-90 · 90 retries · \/Users\/manta\/repos\/squadron · manta/);
  expect(question).toHaveTextContent("Run on any machine:");
  expect(removed).toHaveTextContent("its machine was removed");
});

test("a waiting session names the window to answer in, links to its page, and has no command", () => {
  showFull();
  const session = entries()[3];
  expect(session).toHaveTextContent("Answer it in that session: claude-code on desktop, /home/manta/repos/amoeba");
  expect(session?.querySelector("a")).toHaveAttribute("href", "#/session/session-1");
  expect(session?.querySelector("code")).toBeNull();
});

test("an undelivered message says what is known of it, has its texts, and no command", () => {
  showFull();
  const [first, second] = entries().slice(4);
  expect(first).toHaveTextContent(/trading.*on desktop.*You wrote:Quote both sides/);
  expect(second).toHaveTextContent(/amoeba.*This session ended before it answered\. It may have read this\.said 396/);
  expect(second).toHaveTextContent(
    "amoeba asked:Which name should the flag have?You wrote:Use the second name. The first one is taken.",
  );
  expect(second?.querySelector("code")).toBeNull();
});

test("a refused resume has the answer, why it was refused, and its command with the machine to run it on", () => {
  showFull();
  const refusedResume = entries()[6];
  expect(refusedResume).toHaveTextContent("your answer: Yes, up to two ticks.");
  expect(refusedResume).toHaveTextContent("refused: sq run --resume exited 1");
  expect(refusedResume).toHaveTextContent(
    "Run on desktop:cd '/home/manta/repos/trading bot' && amoeba handle-pause run-20261221-p4-trading",
  );
});

test("a paused run has why it stopped and its resume command; one with no member says what is wrong", () => {
  showFull();
  const [blocked, lost] = entries().slice(7);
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

test("the header links to it, it is read alone every five seconds, and the way back is the board", async () => {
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
  expect(countOf(hub, LIST_PATH)).toBe(lists);
  expect(hub.requests.at(-1)?.body).toEqual({ document: {} });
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
