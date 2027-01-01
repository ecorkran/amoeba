import { screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { READ_INTERVAL_MS, RefusalCode } from "../data/constants";
import { done, refused } from "../testing/fake-hub";
import { fullList, fullResult } from "../testing/full-lists";
import { elapse, follow, open, resetPage, settle, signedInHub, startClock } from "../testing/open-page";
import { documentsOf, type PageHub } from "../testing/page-hub";

const HREF = "#/known";
const FIVE_READS = [
  { subject: "programs", all: true },
  { subject: "members" },
  { subject: "standing" },
  { subject: "machines" },
  { subject: "rules" },
];
const MARKUP = '<img src="x" onerror="alert(1)"><script>alert(2)</script>';

beforeEach(startClock);
afterEach(resetPage);

/** The `full` set's setup, as a hub answers it. */
function fullSetup(): Partial<Omit<PageHub, "requests">> {
  return {
    allPrograms: fullList("programs", { all: true }),
    members: fullList("members"),
    machines: fullList("machines"),
    standing: fullList("standing"),
    rules: fullList("rules"),
  };
}

async function openKnown(overrides: Partial<Omit<PageHub, "requests">> = {}): Promise<PageHub> {
  const hub = signedInHub({ ...fullSetup(), ...overrides });
  follow(HREF);
  open();
  await settle();
  return hub;
}

function part(name: string, root: HTMLElement = document.body): HTMLElement {
  return within(root).getByRole("region", { name });
}

/** A member's block under a program. */
function member(program: string, name: string): HTMLElement {
  return part(name, part(program));
}

/** The checkout of that block on a machine. */
function checkout(block: HTMLElement, machine: string): HTMLElement {
  const row = within(block).getByText(machine).closest("li");
  if (row === null) throw new Error(`${machine} is in no row`);
  return row;
}

/** One list of the `full` set, with a change made to each of its rows. */
function changedRows(subject: "rules" | "standing", change: (row: Record<string, unknown>) => Record<string, unknown>) {
  const result = fullResult(subject) as Record<string, Record<string, unknown>[]>; // the fixture's own shape
  return done({ [subject]: (result[subject] ?? []).map(change) });
}

test("each state is shown by its word, and so is a machine that is behind", async () => {
  await openKnown();
  const atlas = member("manta", "atlas");
  expect(within(atlas).getByText("No checkout on any machine")).toBeVisible();
  expect(atlas).toHaveTextContent("amoeba add in its repo on a machine registers the checkout there.");

  expect(within(member("manta", "squadron")).getByText("Reads no rules")).toBeVisible();

  const core = member("trading", "core");
  const unreadable = checkout(core, "desktop");
  expect(within(unreadable).getByText("Cannot be read")).toBeVisible();
  expect(within(unreadable).getByText("rules entry 'RULES.md' matches no file")).toBeVisible();
  expect(unreadable).toHaveTextContent("Amoeba declines questions there until that is fixed.");
  const notReported = checkout(core, "laptop");
  expect(within(notReported).getByText("Not reported yet")).toBeVisible();
  expect(notReported).toHaveTextContent("A machine reports while a session or an amoeba command runs on it.");

  const amoeba = member("manta", "amoeba");
  expect(within(checkout(amoeba, "laptop")).getByText("behind")).toBeVisible();
  expect(within(checkout(amoeba, "desktop")).queryByText("behind")).toBeNull();
});

test("a listed checkout says where and when it was read, with its files folded under their number", async () => {
  await openKnown();
  const amoeba = member("manta", "amoeba");
  const desktop = checkout(amoeba, "desktop");
  expect(desktop).toHaveTextContent("/home/manta/repos/amoeba");
  expect(desktop).toHaveTextContent(/main at 4f0c21e, as reported 2m ago/);
  expect(within(desktop).getByText("3 rules files")).toBeVisible();
  expect(desktop.querySelector("details")).not.toHaveAttribute("open");
  expect(within(desktop).getByText("rules/python.md")).not.toBeVisible();
  const files = Array.from(desktop.querySelectorAll("details li")).map((file) => file.firstChild?.textContent);
  expect(files).toEqual(["CLAUDE.md", "rules/python.md", "rules/testing.md"]);
  expect(within(checkout(amoeba, "laptop")).getByText("1 rules file")).toBeVisible();
});

test("a reason is outside anything that is folded", async () => {
  await openKnown();
  const reason = within(member("trading", "core")).getByText("rules entry 'RULES.md' matches no file");
  expect(reason.closest("details")).toBeNull();
});

test("each program has its concept and its members, each with that program's dependencies", async () => {
  await openKnown();
  expect(part("trading")).toHaveTextContent("concept: plan, concept.md");
  expect(part("archive")).toHaveTextContent("no concept");
  expect(part("archive")).toHaveTextContent("No members.");
  expect(member("manta", "squadron")).toHaveTextContent("depends on atlas (from_source)");
  expect(member("trading", "squadron")).toHaveTextContent("depends on core (from_source)");
  expect(member("manta", "atlas")).not.toHaveTextContent("depends on");
  expect(part("Programs")).toHaveTextContent("The rules files are the committed ones, on the branch named");
});

test("the standing answers are whole, each with its number and whom it is for", async () => {
  await openKnown();
  const rows = within(part("Standing answers")).getAllByRole("listitem");
  expect(rows.map((row) => row.firstChild?.textContent)).toEqual([
    expect.stringMatching(/^8program manta/),
    expect.stringMatching(/^5core/),
    expect.stringMatching(/^3everything/),
  ]);
  expect(rows[1]?.lastChild?.textContent).toBe("Use the test account for every order.\nNever the live one.");
});

test.each([
  ["program", "program"],
  ["member", "member_name"],
])("a standing answer for a %s with no %s is refused, never shown with a blank", async (reach, key) => {
  await openKnown({
    standing: changedRows("standing", (row) => (row.reach === reach ? { ...row, [key]: null } : row)),
  });
  expect(screen.getByRole("alert")).toBeVisible();
  expect(document.body).not.toHaveTextContent("Prefer the smaller change");
});

test("the machines are the board's section", async () => {
  await openKnown();
  expect(within(part("Machines")).getByText("laptop")).toBeVisible();
});

test("nothing registered names the command that registers", async () => {
  await openKnown({
    allPrograms: done({ programs: [] }),
    members: done({ members: [] }),
    standing: done({ standing: [] }),
    rules: done({ rules: [] }),
  });
  expect(part("Programs")).toHaveTextContent("Nothing is registered. amoeba add in a repo registers it.");
  expect(part("Standing answers")).toHaveTextContent("No standing answers.");
});

test("the five reads repeat every five seconds, and only while this part is on screen", async () => {
  const hub = await openKnown();
  expect(documentsOf(hub, "list")).toHaveLength(FIVE_READS.length);
  expect(documentsOf(hub, "list")).toEqual(expect.arrayContaining(FIVE_READS));
  await elapse(READ_INTERVAL_MS);
  expect(documentsOf(hub, "list")).toHaveLength(FIVE_READS.length * 2);

  follow("#/needs-you");
  await settle();
  const before = documentsOf(hub, "list").length;
  await elapse(READ_INTERVAL_MS * 3);
  const since = documentsOf(hub, "list").slice(before);
  expect(new Set(since.map(({ subject }) => subject))).toEqual(new Set(["mandates"]));
});

test("the board makes none of the reads that are only this part's", async () => {
  const hub = signedInHub();
  open();
  await settle();
  await elapse(READ_INTERVAL_MS * 2);
  const subjects = new Set(documentsOf(hub, "list").map(({ subject }) => subject));
  expect(subjects).toEqual(new Set(["machines", "sessions"]));
});

test.each(["allPrograms", "members", "standing", "machines", "rules"] as const)(
  "when %s is refused the hub's error is shown, and what was read stays",
  async (read) => {
    const hub = await openKnown();
    hub[read] = refused(RefusalCode.HubError, "the store is locked", 500);
    await elapse(READ_INTERVAL_MS);
    await settle();
    expect(screen.getByRole("alert")).toHaveTextContent("the store is locked");
    expect(within(member("manta", "atlas")).getByText("No checkout on any machine")).toBeVisible();
    expect(part("Standing answers")).toHaveTextContent("Prefer the smaller change");
  },
);

test("a first read that is refused shows the hub's error and what the others say", async () => {
  await openKnown({ rules: refused(RefusalCode.HubError, "the store is locked", 500) });
  expect(screen.getByRole("alert")).toHaveTextContent("the store is locked");
  expect(screen.queryByText("Reading…")).toBeNull();
  expect(screen.queryByRole("region", { name: "Programs" })).toBeNull();
  expect(part("Standing answers")).toHaveTextContent("Prefer the smaller change");
});

test("a path, a reason and a standing answer with markup are shown as text", async () => {
  const marked = (text: unknown) => (typeof text === "string" ? `${MARKUP}${text}` : text);
  await openKnown({
    rules: changedRows("rules", (row) => ({
      ...row,
      path: marked(row.path),
      problem: marked(row.problem),
      files: (row.files as Record<string, unknown>[]).map((file) => ({ ...file, path: marked(file.path) })), // the fixture's own shape
    })),
    standing: changedRows("standing", (row) => ({ ...row, text: marked(row.text) })),
  });
  const desktop = checkout(member("manta", "amoeba"), "desktop");
  expect(desktop).toHaveTextContent(`${MARKUP}/home/manta/repos/amoeba`);
  expect(desktop).toHaveTextContent(`${MARKUP}rules/python.md`);
  expect(member("trading", "core")).toHaveTextContent(`${MARKUP}rules entry 'RULES.md' matches no file`);
  expect(part("Standing answers")).toHaveTextContent(`${MARKUP}Prefer the smaller change`);
  expect(document.querySelector("img, script")).toBeNull();
});

test("nothing of a wake command is on the part", async () => {
  await openKnown();
  expect(document.body).not.toHaveTextContent(/wake/i);
});
