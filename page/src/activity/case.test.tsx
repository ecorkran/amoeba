import { screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { hrefOf } from "../address/addresses";
import { caseSchema } from "../data/case-schemas";
import { BasisKind, CaseReason, CaseState } from "../data/constants";
import { fullActivity, lineBody, listedBody, onlyList } from "../testing/activity";
import { fullList } from "../testing/full-lists";
import { done } from "../testing/fake-hub";
import { everything, openActivity } from "../testing/open-activity";
import { follow, resetPage, settle, startClock } from "../testing/open-page";
import type { PageHub } from "../testing/page-hub";
import { closingLabel, REASON_WORDS, reasonWords, STATE_WORDS } from "./case-words";

const LISTS = { programs: fullList("programs"), machines: fullList("machines") };

beforeEach(startClock);
afterEach(resetPage);

function hrefTo(record: string): string {
  return hrefOf({ kind: "activity_record", record });
}

function openCase(number: number): Promise<PageHub> {
  return openActivity((document) => fullActivity(document), hrefTo(`case:${number.toString()}`), LISTS);
}

/** What the fact with this label says; null when the record has none. */
function fact(label: string): string | null {
  return screen.queryByText(label, { selector: "dt" })?.nextElementSibling?.textContent ?? null;
}

/** The text under a label, with whose words it is. */
function text(label: string): HTMLElement {
  const block = screen.getByText(label, { selector: "span" }).closest("div");
  if (block === null) throw new Error(`${label} is not over a text`);
  return block;
}

/** The line of the list that links to this case and says this. */
function line(number: number, words: string): HTMLElement {
  const links = within(everything()).getAllByRole("link", { name: new RegExp(` ${words}$`) });
  const item = links.find((link) => link.getAttribute("href") === hrefTo(`case:${number.toString()}`))?.closest("li");
  if (item === null || item === undefined) throw new Error(`no line says "${words}" of case ${number.toString()}`);
  return item;
}

test("each case of the list says what became of it in words, and whose each text is", async () => {
  await openActivity((document) => fullActivity(document), "#/activity?kind=case", LISTS);
  const decided = line(13, "Amoeba decided");
  expect(decided).toHaveTextContent("on desktop");
  expect(decided).toHaveTextContent(/settled/);
  expect(decided).toHaveTextContent("agent: Want me to run the review?");
  expect(decided).toHaveTextContent("Amoeba: Yes. Run the review, fix the real findings and commit.");
  expect(line(14, "case opened")).toHaveTextContent("being judged");
  expect(line(17, "case opened")).toHaveTextContent("for you (not judged: the check of the decision failed)");
  expect(line(16, "case opened")).toHaveTextContent("for you (the check could not tell what the decision orders)");
  expect(line(15, "case opened")).toHaveTextContent("for you (it orders something that no words of yours allow)");
  expect(line(15, "case opened")).toHaveTextContent("Amoeba: Release 0.9.1.");
  expect(line(12, "case opened")).toHaveTextContent("for you (Amoeba left it to you)");
  expect(line(11, "case opened")).toHaveTextContent("for you (the agent did not act on the decision)");
  expect(line(10, "case opened")).toHaveTextContent("for you (not judged: no judgement came back)");
  expect(line(9, "case opened")).toHaveTextContent("closed (not judged: the model call failed)");
  expect(line(9, "case closed")).toHaveTextContent("closed (you wrote in that session)");
  expect(line(9, "case closed")).toHaveTextContent("PM: yes, start on it");
  expect(line(2, "case closed")).toHaveTextContent("closed (it waited too long)");
  // A line has no door, so it does not say that these are the PM's words.
  expect(line(1, "case closed")).toHaveTextContent("answer: Keep them for one more release.");
  expect(line(4, "case closed")).toHaveTextContent("reason: It no longer matters.");
});

test("every state and reason has words, and seven reasons say that nothing judged it", () => {
  expect(Object.keys(STATE_WORDS)).toEqual(Object.values(CaseState));
  expect(Object.keys(REASON_WORDS)).toEqual(Object.values(CaseReason));
  expect(Object.values(CaseReason).filter((reason) => reasonWords(reason).startsWith("not judged: "))).toHaveLength(7);
});

test("a decided case is shown whole, with what it rests on by number and the message folded", async () => {
  await openCase(13);
  expect(screen.getByRole("region", { name: "Case" })).toHaveTextContent("case:13");
  expect(fact("State")).toBe("settled");
  expect(fact("Why")).toBeNull();
  expect(fact("Model")).toBe("sonnet");
  expect(fact("Cost")).toBe("$0.021");
  expect(fact("Took")).toBe("8.4 s");
  expect(text("Asked")).toHaveTextContent("(agent)Want me to run the review?");
  expect(text("Decided")).toHaveTextContent("(Amoeba)Yes. Run the review");
  const items = within(screen.getByRole("list", { name: "What it rests on" })).getAllByRole("listitem");
  const [standing, said, lookUp, rule] = items;
  if (standing === undefined || said === undefined || lookUp === undefined || rule === undefined) {
    throw new Error("it rests on four things");
  }
  expect(within(standing).getByRole("link", { name: "standing answer 8" })).toHaveAttribute("href", hrefTo("standing:8"));
  expect(standing).toHaveTextContent("(PM)Prefer the smaller change");
  expect(within(said).getByRole("link", { name: "the PM's words number 391" })).toHaveAttribute("href", hrefTo("said:391"));
  expect(said).toHaveTextContent("(agent)The slice is done. Shall I commit it?");
  expect(said).toHaveTextContent("(PM)always review before you commit, <b>as text</b>");
  expect(lookUp).toHaveTextContent("Rests onlook-up 1");
  expect(lookUp).toHaveTextContent("(Amoeba)read_file project-documents/user/reviews/<b>384-review.md</b>: no such file");
  expect(within(lookUp).queryByRole("link")).toBeNull();
  expect(rule).toHaveTextContent("Rests onthe rules file project-documents/CLAUDE.md");
  expect(rule).toHaveTextContent("What it saysCommit after each review, <b>never before</b>.");
  expect(rule).not.toHaveTextContent("PM");
  expect(within(rule).queryByRole("link")).toBeNull();
  expect(document.querySelector("b")).toBeNull();
  const message = screen.getByText("The agent's message", { selector: "summary" }).closest("details");
  expect(message).not.toHaveAttribute("open");
  expect(message).toHaveTextContent("The work is done and the checks pass.");
});

test("a question left to the PM is shown with what it needs of them, as text", async () => {
  await openCase(1);
  expect(fact("Needs of you")).toBe("a yes to a release that is ready");
  expect(text("The question")).toHaveTextContent("(Amoeba)Release the report with <b>last year</b>'s columns?");
  expect(text("Amoeba would")).toHaveTextContent("(Amoeba)Release it, and drop the columns in the next one.");
  expect(document.querySelector("b")).toBeNull();
});

test("a case with no question of the judge's shows none", async () => {
  await openCase(13);
  expect(fact("Needs of you")).toBeNull();
  expect(screen.queryByText("The question")).toBeNull();
  expect(screen.queryByText("Amoeba would")).toBeNull();
});

test("a case that rests on no record says that the judgment is Amoeba's", async () => {
  await openCase(3);
  const list = screen.getByRole("list", { name: "What it rests on" });
  expect(list).toHaveTextContent("Rests onno record");
  expect(list).toHaveTextContent("What decided it (Amoeba)Amoeba's own engineering judgment");
  expect(list).not.toHaveTextContent("PM");
  expect(within(list).queryByRole("link")).toBeNull();
});

test.each([
  ["said", null, null],
  ["look_up", 1, "CLAUDE.md"],
  ["rule", null, null],
  ["judgment", 1, null],
])("a basis of the kind %s is refused with number %s and path %s", (kind, number, path) => {
  const basis = { kind, number, path, given_at: "2026-12-29T12:00:00+00:00", text: "Go on.", question: null };
  const [issue] = caseSchema.shape.based_on.safeParse([basis]).error?.issues ?? [];
  expect(["number", "path"]).toContain(issue?.path.at(-1));
});

test("a rules file that only the judge named is shown by its path alone", async () => {
  await openActivity(() => {
    const route = fullActivity({ record: "case:13" });
    if (route.kind !== "reply") return route;
    const { result } = route.body as { result: { record: { case: { based_on: { kind: string }[] } } } };
    const basis = result.record.case.based_on
      .filter((item) => item.kind === BasisKind.Rule)
      .map((item) => ({ ...item, text: "" }));
    return done({ ...result, record: { ...result.record, case: { ...result.record.case, based_on: basis } } });
  }, hrefTo("case:13"));
  const list = screen.getByRole("list", { name: "What it rests on" });
  expect(list).toHaveTextContent("the rules file project-documents/CLAUDE.md");
  expect(list).not.toHaveTextContent("What it says");
});

test("a case left to the PM says why, and a declined one has the decision and the agent's reply", async () => {
  await openCase(12);
  expect(fact("State")).toBe("for you");
  expect(fact("Why")).toBe("Amoeba left it to you");
  expect(text("Why it was left")).toHaveTextContent("(Amoeba)Only the PM can allow");
  expect(text("Message")).toHaveTextContent("(the record holds only this much)");
  follow(hrefTo("case:11"));
  await settle();
  expect(text("Decided")).toHaveTextContent("(Amoeba)Keep the old name.");
  expect(text("Why it was declined")).toHaveTextContent("(agent)That name is taken");
});

test.each([
  [15, "it orders something that no words of yours allow", "Release 0.9.1.", "Why it was withheld", "said 1 already carried a release, in case 1"],
  [16, "the check could not tell what the decision orders", "Take the second.", "Why it was withheld", "does not say what the second one is"],
  [17, "not judged: the check of the decision failed", "Yes. Rename it", "What failed", "the check gave no reply within 20 seconds"],
])("case %i, whose decision was not given, says why and what Amoeba recommends", async (number, why, decision, label, detail) => {
  await openCase(number);
  expect(fact("State")).toBe("for you");
  expect(fact("Why")).toBe(why);
  expect(text("Amoeba recommends")).toHaveTextContent(`(Amoeba)${decision}`);
  expect(text(label)).toHaveTextContent("(Amoeba)");
  expect(text(label)).toHaveTextContent(detail);
  expect(screen.queryByText("orders", { exact: false, selector: "dt, span" })).toBeNull();
});

test("a closed case has the words that closed it, or that it waited too long", async () => {
  await openCase(9);
  expect(fact("Why")).toBe("not judged: the model call failed");
  expect(text("What failed")).toHaveTextContent("(Amoeba)the model gave no reply within 90 seconds");
  expect(fact("Closed because")).toBe("you wrote in that session");
  expect(screen.getByRole("link", { name: "said:404" })).toHaveAttribute("href", hrefTo("said:404"));
  expect(text("What closed it")).toHaveTextContent("(PM)yes, start on it");
  follow(hrefTo("case:2"));
  await settle();
  expect(fact("Closed because")).toBe("it waited too long");
  expect(fact("By the words")).toBeNull();
});

test("what closed a case is the PM's words only with a record, and else says its door", async () => {
  await openCase(1);
  expect(fact("Closed because")).toBe("it was answered");
  expect(fact("Through")).toBe("cli");
  expect(text("answered from a terminal")).toHaveTextContent(/^answered from a terminalKeep them for one more release\.$/);
  expect(screen.queryByText("What closed it")).toBeNull();
  follow(hrefTo("case:4"));
  await settle();
  expect(fact("Through")).toBe("page");
  expect(text("The reason given")).toHaveTextContent("It no longer matters.");
});

test.each([
  [{ reason: "answered", said: 71, via: "page" }, "What closed it"],
  [{ reason: "answered", said: null, via: "mcp" }, "answered over MCP"],
  [{ reason: "dismissed", said: null, via: "mcp" }, "The reason given"],
] as const)("the words of a case closed by %o are labelled %s", (closed, label) => {
  expect(closingLabel(closed)).toBe(label);
});

test("a case in no member's checkout has its directory and machine", async () => {
  await openCase(8);
  expect(fact("Member")).toBeNull();
  expect(fact("Programs")).toBeNull();
  expect(fact("Machine")).toBe("laptop");
  expect(fact("Directory")).toBe("/home/manta/scratch");
});

test("markup in a case is text, in its line and its record", async () => {
  const markup = "<img src=x onerror=alert(1)> **bold**";
  await openActivity(
    onlyList(
      listedBody([lineBody({ event: "case_opened", kind: "case", id: "1", about: markup, text: markup, state: "settled" })]),
    ),
  );
  expect(within(everything()).getAllByText(markup, { exact: false }).length).toBeGreaterThanOrEqual(2);
  expect(document.querySelector("img")).toBeNull();
  resetPage();
  startClock();
  await openActivity(() => {
    const route = fullActivity({ record: "case:13" });
    if (route.kind !== "reply") return route;
    const { result } = route.body as { result: { record: { case: object } } }; // the fixture's own reply
    const shown = { ...result.record.case, asked: markup, decision: markup, message: markup, detail: markup };
    return done({ ...result, record: { ...result.record, case: shown } });
  }, hrefTo("case:13"));
  expect(screen.getAllByText(markup, { exact: false }).length).toBeGreaterThanOrEqual(4);
  expect(document.querySelector("img")).toBeNull();
});
