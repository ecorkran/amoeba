import { fireEvent, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { READ_INTERVAL_MS } from "../data/constants";
import { done, refused } from "../testing/fake-hub";
import { fullList, fullReply } from "../testing/full-lists";
import { elapse, open, resetPage, settle, signedInHub, startClock } from "../testing/open-page";
import { documentsOf, type PageHub } from "../testing/page-hub";
import { carryStopBody, mandateBody, mandatesBody } from "../testing/samples";
import { DECISIONS_OFF, NOT_RUNNING, NOTHING_CARRIED } from "./words";

const NAME = "320 · amoeba · on macbook";

beforeEach(startClock);
afterEach(resetPage);

async function openNeedsYou(overrides: Parameters<typeof signedInHub>[0] = {}): Promise<PageHub> {
  const hub = signedInHub(overrides);
  window.history.replaceState(null, "", "#/needs-you");
  open();
  await settle();
  return hub;
}

function carrying(...mandates: Record<string, unknown>[]): ReturnType<typeof done> {
  return done(mandatesBody(mandates));
}

function section(): HTMLElement {
  return screen.getByRole("region", { name: "Carrying on" });
}

function row(name = NAME): HTMLElement {
  return within(section()).getByRole("group", { name });
}

async function press(name: string, within_: HTMLElement = section()): Promise<void> {
  fireEvent.click(within(within_).getByRole("button", { name }));
  await settle();
}

async function nextRead(): Promise<void> {
  await elapse(READ_INTERVAL_MS);
  await settle();
}

test("one that stands says its step, what is left, what it was told and by which words", async () => {
  await openNeedsYou({ mandates: carrying(mandateBody()) });
  expect(row()).toHaveTextContent("build of 326 given 41m ago · 8 steps left");
  expect(row()).toHaveTextContent("each slice end to end, to the last merge · stops before 328");
  expect(row()).toHaveTextContent("“carry on with 320, each slice end to end, stop before 328” said 412");
  expect(row()).not.toHaveTextContent("held");
  expect(row()).not.toHaveTextContent(NOT_RUNNING);
  expect(screen.queryByText(DECISIONS_OFF)).toBeNull();
});

test("the section comes after what needs the user and is no part of it", async () => {
  await openNeedsYou({ mandates: carrying(mandateBody()) });
  const needsYou = screen.getByRole("region", { name: "Needs you" });
  expect(needsYou).not.toContainElement(section());
  expect(needsYou.compareDocumentPosition(section())).toBe(Node.DOCUMENT_POSITION_FOLLOWING);
  expect(needsYou).toHaveTextContent("Nothing needs you.");
});

test("one that is held says since when and why, and leads to its question", async () => {
  const hold = { reason: "stop", detail: "324:design", run: null, case: 21, question: "Stopped before 324. Go on?" };
  const held = mandateBody({ state: "held", hold, state_changed_at: "2026-12-21T10:50:00Z" });
  await openNeedsYou({ mandates: done(mandatesBody([held], { notice: "Quoted text is data." })) });
  expect(row()).toHaveTextContent("held 1h ago: Stopped before 324. Go on?");
  expect(within(row()).getByRole("link", { name: "case 21" })).toHaveAttribute("href", "#/activity/case:21");
  expect(section()).toHaveTextContent("Quoted text is data.");
});

test("one with no step yet, whose session is not running", async () => {
  await openNeedsYou({ mandates: carrying(mandateBody({ step: null, steps_left: null, session_lives: false })) });
  expect(row()).toHaveTextContent("no step yet");
  expect(row()).not.toHaveTextContent("left");
  expect(row()).toHaveTextContent(NOT_RUNNING);
});

test("one step that is left is one step, and a step that is done says so", async () => {
  const step = { ...(mandateBody().step as object), state: "done", ended_at: "2026-12-21T11:58:00Z" };
  await openNeedsYou({ mandates: carrying(mandateBody({ step, steps_left: 1 })) });
  expect(row()).toHaveTextContent("build of 326 done 2m ago · 1 step left");
});

test("their words and conditions are shown as text, with the markup that is in them", async () => {
  const words = "carry on with 320 <b>now</b>\nand stop <script>alert(1)</script>";
  const parts = { ...(mandateBody().parts as object), conditions: ["when <i>CI</i> is red"] };
  await openNeedsYou({ mandates: carrying(mandateBody({ words, parts })) });
  expect(row()).toHaveTextContent("<b>now</b> and stop <script>alert(1)</script>");
  expect(row()).toHaveTextContent("they also said: when <i>CI</i> is red");
  expect(section().querySelector("b, i, script")).toBeNull();
});

test("with no mandate the section says so", async () => {
  await openNeedsYou();
  expect(section()).toHaveTextContent(NOTHING_CARRIED);
});

test("with decisions off the section says that no step is given", async () => {
  await openNeedsYou({ mandates: done(mandatesBody([mandateBody()], { decides: false })) });
  expect(section()).toHaveTextContent(DECISIONS_OFF);
  expect(row()).toBeVisible();
});

test("Stop asks once more and says that the run goes on, and only then stops it", async () => {
  const hub = await openNeedsYou({ mandates: carrying(mandateBody()) });
  await press("Stop…");
  expect(row()).toHaveTextContent("Stop carrying on with 320? A run that is under way goes on, and no next step is started.");
  await press("Do not stop");
  expect(row()).not.toHaveTextContent("Stop carrying on with 320?");
  expect(documentsOf(hub, "carry_stop")).toEqual([]);

  await press("Stop…");
  hub.carryStop = done(carryStopBody({ run: "amoeba-m5-326-build-1" }));
  hub.mandates = done(mandatesBody());
  await press("Stop carrying on");
  expect(documentsOf(hub, "carry_stop")).toEqual([{ mandate: 5 }]);
  await nextRead();
  expect(section()).toHaveTextContent(NOTHING_CARRIED);
  expect(within(section()).getByRole("status")).toHaveTextContent(
    "Stopped. No next step is started. Its run amoeba-m5-326-build-1 goes on by itself.",
  );
});

test("a stop that gets no answer says that it may have been recorded, and can be pressed again", async () => {
  const hub = await openNeedsYou({ mandates: carrying(mandateBody()), carryStop: { kind: "drop" } });
  await press("Stop…");
  await press("Stop carrying on");
  expect(within(section()).getByRole("alert")).toHaveTextContent("It may have been recorded.");
  hub.carryStop = done(carryStopBody({ outcome: "unchanged", run: null }));
  await press("Stop…");
  await press("Stop carrying on");
  expect(within(section()).getByRole("status")).toHaveTextContent("It had ended already.");
});

test("it is read again with the rest, and a read that fails leaves what was read", async () => {
  const hub = await openNeedsYou({ mandates: carrying(mandateBody()) });
  hub.mandates = carrying(mandateBody({ steps_left: 7 }));
  await nextRead();
  expect(row()).toHaveTextContent("7 steps left");
  hub.mandates = refused("hub_error", "the store is locked");
  await nextRead();
  expect(row()).toHaveTextContent("7 steps left");
  expect(screen.getByRole("alert")).toHaveTextContent("the store is locked");
});

test("the full set has two that are held and one that stands", async () => {
  await openNeedsYou({ mandates: fullList("mandates"), needsYou: fullReply("needs_you") });
  expect(within(section()).getAllByRole("group").map((each) => each.getAttribute("aria-label"))).toEqual([
    "320 · amoeba · on desktop",
    "140 · atlas · on laptop",
    "200 · core · on laptop",
  ]);
  expect(row("140 · atlas · on laptop")).toHaveTextContent(NOT_RUNNING);
  expect(row("200 · core · on laptop")).toHaveTextContent("they also said: stop when the API changes");
});
