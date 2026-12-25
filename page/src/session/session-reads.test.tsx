import { screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { CALL_PATH_PREFIX, READ_INTERVAL_MS, RefusalCode, SIGN_IN_PATH } from "../data/constants";
import { done, refused } from "../testing/fake-hub";
import { elapse, follow, open, resetPage, settle, signedInHub, startClock } from "../testing/open-page";
import { countOf, stubPageHub } from "../testing/page-hub";
import {
  endedViewBody,
  rejectedViewBody,
  reportBody,
  reportLineBody,
  sessionBody,
  sessionViewBody,
} from "../testing/samples";

const LIST_PATH = CALL_PATH_PREFIX + "list";
const SESSION_PATH = CALL_PATH_PREFIX + "session";
const SESSION_HREF = "#/session/session-1";

beforeEach(startClock);
afterEach(resetPage);

/** The page's own heading for the session's member. */
function memberHeading(): HTMLElement {
  return screen.getByRole("heading", { level: 2, name: "amoeba" });
}

function boardLink(): HTMLElement {
  return screen.getByRole("link", { name: "‹ Board" });
}

test("opening a session reads it alone, and the way back reads the board at once", async () => {
  const hub = signedInHub();
  open();
  await settle();
  follow(SESSION_HREF);
  await settle();
  expect(memberHeading()).toBeVisible();
  expect(screen.queryByRole("region", { name: "Sessions" })).toBeNull();
  const lists = countOf(hub, LIST_PATH);
  await elapse(READ_INTERVAL_MS * 3);
  expect(countOf(hub, LIST_PATH)).toBe(lists);
  expect(countOf(hub, SESSION_PATH)).toBe(4);
  expect(hub.requests.at(-1)?.body).toEqual({ document: { session: "session-1" } });
  follow("#/");
  await settle();
  expect(countOf(hub, LIST_PATH)).toBe(lists + 2);
  expect(screen.getByRole("region", { name: "Sessions" })).toBeVisible();
  await elapse(READ_INTERVAL_MS);
  expect(countOf(hub, SESSION_PATH)).toBe(4);
});

test("the board link leads to the arrangement the session was opened from", async () => {
  signedInHub();
  window.history.replaceState(null, "", "#/states");
  open();
  await settle();
  follow(SESSION_HREF);
  await settle();
  expect(boardLink()).toHaveAttribute("href", "#/states");
});

test("the header says who, in what state, since when, and where it runs", async () => {
  const report = reportBody({ state: "waiting", line: "Alpha or Beta?" });
  signedInHub({ session: done(sessionViewBody({ session: sessionBody({ report, programs: ["manta", "trading"] }) })) });
  window.history.replaceState(null, "", SESSION_HREF);
  open();
  await settle();
  const header = memberHeading().closest("header");
  expect(header).toHaveTextContent("waiting on you");
  expect(header).toHaveTextContent("12m ago");
  expect(header).toHaveTextContent("Alpha or Beta?");
  expect(header).toHaveTextContent("claude-code · desktop · /home/manta/repos/amoeba · up 2h · manta, trading");
  expect(header).not.toHaveTextContent("Upgrade");
});

test("a session on another version is marked, with what to do", async () => {
  signedInHub({ session: done(sessionViewBody({ session: sessionBody({ behind: true, door_version: 6 }) })) });
  window.history.replaceState(null, "", SESSION_HREF);
  open();
  await settle();
  expect(screen.getByText("behind")).toBeVisible();
  expect(screen.getByText("Upgrade Amoeba on desktop, then restart this session.")).toBeVisible();
});

test("a session that ends while its page is open says so, and runs again after it ticks", async () => {
  const hub = signedInHub();
  window.history.replaceState(null, "", SESSION_HREF);
  open();
  await settle();
  expect(screen.queryByText("This session is not running.")).toBeNull();
  hub.session = done(endedViewBody({ reports: [reportLineBody({ line: "The last thing it did" })] }));
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(screen.getByText("This session is not running.")).toBeVisible();
  expect(memberHeading().closest("header")).toHaveTextContent(/desktop · last reported \d\d:\d\d, 1h ago/);
  expect(screen.getByText("The last thing it did")).toBeVisible();
  // Its checkout went with its row.
  expect(screen.queryByRole("region", { name: "From this checkout" })).toBeNull();
  hub.session = done(sessionViewBody());
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(screen.queryByText("This session is not running.")).toBeNull();
  expect(screen.getByRole("region", { name: "From this checkout" })).toBeVisible();
});

test("a session nothing is kept of says so, with a link to the board", async () => {
  signedInHub({ session: done(rejectedViewBody("no_such_session", "no session")) });
  window.history.replaceState(null, "", SESSION_HREF);
  open();
  await settle();
  expect(screen.getByText("No session with this id is running, and nothing of it is kept.")).toBeVisible();
  follow(boardLink().getAttribute("href") ?? "");
  await settle();
  expect(screen.getByRole("region", { name: "Sessions" })).toBeVisible();
});

test("a short id that fits two sessions shows the hub's words for it", async () => {
  signedInHub({ session: done(rejectedViewBody("ambiguous_session", "2 running sessions have an id that starts so")) });
  window.history.replaceState(null, "", "#/session/a1a1a1a1");
  open();
  await settle();
  expect(screen.getByText("2 running sessions have an id that starts so")).toBeVisible();
});

test("an older hub that refuses session shows its message, and the board still works", async () => {
  signedInHub({ session: refused("not_served", "session is not served to the page", 404) });
  open();
  await settle();
  follow(SESSION_HREF);
  await settle();
  expect(screen.getByRole("alert")).toHaveTextContent("session is not served to the page");
  expect(screen.queryByText("Reading…")).toBeNull();
  follow(boardLink().getAttribute("href") ?? "");
  await settle();
  expect(screen.queryByRole("alert")).toBeNull();
  expect(within(screen.getByRole("region", { name: "Sessions" })).getByText("amoeba")).toBeVisible();
});

test("a session's address in a browser not signed in asks for amoeba view and keeps the address", async () => {
  const hub = stubPageHub();
  window.history.replaceState(null, "", SESSION_HREF);
  open();
  await settle();
  expect(screen.getByRole("alert")).toHaveTextContent("Run amoeba view to sign in.");
  expect(window.location.hash).toBe(SESSION_HREF);
  expect(countOf(hub, SIGN_IN_PATH)).toBe(0);
  const reads = countOf(hub, SESSION_PATH);
  await elapse(READ_INTERVAL_MS * 2);
  expect(countOf(hub, SESSION_PATH)).toBe(reads);
});

test("a sign-in that ends while a session is open stops the reads", async () => {
  const hub = signedInHub();
  window.history.replaceState(null, "", SESSION_HREF);
  open();
  await settle();
  hub.session = refused(RefusalCode.SignedOut, "sign in", 401);
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(screen.getByRole("alert")).toHaveTextContent("Run amoeba view to sign in.");
});

test("a hub that stops answering keeps the session's page, dimmed", async () => {
  const hub = signedInHub();
  window.history.replaceState(null, "", SESSION_HREF);
  open();
  await settle();
  hub.session = { kind: "drop" };
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(screen.getByRole("alert")).toHaveTextContent(/Cannot reach the hub since \d/);
  expect(memberHeading().closest("header")?.parentElement).toHaveClass("opacity-(--dimmed)");
});

test("markup in the header is shown as text", async () => {
  const line = "<img src=x onerror=alert(1)>";
  const directory = "/tmp/<script>alert(1)</script>";
  signedInHub({
    session: done(sessionViewBody({ session: sessionBody({ directory, report: reportBody({ line }) }) })),
  });
  window.history.replaceState(null, "", SESSION_HREF);
  open();
  await settle();
  expect(screen.getByText(line)).toBeVisible();
  expect(screen.getByText(directory)).toBeVisible();
  expect(document.querySelector("img, script")).toBeNull();
});
