import { fireEvent, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { CALL_PATH_PREFIX, READ_INTERVAL_MS, REQUEST_TIMEOUT_MS } from "../data/constants";
import { done, refused } from "../testing/fake-hub";
import { elapse, open, resetPage, settle, signedInHub, startClock } from "../testing/open-page";
import { countOf, documentsOf, type PageHub } from "../testing/page-hub";
import {
  answerRecordedBody,
  caseAnsweredBody,
  caseEntryBody,
  dismissResultBody,
  needsYouBody,
} from "../testing/samples";

const REASON = "Why it is closed without an answer (may be left blank)";
const NOTHING = done(needsYouBody());
const DISMISSED = done(dismissResultBody({ key: null, case: { number: 21, closed: "dismissed", words: null } }));

beforeEach(startClock);
afterEach(resetPage);

async function openCase(
  held: Record<string, unknown> = {},
  overrides: Parameters<typeof signedInHub>[0] = {},
): Promise<PageHub> {
  const needsYou = done(needsYouBody({ entries: [caseEntryBody({}, held)] }));
  const hub = signedInHub({ needsYou, answer: done(caseAnsweredBody()), dismiss: DISMISSED, ...overrides });
  window.history.replaceState(null, "", "#/needs-you");
  open();
  await settle();
  return hub;
}

function form(): HTMLElement {
  return screen.getByRole("group", { name: "Answer case 21" });
}

function type(text: string, label = "Your answer"): void {
  fireEvent.change(within(form()).getByLabelText(label), { target: { value: text } });
}

async function press(name: string): Promise<void> {
  fireEvent.click(within(form()).getByRole("button", { name }));
  await settle();
}

async function nextRead(): Promise<void> {
  await elapse(READ_INTERVAL_MS);
  await settle();
}

test("an answer names its case, and says its number and what was told until it is closed", async () => {
  const hub = await openCase();
  type("Keep it.");
  await press("Send answer");
  expect(documentsOf(hub, "answer")).toEqual([{ case: 21, text: "Keep it." }]);
  hub.needsYou = NOTHING;
  await nextRead();
  expect(within(form()).getByRole("status")).toHaveTextContent(
    "Recorded as said 71. The session is told, and reads it when its turn ends.",
  );
  expect(within(form()).getByRole("link", { name: "said 71" })).toHaveAttribute("href", "#/activity/said:71");
  expect(form().querySelector("textarea")).toBeNull();
  await press("Close");
  expect(screen.queryByRole("group")).toBeNull();
});

test("one press does what Amoeba recommends, which stands above the button", async () => {
  const hub = await openCase();
  expect(form()).toHaveTextContent(/^Amoeba recommends: Use the new layout\.Do this/);
  await press("Do this");
  expect(documentsOf(hub, "answer")).toEqual([{ case: 21, recommended: true }]);
  expect(form()).toHaveTextContent("Recorded as said 71.");
});

test("a recommendation that cannot be taken is shown with no button", async () => {
  await openCase({ can_take: false });
  expect(screen.getByRole("region", { name: "Needs you" })).toHaveTextContent("Amoeba recommends: Use the new layout.");
  expect(form()).not.toHaveTextContent("Amoeba recommends");
  expect(within(form()).queryByRole("button", { name: "Do this" })).toBeNull();
});

test.each([
  ["told_at_once", "The session is told now, and reads this when its turn ends.", "The session is told"],
  ["when_it_checks", "The session reads this when it next checks its inbox.", "The session reads it when"],
  ["behind", "the session is not told: that machine needs an upgrade", "Nothing was told: the session that asked needs"],
  ["ended", "nothing is told: the session that asked is not running.", "Nothing was told: the session that asked is not"],
])("what a session that is %s sees is said before and after the answer", async (writing, before, after) => {
  await openCase({ writing }, { answer: done(caseAnsweredBody({ writing })) });
  expect(form()).toHaveTextContent(before);
  type("Keep it.");
  await press("Send answer");
  expect(form()).toHaveTextContent(after);
});

test("dismissing takes two presses, and a reason only if there is one", async () => {
  const hub = await openCase();
  await press("Dismiss…");
  expect(countOf(hub, CALL_PATH_PREFIX + "dismiss")).toBe(0);
  await press("Dismiss the question");
  expect(documentsOf(hub, "dismiss")).toEqual([{ case: 21 }]);
  expect(form()).toHaveTextContent("Dismissed. Nobody was told.");
});

test("a reason that is typed is sent", async () => {
  const hub = await openCase();
  await press("Dismiss…");
  type("It was dropped.", REASON);
  await press("Dismiss the question");
  expect(documentsOf(hub, "dismiss")).toEqual([{ case: 21, reason: "It was dropped." }]);
});

test("a case that is answered in its window meanwhile keeps the text, and says why it was not taken", async () => {
  const hub = await openCase({}, { answer: refused("not_waiting", "case 21 does not wait on you", 409) });
  type("Keep it.");
  await press("Send answer");
  expect(within(form()).getByRole("alert")).toHaveTextContent("nothing was written: case 21 does not wait on you");
  hub.needsYou = NOTHING;
  await nextRead();
  expect(form()).toHaveTextContent("This question no longer waits on you.");
  expect(within(form()).getByLabelText("Your answer")).toHaveValue("Keep it.");
  expect(within(form()).queryByRole("button", { name: "Do this" })).toBeNull();
  // What is kept says which question it was.
  expect(screen.getByText("case 21")).toBeVisible();
  expect(screen.getByText("Should the page keep the old layout?")).toBeVisible();
});

test("no reply to one press: it may have been recorded, and nothing is sent again", async () => {
  const hub = await openCase({}, { answer: { kind: "hang" } });
  await press("Do this");
  expect(within(form()).getByRole("button", { name: "Do this" })).toBeDisabled();
  await elapse(REQUEST_TIMEOUT_MS);
  await settle();
  expect(within(form()).getByRole("alert")).toHaveTextContent("It may have been recorded.");
  await elapse(REQUEST_TIMEOUT_MS * 2);
  expect(countOf(hub, CALL_PATH_PREFIX + "answer")).toBe(1);
});

test("a recorded answer with neither a number nor a case is not taken for done", async () => {
  await openCase({}, { answer: done(answerRecordedBody({ answer_seq: null })) });
  type("Keep it.");
  await press("Send answer");
  expect(within(form()).getByRole("alert")).toHaveTextContent("It may have been recorded.");
});

test("a new read changes neither the text nor the focus, whatever it says of the case", async () => {
  const hub = await openCase();
  type("Keep");
  const box = within(form()).getByLabelText("Your answer");
  box.focus();
  hub.needsYou = done(needsYouBody({ entries: [caseEntryBody({ stalls: "none" }, { writing: "ended", session: null })] }));
  await nextRead();
  expect(within(form()).getByLabelText("Your answer")).toBe(box);
  expect(box).toHaveFocus();
  expect(box).toHaveValue("Keep");
  expect(form()).toHaveTextContent("nothing is told");
});
