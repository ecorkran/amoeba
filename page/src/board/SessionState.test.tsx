import { render } from "@testing-library/react";
import { expect, test } from "vitest";

import { reportViewSchema, sessionsViewSchema } from "../data/schemas";
import { formatClock } from "../look/format-clock";
import { reportBody, sessionBody } from "../testing/samples";
import { SessionState } from "./SessionState";

function show(body: Record<string, unknown> | null): { text: string; mark: string } {
  const report = body === null ? null : reportViewSchema.parse(body);
  const { container, unmount } = render(<SessionState report={report} />);
  const mark = container.querySelector("[aria-hidden]")?.textContent ?? "";
  const text = (container.textContent ?? "").replace(mark, "").trim();
  unmount();
  return { text, mark };
}

const SILENT_SINCE = "2026-12-21T09:55:00+00:00";
const FIVE_STATES = [
  [reportBody(), "working"],
  [reportBody({ state: "waiting" }), "waiting on you"],
  [reportBody({ state: "idle" }), "idle"],
  [reportBody({ silent: true, reported_at: SILENT_SINCE }), `silent since ${formatClock(new Date(SILENT_SINCE))}`],
  [null, "no report"],
] as const;

test.each(FIVE_STATES)("a report reads as its state's words: %j", (body, words) => {
  expect(show(body).text).toBe(words);
});

test("each of the five states has a mark of its own", () => {
  const marks = FIVE_STATES.map(([body]) => show(body).mark);
  expect(marks.every((mark) => mark !== "")).toBe(true);
  expect(new Set(marks).size).toBe(FIVE_STATES.length);
});

test("a clock time is two digits each, in 24 hours", () => {
  expect(formatClock(new Date(2026, 11, 21, 8, 2))).toBe("08:02");
  expect(formatClock(new Date(2026, 11, 21, 0, 12))).toBe("00:12");
});

test("a session with no report key, or an unknown state, is not the body the page expects", () => {
  const without = Object.fromEntries(Object.entries(sessionBody()).filter(([key]) => key !== "report"));
  for (const session of [without, sessionBody({ report: reportBody({ state: "asleep" }) })]) {
    expect(sessionsViewSchema.safeParse({ hub_door_version: 8, sessions: [session] }).success).toBe(false);
  }
});
