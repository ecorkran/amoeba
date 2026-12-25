import { expect, test } from "vitest";

import { boardStateOf } from "../src/board/layout";
import type { Fixture, FixtureRoute } from "../dev/fixture-schema.ts";
import { fixtureNames, loadFixture, readRouteOf } from "../dev/fixture-server.ts";
import { machinesViewSchema, replyEnvelopeSchema, sessionsViewSchema } from "../src/data/schemas";
import { sessionViewSchema } from "../src/data/session-schemas";

function sessionRoutes({ session }: Fixture): FixtureRoute[] {
  return [...Object.values(session.byId), session.other];
}

test("the five sets are there", () => {
  expect(fixtureNames()).toEqual(["empty", "full", "older-hub", "signed-out", "unreachable"]);
});

test.each(fixtureNames())("every route of %s is a hub reply or a dropped connection", (name) => {
  const fixture = loadFixture(name);
  for (const route of [fixture.signIn, fixture.machines, fixture.sessions, ...sessionRoutes(fixture)]) {
    if ("drop" in route) continue;
    expect(replyEnvelopeSchema.safeParse(route.body).success).toBe(true);
  }
});

test.each(fixtureNames())("a done body of %s parses with the app's schemas", (name) => {
  const fixture = loadFixture(name);
  const routes = [
    [fixture.machines, machinesViewSchema],
    [fixture.sessions, sessionsViewSchema],
    ...sessionRoutes(fixture).map((route) => [route, sessionViewSchema] as const),
  ] as const;
  for (const [route, schema] of routes) {
    if ("drop" in route) continue;
    const envelope = replyEnvelopeSchema.parse(route.body);
    if (envelope.outcome === "done") schema.parse(envelope.result);
  }
});

test("unreachable drops every route, and signed-out refuses the reads", () => {
  const unreachable = loadFixture("unreachable");
  expect([unreachable.signIn, unreachable.machines, unreachable.sessions]).toEqual([
    { drop: true },
    { drop: true },
    { drop: true },
  ]);
  const signedOut = loadFixture("signed-out");
  expect(signedOut.machines).toMatchObject({ status: 401, body: { code: "signed_out" } });
});

function resultOf(route: ReturnType<typeof loadFixture>["machines"]): unknown {
  if ("drop" in route) throw new Error("the route drops the connection");
  const envelope = replyEnvelopeSchema.parse(route.body);
  if (envelope.outcome !== "done") throw new Error("the route is refused");
  return envelope.result;
}

test("full has two machines, one behind, a member in two programs and one in none", () => {
  const fixture = loadFixture("full");
  const machines = machinesViewSchema.parse(resultOf(fixture.machines)).machines;
  expect(machines.filter((machine) => machine.behind === true)).toHaveLength(1);
  const sessions = sessionsViewSchema.parse(resultOf(fixture.sessions)).sessions;
  expect(sessions.some((row) => row.programs.length === 2)).toBe(true);
  expect(sessions.some((row) => row.programs.length === 0)).toBe(true);
});

test("full has a session in each of the five states, one behind, and two in one checkout", () => {
  const { sessions } = sessionsViewSchema.parse(resultOf(loadFixture("full").sessions));
  expect(new Set(sessions.map((row) => boardStateOf(row.report))).size).toBe(5);
  expect(sessions.filter((row) => row.behind)).toHaveLength(1);
  expect(new Set(sessions.map((row) => row.machine)).size).toBe(2);
  const checkouts = sessions.map((row) => `${row.machine}:${row.directory}`);
  expect(checkouts).toHaveLength(new Set(checkouts).size + 1);
});

function sessionOf(name: string, id: string): unknown {
  const route = readRouteOf(loadFixture(name), "/view/call/session", { document: { session: id } });
  if (route === undefined) throw new Error("the set has no session route");
  return resultOf(route);
}

test("full has a page for each card and for an ended session, and none for another id", () => {
  const { sessions } = sessionsViewSchema.parse(resultOf(loadFixture("full").sessions));
  for (const row of sessions) {
    const view = sessionViewSchema.parse(sessionOf("full", row.session_id));
    expect(view.outcome === "shown" ? view.session : view.outcome).toEqual(row);
  }
  expect(sessionOf("full", "session-9")).toMatchObject({ outcome: "ended" });
  expect(sessionOf("full", "nobody")).toMatchObject({ outcome: "rejected", rejection: "no_such_session" });
});

test("older-hub serves the lists and refuses a session", () => {
  const fixture = loadFixture("older-hub");
  expect(resultOf(fixture.sessions)).toBeDefined();
  const route = readRouteOf(fixture, "/view/call/session", { document: { session: "session-1" } });
  expect(route).toMatchObject({ status: 404, body: { code: "not_served" } });
});
