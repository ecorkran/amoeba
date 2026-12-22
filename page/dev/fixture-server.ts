import { readdirSync, readFileSync } from "node:fs";
import type { IncomingMessage, ServerResponse } from "node:http";
import { join } from "node:path";

import type { Plugin } from "vite";

import { fixtureSchema, type Fixture, type FixtureRoute } from "./fixture-schema.ts";

const FIXTURE_DIRECTORY = join(import.meta.dirname, "..", "fixtures");
/** Which set answers when the page's address names none. */
const DEFAULT_FIXTURE = "full";
const SIGN_IN_PATH = "/view/sign-in";
const LIST_PATH = "/view/call/list";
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

async function subjectOf(request: IncomingMessage): Promise<string | undefined> {
  return documentSubject(JSON.parse(await readBody(request)));
}

function documentSubject(body: unknown): string | undefined {
  if (typeof body !== "object" || body === null || !("document" in body)) return undefined;
  const { document } = body;
  if (typeof document !== "object" || document === null || !("subject" in document)) return undefined;
  return typeof document.subject === "string" ? document.subject : undefined;
}

async function answer(request: IncomingMessage, response: ServerResponse): Promise<void> {
  const url = new URL(request.url ?? "/", "http://fixtures.invalid");
  const fixture = loadFixture(fixtureNameOf(request.headers.referer));
  if (url.pathname === SIGN_IN_PATH) {
    await readBody(request);
    play(fixture.signIn, request, response);
    return;
  }
  const subject = await subjectOf(request);
  if (subject === "machines") play(fixture.machines, request, response, fixture.hub_time);
  else if (subject === "sessions") play(fixture.sessions, request, response, fixture.hub_time);
  else send(response, 400, { outcome: "refused", code: "not_served", message: `no fixture for ${String(subject)}` });
}

/**
 * A Vite plugin that plays `fixtures/<name>.json` for the page's two POSTs, so the page
 * runs with no Amoeba. `?fixture=<name>` on the page's address picks the set.
 */
export function fixtureServer(): Plugin {
  return {
    name: "amoeba-fixture-server",
    configureServer(server) {
      server.middlewares.use((request, response, next) => {
        const path = (request.url ?? "").split("?")[0];
        if (request.method !== "POST" || (path !== SIGN_IN_PATH && path !== LIST_PATH)) {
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
