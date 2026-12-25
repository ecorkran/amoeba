import { QueryClientProvider } from "@tanstack/react-query";
import { act, render } from "@testing-library/react";
import { vi } from "vitest";

import { App } from "../App";
import { createQueryClient } from "../data/use-reads";
import { HUB_TIME } from "./fake-hub";
import { stubPageHub, type PageHub } from "./page-hub";

/** For `beforeEach`: the clock moves with real time, so waits work, and a test can jump it. */
export function startClock(): void {
  vi.useFakeTimers({ shouldAdvanceTime: true });
  vi.setSystemTime(HUB_TIME);
}

/** For `afterEach`: the real clock and `fetch` again, and the address the page starts at. */
export function resetPage(): void {
  vi.useRealTimers();
  vi.unstubAllGlobals();
  window.history.replaceState(null, "", "/");
}

/** Render the whole page, as opened from a link with this code. */
export function open(code: string | null = null): void {
  render(
    <QueryClientProvider client={createQueryClient()}>
      <App code={code} address="hub.example:8443" />
    </QueryClientProvider>,
  );
}

export async function elapse(milliseconds: number): Promise<void> {
  await act(() => vi.advanceTimersByTimeAsync(milliseconds));
}

/** Let the reads and the state changes they cause finish. */
export async function settle(): Promise<void> {
  await elapse(50);
}

/** Follow a link of the page, as the browser does. */
export function follow(href: string): void {
  act(() => {
    window.history.pushState(null, "", href);
    window.dispatchEvent(new HashChangeEvent("hashchange"));
  });
}

export function signedInHub(overrides: Partial<Omit<PageHub, "requests">> = {}): PageHub {
  return stubPageHub({ signedIn: true, ...overrides });
}
