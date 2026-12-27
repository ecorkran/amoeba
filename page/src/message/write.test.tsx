import { fireEvent, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { CALL_PATH_PREFIX, MESSAGE_MAX_CHARS, READ_INTERVAL_MS, REQUEST_TIMEOUT_MS } from "../data/constants";
import { done, refused } from "../testing/fake-hub";
import { elapse, follow, open, resetPage, settle, signedInHub, startClock } from "../testing/open-page";
import { countOf, documentsOf, type PageHub } from "../testing/page-hub";
import {
  endedViewBody,
  messageBody,
  messageRejectedBody,
  reportBody,
  sentBody,
  sessionBody,
  sessionViewBody,
} from "../testing/samples";

const WRITE = "write_to_session";
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;
const ASKED = "Merge now, or hold it?";
/** One character for the hub, two units of a JavaScript string. */
const EMOJI = "🙂";

beforeEach(startClock);
afterEach(resetPage);

function waitingWith(line: string | null): ReturnType<typeof done> {
  return done(sessionViewBody({ session: sessionBody({ report: reportBody({ state: "waiting", line }) }) }));
}

async function openSession(overrides: Parameters<typeof signedInHub>[0] = {}): Promise<PageHub> {
  const hub = signedInHub(overrides);
  window.history.replaceState(null, "", "#/session/session-1");
  open();
  await settle();
  return hub;
}

function box(): HTMLTextAreaElement {
  return screen.getByRole("textbox", { name: "Your message" });
}

function sendButton(): HTMLElement {
  return screen.getByRole("button", { name: "Send" });
}

function type(text: string): void {
  fireEvent.change(box(), { target: { value: text } });
}

async function press(name: string): Promise<void> {
  fireEvent.click(screen.getByRole("button", { name }));
  await settle();
}

async function nextRead(): Promise<void> {
  await elapse(READ_INTERVAL_MS);
  await settle();
}

function sentKeys(hub: PageHub): unknown[] {
  return documentsOf(hub, WRITE).map(({ key }) => key);
}

test("a message goes to its session with the line it answers and a key, and the box is empty again", async () => {
  const hub = await openSession({ session: waitingWith(ASKED) });
  expect(screen.getByText("Answering:").parentElement).toHaveTextContent(ASKED);
  type("  Hold it.\n");
  await press("Send");
  expect(documentsOf(hub, WRITE)).toEqual([
    {
      session: "session-1",
      text: "  Hold it.\n",
      question: ASKED,
      key: expect.stringMatching(UUID) as unknown,
      replaces: null,
    },
  ]);
  expect(screen.getByText("Sent, as said 413.")).toBeVisible();
  expect(box()).toHaveValue("");
  hub.session = done(sessionViewBody({ messages: [messageBody()] }));
  await nextRead();
  expect(screen.getByRole("region", { name: "Your messages" })).toHaveTextContent(/said 413.*open/);
  type("And");
  expect(screen.queryByText("Sent, as said 413.")).toBeNull();
});

test("a session that waits for nothing, or did not say for what, is asked nothing", async () => {
  const hub = await openSession({ session: waitingWith(null) });
  expect(screen.queryByText("Answering:")).toBeNull();
  type("Go on.");
  await press("Send");
  hub.session = done(sessionViewBody({ session: sessionBody({ report: reportBody({ line: "Working on it" }) }) }));
  await nextRead();
  expect(screen.queryByText("Answering:")).toBeNull();
  type("Go on.");
  await press("Send");
  expect(documentsOf(hub, WRITE).map(({ question }) => question)).toEqual([null, null]);
});

test.each([
  ["told_at_once", "It is told at once, and reads this when its current turn ends."],
  ["when_it_checks", "It sees this when it next checks its inbox. If it is sitting at its prompt,"],
])("a session that is %s says when it sees a message, before anything is typed", async (writing, words) => {
  await openSession({ session: done(sessionViewBody({ writing })) });
  expect(screen.getByRole("region", { name: "Write to it" })).toHaveTextContent(words);
});

test("Send is off while the box is blank, over the limit, or sending", async () => {
  await openSession({ writeToSession: { kind: "hang" } });
  expect(sendButton()).toBeDisabled();
  type(" \n ");
  expect(sendButton()).toBeDisabled();
  type("a".repeat(MESSAGE_MAX_CHARS + 1));
  expect(sendButton()).toBeDisabled();
  expect(screen.getByText("1 over the limit of 4000 characters")).toBeVisible();
  type("a".repeat(MESSAGE_MAX_CHARS));
  expect(sendButton()).toBeEnabled();
  expect(screen.getByText("0 characters left")).toBeVisible();
  await press("Send");
  expect(sendButton()).toBeDisabled();
  expect(box()).toHaveAttribute("readonly");
  expect(screen.getByText("Sending…")).toBeVisible();
});

test("the count is of characters as the hub counts them, and shows only near the limit", async () => {
  await openSession();
  type(EMOJI.repeat(MESSAGE_MAX_CHARS - 201));
  expect(screen.queryByText(/characters left/)).toBeNull();
  type(EMOJI.repeat(MESSAGE_MAX_CHARS - 200));
  expect(screen.getByText("200 characters left")).toBeVisible();
  expect(sendButton()).toBeEnabled();
});

test("Enter makes a line, and Cmd or Ctrl with Enter sends", async () => {
  const hub = await openSession();
  type("One");
  // An event that is not prevented is the browser's, which adds the line.
  expect(fireEvent.keyDown(box(), { key: "Enter" })).toBe(true);
  await settle();
  expect(countOf(hub, CALL_PATH_PREFIX + WRITE)).toBe(0);
  expect(fireEvent.keyDown(box(), { key: "Enter", metaKey: true })).toBe(false);
  await settle();
  type("Two");
  fireEvent.keyDown(box(), { key: "Enter", ctrlKey: true });
  await settle();
  expect(documentsOf(hub, WRITE).map(({ text }) => text)).toEqual(["One", "Two"]);
  fireEvent.keyDown(box(), { key: "Enter", ctrlKey: true });
  await settle();
  expect(countOf(hub, CALL_PATH_PREFIX + WRITE)).toBe(2);
});

test("the session reports again while he types: the line stays, with the text and the focus", async () => {
  const hub = await openSession({ session: waitingWith(ASKED) });
  type("Hold");
  const typing = box();
  typing.focus();
  hub.session = waitingWith("Something else?");
  await nextRead();
  expect(box()).toBe(typing);
  expect(typing).toHaveFocus();
  expect(typing).toHaveValue("Hold");
  expect(screen.getByText("Answering:").parentElement).toHaveTextContent(ASKED);
  type("Hold it.");
  await press("Send");
  expect(documentsOf(hub, WRITE)).toMatchObject([{ text: "Hold it.", question: ASKED }]);
});

test("before he types the line is the session's newest, and typing over nothing keeps none", async () => {
  const hub = await openSession({ session: waitingWith(ASKED) });
  hub.session = waitingWith("Something else?");
  await nextRead();
  expect(screen.getByText("Answering:").parentElement).toHaveTextContent("Something else?");
  hub.session = done(sessionViewBody());
  await nextRead();
  type("By the way");
  hub.session = waitingWith(ASKED);
  await nextRead();
  expect(screen.queryByText("Answering:")).toBeNull();
  await press("Send");
  expect(documentsOf(hub, WRITE)).toMatchObject([{ question: null }]);
});

test.each(["before", "after"])("a line that is cleared %s he types is not sent", async (when) => {
  const hub = await openSession({ session: waitingWith(ASKED) });
  if (when === "after") type("Another thing.");
  await press("Clear the line it answers");
  if (when === "before") type("Another thing.");
  await nextRead();
  expect(screen.queryByText("Answering:")).toBeNull();
  await press("Send");
  expect(documentsOf(hub, WRITE)).toMatchObject([{ text: "Another thing.", question: null }]);
  // A new line of the session's is offered again.
  hub.session = waitingWith("Something else?");
  await nextRead();
  expect(screen.getByText("Answering:").parentElement).toHaveTextContent("Something else?");
});

test("the reply is lost: the text stays, and the same text is sent with the same key", async () => {
  const hub = await openSession({ writeToSession: { kind: "drop" } });
  type("Hold it.");
  await press("Send");
  expect(screen.getByRole("alert")).toHaveTextContent("It may have been sent.");
  expect(box()).toHaveValue("Hold it.");
  hub.writeToSession = done(sentBody());
  await press("Send");
  const [first, second] = sentKeys(hub);
  expect(second).toBe(first);
  // The next message is another one, though its text is the same.
  type("Hold it.");
  await press("Send");
  expect(new Set(sentKeys(hub)).size).toBe(2);
});

test("the reply is lost and the text changed first: another key", async () => {
  const hub = await openSession({ writeToSession: { kind: "drop" } });
  type("Hold it.");
  await press("Send");
  type("Hold it until Friday.");
  expect(screen.getByRole("alert")).toHaveTextContent("It may have been sent.");
  await press("Send");
  expect(new Set(sentKeys(hub)).size).toBe(2);
});

test.each([
  ["ends", endedViewBody()],
  ["falls behind", sessionViewBody({ writing: "behind" })],
])("the reply is lost and the session %s: the same press can still be made, and no other", async (_, view) => {
  const hub = await openSession({ writeToSession: { kind: "drop" } });
  type("Hold it.");
  await press("Send");
  hub.session = done(view);
  await nextRead();
  expect(screen.getByRole("alert")).toHaveTextContent("press Send again");
  expect(screen.queryByText(/until you discard it|Upgrade that machine/)).toBeNull();
  expect(sendButton()).toBeEnabled();
  expect(screen.getByRole("button", { name: "Discard the text" })).toBeEnabled();
  hub.writeToSession = refused("busy", "the store is busy", 503);
  await press("Send");
  expect(sendButton()).toBeEnabled();
  expect(screen.getByRole("alert")).toHaveTextContent(/An earlier press .* may have been sent\..*press Send again/);
  type("Hold it until Friday.");
  expect(sendButton()).toBeDisabled();
  expect(screen.getByRole("alert")).toHaveTextContent(/An earlier press .* may have been sent\.$/);
  expect(new Set(sentKeys(hub)).size).toBe(1);
});

test("the reply is lost, the session ends and the hub says it holds no such message: Send is off", async () => {
  const problem = "no running session has the id session-1: it has ended";
  const hub = await openSession({ writeToSession: { kind: "drop" } });
  type("Hold it.");
  await press("Send");
  hub.session = done(endedViewBody());
  await nextRead();
  hub.writeToSession = done(messageRejectedBody("malformed", "key: not a UUID"));
  await press("Send");
  expect(screen.getByRole("alert")).toHaveTextContent("An earlier press");
  expect(sendButton()).toBeEnabled();
  hub.writeToSession = done(messageRejectedBody("no_such_session", problem));
  await press("Send");
  expect(screen.getByRole("alert")).toHaveTextContent(`nothing was written: ${problem}`);
  expect(screen.getByRole("alert")).not.toHaveTextContent("may have been sent");
  expect(screen.getByText(/^This session has ended, so this cannot be sent to it\./)).toBeVisible();
  expect(sendButton()).toBeDisabled();
  expect(box()).toHaveValue("Hold it.");
});

test("the reply is lost and the changed text is rejected: the first may still have been sent, until one is", async () => {
  const hub = await openSession({ writeToSession: { kind: "drop" } });
  type("Hold it.");
  await press("Send");
  type("Hold it until Friday.");
  hub.writeToSession = done(messageRejectedBody("session_behind", "upgrade that machine"));
  await press("Send");
  expect(screen.getByRole("alert")).toHaveTextContent(/An earlier press .* may have been sent\.$/);
  hub.writeToSession = done(sentBody());
  await press("Send");
  type("Another.");
  hub.writeToSession = refused("busy", "the store is busy", 503);
  await press("Send");
  expect(screen.getByRole("alert")).not.toHaveTextContent("may have been sent");
});

test("two replies are lost and the hub refuses the second text: the first may still have been sent", async () => {
  const hub = await openSession({ writeToSession: { kind: "drop" } });
  type("Hold it.");
  await press("Send");
  type("Hold it until Friday.");
  await press("Send");
  hub.writeToSession = done(messageRejectedBody("no_such_session", "it has ended"));
  await press("Send");
  const [first, second, third] = sentKeys(hub);
  expect(second).not.toBe(first);
  expect(third).toBe(second);
  expect(screen.getByRole("alert")).toHaveTextContent(/nothing was written: .*An earlier press .* may have been sent\.$/);
});

test("the reply is lost, the session ends and the text is changed: the box no longer says to press Send", async () => {
  const hub = await openSession({ writeToSession: { kind: "drop" } });
  type("Hold it.");
  await press("Send");
  hub.session = done(endedViewBody());
  await nextRead();
  type("Hold it until Friday.");
  expect(screen.getByRole("alert")).toHaveTextContent("It may have been sent.");
  expect(screen.getByRole("alert")).not.toHaveTextContent("press Send again");
  expect(screen.getByText(/^This session has ended, so this cannot be sent to it\./)).toBeVisible();
  expect(sendButton()).toBeDisabled();
});

test("a rejection shows, and the text stays", async () => {
  const problem = "no running session has the id session-1: it has ended";
  await openSession({ writeToSession: done(messageRejectedBody("no_such_session", problem)) });
  type("Hold it.");
  await press("Send");
  expect(screen.getByRole("alert")).toHaveTextContent(`nothing was written: ${problem}`);
  expect(box()).toHaveValue("Hold it.");
  expect(sendButton()).toBeEnabled();
});

test("no reply comes and nobody presses anything: it was sent once", async () => {
  const hub = await openSession({ writeToSession: { kind: "hang" } });
  type("Hold it.");
  await press("Send");
  await elapse(REQUEST_TIMEOUT_MS);
  await settle();
  expect(screen.getByRole("alert")).toHaveTextContent("no answer in 15 seconds. It may have been sent.");
  expect(box()).toHaveValue("Hold it.");
  expect(sendButton()).toBeEnabled();
  await elapse(REQUEST_TIMEOUT_MS * 10);
  expect(countOf(hub, CALL_PATH_PREFIX + WRITE)).toBe(1);
});

test("a cancel with no reply is sent once too", async () => {
  const hub = await openSession({
    session: done(sessionViewBody({ messages: [messageBody()] })),
    cancelMessage: { kind: "hang" },
  });
  await press("Cancel message 413");
  await elapse(REQUEST_TIMEOUT_MS * 10);
  expect(screen.getByRole("alert")).toHaveTextContent("It may have been cancelled");
  expect(countOf(hub, CALL_PATH_PREFIX + "cancel_message")).toBe(1);
});

test("the session ends while he types: the box says so and keeps the text and the focus until it is discarded", async () => {
  const hub = await openSession();
  type("Hold");
  const typing = box();
  typing.focus();
  hub.session = done(endedViewBody());
  await nextRead();
  expect(screen.getByText(/^This session has ended, so this cannot be sent to it\./)).toBeVisible();
  expect(box()).toBe(typing);
  expect(typing).toHaveFocus();
  expect(typing).toHaveValue("Hold");
  expect(sendButton()).toBeDisabled();
  await press("Discard the text");
  expect(screen.queryByRole("textbox")).toBeNull();
  expect(countOf(hub, CALL_PATH_PREFIX + WRITE)).toBe(0);
});

test("text is kept by session while another part of the page is open, and only in memory", async () => {
  const hub = await openSession();
  type("Hold");
  hub.session = done(sessionViewBody({ session: sessionBody({ session_id: "session-2" }) }));
  follow("#/session/session-2");
  await settle();
  expect(box()).toHaveValue("");
  hub.session = done(sessionViewBody());
  follow("#/session/session-1");
  await settle();
  expect(box()).toHaveValue("Hold");
  expect([localStorage.length, sessionStorage.length]).toEqual([0, 0]);
});

test("a sign-in that ends keeps the text, which can be sent once the browser is signed in again", async () => {
  const hub = await openSession({ session: waitingWith(ASKED) });
  type("Hold it.");
  hub.signedIn = false;
  await press("Send");
  expect(screen.getByRole("alert")).toHaveTextContent("you are signed out. Run amoeba view to sign in.");
  await nextRead();
  const kept = screen.getByRole("list", { name: "Kept messages" });
  expect(kept).toHaveTextContent(ASKED);
  expect(within(kept).getByRole("textbox", { name: "Your message to amoeba" })).toHaveValue("Hold it.");
  hub.signedIn = true;
  await press("Send");
  expect(kept).toHaveTextContent("Sent, as said 413.");
  expect(documentsOf(hub, WRITE).at(-1)).toMatchObject({ session: "session-1", text: "Hold it.", question: ASKED });
});
