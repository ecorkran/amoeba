import { expect, test } from "vitest";

import { boardStateOf } from "../src/board/layout";
import type { Fixture, FixtureRoute } from "../dev/fixture-schema.ts";
import type { Markers } from "../dev/fixture-activity.ts";
import { fixtureNames, loadFixture, callRouteOf } from "../dev/fixture-server.ts";
import {
  ActivityEvent,
  ActivityKind,
  NeedsYouKind,
  RulesState,
  StandingReach,
  UserMessageState,
  Writing,
} from "../src/data/constants";
import { machinesViewSchema, programsViewSchema, replyEnvelopeSchema, sessionsViewSchema } from "../src/data/schemas";
import { membersViewSchema, rulesViewSchema, standingViewSchema } from "../src/data/known-schemas";
import { needsYouViewSchema } from "../src/data/needs-you-schemas";
import { giveMandateResultSchema, mandatesViewSchema } from "../src/data/mandate-schemas";
import { sessionViewSchema } from "../src/data/session-schemas";
import { EVENTS } from "../src/activity/events";
import { activityPageSchema, activityRecordSchema } from "../src/data/activity-schemas";
import {
  answerRecordedSchema,
  cancelMessageResultSchema,
  carryStopResultSchema,
  dismissResultSchema,
  markReadResultSchema,
  writeToSessionResultSchema,
} from "../src/data/write-schemas";

function byIdRoutes(routes: Fixture["session"]): FixtureRoute[] {
  return [...Object.values(routes.byId), routes.other];
}

function writeRoutes(write: Fixture["answer"]): FixtureRoute[] {
  return [...Object.values(write.byRun), ...Object.values(write.byCase), write.other];
}

function activityOf(name: string, document: Record<string, unknown>, marked?: Partial<Markers>): FixtureRoute {
  const route = callRouteOf(loadFixture(name), "/view/call/activity", { document }, marked);
  if (route === undefined) throw new Error("the set has no activity");
  return route;
}

test("the five sets are there", () => {
  expect(fixtureNames()).toEqual(["empty", "full", "older-hub", "signed-out", "unreachable"]);
});

test.each(fixtureNames())("every route of %s is a hub reply or a dropped connection", (name) => {
  const fixture = loadFixture(name);
  const reads = [fixture.machines, fixture.sessions, ...byIdRoutes(fixture.session), fixture.needsYou];
  reads.push(fixture.programs, fixture.allPrograms, fixture.members, fixture.standing, fixture.rules, fixture.mandates);
  reads.push(activityOf(name, {}), fixture.markRead);
  const writes = [...writeRoutes(fixture.answer), ...writeRoutes(fixture.dismiss)];
  writes.push(...byIdRoutes(fixture.carryStop), ...byIdRoutes(fixture.writeToSession), ...byIdRoutes(fixture.cancelMessage));
  writes.push(...byIdRoutes(fixture.giveMandate));
  for (const route of [fixture.signIn, ...reads, ...writes]) {
    if ("drop" in route) continue;
    expect(replyEnvelopeSchema.safeParse(route.body).success).toBe(true);
  }
});

test.each(fixtureNames())("a done body of %s parses with the app's schemas", (name) => {
  const fixture = loadFixture(name);
  const routes = [
    [fixture.machines, machinesViewSchema],
    [fixture.sessions, sessionsViewSchema],
    ...byIdRoutes(fixture.session).map((route) => [route, sessionViewSchema] as const),
    [fixture.needsYou, needsYouViewSchema],
    [fixture.programs, programsViewSchema],
    [fixture.allPrograms, programsViewSchema],
    [fixture.members, membersViewSchema],
    [fixture.standing, standingViewSchema],
    [fixture.rules, rulesViewSchema],
    [fixture.mandates, mandatesViewSchema],
    [activityOf(name, {}), activityPageSchema],
    [activityOf(name, { unread: true }), activityPageSchema],
    [activityOf(name, { record: "said:0" }), activityRecordSchema],
    [fixture.markRead, markReadResultSchema],
    ...writeRoutes(fixture.answer).map((route) => [route, answerRecordedSchema] as const),
    ...writeRoutes(fixture.dismiss).map((route) => [route, dismissResultSchema] as const),
    ...byIdRoutes(fixture.carryStop).map((route) => [route, carryStopResultSchema] as const),
    ...byIdRoutes(fixture.writeToSession).map((route) => [route, writeToSessionResultSchema] as const),
    ...byIdRoutes(fixture.cancelMessage).map((route) => [route, cancelMessageResultSchema] as const),
    ...byIdRoutes(fixture.giveMandate).map((route) => [route, giveMandateResultSchema] as const),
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

function listOf(name: string, document: Record<string, unknown>): unknown {
  const route = callRouteOf(loadFixture(name), "/view/call/list", { document });
  if (route === undefined) throw new Error("the set has no such list");
  return resultOf(route);
}

test("full has a checkout in every state, on two machines, and a standing answer of every reach", () => {
  const { rules } = rulesViewSchema.parse(listOf("full", { subject: "rules" }));
  expect(new Set(rules.map((row) => row.state))).toEqual(new Set(Object.values(RulesState)));
  expect(new Set(rules.flatMap((row) => ("machine" in row ? [row.machine] : []))).size).toBe(2);
  const { standing } = standingViewSchema.parse(listOf("full", { subject: "standing" }));
  expect(new Set(standing.map((row) => row.reach))).toEqual(new Set(Object.values(StandingReach)));
});

test("full gives a program with no members only when all are asked for", () => {
  const some = programsViewSchema.parse(listOf("full", { subject: "programs" }));
  const every = programsViewSchema.parse(listOf("full", { subject: "programs", all: true }));
  expect(some.programs.every(({ members }) => members.length > 0)).toBe(true);
  expect(every.programs.filter(({ members }) => members.length > 0)).toEqual(some.programs);
  expect(every.programs.length).toBeGreaterThan(some.programs.length);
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

test("full has a message in every state, and a session for each time it is told", () => {
  const views = byIdRoutes(loadFixture("full").session).map((route) => sessionViewSchema.parse(resultOf(route)));
  const states = views.flatMap((view) => ("messages" in view ? view.messages.map(({ state }) => state) : []));
  expect(new Set(states)).toEqual(new Set(Object.values(UserMessageState)));
  const writing = views.flatMap((view) => (view.outcome === "shown" ? [view.writing] : []));
  // A page is of a running session: only a case can say that its session has ended.
  expect(new Set(writing)).toEqual(new Set(Object.values(Writing).filter((each) => each !== Writing.Ended)));
});

test("full answers the writes for a session by the session and by the message", () => {
  const fixture = loadFixture("full");
  const resultFor = (operation: string, document: Record<string, unknown>): unknown => {
    const route = callRouteOf(fixture, `/view/call/${operation}`, { document });
    if (route === undefined) throw new Error("the set has no such write");
    return resultOf(route);
  };
  expect(resultFor("write_to_session", { session: "session-1" })).toMatchObject({
    outcome: "sent",
    message: { session_id: "session-1", state: "open" },
  });
  expect(resultFor("write_to_session", { session: "session-5" })).toMatchObject({ rejection: "session_behind" });
  expect(resultFor("write_to_session", { session: "session-9" })).toMatchObject({ rejection: "no_such_session" });
  expect(resultFor("cancel_message", { id: "user:413" })).toMatchObject({ message: { state: "cancelled" } });
  expect(resultFor("cancel_message", { id: "user:405" })).toMatchObject({ rejection: "not_applicable" });
  expect(resultFor("cancel_message", { id: "user:1" })).toMatchObject({ rejection: "no_such_message" });
});

/** The lines `full` gives for a document, page after page to the end. */
function everyLine(document: Record<string, unknown>) {
  const lines = [];
  let before: string | null = null;
  let pages = 0;
  do {
    const asked: Record<string, unknown> = before === null ? document : { ...document, before };
    const page = activityPageSchema.parse(resultOf(activityOf("full", asked)));
    if (page.outcome !== "listed") throw new Error(page.problems.join(" "));
    lines.push(...page.lines);
    before = page.next;
    pages += 1;
  } while (before !== null);
  return { lines, pages };
}

test("full has a line of every event, on more than one page, and the page's table has each", () => {
  const { lines, pages } = everyLine({});
  expect(pages).toBeGreaterThan(1);
  expect(new Set(lines.map((line) => line.event))).toEqual(new Set(Object.values(ActivityEvent)));
  for (const line of lines) expect(EVENTS[line.event].kind).toBe(line.kind);
  expect(new Set(lines.map((line) => `${line.event} ${line.id}`)).size).toBe(lines.length);
});

test("full has a record of every kind, and says of a line without one that it is not kept", () => {
  const { lines } = everyLine({});
  const kept = lines.flatMap(({ kind, id }) => {
    const view = activityRecordSchema.parse(resultOf(activityOf("full", { record: `${kind}:${id}` })));
    if (view.outcome === "rejected") expect(view.rejection).toBe("no_such_record");
    return view.outcome === "shown" ? [view.record.kind] : [];
  });
  expect(new Set(kept)).toEqual(new Set(Object.values(ActivityKind)));
});

test("full has more than a page of unread answers and cases, and none once both are marked read", () => {
  const { lines, pages } = everyLine({ unread: true });
  expect(pages).toBeGreaterThan(1);
  const first = activityPageSchema.parse(resultOf(activityOf("full", { unread: true })));
  const answers = lines.filter(({ kind }) => kind !== ActivityKind.Case);
  const cases = lines.length - answers.length;
  expect(cases).toBeGreaterThan(0);
  const through = { answers: Math.max(...answers.map((line) => Number(line.id))), cases: 9 };
  expect(first).toMatchObject({
    unread_count: lines.length,
    read_through: through.answers,
    cases_read_through: through.cases,
  });
  expect(resultOf(activityOf("full", { unread: true }, { answers: through.answers }))).toMatchObject({
    unread_count: cases,
    read_through: null,
    cases_read_through: through.cases,
  });
  expect(resultOf(activityOf("full", { unread: true }, through))).toMatchObject({
    lines: [],
    unread_count: 0,
    read_through: null,
    cases_read_through: null,
  });
});

test("full knows every program, member and machine of the page's menus", () => {
  const { programs } = programsViewSchema.parse(resultOf(loadFixture("full").programs));
  const { machines } = machinesViewSchema.parse(resultOf(loadFixture("full").machines));
  const filters = [
    ...programs.map(({ program }) => ({ program })),
    ...programs.flatMap(({ members }) => members.map((member) => ({ member }))),
    ...machines.map(({ name }) => ({ machine: name })),
    ...Object.values(ActivityKind).map((kind) => ({ kind })),
  ];
  for (const filter of filters) expect(everyLine(filter).lines.length).toBeGreaterThan(0);
  expect(resultOf(activityOf("full", { member: "nobody" }))).toMatchObject({ rejection: "unknown_member" });
});
