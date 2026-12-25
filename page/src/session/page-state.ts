import { RefusalCode } from "../data/constants";
import type { ReadError, ReadFailure, ReadResult } from "../data/reads";
import type { MachinesView, SessionsView } from "../data/schemas";
import type { SessionView } from "../data/session-schemas";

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
      /** The open session's; undefined while the board is on screen. */
      session: ReadResult<SessionView> | undefined;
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

/** The latest of every read the page makes. */
export interface ReadStates {
  machines: ReadState<MachinesView>;
  sessions: ReadState<SessionsView>;
  session: ReadState<SessionView>;
}

/** The reads that are on screen: the open session's, or the board's two. */
export function readsOnScreen<T>(
  reads: { machines: T; sessions: T; session: T },
  sessionIsOpen: boolean,
): readonly T[] {
  return sessionIsOpen ? [reads.session] : [reads.machines, reads.sessions];
}

/** When the newest good one of these reads arrived, in the browser's `Date.now()` terms. */
export function lastReadAtOf(reads: readonly ReadState<unknown>[]): number | null {
  const times = reads.flatMap(({ result }) => (result === undefined ? [] : [result.receivedAt]));
  return times.length === 0 ? null : Math.max(...times);
}

/** What the page shows, from where the sign-in is and what the reads last gave. */
export function pageStateOf(phase: Phase, reads: ReadStates, sessionIsOpen: boolean): PageState {
  if (phase.kind === "stopped") return { kind: "needs_sign_in", reason: phase.reason };
  if (phase.kind === "posting") return { kind: "signing_in" };
  const onScreen = readsOnScreen<ReadState<unknown>>(reads, sessionIsOpen);
  const failure = onScreen.find(({ error }) => error !== null)?.error?.failure;
  const neverRead = lastReadAtOf(Object.values(reads)) === null;
  if (failure === undefined && neverRead) return { kind: "signing_in" };
  return {
    kind: "live",
    machines: reads.machines.result,
    sessions: reads.sessions.result,
    session: reads.session.result,
    trouble: failure === undefined ? null : troubleOf(failure, lastReadAtOf(onScreen)),
  };
}
