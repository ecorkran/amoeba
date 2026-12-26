import { act, renderHook } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";

import { hrefOf, parseAddress, type Address } from "./addresses";
import { useAddress, useLastBoard } from "./use-address";

const BY_PROGRAM: Address = { kind: "board", layout: "program" };
const BY_STATE: Address = { kind: "board", layout: "state" };
const NEEDS_YOU: Address = { kind: "needs_you" };
const SESSION: Address = { kind: "session", sessionId: "a1".repeat(16) };

afterEach(() => {
  window.history.replaceState(null, "", "/");
});

/** Follow a link as the browser does: the address changes, then `hashchange` is sent. */
function follow(href: string): void {
  act(() => {
    window.history.pushState(null, "", href);
    window.dispatchEvent(new HashChangeEvent("hashchange"));
  });
}

test.each([
  ["", BY_PROGRAM],
  ["#", BY_PROGRAM],
  ["#/", BY_PROGRAM],
  ["#/states", BY_STATE],
  ["#/states/", BY_STATE],
  [`#/session/${"a1".repeat(16)}`, SESSION],
  ["#/needs-you", NEEDS_YOU],
  ["#/needs-you/", NEEDS_YOU],
  ["#/session/a1a1a1a1", { kind: "session", sessionId: "a1a1a1a1" }],
])("the address %j shows what it names", (hash, shown) => {
  expect(parseAddress(hash)).toEqual(shown);
});

test.each(["#/nowhere", "#/needs-you/x", "#/session/", "#/session/a/b", "#/session/<b>", "#/session/%", "#states", "#other=1"])(
  "the unknown address %j shows the board",
  (hash) => {
    expect(parseAddress(hash)).toEqual(BY_PROGRAM);
  },
);

test.each([BY_PROGRAM, BY_STATE, SESSION, NEEDS_YOU])("the link to %j leads back to it", (address) => {
  expect(parseAddress(hrefOf(address))).toEqual(address);
});

test("the page follows its address, and stores nothing", () => {
  const { result } = renderHook(() => useAddress());
  expect(result.current).toEqual(BY_PROGRAM);
  follow(hrefOf(SESSION));
  expect(result.current).toEqual(SESSION);
  follow(hrefOf(BY_STATE));
  expect(result.current).toEqual(BY_STATE);
  expect(localStorage).toHaveLength(0);
});

test("the link back is to the board that was last shown", () => {
  const { result } = renderHook(() => useLastBoard(useAddress()));
  follow(hrefOf(SESSION));
  expect(result.current).toEqual(BY_PROGRAM);
  follow(hrefOf(BY_STATE));
  follow(hrefOf(SESSION));
  expect(result.current).toEqual(BY_STATE);
});
