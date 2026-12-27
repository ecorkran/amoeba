import { act, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";

import { CALL_PATH_PREFIX, REQUEST_TIMEOUT_MS } from "../data/constants";
import { userMessageSchema } from "../data/message-schemas";
import { done, HUB_TIME, stubHub, type RecordedRequest, type Route } from "../testing/fake-hub";
import { cancelledBody, messageBody, messageRejectedBody } from "../testing/samples";
import { MessageRow } from "./MessageRow";
import { UNDELIVERED_WORDS } from "./words";

const CANCEL_PATH = CALL_PATH_PREFIX + "cancel_message";

beforeEach(() => {
  vi.useFakeTimers();
});
afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

function row(overrides: Record<string, unknown> = {}): React.JSX.Element {
  return (
    <ul>
      <MessageRow message={userMessageSchema.parse(messageBody(overrides))} hubNow={HUB_TIME} />
    </ul>
  );
}

function cancelButton(): HTMLElement | null {
  return screen.queryByRole("button", { name: "Cancel message 413" });
}

async function elapse(milliseconds: number): Promise<void> {
  await act(() => vi.advanceTimersByTimeAsync(milliseconds));
}

async function pressCancel(route: Route): Promise<RecordedRequest[]> {
  const requests = stubHub({ [CANCEL_PATH]: route });
  fireEvent.click(screen.getByRole("button", { name: "Cancel message 413" }));
  await elapse(0);
  return requests;
}

test.each([
  ["open", {}],
  ["answered", { reply: "Done." }],
  ["cancelled", { reason: "sent again as user:420" }],
  ["expired", {}],
  ["undelivered", {}],
])("a message that is %s says so, and only an open one has Cancel", (state, more) => {
  const { container } = render(row({ state, state_changed_at: "2026-12-21T11:59:00+00:00", ...more }));
  expect(container).toHaveTextContent(new RegExp(`said 413 · \\d\\d:\\d\\d · ${state}`));
  // Since when the state holds; an open one holds since it was sent.
  expect(container.querySelectorAll("time")).toHaveLength(state === "open" ? 1 : 2);
  expect(cancelButton() !== null).toBe(state === "open");
  expect(screen.queryByText(UNDELIVERED_WORDS) !== null).toBe(state === "undelivered");
});

test("a cancelled message says why", () => {
  render(row({ state: "cancelled", reason: "sent again as user:420" }));
  expect(screen.getByText(/said 413/)).toHaveTextContent("sent again as user:420");
});

test("the line it answers, the words and the answer each say whose they are", () => {
  render(row({ state: "answered", question: "Merge now?", reply: "Held." }));
  expect(screen.getByText("Merge now?").parentElement).toHaveTextContent("amoeba asked:");
  expect(screen.getByText("Hold it until Friday.").parentElement).toHaveTextContent("You wrote:");
  expect(screen.getByText("Held.").parentElement).toHaveTextContent("amoeba answered:");
});

test("markup in the text, the question and the answer is shown as text", () => {
  const markup = (name: string): string => `<img src=x alt="${name}" onerror=alert(1)>`;
  render(row({ state: "answered", text: markup("text"), question: markup("question"), reply: markup("answer") }));
  for (const name of ["text", "question", "answer"]) expect(screen.getByText(markup(name))).toBeVisible();
  expect(document.querySelector("img")).toBeNull();
});

test("Cancel names the message, and it shows as cancelled before the next read has it", async () => {
  const { container, rerender } = render(row());
  const requests = await pressCancel(done(cancelledBody()));
  expect(requests.map(({ body }) => body)).toEqual([{ document: { id: "user:413" } }]);
  expect(container).toHaveTextContent(/· cancelled/);
  expect(cancelButton()).toBeNull();
  // A read from before the cancel does not bring it back.
  rerender(row());
  expect(container).toHaveTextContent(/· cancelled/);
});

test("a Cancel that comes too late says why, and the next read's answer shows", async () => {
  const { rerender } = render(row());
  await pressCancel(done(messageRejectedBody("not_applicable", "user:413 is already answered")));
  expect(screen.getByRole("alert")).toHaveTextContent("nothing was written: user:413 is already answered");
  expect(cancelButton()).toBeEnabled();
  rerender(row({ state: "answered", reply: "Done." }));
  expect(screen.queryByRole("alert")).toBeNull();
  expect(screen.getByText("Done.")).toBeVisible();
});

test("a Cancel with no reply says that it may be cancelled, and is not sent again by itself", async () => {
  render(row());
  const requests = await pressCancel({ kind: "hang" });
  expect(cancelButton()).toBeDisabled();
  await elapse(REQUEST_TIMEOUT_MS);
  expect(screen.getByRole("alert")).toHaveTextContent("no answer in 15 seconds. It may have been cancelled");
  expect(cancelButton()).toBeEnabled();
  await elapse(REQUEST_TIMEOUT_MS * 10);
  expect(requests).toHaveLength(1);
});
