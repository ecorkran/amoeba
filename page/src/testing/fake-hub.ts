import { vi } from "vitest";

import { HEADER_HUB_TIME } from "../data/constants";

/** What a stubbed route does with a request. */
export type Route =
  /** Answers with this status and body. The hub's time is stamped unless `time` is null. */
  | { kind: "reply"; status?: number; body: unknown; time?: Date | null; raw?: string }
  /** Never answers; ends only when the request is aborted. */
  | { kind: "hang" }
  /** The connection fails at once. */
  | { kind: "drop" };

/** One request the page made. */
export interface RecordedRequest {
  path: string;
  body: unknown;
  credentials: RequestCredentials | undefined;
}

export const HUB_TIME = new Date("2026-12-21T12:00:00Z");

export function done(result: unknown, time: Date | null = HUB_TIME): Route {
  return { kind: "reply", body: { outcome: "done", result }, time };
}

export function refused(code: string, message: string, status = 403): Route {
  return { kind: "reply", status, body: { outcome: "refused", code, message }, time: HUB_TIME };
}

type Routes = Record<string, Route | ((body: unknown) => Route)>;

/** What each `list` gets; `allPrograms` is `programs` asked with `all`. */
export type ListAnswers = Record<"machines" | "sessions", Route> &
  Partial<Record<"programs" | "allPrograms" | "members" | "standing" | "rules" | "mandates", Route>>;

/** A route for `list`, which answers by the subject in the request's document. */
export function bySubject(answers: ListAnswers): (body: unknown) => Route {
  return (body) => {
    const { subject, all } = (body as { document: { subject: keyof ListAnswers; all?: true } }).document; // the page's own request shape
    const route = answers[subject === "programs" && all === true ? "allPrograms" : subject];
    if (route === undefined) throw new Error(`no stubbed list of ${subject}`);
    return route;
  };
}

function replyOf(route: Extract<Route, { kind: "reply" }>): Response {
  const headers = new Headers({ "Content-Type": "application/json" });
  const time = route.time === undefined ? HUB_TIME : route.time;
  if (time !== null) headers.set(HEADER_HUB_TIME, time.toISOString());
  const text = route.raw ?? JSON.stringify(route.body);
  return new Response(text, { status: route.status ?? 200, headers });
}

function hangUntilAborted(signal: AbortSignal | null | undefined): Promise<Response> {
  return new Promise((_resolve, reject) => {
    const abort = (): void => {
      reject(signal?.reason instanceof Error ? signal.reason : new Error("aborted"));
    };
    if (signal?.aborted === true) abort();
    else signal?.addEventListener("abort", abort);
  });
}

/**
 * Stub `fetch` as a hub. `routes` maps a path to a route, or to a function that picks the
 * route for each request, so a test can change the hub's answer as it goes. A path not
 * in `routes` fails the test.
 */
export function stubHub(routes: Routes): RecordedRequest[] {
  const requests: RecordedRequest[] = [];
  vi.stubGlobal("fetch", (input: RequestInfo | URL, init?: RequestInit): Promise<Response> => {
    const path = typeof input === "string" ? input : input instanceof URL ? input.pathname : input.url;
    const entry = routes[path];
    if (entry === undefined) return Promise.reject(new Error(`no stubbed route for ${path}`));
    const body: unknown = typeof init?.body === "string" ? JSON.parse(init.body) : undefined;
    const route = typeof entry === "function" ? entry(body) : entry;
    requests.push({ path, body, credentials: init?.credentials });
    if (route.kind === "hang") return hangUntilAborted(init?.signal);
    if (route.kind === "drop") return Promise.reject(new TypeError("Failed to fetch"));
    return Promise.resolve(replyOf(route));
  });
  return requests;
}
