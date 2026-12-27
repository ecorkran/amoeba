import { screen } from "@testing-library/react";

import { open, settle, signedInHub } from "./open-page";
import { documentsOf, type PageHub } from "./page-hub";

export const HREF = "#/activity";

/** Open the page at the activity, or at `href`. */
export async function openActivity(
  activity: PageHub["activity"],
  href = HREF,
  overrides: Partial<Omit<PageHub, "requests" | "activity">> = {},
): Promise<PageHub> {
  const hub = signedInHub({ ...overrides, activity });
  window.history.replaceState(null, "", href);
  open();
  await settle();
  return hub;
}

/** The part with the whole list. */
export function everything(): HTMLElement {
  return screen.getByRole("region", { name: "Everything" });
}

/** The reads of the whole list, the unread part's left out. */
export function listReads(hub: PageHub): Record<string, unknown>[] {
  return documentsOf(hub, "activity").filter(({ unread }) => unread === undefined);
}
