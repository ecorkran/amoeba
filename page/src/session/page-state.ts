import { RefusalCode } from "../data/constants";
import type { ReadError, ReadFailure, ReadResult } from "../data/reads";
import type { MachinesView, SessionsView } from "../data/schemas";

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

/** The latest of one read: data, and the error of a read after it. */
export interface ReadState<T> {
  result: ReadResult<T> | undefined;
  error: ReadError | null;
}

export type PageState =
  | { kind: "signing_in" }
  | { kind: "needs_sign_in"; reason: StopReason }
  | {
      kind: "live";
      machines: ReadResult<MachinesView> | undefined;
      sessions: ReadResult<SessionsView> | undefined;
      trouble: Trouble | null;
    };

export function isSignedOut(failure: ReadFailure | undefined): boolean {
  return failure?.kind === "refused" && failure.code === RefusalCode.SignedOut;
}

function troubleOf(
  failure: ReadFailure,
  lastGoodAt: number | null,
): Trouble {
  if (failure.kind === "refused") return { kind: "hub_error", message: failure.message };
  return { kind: "unreachable", lastGoodAt };
}

/** When the newest good read of either list arrived, in the browser's `Date.now()` terms. */
function lastGoodOf(...results: (ReadResult<unknown> | undefined)[]): number | null {
  const times = results.flatMap((result) => (result === undefined ? [] : [result.receivedAt]));
  return times.length === 0 ? null : Math.max(...times);
}

/** What the page shows, from where the sign-in is and what the two reads last gave. */
export function pageStateOf(
  phase: Phase,
  machines: ReadState<MachinesView>,
  sessions: ReadState<SessionsView>,
): PageState {
  if (phase.kind === "stopped") return { kind: "needs_sign_in", reason: phase.reason };
  if (phase.kind === "posting") return { kind: "signing_in" };
  const failure = machines.error?.failure ?? sessions.error?.failure;
  if (failure === undefined && machines.result === undefined && sessions.result === undefined) {
    return { kind: "signing_in" };
  }
  const lastGoodAt = lastGoodOf(machines.result, sessions.result);
  return {
    kind: "live",
    machines: machines.result,
    sessions: sessions.result,
    trouble: failure === undefined ? null : troubleOf(failure, lastGoodAt),
  };
}
