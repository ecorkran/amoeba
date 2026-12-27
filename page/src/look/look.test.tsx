import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";

import { Age } from "./Age";
import { Card } from "./Card";
import { formatAge } from "./format-age";
import { formatDate } from "./format-date";
import { formatDay } from "./format-day";
import { ListRow } from "./ListRow";
import { Section } from "./Section";
import { MarkerState, StateMarker } from "./StateMarker";

test("Card renders its children and keeps a class passed to it", () => {
  render(<Card className="extra">inside</Card>);
  const card = screen.getByText("inside");
  expect(card).toHaveClass("extra");
  expect(card).toHaveClass("bg-surface");
});

test("StateMarker shows its state as text beside the mark", () => {
  render(<StateMarker state={MarkerState.Attention} text="behind" />);
  expect(screen.getByText("behind")).toBeVisible();
  expect(screen.getByText("▲")).toHaveAttribute("aria-hidden", "true");
});

test("each StateMarker state has its own mark", () => {
  const marks = Object.values(MarkerState).map((state) => {
    const { container, unmount } = render(<StateMarker state={state} text={state} />);
    const mark = container.querySelector("[aria-hidden]")?.textContent;
    unmount();
    return mark;
  });
  expect(new Set(marks).size).toBe(marks.length);
});

test("ListRow renders its title, detail and trailing text in a list item", () => {
  render(
    <ul>
      <ListRow title="desktop" detail="0.5.0" trailing="behind" />
    </ul>,
  );
  expect(screen.getByRole("listitem")).toHaveTextContent("desktop");
  expect(screen.getByText("0.5.0")).toBeVisible();
  expect(screen.getByText("behind")).toBeVisible();
});

test("ListRow stacks the detail to a second line below the sm width", () => {
  render(<ListRow title="desktop" detail="0.5.0" />);
  expect(screen.getByText("0.5.0")).toHaveClass("col-span-2", "order-last", "sm:col-span-1");
});

test("Section is a labelled region with a heading and, on request, a list", () => {
  render(
    <Section title="Machines" list>
      <ListRow title="desktop" />
    </Section>,
  );
  expect(screen.getByRole("region", { name: "Machines" })).toBeVisible();
  expect(screen.getByRole("heading", { level: 2, name: "Machines" })).toBeVisible();
  expect(screen.getByRole("list")).toBeVisible();
});

test("Section keeps the heading level it is given", () => {
  render(
    <Section title="manta" level={3}>
      body
    </Section>,
  );
  expect(screen.getByRole("heading", { level: 3, name: "manta" })).toBeVisible();
});

test("Age counts from the hub's time, not the browser's", () => {
  const since = new Date("2026-12-21T10:00:00Z");
  const hubNow = new Date("2026-12-21T12:00:30Z");
  render(<Age since={since} hubNow={hubNow} before="up" />);
  expect(screen.getByText("up 2h")).toHaveAttribute("datetime", since.toISOString());
});

test("Age carries words after the age", () => {
  const hubNow = new Date("2026-12-21T12:00:12Z");
  render(<Age since={new Date("2026-12-21T12:00:00Z")} hubNow={hubNow} after="ago" />);
  expect(screen.getByText("12s ago")).toBeVisible();
});

test.each([
  [0, "0s"],
  [59.9, "59s"],
  [60, "1m"],
  [14 * 60, "14m"],
  [3599, "59m"],
  [3600, "1h"],
  [86_399, "23h"],
  [86_400, "1d"],
  [-5, "0s"],
])("formatAge(%s) is %s", (seconds, text) => {
  expect(formatAge(seconds)).toBe(text);
});

test("formatDate is the day in a few letters, with the year when it is another", () => {
  const now = new Date(2026, 11, 21);
  expect(formatDate(new Date(2026, 11, 12), now)).toMatch(/12/);
  expect(formatDate(new Date(2026, 11, 12), now)).not.toMatch(/2026/);
  expect(formatDate(new Date(2025, 11, 30), now)).toMatch(/2025/);
});

test("formatDay names today and yesterday, then the date, with the year when it is another", () => {
  const now = new Date(2026, 0, 2, 0, 5);
  expect(formatDay(new Date(2026, 0, 2, 0, 1), now)).toBe("Today");
  expect(formatDay(new Date(2026, 0, 1, 23, 59), now)).toBe("Yesterday");
  expect(formatDay(new Date(2025, 11, 31, 23, 59), now)).toMatch(/2025/);
  expect(formatDay(new Date(2026, 0, 20), now)).not.toMatch(/2026/);
});
