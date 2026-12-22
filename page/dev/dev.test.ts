import { execFileSync } from "node:child_process";
import { join } from "node:path";

import { expect, test } from "vitest";

import { fixtureNameOf } from "./fixture-server.ts";
import { viewProxy, VIEW_URL_VARIABLE } from "./view-proxy.ts";

const PAGE_ROOT = join(import.meta.dirname, "..");
const VITE = join(PAGE_ROOT, "node_modules", ".bin", "vite");

test("pnpm dev with no AMOEBA_VIEW_URL stops, naming it", () => {
  const environment = { ...process.env, [VIEW_URL_VARIABLE]: "" };
  let failure: { status: number | null; stderr: Buffer } | undefined;
  try {
    execFileSync(VITE, [], { cwd: PAGE_ROOT, env: environment, stdio: "pipe", timeout: 30_000 });
  } catch (error) {
    // The command is expected to fail; what it said is checked below.
    failure = error as { status: number | null; stderr: Buffer }; // child_process errors carry both
  }
  expect(failure?.status).not.toBe(0);
  expect(failure?.status).not.toBeNull();
  expect(failure?.stderr.toString()).toContain(VIEW_URL_VARIABLE);
});

test("the proxy sends the sign-in and the reads to the address, with its origin", () => {
  const routes = viewProxy({ [VIEW_URL_VARIABLE]: "https://hub.example:8443/some/path" });
  expect(Object.keys(routes)).toEqual(["/view/sign-in", "/view/call/"]);
  expect(routes["/view/sign-in"]).toMatchObject({
    target: "https://hub.example:8443",
    changeOrigin: true,
  });
});

test("the fixture comes from the page's address, and is full by default", () => {
  expect(fixtureNameOf("http://localhost:5173/view/?fixture=empty")).toBe("empty");
  expect(fixtureNameOf("http://localhost:5173/view/")).toBe("full");
  expect(fixtureNameOf(undefined)).toBe("full");
});
