import { UserMessageState, Writing } from "../data/constants";
import type { WriteFailure } from "../data/writes";

/** When a message is seen, said before the user types (386 D8). */
export const WRITING_WORDS: Record<Writing, string> = {
  [Writing.ToldAtOnce]: "It is told at once, and reads this when its current turn ends.",
  [Writing.WhenItChecks]:
    "It sees this when it next checks its inbox. If it is sitting at its prompt, that may be only after someone types there.",
  [Writing.Behind]: "Upgrade that machine and restart this session to write to it.",
  [Writing.Ended]: "The session that asked is not running, so nothing is told.",
};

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

/** Why a write for a session is not known to be done; `unknown` says what may have happened. */
export function failureWords(
  failure: WriteFailure | { kind: "not_stored"; message: string },
  unknown: string,
): string {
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
