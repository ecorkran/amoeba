import type { Address } from "../address/addresses";
import type { PageRead } from "../data/page-read";
import type { ReadFailure, ReadState } from "../data/reads";
import type { Reads } from "../data/use-reads";

/** Why the page has stopped reading and asks for a sign-in. */
export type StopReason =
  | { kind: "signed_out" }
  | { kind: "code_refused" }
  | { kind: "sign_in_hub_error"; message: string }
  | { kind: "sign_in_no_answer" };

/** Where the sign-in and the reads are. */
export type Phase =
  | { kind: "reading" }
  | { kind: "posting" }
  | { kind: "stopped"; reason: StopReason };

/** What is wrong with the connection to the hub, while data may still be shown. */
export type Trouble =
  | { kind: "unreachable"; lastGoodAt: number | null }
  | { kind: "hub_error"; message: string };

export type PageState =
  | { kind: "signing_in" }
  | { kind: "needs_sign_in"; reason: StopReason }
  | { kind: "live"; reads: Reads; trouble: Trouble | null };

function troubleOf(
  failure: ReadFailure,
  lastGoodAt: number | null,
): Trouble {
  if (failure.kind === "refused") return { kind: "hub_error", message: failure.message };
  return { kind: "unreachable", lastGoodAt };
}

/** The reads that are on screen, for each thing the page shows. */
export function readsOnScreen(reads: Reads, shown: Address["kind"]): readonly PageRead<unknown>[] {
  switch (shown) {
    case "board":
      return [reads.machines, reads.sessions];
    case "session":
      return [reads.session];
    case "needs_you":
      return [reads.needsYou, reads.mandates];
    case "activity":
      return [reads.activity, reads.unread];
    case "activity_record":
      return [reads.record];
    case "known":
      return [reads.allPrograms, reads.members, reads.standing, reads.machines, reads.rules];
  }
}

/** When the newest good one of these reads arrived, in the browser's `Date.now()` terms. */
export function lastReadAtOf(reads: readonly ReadState<unknown>[]): number | null {
  const times = reads.flatMap(({ result }) => (result === undefined ? [] : [result.receivedAt]));
  return times.length === 0 ? null : Math.max(...times);
}

/** What the page shows, from where the sign-in is and what the reads last gave. */
export function pageStateOf(phase: Phase, reads: Reads, shown: Address["kind"]): PageState {
  if (phase.kind === "stopped") return { kind: "needs_sign_in", reason: phase.reason };
  if (phase.kind === "posting") return { kind: "signing_in" };
  const onScreen = readsOnScreen(reads, shown);
  const failure = onScreen.find(({ error }) => error !== null)?.error?.failure;
  const neverRead = lastReadAtOf(Object.values(reads)) === null;
  if (failure === undefined && neverRead) return { kind: "signing_in" };
  return { kind: "live", reads, trouble: failure === undefined ? null : troubleOf(failure, lastReadAtOf(onScreen)) };
}
