import { fireEvent, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { CALL_PATH_PREFIX, ListSubject, READ_INTERVAL_MS } from "../data/constants";
import { done, refused } from "../testing/fake-hub";
import { fullList, fullReply } from "../testing/full-lists";
import { elapse, follow, open, resetPage, settle, signedInHub, startClock } from "../testing/open-page";
import { countOf, documentsOf, listsOf, type PageHub } from "../testing/page-hub";
import {
  messageRejectedBody,
  needsYouBody,
  questionEntryBody,
  sentBody,
  sessionBody,
  undeliveredEntryBody,
} from "../testing/samples";

const WRITE = "write_to_session";
const CANCEL = "cancel_message";
const TEXT = "Hold it until Friday.";
const NOWHERE = "amoeba has no running session that this can be sent to.";
const NOTHING = done(needsYouBody());

beforeEach(startClock);
afterEach(resetPage);

function waiting(...others: Record<string, unknown>[]): ReturnType<typeof done> {
  return done(needsYouBody({ entries: [undeliveredEntryBody(), ...others] }));
}

function running(...sessions: Record<string, unknown>[]): ReturnType<typeof done> {
  return done({ hub_door_version: 7, sessions: sessions.map((each) => sessionBody(each)) });
}

async function openNeedsYou(overrides: Parameters<typeof signedInHub>[0] = {}): Promise<PageHub> {
  const hub = signedInHub({ needsYou: waiting(), ...overrides });
  window.history.replaceState(null, "", "#/needs-you");
  open();
  await settle();
  return hub;
}

function button(name: string): HTMLElement | null {
  return screen.queryByRole("button", { name });
}

async function press(name: string): Promise<void> {
  fireEvent.click(screen.getByRole("button", { name }));
  await settle();
}

function box(): HTMLTextAreaElement {
  return screen.getByRole("textbox", { name: "Your message" });
}

function sessionsOffered(): HTMLElement[] {
  return screen.queryAllByRole("radio");
}

async function pick(place = 0): Promise<void> {
  const session = sessionsOffered()[place];
  if (session === undefined) throw new Error(`no session is offered at ${place.toString()}`);
  fireEvent.click(session);
  await settle();
}

async function nextRead(): Promise<void> {
  await elapse(READ_INTERVAL_MS);
  await settle();
}

test("it is sent again to the session picked, with the message it replaces and no question", async () => {
  const hub = await openNeedsYou({
    needsYou: done(needsYouBody({ entries: [undeliveredEntryBody({ question: "Merge now?" })] })),
    writeToSession: done(sentBody({ id: "user:414", said: 414 })),
  });
  expect(listsOf(hub, ListSubject.Sessions)).toBe(0);
  await press("Send it again…");
  expect(box()).toHaveValue(TEXT);
  expect(screen.queryByText("Answering:")).toBeNull();
  expect(button("Send")).toBeDisabled();
  await pick();
  await press("Send");
  expect(documentsOf(hub, WRITE)).toEqual([
    { session: "session-1", text: TEXT, question: null, key: expect.any(String) as unknown, replaces: "user:413" },
  ]);
  expect(screen.getByRole("status")).toHaveTextContent("Sent, as said 414.");
  expect(button("Drop it")).toBeNull();
  hub.needsYou = NOTHING;
  await nextRead();
  expect(screen.getByRole("status")).toHaveTextContent("Sent, as said 414.");
  await press("Close");
  expect(screen.queryByRole("status")).toBeNull();
  expect(screen.getByText("Nothing needs you.")).toBeVisible();
});

test("only a running session of the same member that is not behind is offered", async () => {
  await openNeedsYou({
    sessions: running(
      { session_id: "session-2", client: "codex" },
      { session_id: "session-3", member_id: "member-2" },
      { session_id: "session-4", behind: true },
    ),
  });
  await press("Send it again…");
  const group = screen.getByRole("group", { name: "Send it to" });
  expect(within(group).getAllByRole("radio")).toHaveLength(1);
  expect(group).toHaveTextContent("codex on desktop, /home/manta/repos/amoeba");
});

test("a session that was on the board before the form opened is not offered until it is read again", async () => {
  const hub = signedInHub({ needsYou: waiting() });
  open();
  await settle();
  expect(screen.getByRole("region", { name: "Sessions" })).toHaveTextContent("amoeba");
  follow("#/needs-you");
  await settle();
  hub.sessions = { kind: "hang" };
  await press("Send it again…");
  expect(screen.getByText("Reading the sessions…")).toBeVisible();
  expect(sessionsOffered()).toHaveLength(0);
});

test("in the full set one message has two sessions to go to, and the other has none", async () => {
  await openNeedsYou({ needsYou: fullReply("needs_you"), sessions: fullList("sessions") });
  const [none, two] = screen.getAllByRole("button", { name: "Send it again…" });
  if (none === undefined || two === undefined) throw new Error("the full set has fewer than two undelivered messages");
  fireEvent.click(two);
  await settle();
  expect(sessionsOffered()).toHaveLength(2);
  fireEvent.click(none);
  await settle();
  expect(sessionsOffered()).toHaveLength(2);
  expect(screen.getByText(/^trading has no running session/)).toBeVisible();
});

test("with no session to send it to only Drop is offered, until one starts", async () => {
  const hub = await openNeedsYou({ sessions: running() });
  await press("Send it again…");
  expect(screen.getByRole("status")).toHaveTextContent(NOWHERE);
  expect(screen.queryByRole("textbox")).toBeNull();
  expect(button("Send it again…")).toBeNull();
  expect(button("Drop it")).toBeEnabled();
  hub.sessions = running({});
  await nextRead();
  expect(box()).toHaveValue(TEXT);
  expect(sessionsOffered()).toHaveLength(1);
});

test("Drop it cancels the message, and says so until the entry goes", async () => {
  const hub = await openNeedsYou();
  await press("Drop it");
  expect(documentsOf(hub, CANCEL)).toEqual([{ id: "user:413" }]);
  expect(screen.getByRole("status")).toHaveTextContent("Dropped.");
  expect(button("Send it again…")).toBeNull();
  hub.needsYou = NOTHING;
  await nextRead();
  expect(screen.getByText("Nothing needs you.")).toBeVisible();
  expect(screen.queryByText("Dropped.")).toBeNull();
});

test("a message with no session to go to can be dropped from its open form", async () => {
  const hub = await openNeedsYou({ sessions: running() });
  await press("Send it again…");
  await press("Drop it");
  hub.needsYou = NOTHING;
  await nextRead();
  expect(screen.queryByRole("textbox")).toBeNull();
  expect(screen.getByText("Nothing needs you.")).toBeVisible();
});

test("a Drop that comes too late says why", async () => {
  await openNeedsYou({
    cancelMessage: done(messageRejectedBody("not_applicable", "user:413 is already answered")),
  });
  await press("Drop it");
  expect(screen.getByRole("alert")).toHaveTextContent("nothing was written: user:413 is already answered");
});

test.each([
  ["not_undelivered", "user:413 is not undelivered now"],
  ["no_such_session", "no running session has that id: it has ended"],
])("a message that is rejected as %s says why and keeps the text", async (rejection, problem) => {
  await openNeedsYou({ writeToSession: done(messageRejectedBody(rejection, problem)) });
  await press("Send it again…");
  fireEvent.change(box(), { target: { value: "Hold it until Monday." } });
  await pick();
  await press("Send");
  expect(screen.getByRole("alert")).toHaveTextContent(`nothing was written: ${problem}`);
  expect(box()).toHaveValue("Hold it until Monday.");
});

test("the session picked ends: Send is off until another is picked, which has a key of its own", async () => {
  const hub = await openNeedsYou({ writeToSession: refused("busy", "the store is busy", 503) });
  await press("Send it again…");
  await pick();
  await press("Send");
  hub.sessions = running({ session_id: "session-2" });
  await nextRead();
  expect(button("Send")).toBeDisabled();
  expect(screen.getByText(/^The session you picked can no longer be written to\./)).toBeVisible();
  await pick();
  await press("Send");
  const sent = documentsOf(hub, WRITE);
  expect(sent.map(({ session }) => session)).toEqual(["session-1", "session-2"]);
  expect(new Set(sent.map(({ key }) => key)).size).toBe(2);
});

test("the last session ends after the text was changed: the text stays, and it can be discarded", async () => {
  const hub = await openNeedsYou();
  await press("Send it again…");
  fireEvent.change(box(), { target: { value: "Changed" } });
  hub.sessions = running();
  await nextRead();
  expect(box()).toHaveValue("Changed");
  expect(screen.getByRole("status")).toHaveTextContent(NOWHERE);
  expect(button("Drop it")).toBeEnabled();
  await press("Discard the text");
  expect(screen.queryByRole("textbox")).toBeNull();
  expect(button("Send it again…")).toBeEnabled();
});

test("the entry goes while he types: the box keeps its text and focus among the other entries", async () => {
  const other = questionEntryBody({ kind: "paused_run" });
  const hub = await openNeedsYou({ needsYou: waiting(other) });
  await press("Send it again…");
  await pick();
  const typing = box();
  fireEvent.change(typing, { target: { value: "Changed" } });
  typing.focus();
  hub.needsYou = done(needsYouBody({ entries: [other] }));
  await nextRead();
  expect(box()).toBe(typing);
  expect(typing).toHaveFocus();
  expect(typing).toHaveValue("Changed");
  expect(screen.getByRole("status")).toHaveTextContent("This message no longer waits");
  expect(button("Send")).toBeDisabled();
  await press("Discard the text");
  expect(screen.queryByRole("textbox")).toBeNull();
});

test("the reply is lost and the entry goes: the same press can still be made, and says that it was sent", async () => {
  const hub = await openNeedsYou({ writeToSession: { kind: "drop" } });
  await press("Send it again…");
  await pick();
  await press("Send");
  hub.needsYou = NOTHING;
  await nextRead();
  expect(screen.getByRole("alert")).toHaveTextContent("press Send again");
  expect(screen.queryByText(/^This message no longer waits/)).toBeNull();
  hub.writeToSession = done(sentBody({ id: "user:414", said: 414 }));
  await press("Send");
  expect(screen.getByRole("status")).toHaveTextContent("Sent, as said 414.");
  const [first, second] = documentsOf(hub, WRITE);
  expect(second).toEqual(first);
});

test("the form is closed with nothing sent, and the sessions are read only while it is open", async () => {
  const hub = await openNeedsYou();
  await press("Send it again…");
  await nextRead();
  expect(listsOf(hub, ListSubject.Sessions)).toBe(2);
  await press("Do not send it");
  await nextRead();
  expect(listsOf(hub, ListSubject.Sessions)).toBe(2);
  expect(countOf(hub, CALL_PATH_PREFIX + WRITE)).toBe(0);
  expect(button("Send it again…")).toBeEnabled();
});

test("sessions that cannot be read are said to be so, and are tried again", async () => {
  const hub = await openNeedsYou({ sessions: refused("busy", "the store is busy", 503) });
  await press("Send it again…");
  expect(screen.getByText("The sessions could not be read: the store is busy")).toBeVisible();
  expect(button("Send")).toBeDisabled();
  hub.sessions = running({});
  await nextRead();
  expect(sessionsOffered()).toHaveLength(1);
});

test("the page is signed out with the form open: the text and the session picked are kept", async () => {
  const hub = await openNeedsYou();
  await press("Send it again…");
  await pick();
  hub.signedIn = false;
  await nextRead();
  const kept = screen.getByRole("list", { name: "Kept messages" });
  hub.signedIn = true;
  fireEvent.click(within(kept).getByRole("button", { name: "Send" }));
  await settle();
  expect(documentsOf(hub, WRITE)).toMatchObject([{ session: "session-1", replaces: "user:413" }]);
  expect(kept).toHaveTextContent("Sent, as said 413.");
});

test("an open message is on its session's page and is no entry", async () => {
  await openNeedsYou({ needsYou: fullReply("needs_you"), session: fullReply("session", { session: "session-1" }) });
  expect(screen.queryByText(/said 413/)).toBeNull();
  follow("#/session/session-1");
  await settle();
  expect(screen.getByText(/said 413/)).toBeVisible();
});
