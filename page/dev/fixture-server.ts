import { readdirSync, readFileSync } from "node:fs";
import type { IncomingMessage, ServerResponse } from "node:http";
import { join } from "node:path";

import type { Plugin } from "vite";
import { z } from "zod";

import { activityReply, type Markers } from "./fixture-activity.ts";
import { fixtureSchema, type Fixture, type FixtureRoute } from "./fixture-schema.ts";

const FIXTURE_DIRECTORY = join(import.meta.dirname, "..", "fixtures");
/** Which set answers when the page's address names none. */
const DEFAULT_FIXTURE = "full";
const SIGN_IN_PATH = "/view/sign-in";
const LIST_PATH = "/view/call/list";
const SESSION_PATH = "/view/call/session";
const NEEDS_YOU_PATH = "/view/call/needs_you";
const ANSWER_PATH = "/view/call/answer";
const DISMISS_PATH = "/view/call/dismiss";
const CARRY_STOP_PATH = "/view/call/carry_stop";
const WRITE_TO_SESSION_PATH = "/view/call/write_to_session";
const CANCEL_MESSAGE_PATH = "/view/call/cancel_message";
const GIVE_MANDATE_PATH = "/view/call/give_mandate";
const ACTIVITY_PATH = "/view/call/activity";
const MARK_READ_PATH = "/view/call/mark_read";
const PATHS: readonly (string | undefined)[] = [
  SIGN_IN_PATH,
  LIST_PATH,
  SESSION_PATH,
  NEEDS_YOU_PATH,
  ANSWER_PATH,
  DISMISS_PATH,
  CARRY_STOP_PATH,
  WRITE_TO_SESSION_PATH,
  CANCEL_MESSAGE_PATH,
  GIVE_MANDATE_PATH,
  ACTIVITY_PATH,
  MARK_READ_PATH,
];
const HEADER_HUB_TIME = "Amoeba-Hub-Time";

/** The fixture sets there are: the names of `fixtures/*.json`. */
export function fixtureNames(directory = FIXTURE_DIRECTORY): string[] {
  return readdirSync(directory)
    .filter((file) => file.endsWith(".json"))
    .map((file) => file.slice(0, -".json".length))
    .sort();
}

export function loadFixture(name: string, directory = FIXTURE_DIRECTORY): Fixture {
  if (!fixtureNames(directory).includes(name)) {
    throw new Error(`no fixture named ${name}: the sets are ${fixtureNames(directory).join(", ")}`);
  }
  return fixtureSchema.parse(JSON.parse(readFileSync(join(directory, `${name}.json`), "utf8")));
}

/** The fixture the page's own address names (`?fixture=`): it arrives as the `Referer`. */
export function fixtureNameOf(referer: string | undefined): string {
  if (referer === undefined) return DEFAULT_FIXTURE;
  return new URL(referer).searchParams.get("fixture") ?? DEFAULT_FIXTURE;
}

function readBody(request: IncomingMessage): Promise<string> {
  return new Promise((resolve, reject) => {
    const chunks: Buffer[] = [];
    request.on("data", (chunk: Buffer) => chunks.push(chunk));
    request.on("end", () => {
      resolve(Buffer.concat(chunks).toString("utf8"));
    });
    request.on("error", reject);
  });
}

function send(response: ServerResponse, status: number, body: unknown, hubTime?: string): void {
  response.statusCode = status;
  response.setHeader("Content-Type", "application/json");
  response.setHeader("Cache-Control", "no-store");
  if (hubTime !== undefined) response.setHeader(HEADER_HUB_TIME, hubTime);
  response.end(JSON.stringify(body));
}

function play(route: FixtureRoute, request: IncomingMessage, response: ServerResponse, hubTime?: string): void {
  if ("drop" in route) {
    request.socket.destroy();
    return;
  }
  send(response, route.status, route.body, hubTime);
}

/** The `document` of a posted body, or `undefined` when it has none. */
function documentOf(body: unknown): Record<string, unknown> | undefined {
  return z.object({ document: z.record(z.string(), z.unknown()) }).safeParse(body).data?.document;
}

/** One text of the posted `{"document": {...}}`, such as its `subject`. */
function documentText(body: unknown, key: string): string | undefined {
  const text = documentOf(body)?.[key];
  return typeof text === "string" ? text : undefined;
}

/** One number of the posted document, as the text that names it. */
function documentNumber(body: unknown, key: string): string | undefined {
  const number = documentOf(body)?.[key];
  return typeof number === "number" ? number.toString() : undefined;
}

/** The reply for the id the document names, or the one for any other id. */
function byIdOr(routes: Record<string, FixtureRoute>, id: string | undefined, other: FixtureRoute): FixtureRoute {
  return (id === undefined ? undefined : routes[id]) ?? other;
}

/** The reply of a write for the question the document names: a case, or a run. */
function questionRouteOf({ byRun, byCase, other }: Fixture["answer"], body: unknown): FixtureRoute {
  const number = documentNumber(body, "case");
  if (number !== undefined) return byCase[number] ?? other;
  return byIdOr(byRun, documentText(body, "run_id"), other);
}

/** What the set holds for a `list`, or `undefined` for a subject it has none of. */
function listRouteOf(fixture: Fixture, document: Record<string, unknown> | undefined): FixtureRoute | undefined {
  switch (document?.subject) {
    case "programs":
      return document.all === true ? fixture.allPrograms : fixture.programs;
    case "machines":
    case "sessions":
    case "members":
    case "standing":
    case "rules":
    case "mandates":
      return fixture[document.subject];
    default:
      return undefined;
  }
}

/**
 * What the set holds for a call, or `undefined` for a subject it has none of. `marked` is
 * what was marked read since the server started; the set's own marker stands for the rest.
 */
export function callRouteOf(
  fixture: Fixture,
  path: string,
  body: unknown,
  marked: Partial<Markers> = {},
): FixtureRoute | undefined {
  switch (path) {
    case SESSION_PATH:
      return byIdOr(fixture.session.byId, documentText(body, "session"), fixture.session.other);
    case NEEDS_YOU_PATH:
      return fixture.needsYou;
    case ANSWER_PATH:
      return questionRouteOf(fixture.answer, body);
    case DISMISS_PATH:
      return questionRouteOf(fixture.dismiss, body);
    case CARRY_STOP_PATH:
      return byIdOr(fixture.carryStop.byId, documentNumber(body, "mandate"), fixture.carryStop.other);
    case WRITE_TO_SESSION_PATH:
      return byIdOr(fixture.writeToSession.byId, documentText(body, "session"), fixture.writeToSession.other);
    case CANCEL_MESSAGE_PATH:
      return byIdOr(fixture.cancelMessage.byId, documentText(body, "id"), fixture.cancelMessage.other);
    case GIVE_MANDATE_PATH:
      return byIdOr(fixture.giveMandate.byId, documentText(body, "session"), fixture.giveMandate.other);
    case ACTIVITY_PATH: {
      const { activity } = fixture;
      if (!("lines" in activity)) return activity;
      return activityReply(activity, documentOf(body), {
        answers: activity.marker,
        cases: activity.cases_marker,
        ...marked,
      });
    }
    case MARK_READ_PATH:
      return fixture.markRead;
    default:
      return listRouteOf(fixture, documentOf(body));
  }
}

/** Each set's markers, moved by the `mark_read` calls since the server started. */
const markers = new Map<string, Partial<Markers>>();

/** Remember a `mark_read` that the set answers as done. */
function keepMarkers(name: string, path: string | undefined, route: FixtureRoute, body: unknown): void {
  if (path !== MARK_READ_PATH || "drop" in route || route.status !== 200) return;
  const { through, cases_through: casesThrough } = documentOf(body) ?? {};
  markers.set(name, {
    ...markers.get(name),
    ...(typeof through === "number" && { answers: through }),
    ...(typeof casesThrough === "number" && { cases: casesThrough }),
  });
}

async function answer(request: IncomingMessage, response: ServerResponse): Promise<void> {
  const { pathname } = new URL(request.url ?? "/", "http://fixtures.invalid");
  const name = fixtureNameOf(request.headers.referer);
  const fixture = loadFixture(name);
  const text = await readBody(request);
  if (pathname === SIGN_IN_PATH) {
    play(fixture.signIn, request, response);
    return;
  }
  const body: unknown = JSON.parse(text);
  const route = callRouteOf(fixture, pathname, body, markers.get(name));
  if (route === undefined) {
    send(response, 404, { outcome: "refused", code: "not_served", message: `no fixture for ${text}` });
    return;
  }
  keepMarkers(name, pathname, route, body);
  play(route, request, response, fixture.hub_time);
}

/**
 * A Vite plugin that plays `fixtures/<name>.json` for the page's POSTs, so the page
 * runs with no Amoeba. `?fixture=<name>` on the page's address picks the set.
 */
export function fixtureServer(): Plugin {
  return {
    name: "amoeba-fixture-server",
    configureServer(server) {
      server.middlewares.use((request, response, next) => {
        const path = (request.url ?? "").split("?")[0];
        if (request.method !== "POST" || !PATHS.includes(path)) {
          next();
          return;
        }
        answer(request, response).catch((error: unknown) => {
          send(response, 500, { outcome: "refused", code: "hub_error", message: String(error) });
        });
      });
    },
  };
}
