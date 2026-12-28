import { screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { READ_INTERVAL_MS, RefusalCode, REQUEST_TIMEOUT_MS } from "../data/constants";
import { fullActivity, lineBody, listedBody } from "../testing/activity";
import { done, refused, type Route } from "../testing/fake-hub";
import { listReads, openActivity } from "../testing/open-activity";
import { elapse, resetPage, settle, startClock } from "../testing/open-page";
import { documentsOf, type PageHub } from "../testing/page-hub";

const PART = "While you were away";
/** The highest answer and the highest `decision_no` of the `full` set. */
const ALL_READ = { answers: 60, cases: 9 };
const ONLY_CASES_UNREAD = { answers: ALL_READ.answers };
const ONLY_ANSWERS_UNREAD = { cases: ALL_READ.cases };

beforeEach(startClock);
afterEach(resetPage);

function part(): HTMLElement {
  return screen.getByRole("region", { name: PART });
}

function markButton(): HTMLElement {
  return within(part()).getByRole("button", { name: /^Mark \d+ read$/ });
}

function unreadReads(hub: PageHub): Record<string, unknown>[] {
  return documentsOf(hub, "activity").filter(({ unread }) => unread === true);
}

async function press(button: HTMLElement): Promise<void> {
  button.click();
  await settle();
}

/** The cases the part lists, by number. */
function casesListed(): (string | undefined)[] {
  const hrefs = within(part())
    .getAllByRole("link")
    .map((link) => decodeURIComponent(link.getAttribute("href") ?? ""));
  return hrefs.flatMap((href) => /case:(\d+)/.exec(href)?.[1] ?? []);
}

/** A hub with `count` unread answers up to number `through`, and those alone in its list. */
function unreadUpTo(through: number, count: number): PageHub["activity"] {
  const answer = lineBody({ event: "amoeba_answered", kind: "amoeba_answer", id: through.toString(), text: "Yes" });
  return ({ unread }) =>
    done(listedBody([answer], unread === true ? { marker: 0, unread_count: count, read_through: through } : {}));
}

test("the unread answers and cases stand apart, above the list, which has them too", async () => {
  const hub = await openActivity((document) => fullActivity(document));
  expect(unreadReads(hub)).toEqual([{ unread: true }]);
  const headings = screen.getAllByRole("heading", { level: 2 }).map((heading) => heading.textContent);
  expect(headings).toEqual([PART, "Everything"]);
  const links = within(part()).getAllByRole("link", { name: /answered$/ });
  expect(links).toHaveLength(48);
  expect(casesListed()).toEqual(["13", "11"]);
  const [first] = links;
  const everywhere = screen.getAllByRole("link").map((link) => link.getAttribute("href"));
  expect(everywhere.filter((href) => href === first?.getAttribute("href"))).toHaveLength(2);
});

test("with nothing unread the part is not on the page", async () => {
  await openActivity((document) => fullActivity(document, ALL_READ));
  expect(screen.queryByRole("region", { name: PART })).toBeNull();
  expect(screen.queryByRole("button", { name: /^Mark/ })).toBeNull();
});

test("the button counts every unread answer and case and marks both through the newest in one call, with older pages open too", async () => {
  const hub = await openActivity((document) => fullActivity(document));
  expect(markButton()).toHaveTextContent("Mark 60 read");
  await press(within(part()).getByRole("button", { name: "Show older" }));
  expect(within(part()).getAllByRole("link", { name: /answered$/ })).toHaveLength(58);
  expect(markButton()).toHaveTextContent("Mark 60 read");
  await press(markButton());
  expect(documentsOf(hub, "mark_read")).toEqual([{ through: 60, cases_through: 9 }]);
});

test("cases alone are counted and marked, and no number is sent for answers", async () => {
  const hub = await openActivity((document) => fullActivity(document, ONLY_CASES_UNREAD));
  expect(casesListed()).toEqual(["13", "11"]);
  expect(within(part()).queryByRole("link", { name: /answered$/ })).toBeNull();
  expect(markButton()).toHaveTextContent("Mark 2 read");
  await press(markButton());
  expect(documentsOf(hub, "mark_read")).toEqual([{ cases_through: 9 }]);
});

test("answers alone are counted and marked, and no number is sent for cases", async () => {
  const hub = await openActivity((document) => fullActivity(document, ONLY_ANSWERS_UNREAD));
  expect(casesListed()).toEqual([]);
  expect(markButton()).toHaveTextContent("Mark 58 read");
  await press(markButton());
  expect(documentsOf(hub, "mark_read")).toEqual([{ through: 60 }]);
});

test("the part has its own older pages: they stop its timer and not the list's", async () => {
  const hub = await openActivity((document) => fullActivity(document));
  await press(within(part()).getByRole("button", { name: "Show older" }));
  expect(unreadReads(hub)).toHaveLength(2);
  const before = listReads(hub).length;
  await elapse(READ_INTERVAL_MS * 2);
  expect(unreadReads(hub)).toHaveLength(2);
  expect(listReads(hub).length).toBe(before + 2);
  await press(within(part()).getByRole("button", { name: "Newest" }));
  expect(unreadReads(hub)).toHaveLength(3);
  expect(within(part()).getAllByRole("link", { name: /answered$/ })).toHaveLength(48);
});

test("marking takes the part away, and reads both lists again", async () => {
  const hub = await openActivity((document) => fullActivity(document));
  const [listed, unread] = [listReads(hub).length, unreadReads(hub).length];
  hub.activity = (document) => fullActivity(document, ALL_READ);
  await press(markButton());
  expect(screen.queryByRole("region", { name: PART })).toBeNull();
  expect(listReads(hub)).toHaveLength(listed + 1);
  expect(unreadReads(hub)).toHaveLength(unread + 1);
});

test("marking leaves the list below alone while its older lines are open", async () => {
  const hub = await openActivity((document) => fullActivity(document));
  const older = screen.getAllByRole("button", { name: "Show older" }).filter((button) => !part().contains(button));
  expect(older).toHaveLength(1);
  await press(older[0] as HTMLElement);
  const listed = listReads(hub).length;
  hub.activity = (document) => fullActivity(document, ALL_READ);
  await press(markButton());
  expect(screen.queryByRole("region", { name: PART })).toBeNull();
  expect(listReads(hub)).toHaveLength(listed);
  expect(screen.getByText(/It is not read again while older lines are open/)).toBeInTheDocument();
});

test("an answer recorded after the read is not marked, and shows at the next read", async () => {
  const hub = await openActivity(unreadUpTo(7, 2));
  hub.activity = unreadUpTo(8, 1);
  await press(markButton());
  expect(documentsOf(hub, "mark_read")).toEqual([{ through: 7 }]);
  expect(markButton()).toHaveTextContent("Mark 1 read");
  expect(markButton()).toBeEnabled();
});

test("the button is off while it is sent, and with no reply in fifteen seconds the part stays", async () => {
  const hub = await openActivity(unreadUpTo(7, 2));
  hub.markRead = { kind: "hang" };
  await press(markButton());
  expect(markButton()).toBeDisabled();
  await elapse(REQUEST_TIMEOUT_MS);
  expect(within(part()).getByRole("alert")).toHaveTextContent("no answer in 15 seconds. They may have been marked read");
  expect(markButton()).toBeEnabled();
  expect(documentsOf(hub, "mark_read")).toHaveLength(1);
});

test.each<[string, Route, string]>([
  [
    "a rejection",
    done({ outcome: "rejected", rejection: "beyond_last_record", previous: 0, current: 0, problems: ["the last answer is 5"] }),
    "The hub marked nothing read: the last answer is 5",
  ],
  ["a hub error", refused(RefusalCode.HubError, "the store is locked", 500), "The hub marked nothing read: the store is locked"],
  ["a reply of another shape", done("marked"), "not what this page expects"],
])("%s is shown and the part stays, and pressing again can succeed", async (_name, route, words) => {
  const hub = await openActivity(unreadUpTo(7, 2));
  hub.markRead = route;
  await press(markButton());
  expect(within(part()).getByRole("alert")).toHaveTextContent(words);
  hub.markRead = done({ outcome: "unchanged", rejection: null, previous: 7, current: 7, problems: [] });
  await press(markButton());
  expect(within(part()).queryByRole("alert")).toBeNull();
});

test("a sign-in that ended marks nothing, and the page asks for a new one at its next read", async () => {
  const hub = await openActivity(unreadUpTo(7, 2));
  hub.signedIn = false;
  await press(markButton());
  expect(within(part()).getByRole("alert")).toHaveTextContent("Nothing was marked read: you are signed out.");
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(screen.getByRole("alert")).toHaveTextContent("Run amoeba view to sign in.");
});
