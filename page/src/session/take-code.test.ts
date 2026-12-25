import { afterEach, expect, test } from "vitest";

import { takeCodeFromFragment } from "./take-code";

afterEach(() => {
  window.history.replaceState(null, "", "/");
});

test("the code is read from the fragment and taken out of the address", () => {
  window.history.replaceState(null, "", "/view/?a=1#code=abc_DEF-123");
  expect(takeCodeFromFragment(window)).toBe("abc_DEF-123");
  expect(window.location.hash).toBe("#/");
  expect(window.location.pathname + window.location.search).toBe("/view/?a=1");
});

test("another fragment key stays", () => {
  window.history.replaceState(null, "", "/view/#fixture=full&code=abc");
  expect(takeCodeFromFragment(window)).toBe("abc");
  expect(window.location.hash).toBe("#fixture=full");
});

test("no code gives null and leaves the address alone", () => {
  window.history.replaceState(null, "", "/view/#other=1");
  expect(takeCodeFromFragment(window)).toBeNull();
  expect(window.location.hash).toBe("#other=1");
});

test.each(["#/", "#/states", "#/session/a1a1a1a1"])("the address %j holds no code and stays", (hash) => {
  window.history.replaceState(null, "", `/view/${hash}`);
  expect(takeCodeFromFragment(window)).toBeNull();
  expect(window.location.hash).toBe(hash);
});

test("an empty code is no code, and is still taken out", () => {
  window.history.replaceState(null, "", "/view/#code=");
  expect(takeCodeFromFragment(window)).toBeNull();
  expect(window.location.hash).toBe("#/");
});
