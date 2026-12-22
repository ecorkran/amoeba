import { expect, test } from "vitest";

import { sessionRowSchema } from "../data/schemas";
import { sessionBody } from "../testing/samples";
import { groupSessions } from "./group-sessions";

function row(overrides: Record<string, unknown>): ReturnType<typeof sessionRowSchema.parse> {
  return sessionRowSchema.parse(sessionBody(overrides));
}

test("sessions group by program then machine, members in no program last", () => {
  const groups = groupSessions([
    row({ session_id: "a", member_name: "notes", machine: "laptop", programs: [] }),
    row({ session_id: "b", member_name: "core", machine: "laptop", programs: ["trading"] }),
    row({ session_id: "c", member_name: "amoeba", machine: "desktop", programs: ["manta"] }),
    row({ session_id: "d", member_name: "squadron", machine: "desktop", programs: ["manta"] }),
  ]);
  expect(
    groups.map((group) => [
      group.program,
      group.machines.map((machine) => [machine.machine, machine.sessions.map((s) => s.member_name)]),
    ]),
  ).toEqual([
    ["manta", [["desktop", ["amoeba", "squadron"]]]],
    ["trading", [["laptop", ["core"]]]],
    [null, [["laptop", ["notes"]]]],
  ]);
});

test("a member in two programs is under both", () => {
  const groups = groupSessions([row({ member_name: "shared", programs: ["beta", "alpha"] })]);
  expect(groups.map((group) => group.program)).toEqual(["alpha", "beta"]);
  expect(groups.every((group) => group.machines[0]?.sessions[0]?.member_name === "shared")).toBe(true);
});

test("no sessions is no groups", () => {
  expect(groupSessions([])).toEqual([]);
});
