import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";

import { reportViewSchema, sessionsViewSchema } from "../data/schemas";
import { formatClock } from "../look/format-clock";
import { reportBody, sessionBody } from "../testing/samples";
import { SessionReport } from "./SessionReport";

const HUB_NOW = new Date("2026-12-21T12:00:00Z");

function show(body: Record<string, unknown> | null): { text: string; mark: string } {
  const report = body === null ? null : reportViewSchema.parse(body);
  const { container, unmount } = render(<SessionReport report={report} hubNow={HUB_NOW} />);
  const mark = container.querySelector("[aria-hidden]")?.textContent ?? "";
  const text = (container.textContent ?? "").replace(mark, "").trim();
  unmount();
  return { text, mark };
}

const SILENT_SINCE = "2026-12-21T09:55:00+00:00";
const FIVE_STATES = [
  [reportBody(), "working Reading the plan 12m ago"],
  [reportBody({ state: "waiting", line: "Alpha or Beta?" }), "waiting on you Alpha or Beta? 12m ago"],
  [reportBody({ state: "idle", line: "Done." }), "idle Done. 12m ago"],
  [
    reportBody({ silent: true, reported_at: SILENT_SINCE }),
    `silent since ${formatClock(new Date(SILENT_SINCE))} Reading the plan 2h ago`,
  ],
  [null, "no report"],
] as const;

test.each(FIVE_STATES)("a report reads as its state, line and age: %j", (body, words) => {
  expect(show(body).text).toBe(words);
});

test("each of the five states has a mark of its own", () => {
  const marks = FIVE_STATES.map(([body]) => show(body).mark);
  expect(marks.every((mark) => mark !== "")).toBe(true);
  expect(new Set(marks).size).toBe(FIVE_STATES.length);
});

test("a report with no line shows its state and age alone", () => {
  expect(show(reportBody({ state: "waiting", line: null })).text.replace(/\s+/g, " ")).toBe(
    "waiting on you 12m ago",
  );
});

test("a clock time is two digits each, in 24 hours", () => {
  expect(formatClock(new Date(2026, 11, 21, 8, 2))).toBe("08:02");
  expect(formatClock(new Date(2026, 11, 21, 0, 12))).toBe("00:12");
});

test("a line holding markup is shown as text", () => {
  const markup = "<img src=x onerror=alert(1)>";
  const report = reportViewSchema.parse(reportBody({ line: markup }));
  render(<SessionReport report={report} hubNow={HUB_NOW} />);
  expect(screen.getByText(markup)).toBeVisible();
  expect(document.querySelector("img")).toBeNull();
});

test("a session with no report key, or an unknown state, is not the body the page expects", () => {
  const without = Object.fromEntries(Object.entries(sessionBody()).filter(([key]) => key !== "report"));
  for (const session of [without, sessionBody({ report: reportBody({ state: "asleep" }) })]) {
    expect(sessionsViewSchema.safeParse({ hub_door_version: 8, sessions: [session] }).success).toBe(false);
  }
});
