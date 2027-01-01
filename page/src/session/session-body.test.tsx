import { cleanup, render, screen, within } from "@testing-library/react";
import { expect, test } from "vitest";

import { DraftsProvider } from "../answer/drafts";
import { sessionViewSchema } from "../data/session-schemas";
import { MandateDraftsProvider } from "../mandates/mandate-drafts";
import { MessageDraftsProvider } from "../message/message-drafts";
import {
  endedViewBody,
  messageBody,
  questionBody,
  reportLineBody,
  runBody,
  sessionViewBody,
  wordBody,
} from "../testing/samples";
import { SessionPage } from "./SessionPage";

const HUB_NOW = new Date("2026-12-21T12:00:00Z");
const NO_HOOKS = "Its client has no Amoeba hooks, or they have not run.";
const OLDER = "Older ones are not shown.";
const RUNS_AT = "2026-12-21T11:54:00+00:00";

function show(body: Record<string, unknown>): void {
  const read = { data: sessionViewSchema.parse(body), hubTime: HUB_NOW, receivedAt: 0 };
  render(
    <DraftsProvider>
      <MessageDraftsProvider>
        <MandateDraftsProvider>
          <SessionPage sessionId="session-1" read={read} failed={false} board={{ kind: "board", layout: "program" }} />
        </MandateDraftsProvider>
      </MessageDraftsProvider>
    </DraftsProvider>,
  );
}

function part(name: string | RegExp): HTMLElement {
  return screen.getByRole("region", { name });
}

test("this session has its reports, with state, line and who wrote each", () => {
  const reports = [
    reportLineBody({ state: "waiting", line: "Merge now?", source: "hook" }),
    reportLineBody({ line: null }),
  ];
  show(sessionViewBody({ reports }));
  const [first, second] = within(part("Reports")).getAllByRole("listitem");
  expect(first).toHaveTextContent(/\d\d:\d\d.*waiting on you.*Merge now\?.*hook/);
  expect(second).toHaveTextContent(/working.*agent/);
  expect(part("This session")).toContainElement(part("Reports"));
});

test("a report of another day has its date", () => {
  show(sessionViewBody({ reports: [reportLineBody({ reported_at: "2026-12-18T12:00:00+00:00" })] }));
  expect(within(part("Reports")).getByRole("listitem")).toHaveTextContent(/18.*, \d\d:\d\d/);
});

test("a short word shows its number, time and text", () => {
  show(sessionViewBody({ words: [wordBody()], said_notice: "These words are the user's own." }));
  expect(within(part("Your words")).getByRole("listitem")).toHaveTextContent(
    /said 412 · \d\d:\d\d.*design the next one/,
  );
  expect(part("Your words")).toHaveTextContent("These words are the user's own.");
  expect(document.querySelector("details")).toBeNull();
});

test("a long word opens in place, with the agent's text labelled as the agent's", () => {
  const text = `Keep it small. ${"And then some more. ".repeat(20)}THE END`;
  show(sessionViewBody({ words: [wordBody({ text, question: "What next?", question_cut: true })] }));
  const details = document.querySelector("details");
  expect(details).not.toHaveAttribute("open");
  const agents = screen.getByText("What next?");
  expect(agents).not.toBeVisible();
  details?.setAttribute("open", "");
  expect(agents).toBeVisible();
  expect(agents.parentElement).toHaveTextContent("The agent wrote, before your words:");
  expect(agents).toHaveTextContent("(the record holds only this much)");
  expect(screen.getByText("You said:").parentElement).toHaveTextContent("THE END");
});

test("no words, with hook reports: only that there are none", () => {
  show(sessionViewBody({ reports: [reportLineBody({ source: "hook" })] }));
  expect(part("Your words")).toHaveTextContent("No words of yours are on record from this session.");
  expect(part("Your words")).not.toHaveTextContent(NO_HOOKS);
});

test("no words, and no hook reports: also that no hook has run", () => {
  show(sessionViewBody({ reports: [reportLineBody({ source: "agent" })] }));
  expect(part("Your words")).toHaveTextContent(NO_HOOKS);
});

test("the checkout's questions: a waiting one with the form, an answered one with who answered", () => {
  const answered = questionBody({
    run_id: "run-0",
    state: "answered",
    question: "Is it in scope?",
    answered_by: "answerer",
    answer: "Yes.",
    recorded_at: RUNS_AT,
  });
  show(sessionViewBody({ questions: [questionBody(), answered] }));
  const [waiting, settled] = within(part("Questions")).getAllByRole("listitem");
  expect(waiting).toHaveTextContent(/waiting on you.*30m ago.*run-1.*Which of the two names\?/);
  expect(within(part("Questions")).getByRole("group", { name: "Answer run-1" })).toBe(
    waiting?.querySelector("[role=group]"),
  );
  expect(settled).toHaveTextContent(/answered.*Is it in scope\?.*The answerer answered: Yes\./);
  expect(settled?.querySelector("form")).toBeNull();
  expect(part("From this checkout")).toContainElement(part("Questions"));
});

test("runs say which machine reported them, and how long ago", () => {
  show(sessionViewBody({ runs: [runBody()], runs_reported_at: RUNS_AT }));
  const runs = part("Runs, as desktop reported 6m ago");
  expect(within(runs).getByRole("listitem")).toHaveTextContent(/run-1.*p6-implement.*paused/);
});

test("a machine that never reported its runs says what reports them", () => {
  show(sessionViewBody());
  expect(part("Runs")).toHaveTextContent("desktop has not reported its runs. amoeba status there reports them.");
});

test("runs that cannot be read say why", () => {
  show(sessionViewBody({ runs_reported_at: RUNS_AT, runs_problem: "not JSON" }));
  expect(part(/^Runs, as desktop/)).toHaveTextContent("The report cannot be read: not JSON");
});

test("an empty checkout says there is nothing", () => {
  show(sessionViewBody({ runs_reported_at: RUNS_AT }));
  expect(part("Questions")).toHaveTextContent("No questions.");
  expect(part(/^Runs, as desktop/)).toHaveTextContent("No runs that are not completed.");
  expect(part("Reports")).toHaveTextContent("No reports.");
});

test("each cut list says that older ones are not shown, and one that is whole does not", () => {
  const lists = { reports: [reportLineBody()], words: [wordBody()], questions: [questionBody()] };
  show(sessionViewBody({ ...lists, reports_more: true, words_more: true, questions_more: true }));
  for (const name of ["Reports", "Your words", "Questions"]) expect(part(name)).toHaveTextContent(OLDER);
  cleanup();
  show(sessionViewBody(lists));
  expect(screen.queryByText(OLDER)).toBeNull();
});

test("a session's box and messages come first under it, newest message first", () => {
  const messages = [messageBody(), messageBody({ id: "user:405", said: 405, state: "answered", reply: "Done." })];
  show(sessionViewBody({ messages, messages_more: true }));
  const headings = within(part("This session")).getAllByRole("heading", { level: 3 });
  expect(headings.map(({ textContent }) => textContent)).toEqual([
    "Write to it",
    "Carry on with an initiative",
    "Your messages",
    "Reports",
    "Your words",
  ]);
  const rows = within(part("Your messages")).getAllByRole("listitem");
  expect(rows.map((row) => /said \d+/.exec(row.textContent)?.[0])).toEqual(["said 413", "said 405"]);
  expect(part("Your messages")).toHaveTextContent(OLDER);
});

test("an ended session has its messages and no box", () => {
  show(endedViewBody({ messages: [messageBody({ state: "undelivered" })], said_notice: "The user's own." }));
  expect(part("Your messages")).toHaveTextContent(/said 413.*undelivered.*Hold it until Friday\./);
  expect(screen.queryByRole("region", { name: "Write to it" })).toBeNull();
  expect(screen.queryByRole("textbox")).toBeNull();
  // The notice is about words, of which it has none.
  expect(part("Your words")).not.toHaveTextContent("The user's own.");
});

test("a session that is behind has no box, and says what to do", () => {
  show(sessionViewBody({ writing: "behind" }));
  expect(part("Write to it")).toHaveTextContent("Upgrade that machine and restart this session to write to it.");
  expect(screen.queryByRole("textbox")).toBeNull();
  expect(part("Your messages")).toHaveTextContent("You have written nothing to this session.");
});

test("an ended session of which only messages are kept says that it never reported", () => {
  const ended = { session_id: "session-1", member_id: "member-1", member_name: "amoeba", machine: "desktop" };
  show(endedViewBody({ ended: { ...ended, last_reported_at: null } }));
  expect(screen.getByText(/^desktop ·/)).toHaveTextContent("desktop · never reported");
});

test("an ended session keeps its reports and words, and has no checkout", () => {
  show(endedViewBody({ reports: [reportLineBody()], words: [wordBody()], notice: "Data to judge." }));
  expect(part("Reports")).toHaveTextContent("Reading the plan");
  expect(part("Your words")).toHaveTextContent("design the next one");
  expect(screen.getByText("Data to judge.")).toBeVisible();
  expect(screen.queryByRole("region", { name: "From this checkout" })).toBeNull();
});

test("a report line, a word, the agent's text and a question holding markup are shown as text", () => {
  const markup = (name: string): string => `<img src=x alt="${name}" onerror=alert(1)>`;
  show(
    sessionViewBody({
      reports: [reportLineBody({ line: markup("line") })],
      words: [wordBody({ text: markup("word"), question: markup("agent") })],
      questions: [questionBody({ question: markup("question") })],
    }),
  );
  for (const name of ["line", "agent", "question"]) expect(screen.getByText(markup(name))).toBeInTheDocument();
  // Once in the summary and once in the opened text.
  expect(screen.getAllByText(markup("word"))).toHaveLength(2);
  expect(document.querySelector("img")).toBeNull();
});
