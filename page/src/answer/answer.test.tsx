import { fireEvent, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";

import { CALL_PATH_PREFIX, READ_INTERVAL_MS, REQUEST_TIMEOUT_MS } from "../data/constants";
import { done, refused } from "../testing/fake-hub";
import { elapse, follow, open, resetPage, settle, signedInHub, startClock } from "../testing/open-page";
import { countOf, type PageHub } from "../testing/page-hub";
import {
  answerRecordedBody,
  dismissResultBody,
  endedViewBody,
  entryRunBody,
  needsYouBody,
  questionBody,
  questionEntryBody,
  sessionViewBody,
} from "../testing/samples";

const ANSWER_PATH = CALL_PATH_PREFIX + "answer";
const DISMISS_PATH = CALL_PATH_PREFIX + "dismiss";
const GONE = "This question no longer waits on you.";
const SESSION_HREF = "#/session/session-1";

beforeEach(startClock);
afterEach(resetPage);

const WAITING = done(needsYouBody({ entries: [questionEntryBody()] }));
const NOTHING = done(needsYouBody());

async function openNeedsYou(overrides: Parameters<typeof signedInHub>[0] = {}): Promise<PageHub> {
  const hub = signedInHub({ needsYou: WAITING, ...overrides });
  window.history.replaceState(null, "", "#/needs-you");
  open();
  await settle();
  return hub;
}

function form(runId = "run-1"): HTMLElement {
  return screen.getByRole("group", { name: `Answer ${runId}` });
}

function box(label = "Your answer"): HTMLElement {
  return within(form()).getByLabelText(label);
}

function type(text: string, label?: string): void {
  fireEvent.change(box(label), { target: { value: text } });
}

function button(name: string): HTMLElement {
  return within(form()).getByRole("button", { name });
}

async function press(name: string): Promise<void> {
  fireEvent.click(button(name));
  await settle();
}

async function nextRead(): Promise<void> {
  await elapse(READ_INTERVAL_MS);
  await settle();
}

test("an answer names its run and pause, and its outcome stays after the entry goes until closed", async () => {
  const hub = await openNeedsYou();
  type("The second one.");
  await press("Send answer");
  expect(hub.requests.filter(({ path }) => path === ANSWER_PATH).map(({ body }) => body)).toEqual([
    { document: { run_id: "run-1", paused_at: "review-code", text: "The second one." } },
  ]);
  hub.needsYou = NOTHING;
  await nextRead();
  await nextRead();
  expect(screen.getByText("Nothing needs you.")).toBeVisible();
  expect(form()).toHaveTextContent(
    "Recorded as answer 41. desktop hands it to the run at its next call. It last called 2h ago.",
  );
  expect(form()).toHaveTextContent("amoeba retract 41");
  expect(form()).not.toHaveTextContent(GONE);
  expect(form().querySelector("textarea")).toBeNull();
  await press("Close");
  expect(screen.queryByRole("group")).toBeNull();
  expect(countOf(hub, ANSWER_PATH)).toBe(1);
});

test("an answer for a removed machine says that it cannot be handed over", async () => {
  const resume = { outcome: "not_delivered", detail: "the machine the run was on was removed", resume_log: null };
  await openNeedsYou({ answer: done(answerRecordedBody({ waiting_on_machine: null, resume })) });
  type("Keep it.");
  await press("Send answer");
  expect(form()).toHaveTextContent(
    "Recorded as answer 41, but it cannot be handed over: the machine the run was on was removed.",
  );
  expect(form()).toHaveTextContent("amoeba retract 41");
});

test("no reply in 15 seconds: it may have been recorded, the text is kept, and nothing is sent again", async () => {
  const hub = await openNeedsYou({ answer: { kind: "hang" } });
  type("The second one.");
  await press("Send answer");
  expect(form()).toHaveTextContent("Sending…");
  expect(button("Send answer")).toBeDisabled();
  expect(box()).toHaveAttribute("readonly");
  await elapse(REQUEST_TIMEOUT_MS);
  await settle();
  expect(within(form()).getByRole("alert")).toHaveTextContent("no answer in 15 seconds. It may have been recorded.");
  expect(box()).toHaveValue("The second one.");
  await elapse(REQUEST_TIMEOUT_MS * 2);
  expect(countOf(hub, ANSWER_PATH)).toBe(1);
  // The user may send it again.
  hub.answer = done(answerRecordedBody());
  await press("Send answer");
  expect(form()).toHaveTextContent("Recorded as answer 41");
});

test("a reply that is not what the page expects may have been recorded too", async () => {
  await openNeedsYou({ answer: done({ result: "yes" }) });
  type("The second one.");
  await press("Send answer");
  expect(within(form()).getByRole("alert")).toHaveTextContent("It may have been recorded.");
  expect(box()).toHaveValue("The second one.");
});

test("a write the hub refuses says why and keeps the text", async () => {
  const hub = await openNeedsYou({ answer: refused("not_waiting", "it does not wait on you", 409) });
  type("The second one.");
  await press("Send answer");
  expect(within(form()).getByRole("alert")).toHaveTextContent("nothing was written: it does not wait on you");
  // It was answered elsewhere: the next read has no such entry.
  hub.needsYou = NOTHING;
  await nextRead();
  expect(form()).toHaveTextContent(GONE);
  expect(box()).toHaveValue("The second one.");
});

test("an answer the operation rejects says its problems and keeps the text", async () => {
  await openNeedsYou({ answer: done(answerRecordedBody({ outcome: "rejected", problems: ["text: too long"] })) });
  type("The second one.");
  await press("Send answer");
  expect(within(form()).getByRole("alert")).toHaveTextContent("nothing was written: text: too long");
  expect(box()).toHaveValue("The second one.");
});

test("a sign-in that ends keeps the text, which can be sent once the browser is signed in again", async () => {
  const hub = await openNeedsYou();
  type("The second one.");
  hub.signedIn = false;
  await press("Send answer");
  expect(within(form()).getByRole("alert")).toHaveTextContent("you are signed out. Run amoeba view to sign in");
  await nextRead();
  expect(screen.queryByRole("region", { name: "Needs you" })).toBeNull();
  expect(screen.getByRole("list", { name: "Kept answers" })).toHaveTextContent("Which of the two names?");
  expect(box()).toHaveValue("The second one.");
  // Another window signs in: the cookie is the browser's.
  hub.signedIn = true;
  await press("Send answer");
  expect(form()).toHaveTextContent("Recorded as answer 41");
});

test("signed out with nothing typed shows no form", async () => {
  const hub = await openNeedsYou();
  hub.signedIn = false;
  await nextRead();
  expect(screen.getByRole("alert")).toHaveTextContent("Run amoeba view to sign in.");
  expect(screen.queryByRole("list", { name: "Kept answers" })).toBeNull();
});

test("a new read keeps the text and the focus, whatever is listed before it", async () => {
  const hub = await openNeedsYou();
  type("The sec");
  const typing = box();
  typing.focus();
  const earlier = questionEntryBody({ since: "2026-12-21T09:00:00+00:00", run: entryRunBody({ run_id: "run-0" }) });
  hub.needsYou = done(needsYouBody({ entries: [earlier, questionEntryBody({ text: "Which name, then?" })] }));
  await nextRead();
  expect(form("run-0")).toBeVisible();
  expect(box()).toBe(typing);
  expect(typing).toHaveValue("The sec");
  expect(typing).toHaveFocus();
});

test("an entry that goes while the user types says so, in its place, and keeps the text until closed", async () => {
  const later = questionEntryBody({ since: "2026-12-21T11:50:00+00:00", run: entryRunBody({ run_id: "run-2" }) });
  const hub = await openNeedsYou({ needsYou: done(needsYouBody({ entries: [questionEntryBody(), later] })) });
  type("The sec");
  const typing = box();
  typing.focus();
  hub.needsYou = done(needsYouBody({ entries: [later] }));
  await nextRead();
  expect(form()).toHaveTextContent(GONE);
  expect(box()).toBe(typing);
  expect(typing).toHaveFocus();
  expect(typing).toHaveValue("The sec");
  expect(screen.getAllByRole("group")[0]).toBe(form());
  expect(screen.getByText("run-1")).toBeVisible();
  expect(within(form()).queryByRole("button", { name: "Send answer" })).toBeNull();
  await press("Close");
  expect(screen.queryByRole("group", { name: "Answer run-1" })).toBeNull();
  expect(form("run-2")).toBeVisible();
  expect(countOf(hub, ANSWER_PATH)).toBe(0);
});

test("an entry that goes with nothing typed is gone", async () => {
  const hub = await openNeedsYou();
  hub.needsYou = NOTHING;
  await nextRead();
  expect(screen.queryByRole("group")).toBeNull();
});

test("dismissing takes two presses and a reason", async () => {
  const hub = await openNeedsYou();
  expect(within(form()).queryByLabelText(/^Why it is closed/)).toBeNull();
  await press("Dismiss…");
  expect(countOf(hub, DISMISS_PATH)).toBe(0);
  expect(button("Dismiss the question")).toBeDisabled();
  type("  ", "Why it is closed without an answer");
  expect(button("Dismiss the question")).toBeDisabled();
  type("The slice was dropped.", "Why it is closed without an answer");
  await press("Dismiss the question");
  expect(hub.requests.filter(({ path }) => path === DISMISS_PATH).map(({ body }) => body)).toEqual([
    { document: { run_id: "run-1", paused_at: "review-code", reason: "The slice was dropped." } },
  ]);
  hub.needsYou = NOTHING;
  await nextRead();
  expect(form()).toHaveTextContent("Dismissed. The run stays paused in Squadron.");
  await press("Close");
  expect(screen.queryByRole("group")).toBeNull();
});

test("a dismissal can be taken back before it is sent, and one that is refused keeps its reason", async () => {
  await openNeedsYou({ dismiss: done(dismissResultBody({ outcome: "rejected", problems: ["a resume is in flight"] })) });
  await press("Dismiss…");
  await press("Do not dismiss");
  expect(within(form()).queryByLabelText(/^Why it is closed/)).toBeNull();
  await press("Dismiss…");
  type("Dropped.", "Why it is closed without an answer");
  await press("Dismiss the question");
  expect(within(form()).getByRole("alert")).toHaveTextContent("a resume is in flight");
  expect(box("Why it is closed without an answer")).toHaveValue("Dropped.");
});

test("a blank answer cannot be sent", async () => {
  await openNeedsYou();
  expect(button("Send answer")).toBeDisabled();
  type(" \n");
  expect(button("Send answer")).toBeDisabled();
});

test("a refused resume is answered again, and comes back with its new reason", async () => {
  const refusedEntry = (detail: string) =>
    done(
      needsYouBody({
        entries: [
          questionEntryBody({ kind: "refused_resume", run: entryRunBody({ answer: "One.", resume_detail: detail }) }),
        ],
      }),
    );
  const hub = await openNeedsYou({ needsYou: refusedEntry("the run is locked") });
  type("Two.");
  await press("Send answer");
  hub.needsYou = NOTHING;
  await nextRead();
  await press("Close");
  expect(screen.queryByRole("group")).toBeNull();
  hub.needsYou = refusedEntry("no such step");
  await nextRead();
  expect(screen.getByRole("region", { name: "Needs you" })).toHaveTextContent("refused: no such step");
  expect(box()).toHaveValue("");
});

test("a resume refused again while the last outcome is still open can be answered beside it", async () => {
  const refusedAt = (since: string, detail: string) =>
    done(
      needsYouBody({
        entries: [
          questionEntryBody({ kind: "refused_resume", since, run: entryRunBody({ answer: "One.", resume_detail: detail }) }),
        ],
      }),
    );
  const hub = await openNeedsYou({ needsYou: refusedAt("2026-12-21T11:30:00+00:00", "the run is locked") });
  type("Two.");
  await press("Send answer");
  // The next read may still hold the refusal that was answered.
  await nextRead();
  expect(form()).toHaveTextContent("Recorded as answer 41");
  expect(form().querySelector("textarea")).toBeNull();
  hub.needsYou = refusedAt("2026-12-21T11:59:00+00:00", "no such step");
  await nextRead();
  expect(form()).toHaveTextContent("Recorded as answer 41");
  expect(form()).toHaveTextContent("The run has since refused to resume.");
  expect(button("Dismiss…")).toBeVisible();
  expect(box()).toHaveValue("");
  type("Three.");
  expect(form()).toHaveTextContent("Recorded as answer 41");
  // Closing the old outcome keeps what is typed for the new refusal.
  await press("Close");
  expect(form()).not.toHaveTextContent("Recorded as answer 41");
  expect(box()).toHaveValue("Three.");
  await press("Send answer");
  expect(countOf(hub, ANSWER_PATH)).toBe(2);
  expect(form().querySelector("textarea")).toBeNull();
});

test("a question whose resume is first refused while its outcome is still open can be answered beside it", async () => {
  const hub = await openNeedsYou();
  type("One.");
  await press("Send answer");
  // The next read may still hold the question that was answered.
  await nextRead();
  expect(form().querySelector("textarea")).toBeNull();
  const run = entryRunBody({ answer: "One.", resume_detail: "the run is locked" });
  const refusal = questionEntryBody({ kind: "refused_resume", since: "2026-12-21T11:59:00+00:00", run });
  hub.needsYou = done(needsYouBody({ entries: [refusal] }));
  await nextRead();
  expect(form()).toHaveTextContent("Recorded as answer 41");
  expect(form()).toHaveTextContent("The run has since refused to resume. You can answer it again.");
  expect(box()).toHaveValue("");
});

test("a session or a paused run has no form", async () => {
  await openNeedsYou({
    needsYou: done(
      needsYouBody({
        entries: [
          questionEntryBody({
            kind: "session",
            run: null,
            session: { session_id: "session-1", client: "claude-code", directory: "/tmp" },
          }),
          questionEntryBody({ kind: "paused_run" }),
        ],
      }),
    ),
  });
  expect(screen.queryByRole("group")).toBeNull();
});

test("text and an outcome that arrives late are kept while another part of the page is open", async () => {
  const hub = await openNeedsYou({ answer: { kind: "hang" } });
  type("The second one.");
  await press("Send answer");
  follow("#/");
  await settle();
  expect(screen.queryByRole("group")).toBeNull();
  await elapse(REQUEST_TIMEOUT_MS);
  follow("#/needs-you");
  await settle();
  expect(box()).toHaveValue("The second one.");
  expect(form()).toHaveTextContent("It may have been recorded.");
  expect(countOf(hub, ANSWER_PATH)).toBe(1);
  expect(localStorage).toHaveLength(0);
  expect(sessionStorage).toHaveLength(0);
});

test("a session's page answers its waiting question with the same form, and keeps the outcome", async () => {
  const hub = signedInHub({ session: done(sessionViewBody({ questions: [questionBody()] })) });
  window.history.replaceState(null, "", SESSION_HREF);
  open();
  await settle();
  type("The second one.");
  await press("Send answer");
  expect(hub.requests.find(({ path }) => path === ANSWER_PATH)?.body).toEqual({
    document: { run_id: "run-1", paused_at: "review-code", text: "The second one." },
  });
  const answered = questionBody({ state: "answered", answered_by: "pm", answer: "The second one." });
  hub.session = done(sessionViewBody({ questions: [answered] }));
  await nextRead();
  expect(form()).toHaveTextContent("Recorded as answer 41");
  await press("Close");
  expect(screen.queryByRole("group")).toBeNull();
  expect(screen.getByRole("region", { name: "Questions" })).toHaveTextContent("You answered: The second one.");
});

test("a question answered elsewhere while its session's page is open keeps the text", async () => {
  const hub = signedInHub({ session: done(sessionViewBody({ questions: [questionBody()] })) });
  window.history.replaceState(null, "", SESSION_HREF);
  open();
  await settle();
  type("The sec");
  const typing = box();
  hub.session = done(sessionViewBody({ questions: [questionBody({ state: "closed" })] }));
  await nextRead();
  expect(form()).toHaveTextContent(GONE);
  expect(box()).toBe(typing);
  // The session ends: its page has no checkout, and says where the text is.
  hub.session = done(endedViewBody());
  await nextRead();
  expect(screen.queryByRole("group")).toBeNull();
  const kept = screen.getByText(/^An answer you have not sent or closed is kept on/);
  follow(within(kept).getByRole("link", { name: "Needs you" }).getAttribute("href") ?? "");
  await settle();
  expect(box()).toHaveValue("The sec");
});

test("the hub's words for a write are shown as text", async () => {
  const markup = "<img src=x onerror=alert(1)>";
  await openNeedsYou({ answer: refused("not_waiting", markup, 409) });
  type(markup);
  await press("Send answer");
  expect(within(form()).getByRole("alert")).toHaveTextContent(markup);
  expect(document.querySelector("img")).toBeNull();
});
