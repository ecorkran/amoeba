import { UserMessageState } from "../data/constants";
import type { SendOutcome } from "../data/message-writes";

/** What became of a message, in a word. */
export const MESSAGE_STATE_WORDS: Record<UserMessageState, string> = {
  [UserMessageState.Open]: "open",
  [UserMessageState.Answered]: "answered",
  [UserMessageState.Cancelled]: "cancelled",
  [UserMessageState.Expired]: "expired",
  [UserMessageState.Undelivered]: "undelivered",
};

/** What is known of an undelivered message, which is not whether it was read (386 D4). */
export const UNDELIVERED_WORDS = "This session ended before it answered. It may have read this.";

/** Why a message or its cancelling is not known to be done; `unknown` says what may have happened. */
export function failureWords(failure: Exclude<SendOutcome, { kind: "sent" }>, unknown: string): string {
  switch (failure.kind) {
    case "not_taken":
    case "not_stored":
      return `The hub did not take it, and nothing was written: ${failure.message}`;
    case "signed_out":
      return "Nothing was written: you are signed out. Run amoeba view to sign in.";
    case "unknown":
      return `No answer from the hub: ${failure.reason}. ${unknown}`;
  }
}
