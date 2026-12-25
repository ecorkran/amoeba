import { QueryClientProvider } from "@tanstack/react-query";
import { act, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";

import { App } from "./App";
import { CALL_PATH_PREFIX, READ_INTERVAL_MS, RefusalCode, SIGN_IN_PATH } from "./data/constants";
import { createQueryClient } from "./data/use-reads";
import { done, HUB_TIME, refused } from "./testing/fake-hub";
import { countOf, stubPageHub, type PageHub } from "./testing/page-hub";
import { MACHINES_BODY, reportBody, SESSIONS_BODY, sessionBody } from "./testing/samples";

const LIST_PATH = CALL_PATH_PREFIX + "list";
const CODE = "the-code-0123456789";

beforeEach(() => {
  // The clock moves with real time, so Testing Library's waits work, and a test can jump it.
  vi.useFakeTimers({ shouldAdvanceTime: true });
  vi.setSystemTime(HUB_TIME);
});

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
  window.history.replaceState(null, "", "/");
});

function open(code: string | null = null): void {
  render(
    <QueryClientProvider client={createQueryClient()}>
      <App code={code} address="hub.example:8443" />
    </QueryClientProvider>,
  );
}

async function elapse(milliseconds: number): Promise<void> {
  await act(() => vi.advanceTimersByTimeAsync(milliseconds));
}

/** Let the reads and the state changes they cause finish. */
async function settle(): Promise<void> {
  await elapse(50);
}

/** Follow a link of the page, as the browser does. */
function follow(href: string): void {
  act(() => {
    window.history.pushState(null, "", href);
    window.dispatchEvent(new HashChangeEvent("hashchange"));
  });
}

function signedInHub(overrides: Partial<Omit<PageHub, "requests">> = {}): PageHub {
  return stubPageHub({ signedIn: true, ...overrides });
}

test("a signed-in browser shows the header, the machines and the sessions", async () => {
  signedInHub();
  open();
  await settle();
  expect(screen.getByRole("heading", { level: 1, name: "Amoeba" })).toBeVisible();
  expect(screen.getByText("hub.example:8443")).toBeVisible();
  expect(screen.getByText("live")).toBeVisible();
  const machines = screen.getByRole("region", { name: "Machines" });
  expect(within(machines).getByText("desktop")).toBeVisible();
  expect(within(machines).getByText("last call 12s ago")).toBeVisible();
  expect(within(machines).getByText("behind")).toBeVisible();
  const sessions = screen.getByRole("region", { name: "Sessions" });
  expect(within(sessions).getByText("amoeba")).toBeVisible();
  expect(within(sessions).getByText("up 2h")).toBeVisible();
  expect(screen.getByText(/^read \d+s ago$/)).toBeVisible();
});

test("ages come from the hub's time, whatever the browser's clock says", async () => {
  signedInHub();
  vi.setSystemTime(new Date("2031-01-01T00:00:00Z"));
  open();
  await settle();
  expect(screen.getByText("up 2h")).toBeVisible();
  expect(screen.getByText("last call 12s ago")).toBeVisible();
});

test("a machine that has never called says so", async () => {
  signedInHub({
    machines: done({
      hub_door_version: 7,
      machines: [{ ...MACHINES_BODY.machines[0], last_called_at: null, client_version: null }],
    }),
  });
  open();
  await settle();
  expect(screen.getByText("no calls yet")).toBeVisible();
});

test("with no hub, the one machine shows no last call and no version", async () => {
  signedInHub({
    machines: done({
      hub_door_version: 7,
      machines: [
        {
          name: "local",
          last_called_at: null,
          client_version: null,
          door_version: null,
          behind: null,
          calling: false,
          local: true,
        },
      ],
    }),
  });
  open();
  await settle();
  const machines = screen.getByRole("region", { name: "Machines" });
  expect(within(machines).getByText("local")).toBeVisible();
  expect(within(machines).queryByText(/last call/)).toBeNull();
  expect(within(machines).queryByText(/no calls yet/)).toBeNull();
});

test("a hub machine that chose the name local is shown as a machine, not as this one", async () => {
  signedInHub({
    machines: done({
      hub_door_version: 7,
      machines: [
        {
          name: "local",
          last_called_at: "2026-12-21T11:59:48+00:00",
          client_version: "0.5.0",
          door_version: 7,
          behind: false,
          calling: false,
          local: false,
        },
      ],
    }),
  });
  open();
  await settle();
  const machines = screen.getByRole("region", { name: "Machines" });
  expect(within(machines).getByText("0.5.0")).toBeVisible();
  expect(within(machines).queryByText("this machine")).toBeNull();
});

test("no machines and no sessions each say so", async () => {
  signedInHub({
    machines: done({ hub_door_version: 7, machines: [] }),
    sessions: done({ hub_door_version: 7, sessions: [] }),
  });
  open();
  await settle();
  expect(screen.getByText("No machines.")).toBeVisible();
  expect(screen.getByText("No session is running.")).toBeVisible();
});

test("a session that turns waiting moves first at the next read, with no reload", async () => {
  const working = sessionBody({ session_id: "1", member_name: "amoeba", report: reportBody() });
  const squadron = { session_id: "2", member_name: "squadron" };
  const hub = signedInHub({
    sessions: done({
      hub_door_version: 7,
      sessions: [working, sessionBody({ ...squadron, report: reportBody() })],
    }),
  });
  open();
  await settle();
  const cards = (): (string | null)[] =>
    within(screen.getByRole("region", { name: "manta" }))
      .getAllByRole("link")
      .map((card) => card.getAttribute("href"));
  expect(cards()).toEqual(["#/session/1", "#/session/2"]);
  // The hub gives its rows in the board's order, the waiting one now first.
  const waiting = sessionBody({ ...squadron, report: reportBody({ state: "waiting", line: "Merge now?" }) });
  hub.sessions = done({ hub_door_version: 7, sessions: [waiting, working] });
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(cards()).toEqual(["#/session/2", "#/session/1"]);
  follow("#/states");
  const column = screen.getByRole("region", { name: "Waiting on you: 1" });
  expect(within(column).getByText("Merge now?")).toBeVisible();
});

test("a code in the link signs a signed-out browser in, and nothing is stored", async () => {
  const hub = stubPageHub();
  open(CODE);
  await settle();
  expect(hub.requests.find((request) => request.path === SIGN_IN_PATH)?.body).toEqual({ code: CODE });
  expect(screen.getByRole("region", { name: "Machines" })).toBeVisible();
  expect(screen.getByText("live")).toBeVisible();
  expect(localStorage).toHaveLength(0);
  expect(sessionStorage).toHaveLength(0);
});

test("a used link while signed in keeps the lists and does not post the code", async () => {
  const hub = signedInHub({ signIn: refused(RefusalCode.SignInRefused, "used") });
  open(CODE);
  await settle();
  expect(countOf(hub, SIGN_IN_PATH)).toBe(0);
  expect(screen.getByRole("region", { name: "Machines" })).toBeVisible();
});

test("signing in shows a short notice until the sign-in is answered", async () => {
  stubPageHub({ signIn: { kind: "hang" } });
  open(CODE);
  await settle();
  expect(screen.getByText("Signing in…")).toBeVisible();
  expect(screen.getByText("signing in")).toBeVisible();
});

test("not signed in, with no code: asks for amoeba view and stops reading", async () => {
  const hub = stubPageHub();
  open();
  await settle();
  expect(screen.getByRole("alert")).toHaveTextContent("Run amoeba view to sign in.");
  const reads = countOf(hub, LIST_PATH);
  await elapse(READ_INTERVAL_MS * 3);
  expect(countOf(hub, LIST_PATH)).toBe(reads);
  expect(countOf(hub, SIGN_IN_PATH)).toBe(0);
});

test("a refused code asks for amoeba view and says the link was used or ended", async () => {
  const hub = stubPageHub({ signIn: refused(RefusalCode.SignInRefused, "the hub did not accept the code") });
  open(CODE);
  await settle();
  const alert = screen.getByRole("alert");
  expect(alert).toHaveTextContent("Run amoeba view to sign in.");
  expect(alert).toHaveTextContent("already used or has ended");
  const reads = countOf(hub, LIST_PATH);
  await elapse(READ_INTERVAL_MS * 2);
  expect(countOf(hub, LIST_PATH)).toBe(reads);
  expect(countOf(hub, SIGN_IN_PATH)).toBe(1);
});

test("a hub_error on sign-in shows the hub's message and says to open the same link again", async () => {
  stubPageHub({ signIn: refused(RefusalCode.HubError, "the store is busy", 503) });
  open(CODE);
  await settle();
  const alert = screen.getByRole("alert");
  expect(alert).toHaveTextContent("the store is busy");
  expect(alert).toHaveTextContent("open the same link again");
});

test("no answer to the sign-in says the hub did not answer and to run amoeba view again", async () => {
  stubPageHub({ signIn: { kind: "drop" } });
  open(CODE);
  await settle();
  const alert = screen.getByRole("alert");
  expect(alert).toHaveTextContent("The hub did not answer the sign-in.");
  expect(alert).toHaveTextContent("Run amoeba view again");
});

test("when the hub does not answer, the last data stays, dimmed, and the page keeps asking", async () => {
  const hub = signedInHub();
  open();
  await settle();
  hub.machines = { kind: "drop" };
  hub.sessions = { kind: "drop" };
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(screen.getByRole("alert")).toHaveTextContent(/Cannot reach the hub since \d/);
  expect(screen.getByText("cannot reach the hub")).toBeVisible();
  const machines = screen.getByRole("region", { name: "Machines" });
  expect(within(machines).getByText("desktop")).toBeInTheDocument();
  expect(machines.parentElement).toHaveClass("opacity-(--dimmed)");
  const reads = countOf(hub, LIST_PATH);
  await elapse(READ_INTERVAL_MS);
  expect(countOf(hub, LIST_PATH)).toBeGreaterThan(reads);
  // And it recovers by itself.
  hub.machines = done(MACHINES_BODY);
  hub.sessions = done(SESSIONS_BODY);
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(screen.queryByRole("alert")).toBeNull();
  expect(screen.getByText("live")).toBeVisible();
});

test("when the hub answers with an error, the last data and the hub's message show", async () => {
  const hub = signedInHub();
  open();
  await settle();
  hub.machines = refused(RefusalCode.HubError, "the store cannot be read", 503);
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(screen.getByRole("alert")).toHaveTextContent("the store cannot be read");
  expect(screen.getByText("hub error")).toBeVisible();
  expect(within(screen.getByRole("region", { name: "Machines" })).getByText("desktop")).toBeInTheDocument();
});

test("a reply that fails its schema shows as the hub's error", async () => {
  signedInHub({ machines: done({ hub_door_version: 7, machines: "none" }) });
  open();
  await settle();
  expect(screen.getByRole("alert")).toHaveTextContent("not what this page expects");
});

test("a sign-in that ends later stops the reads and asks for amoeba view", async () => {
  const hub = signedInHub();
  open(CODE);
  await settle();
  hub.signedIn = false;
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(screen.getByRole("alert")).toHaveTextContent("Run amoeba view to sign in.");
  // The code in the link was never needed, and is not tried now.
  expect(countOf(hub, SIGN_IN_PATH)).toBe(0);
  const reads = countOf(hub, LIST_PATH);
  await elapse(READ_INTERVAL_MS * 4);
  expect(countOf(hub, LIST_PATH)).toBe(reads);
});
