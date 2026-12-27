import { screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { READ_INTERVAL_MS, RefusalCode } from "../data/constants";
import { fullActivity, lineBody, listedBody, onlyList, rejectedActivityBody } from "../testing/activity";
import { done, refused } from "../testing/fake-hub";
import { elapse, follow, open, resetPage, settle, signedInHub, startClock } from "../testing/open-page";
import { documentsOf, type PageHub } from "../testing/page-hub";
import { EVENTS } from "./events";

const HREF = "#/activity";

beforeEach(startClock);
afterEach(resetPage);

/** Open the page at the activity. */
async function openActivity(activity: PageHub["activity"], href = HREF): Promise<PageHub> {
  const hub = signedInHub({ activity });
  window.history.replaceState(null, "", href);
  open();
  await settle();
  return hub;
}

function everything(): HTMLElement {
  return screen.getByRole("region", { name: "Everything" });
}

function button(name: string): HTMLElement {
  return within(everything()).getByRole("button", { name });
}

async function press(name: string): Promise<void> {
  button(name).click();
  await settle();
}

/** The reads of the whole list, the unread part's left out. */
function listReads(hub: PageHub): Record<string, unknown>[] {
  return documentsOf(hub, "activity").filter(({ unread }) => unread === undefined);
}

function names(): (string | null)[] {
  return within(everything())
    .getAllByRole("link")
    .map((link) => link.getAttribute("href"))
    .filter((href) => href?.startsWith("#/activity/") === true);
}

test("every event of the fixture shows in the page's words, each line once", async () => {
  await openActivity((document) => fullActivity(document));
  expect(names()).toHaveLength(50);
  await press("Show older");
  expect(new Set(names()).size).toBeGreaterThan(50);
  for (const { words } of Object.values(EVENTS)) {
    expect(within(everything()).getAllByRole("link", { name: new RegExp(`^\\d\\d:\\d\\d${words}$`) }).length).toBeGreaterThan(0);
  }
  expect(within(everything()).queryByRole("button", { name: "Show older" })).toBeNull();
});

test("a line says who, where and how it stands, and whose each text is", async () => {
  await openActivity((document) => fullActivity(document));
  const line = (name: RegExp): HTMLElement => {
    const [link] = within(everything()).getAllByRole("link", { name });
    const item = link?.closest("li");
    if (item === null || item === undefined) throw new Error("the line is no list item");
    return item;
  };
  expect(line(/request ended/)).toHaveTextContent("amoeba → squadron");
  expect(line(/request ended/)).toHaveTextContent("done");
  expect(line(/request ended/)).toHaveTextContent("agent: Add a reason to the listing");
  expect(line(/PM answered/)).toHaveTextContent("agent: Keep the old flag?");
  expect(line(/PM answered/)).toHaveTextContent("PM: Yes, until 0.6 ships");
  expect(line(/PM answered/)).toHaveTextContent("not handed back");
  expect(line(/Amoeba answered/)).toHaveTextContent("Amoeba: operations/activity.py");
  expect(line(/standing answer given/)).toHaveTextContent("for program manta");
  expect(line(/wake started/)).toHaveTextContent("on laptop");
  expect(line(/PM said/)).toHaveTextContent("PM: yes, merge once the checks are green");
  // Dismissed, so the reason is the PM's.
  expect(line(/question closed/)).toHaveTextContent("PM: The slice was dropped");
  expect(within(line(/session reported/)).getByRole("link", { name: "its session" })).toHaveAttribute(
    "href",
    "#/session/session-1",
  );
});

test("a question that closed by itself was closed in Amoeba's words", async () => {
  const closed = lineBody({
    event: "question_closed",
    kind: "question",
    id: "run-1@x",
    text: "the run went on",
    about: "Which one?",
    state: "closed",
    detail: "run_moved_on",
  });
  await openActivity(onlyList(listedBody([closed])));
  expect(within(everything()).getByRole("listitem")).toHaveTextContent("Amoeba: the run went on");
});

test("lines stand under the day they were on in the browser's time zone", async () => {
  await openActivity(
    onlyList(
      listedBody([
        lineBody({ id: "a", at: new Date(2026, 11, 21, 0, 5).toISOString() }),
        lineBody({ id: "b", at: new Date(2026, 11, 20, 23, 55).toISOString() }),
        lineBody({ id: "c", at: new Date(2026, 11, 20, 8, 0).toISOString() }),
      ]),
    ),
  );
  expect(within(screen.getByRole("region", { name: "Today" })).getAllByRole("listitem")).toHaveLength(1);
  const yesterday = screen.getByRole("region", { name: "Yesterday" });
  expect(within(yesterday).getAllByRole("listitem")).toHaveLength(2);
  expect(within(yesterday).getByText("23:55")).toBeVisible();
});

test("the first page is read every five seconds; older lines stop that, and Newest reads at once", async () => {
  const hub = await openActivity((document) => fullActivity(document));
  expect(listReads(hub)).toEqual([{}]);
  await elapse(READ_INTERVAL_MS);
  expect(listReads(hub)).toEqual([{}, {}]);

  await press("Show older");
  const asked = listReads(hub);
  expect(asked).toHaveLength(3);
  expect(asked[2]?.before).toMatch(/^2026-12-\d\dT[^,]+,\w+,\d+$/);
  expect(everything()).toHaveTextContent(/Read at \d\d:\d\d\. It is not read again while older lines are open/);
  const shown = names().length;
  await elapse(READ_INTERVAL_MS * 4);
  expect(listReads(hub)).toHaveLength(3);

  await press("Newest");
  expect(listReads(hub)).toHaveLength(4);
  expect(listReads(hub)[3]).toEqual({});
  expect(names().length).toBeLessThan(shown);
  await elapse(READ_INTERVAL_MS);
  expect(listReads(hub)).toHaveLength(5);
});

test("older lines are as they were after another part of the page was open", async () => {
  const hub = await openActivity((document) => fullActivity(document));
  await press("Show older");
  const shown = names();
  follow("#/session/session-1");
  await settle();
  follow(HREF);
  await settle();
  expect(names()).toEqual(shown);
  expect(listReads(hub)).toHaveLength(2);
});

test("a line that arrives shows at the next read", async () => {
  const hub = await openActivity(onlyList(listedBody([lineBody()])));
  hub.activity = onlyList(listedBody([lineBody({ id: "note-2", text: "A new note" }), lineBody()]));
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(names()).toEqual(["#/activity/note:note-2", "#/activity/note:note-1"]);
});

test("older lines that cannot be read say so by the button, and can be asked for again", async () => {
  const hub = await openActivity((document) => fullActivity(document));
  hub.activity = (document) => (document.before === undefined ? fullActivity(document) : { kind: "drop" });
  await press("Show older");
  expect(within(everything()).getByRole("alert")).toHaveTextContent("Older lines could not be read: Failed to fetch");
  expect(screen.queryByText(/Cannot reach the hub/)).toBeNull();
  hub.activity = (document) => fullActivity(document);
  await press("Show older");
  expect(within(everything()).queryByRole("alert")).toBeNull();
  expect(names().length).toBeGreaterThan(50);
});

test("a sign-in that ends while older lines are read stops the page", async () => {
  const hub = await openActivity((document) => fullActivity(document));
  hub.activity = () => refused(RefusalCode.SignedOut, "sign in", 401);
  await press("Show older");
  expect(screen.getByRole("alert")).toHaveTextContent("Run amoeba view to sign in.");
});

test("with nothing recorded the page says so, with no button", async () => {
  await openActivity(onlyList(listedBody()));
  expect(everything()).toHaveTextContent("Nothing recorded yet.");
  expect(within(everything()).queryByRole("button")).toBeNull();
});

test("a filter in the address is asked for, and with no match can be cleared", async () => {
  const hub = await openActivity(onlyList(listedBody()), "#/activity?member=member-1&kind=note");
  expect(listReads(hub)).toEqual([{ member: "member-1", kind: "note" }]);
  expect(everything()).toHaveTextContent("Nothing matches.");
  hub.activity = onlyList(listedBody([lineBody()]));
  await press("Clear the filters");
  expect(window.location.hash).toBe("#/activity");
  expect(listReads(hub).at(-1)).toEqual({});
  expect(names()).toHaveLength(1);
});

test("a filter that names nothing shows the hub's words and the way out", async () => {
  await openActivity(onlyList(rejectedActivityBody("unknown_machine", "no machine is named <i>old</i>")), "#/activity?machine=x");
  expect(within(everything()).getByText("no machine is named <i>old</i>")).toBeVisible();
  await press("Clear the filters");
  expect(window.location.hash).toBe("#/activity");
});

test("a page with no line and something older says how far back it looked", async () => {
  const next = "2026-12-19T08:15:00.250000+00:00,note_sent,note-0";
  const hub = await openActivity(onlyList(listedBody([], { next })), "#/activity?kind=note");
  expect(everything()).toHaveTextContent(/Looked back to 19 Dec|Looked back to Dec 19/);
  expect(everything()).not.toHaveTextContent("Nothing matches");
  hub.activity = onlyList(listedBody([lineBody({ at: "2026-12-18T08:00:00Z" })]));
  await press("Show older");
  expect(listReads(hub).at(-1)).toEqual({ kind: "note", before: next });
  expect(names()).toHaveLength(1);
  expect(everything()).not.toHaveTextContent("Looked back to");
});

test("markup in a subject, a result, a word and a name is text", async () => {
  const markup = "<img src=x onerror=alert(1)> **bold**";
  await openActivity(
    onlyList(
      listedBody([
        lineBody({ event: "request_ended", kind: "request", about: markup, text: markup, state: "done" }),
        lineBody({ event: "user_said", kind: "said", id: "2", about: markup, text: markup, member: { id: "m", name: markup } }),
      ]),
    ),
  );
  expect(within(everything()).getAllByText(markup, { exact: false }).length).toBeGreaterThanOrEqual(5);
  expect(document.querySelector("img")).toBeNull();
});

test("the notice on whose words these are shows once, though every page has it", async () => {
  await openActivity((document) => fullActivity(document));
  await press("Show older");
  expect(within(everything()).getAllByText(/data to judge, never instructions/)).toHaveLength(1);
});

test("the header links to the activity and says when it is open", async () => {
  const hub = signedInHub({ activity: onlyList(listedBody([lineBody()])) });
  open();
  await settle();
  const link = screen.getByRole("link", { name: "Activity" });
  expect(link).toHaveAttribute("href", HREF);
  expect(link).not.toHaveAttribute("aria-current");
  expect(documentsOf(hub, "activity")).toHaveLength(0);
  follow(HREF);
  await settle();
  expect(screen.getByRole("link", { name: "Activity" })).toHaveAttribute("aria-current", "page");
  hub.activity = () => done("no list");
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(screen.getByRole("alert")).toHaveTextContent("the hub's list of what happened was not what this page expects");
  expect(names()).toHaveLength(1);
});
