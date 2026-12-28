import type { Markers } from "../../dev/fixture-activity.ts";
import { callRouteOf, loadFixture } from "../../dev/fixture-server.ts";
import { done, type Route } from "./fake-hub";

/** One line of `activity` as the Python model dumps it. */
export function lineBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    event: "note_sent",
    kind: "note",
    id: "note-1",
    at: "2026-12-21T11:40:00Z",
    member: { id: "member-1", name: "amoeba" },
    to: null,
    to_program: null,
    programs: [],
    machine: null,
    session: null,
    text: "A note",
    about: null,
    text_cut: false,
    state: null,
    detail: null,
    ...overrides,
  };
}

/** `activity` with these lines, and nothing older unless `overrides` has a `next`. */
export function listedBody(
  lines: readonly Record<string, unknown>[] = [],
  overrides: Record<string, unknown> = {},
): Record<string, unknown> {
  return {
    outcome: "listed",
    rejection: null,
    problems: [],
    notice: null,
    lines,
    next: null,
    marker: null,
    cases_marker: null,
    unread_count: null,
    read_through: null,
    cases_read_through: null,
    record: null,
    ...overrides,
  };
}

export function rejectedActivityBody(rejection: string, ...problems: string[]): Record<string, unknown> {
  return { ...listedBody(), outcome: "rejected", rejection, problems };
}

const FULL = loadFixture("full");

/** What the `full` fixture set gives for this document, with what is up to `marked` read. */
export function fullActivity(document: unknown, marked?: Partial<Markers>): Route {
  const route = callRouteOf(FULL, "/view/call/activity", { document }, marked);
  if (route === undefined || "drop" in route) throw new Error("the full set has no activity");
  return { kind: "reply", status: route.status, body: route.body };
}

/** An `activity` that gives this for the list, and nothing for the unread answers. */
export function onlyList(list: Record<string, unknown>): (document: Record<string, unknown>) => Route {
  return (document) =>
    done(document.unread === true ? listedBody([], { marker: 0, cases_marker: 0, unread_count: 0 }) : list);
}
