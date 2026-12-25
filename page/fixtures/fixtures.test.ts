import { expect, test } from "vitest";

import { boardStateOf } from "../src/board/layout";
import { fixtureNames, loadFixture } from "../dev/fixture-server.ts";
import { machinesViewSchema, replyEnvelopeSchema, sessionsViewSchema } from "../src/data/schemas";

const ROUTES = [
  ["machines", machinesViewSchema],
  ["sessions", sessionsViewSchema],
] as const;

test("the four sets are there", () => {
  expect(fixtureNames()).toEqual(["empty", "full", "signed-out", "unreachable"]);
});

test.each(fixtureNames())("every route of %s is a hub reply or a dropped connection", (name) => {
  const fixture = loadFixture(name);
  for (const route of [fixture.signIn, fixture.machines, fixture.sessions]) {
    if ("drop" in route) continue;
    expect(replyEnvelopeSchema.safeParse(route.body).success).toBe(true);
  }
});

test.each(fixtureNames())("a done body of %s parses with the app's schemas", (name) => {
  const fixture = loadFixture(name);
  for (const [key, schema] of ROUTES) {
    const route = fixture[key];
    if ("drop" in route) continue;
    const envelope = replyEnvelopeSchema.parse(route.body);
    if (envelope.outcome === "done") expect(schema.safeParse(envelope.result).success).toBe(true);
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
