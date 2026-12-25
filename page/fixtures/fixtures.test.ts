import { expect, test } from "vitest";

import { boardStateOf } from "../src/board/layout";
import type { Fixture, FixtureRoute } from "../dev/fixture-schema.ts";
import { fixtureNames, loadFixture, callRouteOf } from "../dev/fixture-server.ts";
import { NeedsYouKind } from "../src/data/constants";
import { machinesViewSchema, replyEnvelopeSchema, sessionsViewSchema } from "../src/data/schemas";
import { needsYouViewSchema } from "../src/data/needs-you-schemas";
import { sessionViewSchema } from "../src/data/session-schemas";
import { answerRecordedSchema, dismissResultSchema } from "../src/data/write-schemas";

function sessionRoutes({ session }: Fixture): FixtureRoute[] {
  return [...Object.values(session.byId), session.other];
}

function writeRoutes(write: Fixture["answer"]): FixtureRoute[] {
  return [...Object.values(write.byRun), write.other];
}

test("the five sets are there", () => {
  expect(fixtureNames()).toEqual(["empty", "full", "older-hub", "signed-out", "unreachable"]);
});

test.each(fixtureNames())("every route of %s is a hub reply or a dropped connection", (name) => {
  const fixture = loadFixture(name);
  const reads = [fixture.machines, fixture.sessions, ...sessionRoutes(fixture), fixture.needsYou];
  for (const route of [fixture.signIn, ...reads, ...writeRoutes(fixture.answer), ...writeRoutes(fixture.dismiss)]) {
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
    [fixture.needsYou, needsYouViewSchema],
    ...writeRoutes(fixture.answer).map((route) => [route, answerRecordedSchema] as const),
    ...writeRoutes(fixture.dismiss).map((route) => [route, dismissResultSchema] as const),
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
  const route = callRouteOf(loadFixture(name), "/view/call/session", { document: { session: id } });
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
  const route = callRouteOf(fixture, "/view/call/session", { document: { session: "session-1" } });
  expect(route).toMatchObject({ status: 404, body: { code: "not_served" } });
});

test("full has an entry of every kind, and a machine for each thing the page says of one", () => {
  const view = needsYouViewSchema.parse(resultOf(loadFixture("full").needsYou));
  if (view.outcome !== "listed") throw new Error("the list is rejected");
  expect(new Set(view.entries.map((entry) => entry.kind))).toEqual(new Set(Object.values(NeedsYouKind)));
  expect(view.machines.some((machine) => machine.waiting_work.length > 0)).toBe(true);
  expect(view.machines.some((machine) => machine.runs_reported_at === null)).toBe(true);
  expect(view.machines.some((machine) => machine.runs_problem !== null)).toBe(true);
});

test("full answers a write by its run: recorded, for a removed machine, dismissed, or not waiting", () => {
  const fixture = loadFixture("full");
  const write = (operation: string, runId: string): FixtureRoute | undefined =>
    callRouteOf(fixture, `/view/call/${operation}`, { document: { run_id: runId, paused_at: "x" } });
  const resultFor = (operation: string, runId: string): unknown => {
    const route = write(operation, runId);
    if (route === undefined) throw new Error("the set has no such write");
    return resultOf(route);
  };
  expect(resultFor("answer", "run-20261219-p5-90")).toMatchObject({
    result: { outcome: "recorded", waiting_on_machine: { machine: "laptop" } },
  });
  expect(resultFor("answer", "run-20261215-old")).toMatchObject({
    result: { outcome: "recorded", resume: { outcome: "not_delivered" } },
  });
  expect(resultFor("dismiss", "run-20261219-p5-90")).toMatchObject({ outcome: "dismissed" });
  for (const operation of ["answer", "dismiss"]) {
    expect(write(operation, "another")).toMatchObject({ status: 409, body: { code: "not_waiting" } });
  }
});
