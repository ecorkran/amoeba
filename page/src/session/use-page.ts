import { useEffect, useRef, useState } from "react";

import type { Address } from "../address/addresses";
import { RefusalCode } from "../data/constants";
import { postSignIn, type SignInOutcome } from "../data/sign-in";
import { isSignedOut } from "../data/reads";
import { useReads } from "../data/use-reads";
import {
  lastReadAtOf,
  pageStateOf,
  readsOnScreen,
  type PageState,
  type Phase,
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
  const signedOut = readsOnScreen(reads, shown.kind).some(({ error }) => isSignedOut(error?.failure));
  const signedInBefore = Object.values(reads).some(({ result }) => result !== undefined);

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
      await Promise.all(readsOnScreen(reads, shown.kind).map((read) => read.refetch()));
      setPhase({ kind: "reading" });
    });
  }, [phase.kind, signedOut, signedInBefore, code, reads, shown.kind]);

  return {
    state: pageStateOf(phase, reads, shown.kind),
    lastReadAt: lastReadAtOf(readsOnScreen(reads, shown.kind)),
  };
}
