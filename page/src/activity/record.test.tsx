import { screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { hrefOf } from "../address/addresses";
import { READ_INTERVAL_MS } from "../data/constants";
import { fullActivity, rejectedActivityBody } from "../testing/activity";
import { fullList } from "../testing/full-lists";
import { done } from "../testing/fake-hub";
import { HREF, openActivity } from "../testing/open-activity";
import { elapse, follow, resetPage, settle, startClock } from "../testing/open-page";
import { documentsOf, type PageHub } from "../testing/page-hub";

const LISTS = { programs: fullList("programs"), machines: fullList("machines") };

beforeEach(startClock);
afterEach(resetPage);

function hrefTo(record: string): string {
  return hrefOf({ kind: "activity_record", record });
}

function openRecord(record: string): Promise<PageHub> {
  return openActivity((document) => fullActivity(document), hrefTo(record), LISTS);
}

/** The record on the page, by its heading. */
function shown(kind: string): HTMLElement {
  return screen.getByRole("region", { name: kind });
}

/** What the fact with this label says. */
function fact(label: string): HTMLElement {
  const term = screen.getByText(label, { selector: "dt" });
  const says = term.nextElementSibling;
  if (!(says instanceof HTMLElement)) throw new Error(`${label} says nothing`);
  return says;
}

/** The text under a label, with whose words it is. */
function text(label: string): HTMLElement {
  const block = screen.getByText(label, { selector: "span" }).closest("div");
  if (block === null) throw new Error(`${label} is not over a text`);
  return block;
}

test("a request is shown whole: its parties, its state, its texts and the words it names", async () => {
  const hub = await openRecord("request:ask-384");
  expect(documentsOf(hub, "activity")).toEqual([{ record: "request:ask-384" }]);
  expect(shown("Request")).toHaveTextContent("request:ask-384");
  expect(fact("From")).toHaveTextContent("amoeba");
  expect(within(fact("To")).getByRole("link", { name: "squadron" })).toHaveAttribute(
    "href",
    "#/activity?member=member-squadron",
  );
  expect(fact("State")).toHaveTextContent("done");
  expect(fact("Version")).toHaveTextContent("0.25.15");
  expect(text("Subject")).toHaveTextContent("(agent)Add a reason to the listing");
  expect(text("Body")).toHaveTextContent("Please add one, <b>as text</b>.");
  expect(text("Result")).toHaveTextContent("In 0.25.15");
  expect(shown("Request")).toHaveTextContent("the PM's words number 398, which are no longer kept");
  expect(document.querySelector("b")).toBeNull();
});

test("a note to a program has its whole subject, and the words it names as the PM's", async () => {
  await openRecord("note:note-88");
  expect(within(fact("To")).getByRole("link", { name: "trading" })).toHaveAttribute("href", "#/activity?program=trading");
  expect(text("Subject")).toHaveTextContent(/before the week ends\.$/);
  expect(text("Body")).toHaveTextContent("<script>alert(1)</script> is only text.");
  expect(screen.getByRole("link", { name: "the PM's words number 412" })).toHaveAttribute("href", hrefTo("said:412"));
  expect(text("Those words")).toHaveTextContent("(PM)");
});

test("a release note opens by its id, which has a colon", async () => {
  await openRecord("note:release:4f0c2a9d1b7e4f0c");
  expect(text("Subject")).toHaveTextContent("squadron released 0.25.15");
});

test("a question links to its answer, and the answer back to it", async () => {
  await openRecord("question:run-20261221-p6-91@2026-12-21T11:44:00+00:00");
  expect(shown("Question")).toHaveTextContent("run-20261221-p6-91");
  expect(fact("State")).toHaveTextContent("answered");
  expect(text("Question")).toHaveTextContent("(agent)Keep the old flag?");
  const answer = within(fact("Answers")).getByRole("link", { name: "pm_answer:60" });
  follow(answer.getAttribute("href") ?? "");
  await settle();
  expect(shown("PM's answer")).toHaveTextContent("Yes, until 0.6 ships");
  expect(text("Answer")).toHaveTextContent("(PM)Yes, until 0.6 ships");
  expect(fact("Handed back")).toHaveTextContent("not handed back");
  expect(fact("Asked the PM because")).toHaveTextContent("no answer on file");
  expect(within(fact("Answers")).getByRole("link")).toHaveAttribute(
    "href",
    hrefTo("question:run-20261221-p6-91@2026-12-21T11:44:00+00:00"),
  );
});

test("a question that waits on a request links to it", async () => {
  await openActivity(
    (document) => {
      const route = fullActivity({ record: "question:run-20261221-p4-12@2026-12-21T10:58:00+00:00" });
      if (document.record === undefined || route.kind !== "reply") return route;
      const { result } = route.body as { result: { record: { question: object } } }; // the fixture's own reply
      const question = { ...result.record.question, state: "waiting_on_request", request_id: "ask-384" };
      return done({ ...result, record: { ...result.record, question } });
    },
    hrefTo("question:run-1@x"),
  );
  expect(fact("State")).toHaveTextContent("waiting on request");
  expect(within(fact("On request")).getByRole("link")).toHaveAttribute("href", hrefTo("request:ask-384"));
});

test("a dismissed question has the PM's reason, and Amoeba's for not answering", async () => {
  await openRecord("question:run-20261221-p4-12@2026-12-21T10:58:00+00:00");
  expect(text("Why it was closed")).toHaveTextContent("(PM)The slice was dropped");
  expect(text("Why it was not answered")).toHaveTextContent("(Amoeba)No passage says.");
});

test("Amoeba's answer says what it cited and how the check went", async () => {
  await openRecord("amoeba_answer:59");
  expect(text("Answer")).toHaveTextContent("(Amoeba)operations/activity.py");
  expect(fact("Handed back")).toHaveTextContent("resumed");
  expect(fact("Cites s-7")).toHaveTextContent("standing:7");
  expect(fact("Check")).toHaveTextContent("yes");
});

test("a standing answer says whom it is for and what became of it", async () => {
  await openRecord("standing:8");
  expect(shown("Standing answer")).toHaveTextContent("Prefer the smaller change");
  expect(within(fact("For")).getByRole("link", { name: "manta" })).toBeVisible();
  expect(fact("State")).toHaveTextContent("active");
  follow(hrefTo("standing:7"));
  await settle();
  expect(fact("For")).toHaveTextContent("every member");
  expect(fact("State")).toHaveTextContent("withdrawn");
  expect(text("Why it was withdrawn")).toHaveTextContent("(PM)Only for the page");
});

test("a release has its commit, its version and what it touched", async () => {
  await openRecord("release:31");
  expect(fact("Version")).toHaveTextContent("0.25.15");
  expect(fact("Commit")).toHaveTextContent("4f0c2a9d1b7e4f0c2a9d1b7e4f0c2a9d1b7e4f0c");
  expect(fact("Touched")).toHaveTextContent("cli, listing");
  expect(text("What changed")).toHaveTextContent("the --quiet flag");
});

test("a wake has its machine, its end and its exit code", async () => {
  await openRecord("wake:wake-7");
  expect(within(fact("Machine")).getByRole("link", { name: "laptop" })).toHaveAttribute("href", "#/activity?machine=laptop");
  expect(fact("State")).toHaveTextContent("exited");
  expect(fact("Exit code")).toHaveTextContent("0");
});

test.each([
  ["2026-12-21T12:00:01Z", "running"],
  ["2026-12-21T12:00:00Z", "overdue"],
])("a wake with no end and a deadline of %s is %s at noon", async (deadline, words) => {
  await openActivity(() => {
    const route = fullActivity({ record: "wake:wake-7" });
    if (route.kind !== "reply") return route;
    const { result } = route.body as { result: { record: { wake: object } } }; // the fixture's own reply
    const wake = { ...result.record.wake, deadline_at: deadline, ended_at: null, outcome: null, exit_code: null };
    return done({ ...result, record: { ...result.record, wake } });
  }, hrefTo("wake:wake-7"));
  expect(fact("State")).toHaveTextContent(words);
});

test("a session report and the PM's words link to the session's page", async () => {
  await openRecord("report:140");
  expect(text("Line")).toHaveTextContent("(agent)Merge now, or hold it for the release?");
  expect(within(fact("Session")).getByRole("link")).toHaveAttribute("href", "#/session/session-1");
  follow(hrefTo("said:412"));
  await settle();
  expect(within(fact("Session")).getByRole("link")).toHaveAttribute("href", "#/session/session-1");
  expect(text("Before the words")).toHaveTextContent("(agent)The branch is ready.");
  expect(text("The words")).toHaveTextContent("(PM)yes, merge once the checks are green");
});

test("a message to a session has the PM's words, what they answer and the agent's answer", async () => {
  await openRecord("message:user:405");
  expect(shown("Message to a session")).toHaveTextContent("message:user:405");
  expect(within(fact("Session")).getByRole("link")).toHaveAttribute("href", "#/session/session-1");
  expect(fact("State")).toHaveTextContent("answered");
  expect(text("Words")).toHaveTextContent("(PM)Keep the two fixture sets apart.");
  expect(text("Answer")).toHaveTextContent("(agent)Done: each set has its own file.");
  follow(hrefTo("message:user:396"));
  await settle();
  expect(fact("State")).toHaveTextContent("undelivered");
  expect(text("It answers")).toHaveTextContent("(agent)Which name should the flag have?");
});

test("a record that is gone says so and links to the list", async () => {
  await openRecord("note:gone-1");
  expect(screen.getByText("This record is no longer kept.")).toBeVisible();
  expect(screen.getByRole("link", { name: "Everything that is kept" })).toHaveAttribute("href", HREF);
});

test("an address that names no kind of record shows the hub's words", async () => {
  await openActivity(() => done(rejectedActivityBody("malformed", "record is <kind>:<id>")), "#/activity/what");
  expect(screen.getByText("record is <kind>:<id>")).toBeVisible();
  expect(screen.getByRole("link", { name: "Everything that is kept" })).toBeVisible();
});

test("a record goes back to the list as it was narrowed, and is read again while open", async () => {
  const hub = await openActivity((document) => fullActivity(document), "#/activity?kind=wake", LISTS);
  follow(hrefTo("wake:wake-7"));
  await settle();
  const back = within(screen.getByRole("navigation", { name: "Back" })).getByRole("link");
  expect(back).toHaveAttribute("href", "#/activity?kind=wake");
  const before = documentsOf(hub, "activity").length;
  await elapse(READ_INTERVAL_MS);
  expect(documentsOf(hub, "activity").slice(before)).toEqual([{ record: "wake:wake-7" }]);
});

test("a member no program names shows by its id", async () => {
  await openActivity((document) => fullActivity(document), hrefTo("request:ask-384"));
  expect(fact("From")).toHaveTextContent("amoeba");
  expect(fact("To")).toHaveTextContent("member-squadron");
});

test("words typed on the page say so in place of a directory", async () => {
  await openActivity(() => {
    const route = fullActivity({ record: "said:412" });
    if (route.kind !== "reply") return route;
    const { result } = route.body as { result: { record: { said: object } } }; // the fixture's own reply
    const said = { ...result.record.said, source: "page", machine: null, directory: null, session_id: null };
    return done({ ...result, record: { ...result.record, said, machine: null, session: null } });
  }, hrefTo("said:412"));
  expect(fact("Typed")).toHaveTextContent("on Amoeba's page");
  expect(screen.queryByText("Directory", { selector: "dt" })).toBeNull();
  expect(text("The words")).toHaveTextContent("(PM)yes, merge once the checks are green");
});
