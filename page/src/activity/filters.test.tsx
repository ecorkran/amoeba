import { fireEvent, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { READ_INTERVAL_MS } from "../data/constants";
import { fullActivity, lineBody, listedBody, onlyList, rejectedActivityBody } from "../testing/activity";
import { everything, HREF, listReads, openActivity } from "../testing/open-activity";
import { fullList } from "../testing/full-lists";
import { elapse, follow, resetPage, settle, startClock } from "../testing/open-page";
import { documentsOf, type PageHub } from "../testing/page-hub";
import { EVENTS, KIND_NAMES } from "./events";

const LISTS = { programs: fullList("programs"), machines: fullList("machines") };
const REMOVED = "member-gone";

beforeEach(startClock);
afterEach(resetPage);

function openFull(href = HREF): Promise<PageHub> {
  return openActivity((document) => fullActivity(document), href, LISTS);
}

function menu(name: string): HTMLSelectElement {
  return within(everything()).getByRole<HTMLSelectElement>("combobox", { name });
}

function entries(name: string): (string | null)[] {
  return within(menu(name))
    .getAllByRole("option")
    .map((option) => option.textContent);
}

function chosen(name: string): string | undefined {
  return menu(name).selectedOptions[0]?.textContent;
}

async function choose(name: string, entry: string): Promise<void> {
  const option = within(menu(name)).getByRole<HTMLOptionElement>("option", { name: entry });
  fireEvent.change(menu(name), { target: { value: option.value } });
  await settle();
}

/** Press a link of the first line that has it. */
async function pressOnLine(name: string): Promise<void> {
  const [link] = within(everything()).getAllByRole("link", { name });
  const href = link?.getAttribute("href");
  if (href === undefined || href === null) throw new Error(`no line links to ${name}`);
  follow(href);
  await settle();
}

test("the menus hold the active members of every program once, the machines and every kind", async () => {
  await openFull();
  expect(entries("Program")).toEqual(["Any", "manta", "trading"]);
  // `plan` holds a concept and is in no program, so it is a name and no entry.
  expect(entries("Member")).toEqual(["Any", "amoeba", "atlas", "core", "squadron"]);
  expect(entries("Machine")).toEqual(["Any", "desktop", "laptop", "tablet"]);
  expect(entries("Kind")).toEqual(["Any", ...Object.values(KIND_NAMES)]);
});

test("a menu sets its filter in the address, keeps the others, and Any takes it out", async () => {
  const hub = await openFull();
  await choose("Kind", "Request");
  expect(window.location.hash).toBe("#/activity?kind=request");
  await choose("Member", "squadron");
  expect(window.location.hash).toBe("#/activity?member=member-squadron&kind=request");
  expect(listReads(hub).at(-1)).toEqual({ member: "member-squadron", kind: "request" });
  expect(chosen("Member")).toBe("squadron");
  await choose("Kind", "Any");
  expect(window.location.hash).toBe("#/activity?member=member-squadron");
  expect(listReads(hub).at(-1)).toEqual({ member: "member-squadron" });
});

test("the kind of a message to a session leaves those sent and those ended", async () => {
  await openFull();
  await choose("Kind", KIND_NAMES.message);
  expect(window.location.hash).toBe("#/activity?kind=message");
  const lines = within(everything()).getAllByRole("listitem").map((line) => line.textContent);
  const words = lines.map((line) => /message (?:sent|ended)/.exec(line)?.[0]);
  expect(new Set(words)).toEqual(new Set([EVENTS.message_sent.words, EVENTS.message_ended.words]));
});

test("the address sets the menus, and going back takes the filter out again", async () => {
  await openFull();
  follow("#/activity?program=trading&machine=laptop");
  await settle();
  expect(chosen("Program")).toBe("trading");
  expect(chosen("Machine")).toBe("laptop");
  follow(HREF);
  await settle();
  expect(chosen("Program")).toBe("Any");
  expect(chosen("Machine")).toBe("Any");
});

test("a press on a line's member, program or machine filters by it and keeps the rest", async () => {
  await openFull("#/activity?kind=wake");
  await pressOnLine("laptop");
  expect(window.location.hash).toBe("#/activity?machine=laptop&kind=wake");
  await pressOnLine("atlas");
  expect(window.location.hash).toBe("#/activity?member=member-atlas&machine=laptop&kind=wake");
  await pressOnLine("manta");
  expect(window.location.hash).toBe("#/activity?program=manta&member=member-atlas&machine=laptop&kind=wake");
});

test("a removed member is filtered by its id, though another member has its name", async () => {
  const hub = await openActivity(
    onlyList(listedBody([lineBody({ member: { id: REMOVED, name: "core" } })])),
    HREF,
    LISTS,
  );
  await pressOnLine("core");
  expect(listReads(hub).at(-1)).toEqual({ member: REMOVED });
  expect(chosen("Member")).toBe(`core (${REMOVED})`);
});

test("a filter no menu holds shows as it is, with the hub's words and the way out", async () => {
  await openActivity(
    (document) =>
      document.machine === undefined
        ? fullActivity(document)
        : onlyList(rejectedActivityBody("unknown_machine", "no machine is registered as 'old'"))(document),
    "#/activity?machine=old",
    LISTS,
  );
  expect(chosen("Machine")).toBe("old");
  expect(everything()).toHaveTextContent("no machine is registered as 'old'");
  within(everything()).getByRole("button", { name: "Clear the filters" }).click();
  await settle();
  expect(chosen("Machine")).toBe("Any");
  expect(within(everything()).getAllByRole("listitem").length).toBeGreaterThan(0);
});

test("the menus are read when the part opens and not again", async () => {
  const hub = await openFull();
  await elapse(READ_INTERVAL_MS * 3);
  expect(documentsOf(hub, "list")).toEqual([{ subject: "programs" }, { subject: "machines" }]);
  follow("#/needs-you");
  await settle();
  follow(HREF);
  await settle();
  const menus = documentsOf(hub, "list").filter(({ subject }) => subject !== "mandates");
  expect(menus).toHaveLength(4);
});

test("menus that cannot be read say so beside the list, and are tried again", async () => {
  const hub = await openActivity((document) => fullActivity(document), HREF, { ...LISTS, programs: { kind: "drop" } });
  expect(within(everything()).getByRole("status")).toHaveTextContent(/could not be read: Failed to fetch/);
  expect(screen.queryByText(/Cannot reach the hub/)).toBeNull();
  expect(within(everything()).getAllByRole("listitem").length).toBeGreaterThan(0);
  hub.programs = LISTS.programs;
  await elapse(READ_INTERVAL_MS);
  await settle();
  expect(within(everything()).queryByRole("status")).toBeNull();
  expect(entries("Program")).toContain("manta");
});
