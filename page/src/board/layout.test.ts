import { expect, test } from "vitest";

import { sessionRowSchema, type SessionRow } from "../data/schemas";
import { reportBody, sessionBody } from "../testing/samples";
import { byProgram, byState } from "./layout";

function row(member: string, overrides: Record<string, unknown>): SessionRow {
  return sessionRowSchema.parse(sessionBody({ session_id: member, member_name: member, ...overrides }));
}

/** Five states, two machines and two programs, in the order the hub gives. */
const ROWS = [
  row("shared", { machine: "laptop", programs: ["trading", "manta"], report: reportBody({ state: "waiting" }) }),
  row("amoeba", { programs: ["manta"], report: reportBody() }),
  row("squadron", { programs: ["manta"], report: reportBody({ silent: true }) }),
  row("core", { machine: "laptop", programs: ["trading"], report: reportBody({ state: "idle" }) }),
  row("notes", { machine: "laptop", programs: [], report: null }),
];

function names(rows: readonly SessionRow[]): string[] {
  return rows.map((each) => each.member_name);
}

test("by program: program, then machine, a member in two under both, those in none last", () => {
  const groups = byProgram(ROWS).map((group) => [
    group.program,
    group.machines.map(({ machine, sessions }) => [machine, names(sessions)]),
  ]);
  expect(groups).toEqual([
    [
      "manta",
      [
        ["desktop", ["amoeba", "squadron"]],
        ["laptop", ["shared"]],
      ],
    ],
    ["trading", [["laptop", ["shared", "core"]]]],
    [null, [["laptop", ["notes"]]]],
  ]);
});

test("by program keeps the order the rows were given in", () => {
  const rows = [row("zeta", {}), row("alpha", {})];
  expect(names(byProgram(rows)[0]?.machines[0]?.sessions ?? [])).toEqual(["zeta", "alpha"]);
});

test("by state: a column for each state in the board's order, each session once", () => {
  expect(byState(ROWS).map(({ state, sessions }) => [state, names(sessions)])).toEqual([
    ["waiting", ["shared"]],
    ["working", ["amoeba"]],
    ["silent", ["squadron"]],
    ["idle", ["core"]],
    ["no_report", ["notes"]],
  ]);
});

test("an empty column stays, so that none waiting can be read", () => {
  const columns = byState(ROWS.slice(1));
  expect(columns[0]).toEqual({ state: "waiting", sessions: [] });
  expect(byState([]).map(({ sessions }) => sessions.length)).toEqual([0, 0, 0, 0, 0]);
});

test("no sessions is no groups by program", () => {
  expect(byProgram([])).toEqual([]);
});
