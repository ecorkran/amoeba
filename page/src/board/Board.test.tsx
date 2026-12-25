import { render, screen, within } from "@testing-library/react";
import { expect, test } from "vitest";

import { loadFixture } from "../../dev/fixture-server.ts";
import { replyEnvelopeSchema, sessionsViewSchema, type SessionsView } from "../data/schemas";
import { reportBody, sessionBody } from "../testing/samples";
import { Board } from "./Board";
import type { BoardLayout } from "./layout";

const HUB_NOW = new Date("2026-12-21T12:00:00Z");

function view(sessions: Record<string, unknown>[]): SessionsView {
  return sessionsViewSchema.parse({ hub_door_version: 7, sessions });
}

/** The sessions of `fixtures/full.json`: all five states, two machines, two programs. */
function fullView(): SessionsView {
  const route = loadFixture("full").sessions;
  if ("drop" in route) throw new Error("full.json drops the sessions");
  const envelope = replyEnvelopeSchema.parse(route.body);
  if (envelope.outcome !== "done") throw new Error("full.json refuses the sessions");
  return sessionsViewSchema.parse(envelope.result);
}

function show(data: SessionsView, layout: BoardLayout): HTMLElement {
  render(<Board read={{ data, hubTime: HUB_NOW, receivedAt: 0 }} layout={layout} />);
  return screen.getByRole("region", { name: "Sessions" });
}

/** The page each card of a part opens, in order. */
function cardsOf(part: HTMLElement): (string | null)[] {
  return within(part)
    .queryAllByRole("listitem")
    .map((item) => within(item).getByRole("link").getAttribute("href"));
}

function hrefs(...numbers: number[]): string[] {
  return numbers.map((number) => `#/session/session-${number.toString()}`);
}

test("by program: every card under its programs and machine, those in none last", () => {
  const board = show(fullView(), "program");
  const headings = within(board).getAllByRole("heading").slice(1);
  expect(headings.map((heading) => `${heading.tagName}:${heading.textContent ?? ""}`)).toEqual([
    "H3:manta",
    "H4:desktop",
    "H4:laptop",
    "H3:trading",
    "H4:desktop",
    "H4:laptop",
    "H3:In no program",
    "H4:laptop",
  ]);
  const manta = within(board).getByRole("region", { name: "manta" });
  expect(cardsOf(within(manta).getByRole("region", { name: "desktop" }))).toEqual(hrefs(1, 6, 2));
  expect(cardsOf(within(manta).getByRole("region", { name: "laptop" }))).toEqual(hrefs(5));
  // squadron is in both programs.
  expect(cardsOf(within(board).getByRole("region", { name: "trading" }))).toEqual(hrefs(2, 3));
  expect(cardsOf(within(board).getByRole("region", { name: "In no program" }))).toEqual(hrefs(4));
});

test("by state: a counted column each, one card for each session, naming its programs", () => {
  const board = show(fullView(), "state");
  const columns = within(board)
    .getAllByRole("heading", { level: 3 })
    .map((heading) => heading.textContent);
  expect(columns).toEqual(["Waiting on you: 1", "Working: 2", "Silent: 1", "Idle: 1", "No report: 1"]);
  expect(cardsOf(board)).toEqual(hrefs(1, 6, 2, 3, 4, 5));
  const working = within(board).getByRole("region", { name: "Working: 2" });
  expect(within(working).getByText("manta, trading")).toBeVisible();
  expect(within(board).getByRole("region", { name: "Idle: 1" })).toHaveTextContent("In no program");
});

test("an empty column stays with its count", () => {
  const board = show(view([sessionBody()]), "state");
  const waiting = within(board).getByRole("region", { name: "Waiting on you: 0" });
  expect(cardsOf(waiting)).toEqual([]);
});

test("the switch is two links, the shown one marked", () => {
  const board = show(fullView(), "state");
  const byProgram = within(board).getByRole("link", { name: "By program" });
  const byState = within(board).getByRole("link", { name: "By state" });
  expect(byProgram).toHaveAttribute("href", "#/");
  expect(byProgram).not.toHaveAttribute("aria-current");
  expect(byState).toHaveAttribute("href", "#/states");
  expect(byState).toHaveAttribute("aria-current", "page");
});

test("a card is one link named by its state, member and line, with the rest beside it", () => {
  const report = reportBody({ state: "waiting", line: "Alpha or Beta?" });
  const board = show(view([sessionBody({ report })]), "program");
  const card = within(within(board).getByRole("listitem")).getByRole("link", {
    name: /waiting on you amoeba Alpha or Beta\?$/,
  });
  expect(card).toHaveAttribute("href", "#/session/session-1");
  expect(card).toHaveAccessibleDescription("claude-code · desktop · up 2h");
  expect(within(card).getByText("12m ago")).toBeVisible();
});

test("two sessions of one member are told apart by how long they have been up", () => {
  const second = sessionBody({ session_id: "session-2", started_at: "2026-12-21T11:55:00+00:00" });
  const board = show(view([sessionBody(), second]), "program");
  expect(within(board).getByText("up 2h")).toBeVisible();
  expect(within(board).getByText("up 5m")).toBeVisible();
});

test("a session on an older version is marked behind and says to upgrade its machine", () => {
  const board = show(view([sessionBody({ behind: true, door_version: 6, machine: "laptop" })]), "program");
  const card = within(board).getByRole("listitem");
  expect(within(card).getByText("behind").previousSibling).toHaveTextContent("▲");
  expect(card).toHaveTextContent("no report");
  expect(card).toHaveTextContent("Upgrade Amoeba on laptop, then restart this session.");
});

test("a session on a newer version than the hub's says to upgrade the hub", () => {
  const board = show(view([sessionBody({ behind: true, door_version: 8 })]), "program");
  const card = within(board).getByRole("listitem");
  expect(within(card).getByText("ahead")).toBeVisible();
  expect(card).toHaveTextContent("Upgrade Amoeba on the hub.");
  expect(card).not.toHaveTextContent("restart this session");
});

test("no report without the mark gives no advice", () => {
  const board = show(view([sessionBody()]), "program");
  expect(board).toHaveTextContent("no report");
  expect(board).not.toHaveTextContent("Upgrade");
});

test("a line and a member name holding markup are shown as text", () => {
  const name = "<img src=x onerror=alert(1)>";
  const line = "<script>alert(1)</script>";
  const board = show(view([sessionBody({ member_name: name, report: reportBody({ line }) })]), "state");
  expect(within(board).getByText(name)).toBeVisible();
  expect(within(board).getByText(line)).toBeVisible();
  expect(document.querySelector("img, script")).toBeNull();
});

test("no sessions says so, and before the first read the board says it is reading", () => {
  expect(show(view([]), "state")).toHaveTextContent("No session is running.");
  render(<Board read={undefined} layout="program" />);
  expect(screen.getByText("Reading…")).toBeVisible();
});
