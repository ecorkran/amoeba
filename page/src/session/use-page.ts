import { useEffect, useRef, useState } from "react";

import type { Address } from "../address/addresses";
import { RefusalCode } from "../data/constants";
import { postSignIn, type SignInOutcome } from "../data/sign-in";
import { useReads, type Read } from "../data/use-reads";
import {
  isSignedOut,
  lastReadAtOf,
  pageStateOf,
  readsOnScreen,
  type PageState,
  type Phase,
  type ReadState,
  type StopReason,
} from "./page-state";

/** What a failed sign-in stops the page with. */
function stopReasonOf(outcome: Exclude<SignInOutcome, { kind: "signed_in" }>): StopReason {
  if (outcome.kind === "no_answer") return { kind: "sign_in_no_answer" };
  if (outcome.code === RefusalCode.SignInRefused) return { kind: "code_refused" };
  return { kind: "sign_in_hub_error", message: outcome.message };
}

/**
 * The page's life: read first; post the code only when a read is refused as `signed_out`,
 * and only once, so a link that fails never signs out a browser that is signed in. A read
 * refused as `signed_out` with no code, or after the code was used, stops the reads.
 * Only what `shown`, the page's address, puts on screen is read.
 */
export function usePage(
  code: string | null,
  shown: Address,
): { state: PageState; lastReadAt: number | null } {
  const [phase, setPhase] = useState<Phase>({ kind: "reading" });
  const codeSpent = useRef(false);
  const reads = useReads(phase.kind === "reading", shown);
  const { machines, sessions, session, needsYou } = reads;
  const signedOut = readsOnScreen<Read<unknown>>(reads, shown.kind).some(({ error }) =>
    isSignedOut(error?.failure),
  );
  const signedInBefore = [machines, sessions, session, needsYou].some(({ data }) => data !== undefined);

  useEffect(() => {
    if (phase.kind !== "reading" || !signedOut) return;
    // A browser that has read once was signed in when the page opened, so a later
    // signed_out is the sign-in ending, and the link's code is not for it.
    if (code === null || codeSpent.current || signedInBefore) {
      setPhase({ kind: "stopped", reason: { kind: "signed_out" } });
      return;
    }
    codeSpent.current = true;
    setPhase({ kind: "posting" });
    void postSignIn(code).then(async (outcome) => {
      if (outcome.kind !== "signed_in") {
        setPhase({ kind: "stopped", reason: stopReasonOf(outcome) });
        return;
      }
      // The reads were off while the code was posted; `refetch` runs a disabled query too.
      const refused = readsOnScreen<Read<unknown>>(
        { machines, sessions, session, needsYou },
        shown.kind,
      );
      await Promise.all(refused.map((read) => read.refetch()));
      setPhase({ kind: "reading" });
    });
  }, [phase.kind, signedOut, signedInBefore, code, machines, sessions, session, needsYou, shown.kind]);

  const states = {
    machines: { result: machines.data, error: machines.error },
    sessions: { result: sessions.data, error: sessions.error },
    session: { result: session.data, error: session.error },
    needsYou: { result: needsYou.data, error: needsYou.error },
  };
  return {
    state: pageStateOf(phase, states, shown.kind),
    lastReadAt: lastReadAtOf(readsOnScreen<ReadState<unknown>>(states, shown.kind)),
  };
}
