import { QueryClientProvider } from "@tanstack/react-query";
import { act, renderHook } from "@testing-library/react";
import { createElement, type ReactNode } from "react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";

import type { Address } from "../address/addresses";
import { bySubject, done, HUB_TIME, refused, stubHub } from "../testing/fake-hub";
import { MACHINES_BODY, SESSIONS_BODY, sessionViewBody } from "../testing/samples";
import {
  CALL_PATH_PREFIX,
  HEADER_HUB_TIME,
  READ_INTERVAL_MS,
  REQUEST_TIMEOUT_MS,
  RefusalCode,
  SIGN_IN_PATH,
} from "./constants";
import { post } from "./post";
import { ReadError, readMachines, readSessions } from "./reads";
import { postSignIn } from "./sign-in";
import { createQueryClient, useReads } from "./use-reads";

const LIST_PATH = CALL_PATH_PREFIX + "list";
const SESSION_PATH = CALL_PATH_PREFIX + "session";
const NOTIFY_SETTLE_MS = 100;

beforeEach(() => {
  vi.useFakeTimers();
});

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

async function failureOf(read: Promise<unknown>): Promise<ReadError> {
  const error = await read.then(
    () => undefined,
    (caught: unknown) => caught,
  );
  expect(error).toBeInstanceOf(ReadError);
  return error as ReadError; // narrowed by the assertion above
}

test("a request with no answer is aborted at 15 seconds and counts as no answer", async () => {
  stubHub({ [LIST_PATH]: { kind: "hang" } });
  let outcome: Awaited<ReturnType<typeof post>> | undefined;
  void post(LIST_PATH, {}).then((result) => {
    outcome = result;
  });
  await vi.advanceTimersByTimeAsync(REQUEST_TIMEOUT_MS - 1);
  expect(outcome).toBeUndefined();
  await vi.advanceTimersByTimeAsync(1);
  expect(outcome?.kind).toBe("no_answer");
});

test("a read that gets no answer fails as no answer", async () => {
  stubHub({ [LIST_PATH]: { kind: "hang" } });
  const failing = failureOf(readMachines());
  await vi.advanceTimersByTimeAsync(REQUEST_TIMEOUT_MS);
  expect((await failing).failure.kind).toBe("no_answer");
});

test("a dropped connection and a reply that is not a hub reply are no answer", async () => {
  stubHub({ [LIST_PATH]: { kind: "drop" } });
  expect((await failureOf(readMachines())).failure.kind).toBe("no_answer");
  vi.unstubAllGlobals();
  stubHub({ [LIST_PATH]: { kind: "reply", status: 502, body: null, raw: "<html>Bad gateway</html>" } });
  expect((await failureOf(readMachines())).failure.kind).toBe("no_answer");
});

test("a done reply that fails its schema shows as the hub's error", async () => {
  stubHub({ [LIST_PATH]: done({ hub_door_version: 7, machines: [{ name: "desktop" }] }) });
  const failure = (await failureOf(readMachines())).failure;
  expect(failure).toMatchObject({ kind: "refused", code: RefusalCode.HubError });
  expect(failure.kind === "refused" && failure.message).toContain("machines");
});

test("a read reply with no hub time shows as the hub's error", async () => {
  stubHub({ [LIST_PATH]: done(MACHINES_BODY, null) });
  expect((await failureOf(readMachines())).failure).toMatchObject({
    kind: "refused",
    code: RefusalCode.HubError,
  });
});

test("a reply whose hub time is not a time is no answer, naming the header", async () => {
  const reply = new Response(JSON.stringify({ outcome: "done", result: MACHINES_BODY }), {
    headers: { [HEADER_HUB_TIME]: "not a time" },
  });
  vi.stubGlobal("fetch", () => Promise.resolve(reply));
  const outcome = await post(LIST_PATH, {});
  expect(outcome).toMatchObject({ kind: "no_answer" });
  expect(outcome.kind === "no_answer" && outcome.reason).toContain(HEADER_HUB_TIME);
});

test("a refused read keeps the hub's code and words", async () => {
  stubHub({ [LIST_PATH]: refused(RefusalCode.SignedOut, "sign in again", 401) });
  expect((await failureOf(readSessions())).failure).toEqual({
    kind: "refused",
    code: "signed_out",
    message: "sign in again",
    hubTime: HUB_TIME,
  });
});

test("a read sends its subject with the cookie and gives back the hub's time", async () => {
  const requests = stubHub({ [LIST_PATH]: done(SESSIONS_BODY) });
  const result = await readSessions();
  expect(requests).toEqual([
    { path: LIST_PATH, body: { document: { subject: "sessions" } }, credentials: "same-origin" },
  ]);
  expect(result.hubTime).toEqual(HUB_TIME);
  expect(result.data.sessions[0]?.started_at).toBeInstanceOf(Date);
});

test("after a sign-in and both reads, localStorage and sessionStorage are empty", async () => {
  stubHub({
    [SIGN_IN_PATH]: done({}),
    [LIST_PATH]: bySubject({ machines: done(MACHINES_BODY), sessions: done(SESSIONS_BODY) }),
  });
  expect(await postSignIn("a-code")).toEqual({ kind: "signed_in" });
  await readMachines();
  await readSessions();
  expect(localStorage).toHaveLength(0);
  expect(sessionStorage).toHaveLength(0);
});

test("a refused sign-in carries the hub's code", async () => {
  stubHub({ [SIGN_IN_PATH]: refused(RefusalCode.SignInRefused, "used") });
  expect(await postSignIn("a-code")).toEqual({
    kind: "refused",
    code: "sign_in_refused",
    message: "used",
  });
});

// ---- the polling ----

function listCount(requests: { path: string }[]): number {
  return requests.filter((request) => request.path === LIST_PATH).length;
}

const BOARD: Address = { kind: "board", layout: "program" };

function renderReads(enabled = true, onScreen: Address = BOARD) {
  const client = createQueryClient();
  const wrapper = ({ children }: { children: ReactNode }): React.JSX.Element =>
    createElement(QueryClientProvider, { client }, children);
  return renderHook(({ on, shown }: { on: boolean; shown: Address }) => useReads(on, shown), {
    wrapper,
    initialProps: { on: enabled, shown: onScreen },
  });
}

function setVisibility(state: "hidden" | "visible"): void {
  Object.defineProperty(document, "visibilityState", { configurable: true, value: state });
  document.dispatchEvent(new Event("visibilitychange", { bubbles: true }));
}

test("both reads repeat every five seconds, not while the tab is hidden, and at once when it is shown", async () => {
  const requests = stubHub({
    [LIST_PATH]: bySubject({ machines: done(MACHINES_BODY), sessions: done(SESSIONS_BODY) }),
  });
  renderReads();
  await act(() => vi.advanceTimersByTimeAsync(0));
  expect(listCount(requests)).toBe(2);
  await act(() => vi.advanceTimersByTimeAsync(READ_INTERVAL_MS));
  expect(listCount(requests)).toBe(4);

  setVisibility("hidden");
  await act(() => vi.advanceTimersByTimeAsync(READ_INTERVAL_MS * 3));
  expect(listCount(requests)).toBe(4);

  setVisibility("visible");
  await act(() => vi.advanceTimersByTimeAsync(0));
  expect(listCount(requests)).toBe(6);
});

test("the last good data is kept when a later read fails", async () => {
  let answer: "good" | "drop" = "good";
  stubHub({
    [LIST_PATH]: () => (answer === "good" ? done(MACHINES_BODY) : { kind: "drop" }),
  });
  const { result } = renderReads();
  await act(() => vi.advanceTimersByTimeAsync(0));
  expect(result.current.machines.result?.data.machines).toHaveLength(2);
  answer = "drop";
  await act(() => vi.advanceTimersByTimeAsync(READ_INTERVAL_MS));
  // TanStack Query hands a changed result to its observers on a short timer.
  await act(() => vi.advanceTimersByTimeAsync(NOTIFY_SETTLE_MS));
  expect(result.current.machines.error?.failure.kind).toBe("no_answer");
  expect(result.current.machines.result?.data.machines).toHaveLength(2);
});

test("no read is made while reads are disabled", async () => {
  const requests = stubHub({ [LIST_PATH]: done(MACHINES_BODY) });
  renderReads(false);
  await act(() => vi.advanceTimersByTimeAsync(READ_INTERVAL_MS * 3));
  expect(requests).toHaveLength(0);
});

test("an open session is read every five seconds, and the lists not; the way back reads them at once", async () => {
  const requests = stubHub({
    [LIST_PATH]: bySubject({ machines: done(MACHINES_BODY), sessions: done(SESSIONS_BODY) }),
    [SESSION_PATH]: done(sessionViewBody()),
  });
  const countOfSession = (): number => requests.filter(({ path }) => path === SESSION_PATH).length;
  const { rerender } = renderReads(true, { kind: "session", sessionId: "session-1" });
  await act(() => vi.advanceTimersByTimeAsync(READ_INTERVAL_MS));
  expect(countOfSession()).toBe(2);
  expect(requests[0]?.body).toEqual({ document: { session: "session-1" } });
  expect(listCount(requests)).toBe(0);
  rerender({ on: true, shown: BOARD });
  await act(() => vi.advanceTimersByTimeAsync(0));
  expect(listCount(requests)).toBe(2);
  await act(() => vi.advanceTimersByTimeAsync(READ_INTERVAL_MS));
  expect(countOfSession()).toBe(2);
});
