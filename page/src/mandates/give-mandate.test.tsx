import { fireEvent, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { READ_INTERVAL_MS } from "../data/constants";
import { done, refused } from "../testing/fake-hub";
import { elapse, follow, open, resetPage, settle, signedInHub, startClock } from "../testing/open-page";
import { documentsOf, type PageHub } from "../testing/page-hub";
import { endedViewBody, givenBody, giveRejectedBody, messageBody, reportLineBody, sessionViewBody } from "../testing/samples";

const GIVE = "give_mandate";
const TITLE = "Carry on with an initiative";
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;
const END_TO_END = "each slice end to end";
const BY_PHASE = "all designs, all tasks, all builds";

beforeEach(startClock);
afterEach(resetPage);

/** A session whose hook reports, so it can be given steps. */
function hooked(overrides: Record<string, unknown> = {}): ReturnType<typeof done> {
  return done(sessionViewBody({ reports: [reportLineBody({ source: "hook" })], reports_more: false, ...overrides }));
}

async function openSession(overrides: Parameters<typeof signedInHub>[0] = {}): Promise<PageHub> {
  const hub = signedInHub({ session: hooked(), ...overrides });
  window.history.replaceState(null, "", "#/session/session-1");
  open();
  await settle();
  return hub;
}

function section(): HTMLElement {
  return screen.getByRole("region", { name: TITLE });
}

function field(name: string): HTMLInputElement {
  return within(section()).getByRole("textbox", { name });
}

function type(name: string, value: string): void {
  fireEvent.change(field(name), { target: { value } });
}

function choose(name: string): void {
  fireEvent.click(within(section()).getByRole("radio", { name }));
}

function radio(name: string): HTMLInputElement {
  return within(section()).getByRole("radio", { name });
}

function button(): HTMLElement {
  return within(section()).getByRole("button", { name: "Carry on" });
}

async function press(): Promise<void> {
  fireEvent.click(button());
  await settle();
}

async function nextRead(): Promise<void> {
  await elapse(READ_INTERVAL_MS);
  await settle();
}

test("nothing is chosen beforehand but the extent, and the button waits for an order", async () => {
  await openSession();
  expect([radio(END_TO_END).checked, radio(BY_PHASE).checked]).toEqual([false, false]);
  expect(radio("the merge")).toBeChecked();
  expect(button()).toBeDisabled();
  type("Initiative", "320");
  expect(button()).toBeDisabled();
  expect(section()).not.toHaveTextContent("You say:");
  choose(END_TO_END);
  expect(button()).toBeEnabled();
  expect(section()).toHaveTextContent(
    "You say: Carry on with initiative 320: each slice end to end, to the last merge.",
  );
});

test.each([
  [END_TO_END, "the merge", "each slice end to end, to the last merge."],
  [END_TO_END, "the tasks", "the design and task breakdown of each slice, to the last task breakdown."],
  [END_TO_END, "the design", "the design of each slice, to the last design."],
  [BY_PHASE, "the merge", "all designs, then all task breakdowns, then all builds, to the last merge."],
  [BY_PHASE, "the tasks", "all designs, then all task breakdowns, to the last task breakdown."],
  [BY_PHASE, "the design", "all designs, to the last design."],
])("%s, as far as %s: the sentence says so", async (order, extent, said) => {
  await openSession();
  type("Initiative", "320");
  choose(order);
  choose(extent);
  expect(section()).toHaveTextContent(`You say: Carry on with initiative 320: ${said}`);
});

test("one press gives what was picked with a key, and the form is empty again", async () => {
  const hub = await openSession();
  type("Initiative", " 320 ");
  type("Stop before slices", "328, 330 328");
  type("Last slice, if not all", "331");
  choose(END_TO_END);
  choose("the tasks");
  await press();
  expect(documentsOf(hub, GIVE)).toEqual([
    {
      session: "session-1",
      initiative: 320,
      order: "slices",
      through: "tasks",
      last_slice: 331,
      stops: [{ slice: 328 }, { slice: 330 }],
      key: expect.stringMatching(UUID) as unknown,
    },
  ]);
  expect(within(section()).getByText(/^Given as mandate 5/)).toHaveTextContent("with your words as said 413.");
  expect([field("Initiative").value, field("Stop before slices").value]).toEqual(["", ""]);
  expect(radio(END_TO_END)).not.toBeChecked();
});

test("the message that gave it says which", async () => {
  await openSession({ session: hooked({ messages: [messageBody({ mandate: 5 })] }) });
  expect(screen.getByRole("region", { name: "Your messages" })).toHaveTextContent("gave mandate 5");
});

test("what is no number is named, and nothing can be sent", async () => {
  await openSession();
  choose(END_TO_END);
  type("Initiative", "the last one");
  type("Stop before slices", "328 <b>x</b>, 0");
  type("Last slice, if not all", "3.5");
  for (const problem of [
    "the last one is not the number of an initiative.",
    "<b>x</b> is not the number of a slice.",
    "0 is not the number of a slice.",
    "3.5 is not the number of a slice.",
  ]) {
    expect(within(section()).getByText(problem)).toBeVisible();
  }
  expect(button()).toBeDisabled();
});

test("a refusal is the hub's, and what was picked stays", async () => {
  const problem = "the session carries initiative 200 already, as mandate 5: stop that first";
  await openSession({ giveMandate: done(giveRejectedBody("session_busy", problem)) });
  type("Initiative", "320");
  choose(END_TO_END);
  await press();
  expect(within(section()).getByRole("alert")).toHaveTextContent(`nothing was written: ${problem}`);
  expect(field("Initiative")).toHaveValue("320");
  expect(button()).toBeEnabled();
});

test("a press with no reply can be made again with the same key, and another pick has its own", async () => {
  const hub = await openSession({ giveMandate: { kind: "drop" } });
  type("Initiative", "320");
  choose(END_TO_END);
  await press();
  expect(within(section()).getByRole("alert")).toHaveTextContent("It may have been given.");
  // The hub answers a repeat also for a session that has ended since.
  hub.session = done(endedViewBody());
  await nextRead();
  expect(section()).not.toHaveTextContent("This session has ended");
  await press();
  choose(BY_PHASE);
  expect(section()).toHaveTextContent("This session has ended");
  expect(button()).toBeDisabled();
  hub.session = hooked();
  await nextRead();
  hub.giveMandate = done(givenBody());
  await press();
  const keys = documentsOf(hub, GIVE).map(({ key }) => key);
  expect(keys[0]).toBe(keys[1]);
  expect(keys[2]).not.toBe(keys[0]);
});

test("a new read and another page leave what was picked, and a sign-out does too", async () => {
  const hub = await openSession();
  type("Initiative", "320");
  choose(BY_PHASE);
  hub.session = hooked({ reports_more: true });
  await nextRead();
  expect(field("Initiative")).toHaveValue("320");
  follow("#/needs-you");
  await settle();
  follow("#/session/session-1");
  await settle();
  expect(field("Initiative")).toHaveValue("320");
  expect(radio(BY_PHASE)).toBeChecked();
  hub.giveMandate = refused("signed_out", "sign in", 401);
  await press();
  expect(within(section()).getByRole("alert")).toHaveTextContent("Nothing was written: you are signed out.");
});

test.each([
  ["is behind", hooked({ writing: "behind" }), "This session runs another version of Amoeba."],
  ["has no hook", hooked({ reports: [reportLineBody({ source: "agent" })] }), "No hook of Amoeba's reports for this session"],
])("for a session that %s the page says why, with no form", async (_what, session, why) => {
  await openSession({ session });
  expect(section()).toHaveTextContent(why);
  expect(within(section()).queryByRole("button")).toBeNull();
});

test("a session whose older reports are not shown may have a hook, so the hub decides", async () => {
  await openSession({ session: hooked({ reports: [reportLineBody({ source: "agent" })], reports_more: true }) });
  expect(button()).toBeVisible();
});

test("a session that has ended has no form", async () => {
  await openSession({ session: done(endedViewBody()) });
  expect(screen.queryByRole("region", { name: TITLE })).toBeNull();
});
