import { expect, test } from "vitest";

import { membersViewSchema, rulesViewSchema } from "../data/known-schemas";
import { machinesViewSchema, programsViewSchema } from "../data/schemas";
import { fullResult } from "../testing/full-lists";
import { groupSetup, type KnownProgram, type SetupReplies } from "./group";

/** The `full` set's replies. */
function fullReplies(): SetupReplies {
  return {
    programs: programsViewSchema.parse(fullResult("programs", { all: true })),
    members: membersViewSchema.parse(fullResult("members")),
    machines: machinesViewSchema.parse(fullResult("machines")),
    rules: rulesViewSchema.parse(fullResult("rules")),
  };
}

function programOf(programs: readonly KnownProgram[], name: string): KnownProgram {
  const found = programs.find(({ program }) => program === name);
  if (found === undefined) throw new Error(`no program ${name}`);
  return found;
}

function namesIn(programs: readonly KnownProgram[], name: string): string[] {
  return programOf(programs, name).members.map((member) => member.name);
}

test("a member in two programs is under both, each with only that program's dependencies", () => {
  const programs = groupSetup(fullReplies());
  expect(namesIn(programs, "manta")).toEqual(["amoeba", "atlas", "squadron"]);
  expect(namesIn(programs, "trading")).toEqual(["core", "squadron"]);
  const dependenciesIn = (program: string) =>
    programOf(programs, program).members.find(({ name }) => name === "squadron")?.dependencies;
  expect(dependenciesIn("manta")).toEqual([{ name: "atlas", consumed: "from_source" }]);
  expect(dependenciesIn("trading")).toEqual([{ name: "core", consumed: "from_source" }]);
});

test("a program with no members is kept, and a concept is named by its member, in the program or not", () => {
  const programs = groupSetup(fullReplies());
  expect(programOf(programs, "archive")).toEqual({ program: "archive", concept: null, members: [] });
  expect(programOf(programs, "trading").concept).toEqual({ member: "plan", path: "concept.md" });
});

test("a concept whose member has no name says so, and never passes its id off as a name", () => {
  const replies = fullReplies();
  const programs = replies.programs.programs.map((program) => ({ ...program, names: {} }));
  const grouped = groupSetup({ ...replies, programs: { programs } });
  expect(programOf(grouped, "trading").concept?.member).toMatch(/^\(no name for member-/);
});

test("a member has its checkouts on every machine, each marked when its machine is behind", () => {
  const { members } = programOf(groupSetup(fullReplies()), "manta");
  const checkouts = members.map(({ name, checkouts: each }) => [
    name,
    each.map(({ row, behind }) => `${row.machine} ${row.state}${behind ? " behind" : ""}`),
  ]);
  expect(checkouts).toEqual([
    ["amoeba", ["desktop listed", "laptop listed behind"]],
    ["atlas", []],
    ["squadron", ["desktop no_rules"]],
  ]);
});

test("a member that only one of the replies has is left out until they agree", () => {
  const replies = fullReplies();
  const without = (id: string) => replies.members.members.filter((member) => member.project_id !== id);

  // Removed after the programs were read: gone, and so is what depended on it.
  const removed = groupSetup({ ...replies, members: { members: without("member-atlas") } });
  expect(namesIn(removed, "manta")).toEqual(["amoeba", "squadron"]);
  expect(programOf(removed, "manta").members.at(-1)?.dependencies).toEqual([]);

  // Taken out of one program after the programs were read, or added to one before the members were.
  const left = replies.members.members.map((member) => ({ ...member, programs: member.programs.slice(0, 1) }));
  const moved = groupSetup({ ...replies, members: { members: left } });
  expect(namesIn(moved, "manta")).toContain("squadron");
  expect(namesIn(moved, "trading")).toEqual(["core"]);

  // Added after the rules were read: nothing is known of its checkouts yet.
  const rules = replies.rules.rules.filter((row) => row.member_id !== "member-core");
  expect(namesIn(groupSetup({ ...replies, rules: { rules } }), "trading")).toEqual(["squadron"]);
});

test("a checkout on a machine the list of machines does not have is not marked", () => {
  const replies = fullReplies();
  const programs = groupSetup({ ...replies, machines: { ...replies.machines, machines: [] } });
  expect(programs.flatMap(({ members }) => members.flatMap(({ checkouts }) => checkouts)).some(({ behind }) => behind)).toBe(false);
});
